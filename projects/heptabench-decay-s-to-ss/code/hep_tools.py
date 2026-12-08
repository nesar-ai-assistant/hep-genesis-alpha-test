"""Client for the research tools of HEP-Genesis-Agent (standard library only).

Code written by a coding task calls the same verified tools the research
agent uses (emulators, catalog queries, literature search, facility status)
instead of re-implementing them. While a task runs inside the app or the
headless CLI, the harness exports 'HEP_TOOLS_URL' and 'HEP_TOOLS_TOKEN'
and every call is recorded in the project's provenance ledger with an id
('tc-...') you can cite. Outside the app the bridge is absent: pass a
'cache' directory so fetched inputs are stored under 'data/' and the
analysis reruns from the cache.

Usage::

    from hep_tools import call, list_tools, available

    res = call("baryon_suppression", z=0.0, model="spk", cache="data/cache")
    res.text    # the tool's text result
    res.data    # parsed JSON when the result is JSON, else None
    res.files   # files the tool wrote (absolute paths)
    res.id      # provenance id (tc-...), cite it in the README

Tools are listed with their parameters in TOOLS.md next to this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path


class ToolsUnavailable(RuntimeError):
    """The tool bridge is not reachable (running outside the app or CLI)."""


class ToolError(RuntimeError):
    """The tool ran and reported an error; 'result' holds the details."""

    def __init__(self, result: "ToolResult"):
        super().__init__(result.text)
        self.result = result


@dataclass
class ToolResult:
    """One tool call: result text, parsed JSON (if any), files and provenance id."""

    tool: str
    text: str
    files: list[str] = field(default_factory=list)
    id: str = ""
    ok: bool = True

    @property
    def data(self):
        """The result parsed as JSON, or None when it is not JSON."""
        try:
            return json.loads(self.text)
        except ValueError:
            return None


def available() -> bool:
    """True when the harness exported the bridge for this process."""
    return bool(os.environ.get("HEP_TOOLS_URL") and os.environ.get("HEP_TOOLS_TOKEN"))


def _request(path: str, payload: dict | None = None) -> dict:
    if not available():
        raise ToolsUnavailable(
            "HEP_TOOLS_URL/HEP_TOOLS_TOKEN are not set: run this inside a coding task of the app "
            "or the CLI, or rerun from the cached inputs under data/."
        )
    url = os.environ["HEP_TOOLS_URL"].rstrip("/") + path
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, method="POST" if body else "GET")
    req.add_header("Authorization", "Bearer " + os.environ["HEP_TOOLS_TOKEN"])
    req.add_header("Content-Type", "application/json")
    # The bridge is on the loopback interface: never route it through a
    # proxy from the environment (facility and CI proxies are common).
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=3600) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise ToolsUnavailable(f"tool bridge answered HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ToolsUnavailable(f"tool bridge not reachable: {exc.reason}") from exc


def list_tools() -> list[dict]:
    """The tools available to this code: name, server, description, parameters."""
    return _request("/tools").get("tools", [])


def _cache_file(cache: str | os.PathLike, name: str, args: dict) -> Path:
    key = hashlib.sha256(json.dumps([name, args], sort_keys=True, default=str).encode()).hexdigest()[:16]
    return Path(cache) / f"{name}-{key}.json"


def call(name: str, cache: str | os.PathLike | None = None, **args) -> ToolResult:
    """Call a research tool by name with keyword arguments.

    Parameters
    ----------
    name : str
        Tool name exactly as listed in TOOLS.md.
    cache : path-like, optional
        Directory for cached results (use a folder under 'data/'). A cached
        result is returned without calling the tool, which also makes the
        code rerunnable outside the app.
    **args
        The tool's parameters.

    Raises
    ------
    ToolError
        The tool reported an error ('exc.result' has the text).
    ToolsUnavailable
        No bridge and no cached result.
    """
    cached = _cache_file(cache, name, args) if cache is not None else None
    if cached is not None and cached.is_file():
        rec = json.loads(cached.read_text(encoding="utf-8"))
        return ToolResult(tool=name, text=rec["text"], files=rec.get("files", []), id=rec.get("id", ""), ok=True)
    out = _request("/call", {"tool": name, "args": args})
    res = ToolResult(
        tool=name,
        text=str(out.get("text", "")),
        files=list(out.get("files", [])),
        id=str(out.get("tool_call_id", "")),
        ok=not out.get("is_error", False),
    )
    if not res.ok:
        raise ToolError(res)
    if cached is not None:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps({"tool": name, "args": args, "text": res.text, "files": res.files,
                                      "id": res.id}, indent=1, default=str), encoding="utf-8")
    return res
