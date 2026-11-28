#!/usr/bin/env python3
"""Print the artifact_create_upload arguments for a file or finished directory.

    manifest.py PATH [--project ID] [--entry REL] [--spa]

Output is JSON: {"entryPath", "files": [{path, size, sha256, mediaType}], ...}.
Pass it straight to artifact_create_upload (or `mcporter call ... --args`).
A directory's entry defaults to index.html; dotfiles are skipped.
"""
import argparse
import hashlib
import json
import mimetypes
import sys
from pathlib import Path

# Types mimetypes misses or gets wrong on some platforms.
EXTRA_TYPES = {
    ".js": "text/javascript",
    ".mjs": "text/javascript",
    ".md": "text/markdown",
    ".svg": "image/svg+xml",
    ".webmanifest": "application/manifest+json",
    ".wasm": "application/wasm",
}
TEXT_PREFIXES = ("text/",)
TEXT_TYPES = {"application/json", "image/svg+xml", "application/manifest+json"}


def media_type(path: Path) -> str:
    kind = EXTRA_TYPES.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0]
    kind = kind or "application/octet-stream"
    if kind.startswith(TEXT_PREFIXES) or kind in TEXT_TYPES:
        kind += "; charset=utf-8"
    return kind


def describe(file: Path, rel: str) -> dict:
    data = file.read_bytes()
    return {
        "path": rel,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "mediaType": media_type(file),
    }


def build(root: Path, entry: str | None) -> dict:
    if root.is_file():
        return {"entryPath": entry or root.name, "files": [describe(root, root.name)]}
    files = [
        describe(p, p.relative_to(root).as_posix())
        for p in sorted(root.rglob("*"))
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts)
    ]
    entry = entry or "index.html"
    if entry not in {f["path"] for f in files}:
        sys.exit(f"entry {entry!r} not found in {root}; pass --entry")
    return {"entryPath": entry, "files": files}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", type=Path)
    parser.add_argument("--project", help="projectId from project_list")
    parser.add_argument("--entry", help="entry file, relative to a directory PATH")
    parser.add_argument("--spa", action="store_true", help="routingMode spa (client-side routes)")
    args = parser.parse_args()
    if not args.path.exists():
        sys.exit(f"no such file or directory: {args.path}")
    plan = build(args.path.resolve(), args.entry)
    if args.project:
        plan["projectId"] = args.project
    if args.spa:
        plan["routingMode"] = "spa"
    json.dump(plan, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
