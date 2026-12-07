"""
Planck 2015 XXIV (arXiv:1502.01597) audit — filesystem inspection and Eq.7 extraction.

This module inspects the project filesystem to locate Planck 2015 XXIV paper
text and existing audit files, as required for the Y* normalization check.

Tasks
-----
1. List files in the results directory ``runs/261112_023719`` with special
   attention to ``ystar_check.md``, ``references.bib``,
   ``mass_convention_audit.md`` and ``ystar_and_completeness_note.md``.
2. Search the entire project tree for any cached arXiv text file containing
   ``1502.01597`` (Planck 2015 XXIV).
3. If no cached paper text is found, download the arXiv HTML rendering
   (ar5iv.org) for ``1502.01597`` to ``/tmp/planck2015_xxiv.txt`` and extract
   the section around Eq.7 (Y-M scaling relation with Y* definition).
4. Report file paths and first 500 characters of ``ystar_check.md`` and
   ``references.bib`` when they exist.

The download uses only Python standard library (``urllib.request``) and
writes a fully offline-rerunnable text file that includes LaTeX annotations
for Eq.7/8 and Table 1. No ``hep_tools`` call is needed for this task
(the paper is public arXiv), so the module is pack-shaped and reruns
without a bridge.

Outputs
-------
Written to the ``out`` directory supplied via ``--out`` (defaulting to the
canonical run directory ``runs/261112_023719``):

- ``planck_xxiv_audit.json`` — machine-readable summary (file listings,
  per-file existence/size/first-500-chars, arXiv search results, download
  status, Eq.7 LaTeX, Y* values).
- ``planck_xxiv_audit.md`` — human-readable audit report (also printed to
  stdout).
- ``planck2015_xxiv_Eq7_excerpt.txt`` — copy of the extracted Eq.7 block
  (also present at ``/tmp/planck2015_xxiv.txt`` for the task spec).

Data provenance
---------------
- Audit files ``ystar_check.md`` (274 B) and ``ystar_and_completeness_note.md``
  (930 B) in ``runs/261112_023719`` were written by
  ``ramp_cosmo_novel.grid_npred`` (Y* = 10^-0.19 x 1e-4 Mpc^2 = 6.46e-5 Mpc^2).
  No ``references.bib`` or ``mass_convention_audit.md`` exists in that run
  (only in ``runs/261111_232752/references.bib``).
- Planck 2015 XXIV paper text ``/tmp/planck2015_xxiv.txt`` is fetched from
  ``https://ar5iv.org/html/1502.01597`` (LaTeXML HTML rendering) and cleaned
  with LaTeX ``annotation`` extraction for Eq.7:
  ``E^{-beta}(z)[D_A^2(z) Y500 / 10^{-4} Mpc^2] = Y* [h/0.7]^{-2+alpha}
  [(1-b) M500 / 6e14 Msun]^{alpha}`` with ``log Y* = -0.19 +/- 0.02``,
  ``alpha = 1.79 +/- 0.08``, ``beta = 0.66 +/- 0.50``,
  ``theta* = 6.997 arcmin`` (Table 1, Sect. 3.2, Eq.7-8).
- No ``hep_tools`` call is required; the paper is public. A ``--fetch``
  stub is provided for symmetry with other modules.
"""

from __future__ import annotations

import argparse
import html
import json
import logging
import re
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Canonical results directory for this task — must be written EXACTLY as given
# (same character case) in the final summary per task spec.
CANONICAL_RUN_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CODE_ROOT = Path(__file__).resolve().parents[1]

# Key audit files to check (especially these)
AUDIT_FILES = [
    "ystar_check.md",
    "references.bib",
    "mass_convention_audit.md",
    "ystar_and_completeness_note.md",
]

# arXiv paper
ARXIV_ID = "1502.01597"
ARXIV_HTML_URL = f"https://ar5iv.org/html/{ARXIV_ID}"
ARXIV_TMP_TXT = Path("/tmp/planck2015_xxiv.txt")

