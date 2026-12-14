#!/usr/bin/env python3
"""Sync the HEP-Genesis testing tree to the private GitHub repo.

Pushes: docs, ISSUES.md, SCOPE.md, research-results, run summaries +
per-case transcripts (small text), and small project metadata (boards,
findings, tex sources). Excludes: binary PDFs of arXiv papers, venvs,
downloads, any .env / key material.

Run from anywhere:  python3 scripts/sync_to_github.py [--dry]
"""
import subprocess
import sys
from pathlib import Path

BASE = Path.home() / "hep-genesis-testing"
REPO_URL = "git@github.com:nesar-ai-assistant/hep-genesis-alpha-test.git"
REPO_NAME = "hep-genesis-alpha-test"

DRY = "--dry" in sys.argv


def sh(cmd, cwd=None, capture=True, check=True):
    print(f"  $ {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=capture, shell=isinstance(cmd, str))
    if check and r.returncode != 0:
        print(r.stdout or "")
        print(r.stderr or "", file=sys.stderr)
        raise SystemExit(f"command failed: {cmd}")
    return r


def main():
    # Rebuild the flat papers/ view so GitHub has one browsable folder
    try:
        import importlib.util, pathlib
        spec = importlib.util.spec_from_file_location("build_papers", str(BASE / "scripts/build_papers.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main()
        print("[sync] papers/ rebuilt")
    except Exception as e:
        print(f"[sync] WARNING: build_papers failed: {e} (continuing)")

    if not (BASE / ".git").exists():
        print("[sync] initializing repo")
        sh(["git", "init"], cwd=BASE)
        sh(["git", "remote", "add", "origin", REPO_URL], cwd=BASE)
        sh(["git", "branch", "-M", "main"], cwd=BASE)
    # ensure remote exists & is ours
    r = sh(["git", "remote", "get-url", "origin"], cwd=BASE, capture=True)
    if REPO_URL not in r.stdout:
        raise SystemExit("origin remote is not the expected repo — aborting")

    # stage everything per .gitignore, letting git apply the rules
    print("[sync] staging (git add -A)")
    sh(["git", "add", "-A"], cwd=BASE)
    staged = sh(["git", "diff", "--cached", "--name-only"], cwd=BASE, capture=True).stdout.strip().splitlines()
    if not staged:
        print("[sync] nothing to sync")
        return
    print(f"[sync] {len(staged)} files staged")
    # safety: refuse to commit any file that looks like a secret
    bad = [f for f in staged if f.endswith((".env", ".env.")) or "secret" in f.lower() or "token" in f.lower()]
    if bad:
        raise SystemExit(f"REFUSING: suspicious files staged: {bad}")
    sizes = []
    for f in staged:
        try:
            if (BASE / f).stat().st_size > 3_000_000:
                sizes.append(f)
        except OSError:
            pass
    if sizes:
        print("[sync] large files (>3MB) staged:", sizes)
    if DRY:
        print("[sync] dry run — stopping before commit")
        return
    msg = f"testing update {__import__('datetime').date.today().isoformat()}"
    sh(["git", "commit", "-m", msg, "--quiet"], cwd=BASE)
    sh(["git", "push", "-u", "origin", "main"], cwd=BASE)
    print(f"[sync] pushed {len(staged)} files -> {REPO_URL}")


if __name__ == "__main__":
    main()
