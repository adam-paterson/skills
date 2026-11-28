#!/usr/bin/env python3
"""Bundle the UI SDK components a page uses and inline them into the page.

    inline-ui-sdk.py PAGE.html [--version 0.1.0-beta.19]

Finds every <ui-*> tag in PAGE, bundles those components and web.css with
esbuild, and writes them between <!-- ui-sdk:start --> and <!-- ui-sdk:end -->
in <head> (inserted before </head> the first time). Rerun after adding tags.
The page then makes no network request for UI SDK, which the Artifact Server
Review viewer and the Inbox preview need: both block CDN scripts and styles.
Needs node and npm. Packages are cached in ~/.cache/artifacts-skill/.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

START, END = "<!-- ui-sdk:start -->", "<!-- ui-sdk:end -->"
CACHE = Path.home() / ".cache/artifacts-skill"


def install(version: str) -> Path:
    root = CACHE / f"ui-sdk-{version}"
    if not (root / "node_modules/@ui-sdk/web/package.json").is_file():
        root.mkdir(parents=True, exist_ok=True)
        (root / "package.json").write_text('{"private": true}\n')
        subprocess.run(
            ["npm", "install", "--silent", "--no-audit", "--no-fund",
             f"@ui-sdk/web@{version}", f"@ui-sdk/core@{version}", "esbuild@0.25"],
            cwd=root, check=True,
        )
    return root


def components(root: Path, html: str) -> list[str]:
    exports = json.loads((root / "node_modules/@ui-sdk/web/package.json").read_text())["exports"]
    known = {key[2:] for key in exports if key.startswith("./") and key != "./package.json"}
    found = set()
    for tag in set(re.findall(r"<ui-([a-z][a-z0-9-]*)", html)):
        parts = tag.split("-")
        # Longest known prefix: ui-alert-dialog-content -> alert-dialog.
        name = next(("-".join(parts[:n]) for n in range(len(parts), 0, -1) if "-".join(parts[:n]) in known), None)
        if name is None:
            sys.exit(f"<ui-{tag}> matches no UI SDK component; check the tag name")
        found.add(name)
    return sorted(found)


def bundle(root: Path, names: list[str]) -> str:
    entry = root / "entry.js"
    entry.write_text("".join(f'import "@ui-sdk/web/{n}";\n' for n in names))
    out = subprocess.run(
        ["node_modules/.bin/esbuild", "entry.js", "--bundle", "--format=esm", "--minify", "--log-level=warning"],
        cwd=root, check=True, capture_output=True, text=True,
    ).stdout
    css = (root / "node_modules/@ui-sdk/web/browser/web.css").read_text()
    # Keep a literal "</" from closing the inline element early.
    out, css = out.replace("</script", "<\\/script"), css.replace("</style", "<\\/style")
    return f"{START}\n<style>{css}</style>\n<script type=\"module\">{out}</script>\n{END}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("page", type=Path)
    parser.add_argument("--version", default="0.1.0-beta.19")
    args = parser.parse_args()
    html = args.page.read_text()
    root = install(args.version)
    stripped = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
    names = components(root, stripped)
    if not names:
        sys.exit("no <ui-*> tags found; nothing to inline")
    block = bundle(root, names)
    if START in html:
        html = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, html, count=1, flags=re.S)
    elif "</head>" in html:
        html = html.replace("</head>", block + "\n</head>", 1)
    else:
        sys.exit("no </head> in page")
    args.page.write_text(html)
    print(f"inlined UI SDK {args.version}: {', '.join(names)} ({len(block) // 1024} KB)")


if __name__ == "__main__":
    main()
