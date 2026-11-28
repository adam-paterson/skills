#!/usr/bin/env python3
"""PUT each file of an Artifact Server upload plan.

    upload.py PATH PLAN.json        (or PLAN on stdin: upload.py PATH -)

PATH is the same file or directory given to manifest.py. PLAN is the JSON
artifact_create_upload returned. The bearer credential comes from
$ARTIFACT_SERVER_AGENT_TOKEN, else ~/.config/mcp/artifact-server-token.
Never print the credential.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import media_type  # noqa: E402

TOKEN_FILE = Path.home() / ".config/mcp/artifact-server-token"


def token() -> str:
    value = os.environ.get("ARTIFACT_SERVER_AGENT_TOKEN", "").strip()
    if not value and TOKEN_FILE.is_file():
        value = TOKEN_FILE.read_text().strip()
    if not value:
        sys.exit(f"no credential: set ARTIFACT_SERVER_AGENT_TOKEN or write {TOKEN_FILE}")
    return value


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    raw = sys.stdin.read() if sys.argv[2] == "-" else Path(sys.argv[2]).read_text()
    plan = json.loads(raw)
    plan = plan.get("structuredContent", plan)  # mcporter --output json may wrap it
    bearer = token()
    failed = 0
    for item in plan["files"]:
        file = root if root.is_file() else root / item["path"]
        data = file.read_bytes()
        if len(data) != item["size"]:
            sys.exit(f"{item['path']}: size changed since the plan ({len(data)} != {item['size']})")
        request = urllib.request.Request(
            item["uploadUrl"],
            data=data,
            method=item.get("method", "PUT"),
            headers={
                "Authorization": f"Bearer {bearer}",
                "Content-Type": media_type(file),
                # Cloudflare rejects urllib's default agent (error 1010).
                "User-Agent": "artifacts-skill/1",
            },
        )
        try:
            with urllib.request.urlopen(request) as response:
                print(f"{response.status} {item['path']}")
        except urllib.error.HTTPError as error:
            failed += 1
            print(f"{error.code} {item['path']}: {error.read()[:300].decode(errors='replace')}", file=sys.stderr)
    if failed:
        sys.exit(f"{failed} file(s) failed; fix and rerun before artifact_commit_upload")
    print(f"uploaded {len(plan['files'])} file(s); now call artifact_commit_upload with uploadId {plan['uploadId']}")


if __name__ == "__main__":
    main()
