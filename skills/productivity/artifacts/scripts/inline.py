#!/usr/bin/env python3
"""Make a page self-contained: inline its scripts and stylesheets.

    inline.py PAGE.html                         inline every remote <script src> and stylesheet <link>
    inline.py PAGE.html --npm PKG@VER --import SPEC [--import SPEC ...]
                                                also bundle npm modules into one inline module script
    inline.py PAGE.html --check                 list remote scripts and stylesheets left; exit 1 if any

The Artifact Server Review viewer and the Inbox preview block scripts and
styles from other hosts, so a published page must carry its own. Images and
fonts may stay remote. Works with any library: a single-file build (UMD, IIFE,
or a module with no imports) inlines as it is; a module that imports other
files needs --npm/--import so esbuild bundles it. The page is edited in place.
The bundle sits between <!-- inline:bundle:start --> and <!-- inline:bundle:end -->,
and a rerun replaces it. Bundling needs node and npm; packages are cached in
~/.cache/artifacts-skill/.
"""
import argparse
import hashlib
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

START, END = "<!-- inline:bundle:start -->", "<!-- inline:bundle:end -->"
CACHE = Path.home() / ".cache/artifacts-skill"
REMOTE_SCRIPT = re.compile(r"<script\b([^>]*?)\bsrc=[\"'](https?://[^\"']+)[\"']([^>]*)>\s*</script>", re.I)
REMOTE_STYLE = re.compile(r"<link\b(?=[^>]*\brel=[\"']?stylesheet)[^>]*?\bhref=[\"'](https?://[^\"']+)[\"'][^>]*>", re.I)
MODULE_IMPORT = re.compile(r"\bimport\s*\(|\bimport\s*[\"'{*]|\bfrom\s*[\"']")


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "artifacts-skill/1"})
    with urllib.request.urlopen(request) as response:
        return response.read().decode("utf-8")


def safe(text: str, tag: str) -> str:
    # A literal "</script" or "</style" inside the code would close the element early.
    return re.sub(f"</({tag})", lambda m: f"<\\/{m.group(1)}", text, flags=re.I)


def inline_script(match: re.Match) -> str:
    before, url, after = match.groups()
    code = fetch(url)
    attrs = re.sub(r"\s+(async|defer|crossorigin(=[\"'][^\"']*[\"'])?|integrity=[\"'][^\"']*[\"'])", "", before + after)
    if "module" in attrs and MODULE_IMPORT.search(code):
        sys.exit(f"{url} imports other files, so it cannot be inlined as one file.\n"
                 f"Remove the tag and bundle it instead: --npm <package>@<version> --import <entry>")
    return f"<script{attrs.rstrip()} data-inlined-from=\"{url}\">{safe(code, 'script')}</script>"


def inline_style(match: re.Match) -> str:
    url = match.group(1)
    css = fetch(url)
    if re.search(r"@import\b", css):
        sys.exit(f"{url} uses @import; inline the imported stylesheets as their own <link> tags")
    # Relative url() targets (fonts, images) stay remote, so make them absolute.
    css = re.sub(r"url\(\s*([\"']?)(?!data:|https?:|#)([^\"')]+)\1\s*\)",
                 lambda m: f"url({m.group(1)}{urllib.parse.urljoin(url, m.group(2))}{m.group(1)})", css)
    return f"<style data-inlined-from=\"{url}\">{safe(css, 'style')}</style>"


def bundle(packages: list[str], imports: list[str]) -> str:
    root = CACHE / hashlib.sha256(" ".join(sorted(packages)).encode()).hexdigest()[:16]
    if not (root / "node_modules/.bin/esbuild").exists():
        root.mkdir(parents=True, exist_ok=True)
        (root / "package.json").write_text('{"private": true}\n')
        subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund", *packages, "esbuild@0.25"],
                       cwd=root, check=True)
    (root / "entry.js").write_text("".join(f'import "{spec}";\n' for spec in imports))
    code = subprocess.run(
        ["node_modules/.bin/esbuild", "entry.js", "--bundle", "--format=esm", "--minify", "--log-level=warning"],
        cwd=root, check=True, capture_output=True, text=True,
    ).stdout
    return f"{START}\n<script type=\"module\">{safe(code, 'script')}</script>\n{END}"


def remote(html: str) -> list[str]:
    return [m.group(2) for m in REMOTE_SCRIPT.finditer(html)] + [m.group(1) for m in REMOTE_STYLE.finditer(html)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("page", type=Path)
    parser.add_argument("--npm", action="append", default=[], help="package to install, e.g. chart.js@4.4.1")
    parser.add_argument("--import", dest="imports", action="append", default=[], help="module to bundle, e.g. chart.js/auto")
    parser.add_argument("--check", action="store_true", help="report remote scripts and stylesheets, change nothing")
    args = parser.parse_args()
    html = args.page.read_text()

    if args.check:
        left = remote(html)
        for url in left:
            print(f"remote: {url}")
        print(f"{len(left)} remote script(s) or stylesheet(s)" if left else "self-contained")
        sys.exit(1 if left else 0)
    if bool(args.npm) != bool(args.imports):
        sys.exit("--npm and --import go together")

    html = REMOTE_SCRIPT.sub(inline_script, html)
    html = REMOTE_STYLE.sub(inline_style, html)
    if args.imports:
        block = bundle(args.npm, args.imports)
        pattern = re.escape(START) + r".*?" + re.escape(END)
        if re.search(pattern, html, flags=re.S):
            html = re.sub(pattern, lambda _: block, html, count=1, flags=re.S)
        elif "</head>" in html:
            html = html.replace("</head>", block + "\n</head>", 1)
        else:
            sys.exit("no </head> in page")
    args.page.write_text(html)
    print(f"self-contained: {args.page} ({len(html.encode()) // 1024} KB)")


if __name__ == "__main__":
    main()
