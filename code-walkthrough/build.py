#!/usr/bin/env python3
"""Render a code-walkthrough artifact and a terminal fallback opener.

usage: build.py <data.json> <out_dir>
writes: <out_dir>/<slug>.html  (publish with the Artifact tool)
        <out_dir>/zo           (terminal fallback: `zo <n>` opens step n in Zed)
"""

from __future__ import annotations

import html
import json
import os
import re
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).parent
ZED_CLI = os.environ.get("ZED_CLI", "zed")


def project_root(path: Path) -> Path:
    """Nearest ancestor that is its own Python project (pyproject.toml + .venv).

    Files inside a .venv belong to the project that owns that venv, so the
    search starts above it. Opening this directory as the Zed worktree is what
    lets the language server pick the right interpreter and resolve imports.
    """
    parts = path.parts
    start = Path(*parts[: parts.index(".venv")]) if ".venv" in parts else path.parent
    for d in [start, *start.parents]:
        if (d / "pyproject.toml").exists() and (d / ".venv").is_dir():
            return d
    for d in [start, *start.parents]:
        if (d / ".git").exists():
            return d
    return start


def main() -> None:
    data_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    data = json.loads(data_path.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)

    steps: dict[int, dict[str, object]] = {}
    for sec in data.get("sections", []):
        for block in sec.get("blocks", []):
            if block.get("type") == "steps":
                for s in block["items"]:
                    path = Path(str(s["path"]))
                    if not path.exists():
                        sys.exit(f"step {s['n']}: missing file {path}")
                    if s.get("line") and int(s["line"]) > len(path.read_text(errors="replace").splitlines()):
                        sys.exit(f"step {s['n']}: line {s['line']} past end of {path}")
                    s.setdefault("root", str(project_root(path)))
                    steps[int(s["n"])] = s

    title = data["title"]["en"] if isinstance(data["title"], dict) else data["title"]
    slug = re.sub(r"[^a-z0-9]+", "-", data.get("slug", title).lower()).strip("-")
    out_html = out_dir / f"{slug}.html"
    zo = out_dir / "zo"
    roots = sorted({str(s["root"]) for s in steps.values()})
    data["roots"] = roots
    data["zo"] = str(zo)

    # `</` inside the JSON would close the <script> block early.
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    page = (HERE / "template.html").read_text()
    page = page.replace("__TITLE__", html.escape(title)).replace("__DATA__", payload)
    out_html.write_text(page)

    cli = shlex.quote(ZED_CLI)
    lines = [
        "#!/bin/bash",
        "# usage: zo roots   open each project root in its own Zed window (do this first)",
        "#        zo <n>     open step n; it lands in the window whose project contains it",
        'case "$1" in',
        "  roots) " + " ; ".join(f"{cli} -n {shlex.quote(r)}" for r in roots) + " ;;",
    ]
    for n, s in sorted(steps.items()):
        target = f"{s['path']}:{s['line']}" if s.get("line") else str(s["path"])
        lines.append(f"  {n}) exec {shlex.quote(ZED_CLI)} {shlex.quote(target)} ;;")
    lines += ['  *) echo "steps: ' + " ".join(map(str, sorted(steps))) + '"; exit 1 ;;', "esac", ""]
    zo.write_text("\n".join(lines))
    zo.chmod(0o755)

    print(out_html)
    print(zo)


if __name__ == "__main__":
    main()