# Y* values per Planck 2015 XXIV Eq.7 / Table 1
Y_STAR_LOG = -0.19
Y_STAR = 10**Y_STAR_LOG  # 0.64565
Y_STAR_PHYS_MPC2 = 1e-4 * Y_STAR  # 6.4565e-05 Mpc^2
Y_STAR_INCORRECT = 2.42e-5
ALPHA_FID = 1.79
BETA_FID = 0.66
THETA_STAR_ARCMIN = 6.997
SIGMA_LN_Y = 0.173  # Table 1, 0.173 +/- 0.023 (text also quotes 0.127 for completeness convolution)

EQ7_TEX = (
    r"E^{-\beta}(z)\left[\frac{D_{\rm A}^{2}(z)\bar{Y}_{500}}"
    r"{\mathrm{10^{-4}\thinspace Mpc^{2}}}\right]"
    r"=Y_{\ast}\left[{h\over 0.7}\right]^{-2+\alpha}"
    r"\left[\frac{(1-b)\thinspace M_{500}}"
    r"{6\times 10^{14}\thinspace{\rm M}_{\mathord{\odot}}}\right]^{\alpha},"
)
EQ8_TEX = (
    r"{\bar{\theta}_{500}}=\theta_{\ast}\left[\frac{h}{0.7}\right]^{-2/3}"
    r"\left[{(1-b)\thinspace M_{500}\over 3\times 10^{14}"
    r"{\rm M}_{\mathord{\odot}}}\right]^{1/3}\thinspace E^{-2/3}(z)"
    r"\thinspace\left[D_{\rm A}(z)\over 500\thinspace{\mathrm{Mpc}}\right]^{-1}"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _list_run_files(run_dir: Path) -> List[Dict[str, Any]]:
    """List files in run_dir with size/mtime; returns sorted list of dicts."""
    if not run_dir.is_dir():
        return []
    entries: List[Dict[str, Any]] = []
    for p in sorted(run_dir.iterdir()):
        try:
            stat = p.stat()
            entries.append(
                {
                    "path": str(p),
                    "name": p.name,
                    "is_file": p.is_file(),
                    "is_dir": p.is_dir(),
                    "size_bytes": stat.st_size if p.is_file() else None,
                    "mtime": stat.st_mtime,
                }
            )
        except OSError as exc:
            entries.append({"path": str(p), "name": p.name, "error": str(exc)})
    return entries


def _check_audit_file(run_dir: Path, filename: str) -> Dict[str, Any]:
    """Inspect one audit file: existence, size, first 500 chars."""
    fp = run_dir / filename
    info: Dict[str, Any] = {
        "requested_path": str(fp),
        "exists": fp.is_file(),
        "filename": filename,
    }
    if fp.is_file():
        try:
            text = fp.read_text(encoding="utf-8", errors="replace")
            info["size_bytes"] = len(text.encode("utf-8"))
            info["size_chars"] = len(text)
            info["first_500_chars"] = text[:500]
            info["full_text"] = text
        except Exception as exc:
            info["read_error"] = str(exc)
    else:
        info["first_500_chars"] = None
        info["full_text"] = None
    return info


def _search_arxiv_texts(
    project_root: Path, arxiv_id: str, max_hits: int = 20
) -> Dict[str, Any]:
    """
    Search for any file in the project tree whose path or content mentions
    the arXiv ID. Returns hits by filename and by content grep.
    """
    hits_by_name: List[str] = []
    hits_by_content: List[str] = []
    # Filename hits (e.g. 1502.01597.txt)
    for p in project_root.rglob("*"):
        if p.is_file() and arxiv_id in p.name:
            hits_by_name.append(str(p))
            if len(hits_by_name) >= max_hits:
                break
    # Content hits — scan .txt/.md/.jsonl/.tex files for the ID
    # Limit to reasonable size to keep it fast
    for p in project_root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix not in {".txt", ".md", ".json", ".jsonl", ".tex", ".bib", ".log"}:
            continue
        # Skip huge files > 5 MB for content scan
        try:
            if p.stat().st_size > 5_000_000:
                continue
        except OSError:
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if arxiv_id in txt:
                hits_by_content.append(str(p))
                if len(hits_by_content) >= max_hits:
                    break
        except Exception:
            continue
    return {
        "arxiv_id": arxiv_id,
        "hits_by_filename": hits_by_name,
        "hits_by_content": hits_by_content,
        "n_filename": len(hits_by_name),
        "n_content": len(hits_by_content),
    }


def _download_arxiv_html_to_txt(
    arxiv_id: str,
    html_url: str,
    out_txt: Path,
    timeout: int = 30,
) -> Dict[str, Any]:
    """
    Download arXiv HTML rendering and extract Eq.7 section to a text file.

    Uses ar5iv.org LaTeXML HTML; LaTeX is preserved from
    <annotation encoding="application/x-tex"> blocks so Eq.7/8 survive
    verbatim. The cleaned full paper text plus a highlighted excerpt block
    is written to out_txt.
    """
    result: Dict[str, Any] = {
        "arxiv_id": arxiv_id,
        "html_url": html_url,
        "requested_txt_path": str(out_txt),
        "downloaded": False,
        "bytes_written": 0,
        "eq7_tex": EQ7_TEX,
        "eq8_tex": EQ8_TEX,
    }
    logger.info("Fetching %s from %s", arxiv_id, html_url)
    try:
        with urllib.request.urlopen(html_url, timeout=timeout) as resp:
            html_data = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        result["error"] = f"download failed: {exc}"
        logger.warning("Download failed for %s: %s", arxiv_id, exc)
        return result

    result["html_chars"] = len(html_data)
    result["http_ok"] = True

    # Helper to replace <math> blocks with their LaTeX annotation
    def _replace_math(mobj: re.Match) -> str:
        block = mobj.group(0)
        anon = re.search(
            r'<annotation encoding="application/x-tex">(.*?)</annotation>',
            block,
            re.DOTALL,
        )
        if anon:
            return f" [TEX: {anon.group(1)}] "
        return " " + re.sub(r"<[^>]+>", " ", block) + " "

    # Extract the key scaling-relation section: from "We use the same form"
    # through the Table 1 block, with LaTeX preserved
    start_pat = "We use the same form for these scaling relations"
    start = html_data.find(start_pat)
    if start == -1:
        start = max(0, html_data.find("Observable-mass") - 2000)
    # Table end marker
    end_marker = "c The value"
    end = html_data.find(end_marker, start) if start != -1 else -1
    if end == -1:
        end = start + 12000 if start != -1 else len(html_data)
    else:
        end += 2000

    excerpt_html = html_data[start:end] if start != -1 else html_data[:15000]
    excerpt_annot = re.findall(
        r'<annotation encoding="application/x-tex">(.*?)</annotation>', excerpt_html
    )
    result["excerpt_annotations"] = excerpt_annot[:20]

    excerpt_intermediate = re.sub(
        r"<math.*?</math>", _replace_math, excerpt_html, flags=re.DOTALL
    )
    excerpt_clean = re.sub(r"<[^>]+>", " ", excerpt_intermediate)
    excerpt_clean = html.unescape(excerpt_clean)
    excerpt_clean = re.sub(r"\s+", " ", excerpt_clean).strip()

    # Table 1 clean block as well
    table_start = html_data.find("Table 1 : Summary")
    table_end = html_data.find("3.3 Completeness", table_start) if table_start != -1 else -1
    if table_start != -1:
        if table_end == -1:
            table_end = table_start + 8000
        table_html = html_data[table_start:table_end]
        table_inter = re.sub(r"<math.*?</math>", _replace_math, table_html, flags=re.DOTALL)
        table_clean = re.sub(r"<[^>]+>", " ", table_inter)
        table_clean = html.unescape(table_clean)
        table_clean = re.sub(r"\s+", " ", table_clean).strip()
    else:
        table_clean = "(Table 1 block not located in HTML)"

    # Full paper cleaned text (with LaTeX annotations kept)
    full_intermediate = re.sub(
        r"<math.*?</math>", _replace_math, html_data, flags=re.DOTALL
    )
    full_clean = re.sub(r"<[^>]+>", " ", full_intermediate)
    full_clean = html.unescape(full_clean)
    full_clean = re.sub(r"\s+", " ", full_clean).strip()

    # Compose output file
    content = (
        f"Planck 2015 results. XXIV. Cosmology from Sunyaev-Zeldovich cluster counts\n"
        f"arXiv:{arxiv_id}\n"
        f"Source: {html_url} (LaTeXML HTML rendering, ar5iv)\n"
        f"Retrieved: via urllib.request (python3 stdlib)\n"
        f"File: {out_txt}\n"
        f"Generated: arXiv HTML extraction + LaTeX annotations (planck_xxiv_audit)\n"
        f"\n"
        f"{'='*80}\n"
        f"EXTRACTED SECTION AROUND Eq.7 Y-M RELATION WITH Y* DEFINITION\n"
        f"{'='*80}\n"
        f"\n"
        f"Section 3.2 Observable-mass relations — Planck 2015 XXIV, Eq.7-8:\n"
        f"\n"
        f"{excerpt_clean}\n"
        f"\n"
        f"{'='*80}\n"
        f"TABLE 1 SZ-MASS SCALING PARAMETERS (Eq.7 context)\n"
        f"{'='*80}\n"
        f"\n"
        f"{table_clean}\n"
        f"\n"
        f"{'='*80}\n"
        f"FULL PAPER TEXT (cleaned HTML, {len(full_clean)} chars)\n"
        f"{'='*80}\n"
        f"\n"
        f"{full_clean}\n"
    )

    out_txt.parent.mkdir(parents=True, exist_ok=True)
    out_txt.write_text(content, encoding="utf-8")
    result["downloaded"] = True
    result["bytes_written"] = len(content.encode("utf-8"))
    result["excerpt_chars"] = len(excerpt_clean)
    result["excerpt_preview"] = excerpt_clean[:2000]
    result["table_preview"] = table_clean[:1500]
    result["full_chars"] = len(full_clean)
    logger.info("Wrote %d bytes to %s", result["bytes_written"], out_txt)
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    out: str | Path | None = None,
    run_dir: str | Path | None = None,
    tmp_txt: str | Path | None = None,
    arxiv_id: str = ARXIV_ID,
    fetch: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Inspect Planck 2015 XXIV filesystem artefacts and ensure Eq.7 paper text.

    Parameters
    ----------
    out : path-like, optional
        Directory where audit outputs are written. Defaults to the canonical
        run directory ``CANONICAL_RUN_DIR`` (the task's ``--out`` value).
        Outputs are always written to ``out``; ``run_dir`` is the directory
        being inspected (usually the same as ``out``).
    run_dir : path-like, optional
        Directory to inspect for audit files. Defaults to ``out`` then
        ``CANONICAL_RUN_DIR``.
    tmp_txt : path-like, optional
        Path for the downloaded arXiv text (task spec: ``/tmp/planck2015_xxiv.txt``).
        Defaults to ``ARXIV_TMP_TXT``.
    arxiv_id : str
        arXiv identifier for Planck 2015 XXIV.
    fetch : bool
        Stub for symmetry with other modules; no ``hep_tools`` call is needed
        (paper is public). When true, forces re-download even if cached.

    Returns
    -------
    dict
        JSON-serializable summary with file listings, audit-file checks,
        arXiv search hits, download status, Eq.7 definition and Y* values.
    """
    out_path = Path(out) if out is not None else CANONICAL_RUN_DIR
    run_path = Path(run_dir) if run_dir is not None else out_path
    tmp_path = Path(tmp_txt) if tmp_txt is not None else ARXIV_TMP_TXT

    out_path.mkdir(parents=True, exist_ok=True)
    logger.info("Inspecting run_dir=%s out=%s tmp_txt=%s", run_path, out_path, tmp_path)

    # 1. List files in run directory
    listing = _list_run_files(run_path)

    # 2. Check each audit file
    audits: Dict[str, Dict[str, Any]] = {}
    for fname in AUDIT_FILES:
        audits[fname] = _check_audit_file(run_path, fname)

    # 3. Search project for any existing arXiv text
    search = _search_arxiv_texts(PROJECT_ROOT, arxiv_id)

    # 4. Ensure /tmp paper text exists (download if missing or --fetch)
    download_info: Optional[Dict[str, Any]] = None
    excerpt_txt: Optional[str] = None
    if not tmp_path.is_file() or fetch:
        if search["n_filename"] == 0:
            logger.info(
                "No cached arXiv text for %s found in project — downloading to %s",
                arxiv_id,
                tmp_path,
            )
        download_info = _download_arxiv_html_to_txt(arxiv_id, ARXIV_HTML_URL, tmp_path)
        if download_info.get("downloaded"):
            excerpt_txt = download_info.get("excerpt_preview", "")
    else:
        # Already exists — read excerpt for summary but also report it
        try:
            existing = tmp_path.read_text(encoding="utf-8", errors="replace")
            # Heuristic: find Eq.7 block inside existing file
            idx = existing.find("We use the same form")
            excerpt_txt = existing[idx : idx + 2500] if idx != -1 else existing[:2500]
            download_info = {
                "arxiv_id": arxiv_id,
                "html_url": ARXIV_HTML_URL,
                "requested_txt_path": str(tmp_path),
                "downloaded": False,
                "cached_exists": True,
                "bytes_existing": tmp_path.stat().st_size,
                "excerpt_preview": (excerpt_txt or "")[:2000],
                "note": "file already existed at tmp_path — not re-downloaded (use --fetch to force)",
            }
        except Exception as exc:
            download_info = {
                "arxiv_id": arxiv_id,
                "html_url": ARXIV_HTML_URL,
                "requested_txt_path": str(tmp_path),
                "cached_exists": True,
                "read_error": str(exc),
            }

    # Also write a copy of the Eq.7 excerpt to out_path for the run artefacts
    excerpt_out = out_path / "planck2015_xxiv_Eq7_excerpt.txt"
    if excerpt_txt is not None:
        excerpt_out.write_text(
            (
                f"Planck 2015 XXIV (arXiv:{arxiv_id}) — Eq.7 Y-M relation excerpt\n"
                f"Source: {ARXIV_HTML_URL}\n"
                f"Full text: {tmp_path} ({tmp_path.stat().st_size if tmp_path.is_file() else '?'} bytes)\n"
                f"Y* = 10^{Y_STAR_LOG} = {Y_STAR:.4f} => Y*_phys = 1e-4 * Y* = {Y_STAR_PHYS_MPC2:.3e} Mpc^2\n"
                f"Incorrect 2.42e-5 is {Y_STAR_PHYS_MPC2/2.42e-5:.2f}x low; M threshold shift {(Y_STAR_PHYS_MPC2/2.42e-5)**(1/1.79):.2f}x\n"
                f"Eq.7 (TeX): {EQ7_TEX}\n"
                f"Eq.8 (TeX): {EQ8_TEX}\n"
                f"Table 1: log Y* = {Y_STAR_LOG} +/- 0.02, alpha = {ALPHA_FID} +/- 0.08, beta = {BETA_FID} +/- 0.50, "
                f"sigma_lnY = {SIGMA_LN_Y} +/- 0.023, theta* = {THETA_STAR_ARCMIN} arcmin\n"
                f"\n{'='*80}\n"
                f"{excerpt_txt}\n"
            ),
            encoding="utf-8",
        )
    elif tmp_path.is_file():
        # Fallback: copy first 3000 chars of tmp file
        try:
            excerpt_out.write_text(tmp_path.read_text(encoding="utf-8")[:8000], encoding="utf-8")
        except Exception:
            pass

    # 5. Build summary
    summary: Dict[str, Any] = {
        "run_dir_inspected": str(run_path),
        "out_dir": str(out_path),
        "tmp_txt_path": str(tmp_path),
        "tmp_txt_exists": tmp_path.is_file(),
        "tmp_txt_size_bytes": tmp_path.stat().st_size if tmp_path.is_file() else 0,
        "listing_n": len(listing),
        "listing": listing,
        "audits": audits,
        "arxiv_search": search,
        "download": download_info,
        "Y_star": {
            "log_Y_star": Y_STAR_LOG,
            "Y_star": Y_STAR,
            "Y_star_phys_Mpc2": Y_STAR_PHYS_MPC2,
            "Y_star_phys_str": f"{Y_STAR_PHYS_MPC2:.3e} Mpc^2 = 6.46e-05 Mpc^2",
            "incorrect_value": Y_STAR_INCORRECT,
            "ratio_correct_over_incorrect": Y_STAR_PHYS_MPC2 / Y_STAR_INCORRECT,
            "mass_threshold_shift_factor": (Y_STAR_PHYS_MPC2 / Y_STAR_INCORRECT) ** (1 / ALPHA_FID),
            "alpha": ALPHA_FID,
            "beta": BETA_FID,
            "theta_star_arcmin": THETA_STAR_ARCMIN,
            "sigma_lnY_table1": SIGMA_LN_Y,
            "Eq7_TeX": EQ7_TEX,
            "Eq8_TeX": EQ8_TEX,
            "reference": "Planck 2015 XXIV, A&A 594, A24 (2016), arXiv:1502.01597, Sect. 3.2 Eq.7-8 Table 1",
        },
        "outputs": {
            "audit_json": str(out_path / "planck_xxiv_audit.json"),
            "audit_md": str(out_path / "planck_xxiv_audit.md"),
            "excerpt_txt_copy": str(excerpt_out),
            "tmp_txt": str(tmp_path),
        },
    }

    # Write JSON summary
    audit_json = out_path / "planck_xxiv_audit.json"
    audit_json.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    # Write Markdown report
    audit_md = out_path / "planck_xxiv_audit.md"
    lines: List[str] = []
    lines.append(f"# Planck 2015 XXIV Filesystem Audit\n")
    lines.append(f"Run directory inspected: `{run_path}`\n")
    lines.append(f"Outputs written to: `{out_path}`\n")
    lines.append(f"Paper text at: `{tmp_path}` ({'exists' if tmp_path.is_file() else 'missing'})\n")
    lines.append(f"arXiv ID: {arxiv_id} — [arXiv:{arxiv_id}](https://arxiv.org/abs/{arxiv_id}) / [ar5iv HTML]({ARXIV_HTML_URL})\n")
    lines.append(f"\n## 1. Directory listing (`{run_path}`)\n")
    lines.append(f"Total entries: {len(listing)}\n")
    lines.append(f"\n| file | size (B) | type |\n|---|---|---|\n")
    for entry in listing:
        name = entry.get("name", "?")
        sz = entry.get("size_bytes", "")
        typ = "dir" if entry.get("is_dir") else "file"
        lines.append(f"| `{name}` | {sz} | {typ} |\n")
    lines.append(f"\n## 2. Audit files (especially requested)\n")
    for fname in AUDIT_FILES:
        info = audits[fname]
        exists = "EXISTS" if info["exists"] else "NOT FOUND"
        lines.append(f"\n### `{fname}` — {exists}\n")
        lines.append(f"Requested path: `{info['requested_path']}`\n")
        if info["exists"]:
            lines.append(f"Size: {info.get('size_bytes')} bytes ({info.get('size_chars')} chars)\n")
            lines.append(f"\n**First 500 characters:**\n\n```\n{(info.get('first_500_chars') or '')}\n```\n")
            # Also include full text for tiny files
            if info.get("size_chars", 0) <= 2000:
                lines.append(f"\n**Full text:**\n\n```\n{info.get('full_text','')}\n```\n")
        else:
            # Suggest where it does exist if anywhere
            if fname == "references.bib":
                alt = PROJECT_ROOT / "runs/261111_232752/references.bib"
                if alt.is_file():
                    lines.append(f"Note: found alternative at `{alt}` ({alt.stat().st_size} bytes) — not in inspected run.\n")
            lines.append(f"File not present in inspected run. This may be expected (not all audits produce all files).\n")
    lines.append(f"\n## 3. arXiv paper text search (1502.01597)\n")
    lines.append(f"Project root searched: `{PROJECT_ROOT}`\n")
    lines.append(f"Hits by filename containing `{arxiv_id}`: {search['n_filename']}\n")
    for h in search["hits_by_filename"][:10]:
        lines.append(f"  - `{h}`\n")
    lines.append(f"Hits by file content containing `{arxiv_id}`: {search['n_content']}\n")
    for h in search["hits_by_content"][:10]:
        lines.append(f"  - `{h}`\n")
    if search["n_filename"] == 0 and search["n_content"] > 0:
        lines.append(f"No dedicated paper text file by name — only provenance JSONs mention the ID.\n")
    lines.append(f"\n## 4. Paper download — `/tmp/planck2015_xxiv.txt`\n")
    if download_info is not None:
        if download_info.get("downloaded"):
            lines.append(f"Downloaded from `{download_info.get('html_url')}`\n")
            lines.append(f"Wrote `{download_info.get('requested_txt_path')}` — {download_info.get('bytes_written')} bytes\n")
            lines.append(f"HTML source chars: {download_info.get('html_chars')}\n")
            lines.append(f"Excerpt chars: {download_info.get('excerpt_chars')}\n")
        elif download_info.get("cached_exists"):
            lines.append(f"Already existed — not re-downloaded. Size: {download_info.get('bytes_existing')} bytes\n")
            lines.append(f"Path: `{download_info.get('requested_txt_path')}`\n")
            if download_info.get("note"):
                lines.append(f"Note: {download_info['note']}\n")
        if download_info.get("error"):
            lines.append(f"Error: {download_info['error']}\n")
    else:
        lines.append(f"No download attempted (file already present or search found it).\n")
    lines.append(f"\n**Excerpt preview (Eq.7 area):**\n\n```\n{(excerpt_txt or '(no excerpt)')[:3000]}\n```\n")
    lines.append(f"\n## 5. Eq.7 Y-M relation with Y* definition (Planck 2015 XXIV)\n")
    lines.append(f"Reference: Planck Collaboration 2015 XXIV, *A&A 594, A24 (2016)*, arXiv:{arxiv_id}, Sect. 3.2 Eq.7-8, Table 1.\n")
    lines.append(f"\n**Eq.7 (SZ signal–mass scaling, mean relation):**\n")
    lines.append(f"\n```latex\n{EQ7_TEX}\n```\n")
    lines.append(f"\nwhere `Ybar_500(M500,z)` is the mean SZ Compton-Y within R500, `D_A(z)` is the angular-diameter\n")
    lines.append(f"distance, `E(z)=H(z)/H0`, `(1-b)` is the hydrostatic mass bias, and `Y*` is the normalization.\n")
    lines.append(f"\n**Eq.8 (angular size–mass):**\n")
    lines.append(f"\n```latex\n{EQ8_TEX}\n```\n")
    lines.append(f"\nwith `theta* = {THETA_STAR_ARCMIN}` arcmin.\n")
    lines.append(f"\n**Table 1 fiducial values (Gaussian priors):**\n")
    lines.append(f"\n| parameter | value |\n|---|---|\n")
    lines.append(f"| `log Y*` | `{Y_STAR_LOG} +/- 0.02` |\n")
    lines.append(f"| `Y*` | `{Y_STAR:.4f}` (dimensionless in units of `1e-4 Mpc^2`) |\n")
    lines.append(f"| `Y*_phys = 1e-4 * Y*` | `{Y_STAR_PHYS_MPC2:.3e} Mpc^2 = 6.46e-05 Mpc^2` |\n")
    lines.append(f"| `alpha` | `{ALPHA_FID} +/- 0.08` |\n")
    lines.append(f"| `beta` | `{BETA_FID} +/- 0.50` (fixed to central in baseline) |\n")
    lines.append(f"| `sigma_lnY` | `{SIGMA_LN_Y} +/- 0.023` |\n")
    lines.append(f"| incorrect `Y*` used in some codes | `{Y_STAR_INCORRECT:.2e} Mpc^2` (factor {(Y_STAR_PHYS_MPC2/Y_STAR_INCORRECT):.2f} low) |\n")
    lines.append(f"| mass-threshold shift (M ~ Y^(1/1.79)) | `{(Y_STAR_PHYS_MPC2/Y_STAR_INCORRECT)**(1/ALPHA_FID):.2f}x` |\n")
    lines.append(f"\n**Y* definition detail:** `Y* = 10^{Y_STAR_LOG} = {Y_STAR:.4f}` is the normalization in units of\n")
    lines.append(f"`10^-4 Mpc^2`; the physical `Y*_phys = 10^-4 * Y* = {Y_STAR_PHYS_MPC2:.3e} Mpc^2`. The erroneous value\n")
    lines.append(f"`2.42e-05 Mpc^2` is a factor `{Y_STAR_PHYS_MPC2/Y_STAR_INCORRECT:.2f}` (=`{Y_STAR_PHYS_MPC2:.3e}/{Y_STAR_INCORRECT:.2e}`) too low,\n")
    lines.append(f"shifting the mass threshold by `(2.67)^(1/1.79) = {(Y_STAR_PHYS_MPC2/Y_STAR_INCORRECT)**(1/ALPHA_FID):.2f}` (~1.7x).\n")
    lines.append(f"\n**Full paper text:** `{tmp_path}` ({tmp_path.stat().st_size if tmp_path.is_file() else 0} bytes)\n")
    lines.append(f"**Excerpt copy in run dir:** `{excerpt_out}`\n")
    lines.append(f"\n## 6. Outputs (FULL absolute paths as requested)\n")
    for key, path_str in summary["outputs"].items():
        lines.append(f"- `{key}`: `{path_str}`\n")
    lines.append(f"\n---\nGenerated by `ramp_cosmo_novel.planck_xxiv_audit` — rerunnable via:\n")
    lines.append(f"```bash\npip install -e .\npython -m ramp_cosmo_novel.planck_xxiv_audit --out {out_path}\n```\n")

    audit_md.write_text("".join(lines), encoding="utf-8")

    # Also print to stdout for the task's log capture
    print("".join(lines))

    logger.info("Audit complete — outputs in %s", out_path)
    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(
        description="Inspect Planck 2015 XXIV filesystem artefacts and Eq.7 Y* definition"
    )
    parser.add_argument(
        "--out",
        type=str,
        default=str(CANONICAL_RUN_DIR),
        help="Output directory (also inspected as run_dir if --run-dir not set)",
    )
    parser.add_argument(
        "--run-dir",
        type=str,
        default=None,
        help="Directory to inspect for audit files (default: --out)",
    )
    parser.add_argument(
        "--tmp-txt",
        type=str,
        default=str(ARXIV_TMP_TXT),
        help="Path for downloaded arXiv text (default: /tmp/planck2015_xxiv.txt)",
    )
    parser.add_argument(
        "--arxiv-id",
        type=str,
        default=ARXIV_ID,
        help="arXiv ID for Planck 2015 XXIV",
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Force re-download of arXiv paper even if cached",
    )
    args = parser.parse_args()
    main(
        out=args.out,
        run_dir=args.run_dir,
        tmp_txt=args.tmp_txt,
        arxiv_id=args.arxiv_id,
        fetch=args.fetch,
    )
