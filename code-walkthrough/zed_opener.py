#!/usr/bin/env python3
"""Local bridge so walkthrough artifact links can open Zed.

claude.ai artifacts block custom-scheme (zed://) navigation, but plain http
links open in a new tab. This listens on 127.0.0.1 only and turns
  GET /open?path=<abs file>&line=<n>&root=<abs project dir>
into a Zed CLI call. The first time a root is seen it is opened in its own
window (`cli -n root file:line`) so the language server picks up that
project's .venv; later files from the same root go to that window.

Run from a project or workspace directory. Only existing paths under that
directory are opened. Set ZED_CLI to override the default `zed` executable.
"""

from __future__ import annotations

import html
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PORT = 17311
ZED_CLI = os.environ.get("ZED_CLI", "zed")
ALLOWED_PREFIXES = (Path.cwd().resolve(),)
_opened_roots: set[str] = set()


def _allowed(p: Path) -> bool:
    return any(p == a or a in p.parents for a in ALLOWED_PREFIXES)


def _page(title: str, body: str, status: int = 200) -> tuple[int, bytes]:
    doc = (
        "<!doctype html><meta charset=utf-8><title>" + html.escape(title) + "</title>"
        "<style>body{font:15px system-ui;margin:3rem;color:#1b2230;background:#f6f7f9}"
        "@media(prefers-color-scheme:dark){body{color:#e4e8ef;background:#12151b}}"
        "code{font:13px ui-monospace,monospace}</style>"
        "<p>" + body + "</p><script>setTimeout(()=>window.close(),600)</script>"
    )
    return status, doc.encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        if url.path == "/health":
            status, body = 200, b"ok"
        elif url.path == "/open":
            status, body = self._open(parse_qs(url.query))
        else:
            status, body = 404, b"not found"
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if body[:1] == b"<" else "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _open(self, q: dict[str, list[str]]) -> tuple[int, bytes]:
        raw = q.get("path", [""])[0]
        path = Path(raw).resolve() if raw else None
        if path is None or not path.exists() or not _allowed(path):
            return _page("Not opened", f"Refused: <code>{html.escape(raw)}</code> is missing or outside the allowed folders.", 400)
        line = q.get("line", [""])[0]
        target = f"{path}:{line}" if line.isdigit() and path.is_file() else str(path)
        root_raw = q.get("root", [""])[0]
        root = Path(root_raw).resolve() if root_raw else None
        if root is not None and root.is_dir() and _allowed(root) and str(root) not in _opened_roots:
            _opened_roots.add(str(root))
            args = [ZED_CLI, "-n", str(root)] + ([target] if target != str(root) else [])
        else:
            args = [ZED_CLI, target]
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return _page("Opened in Zed", f"Opened <code>{html.escape(target)}</code> in Zed. This tab closes itself.")

    def log_message(self, *_: object) -> None:
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
