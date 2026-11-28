#!/usr/bin/env python3
"""Self-check for manifest.py: python3 -I scripts/test_manifest.py"""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import build, media_type  # noqa: E402


class ManifestTest(unittest.TestCase):
    def test_single_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp, "mock.html")
            page.write_bytes(b"<p>hi</p>")
            plan = build(page, None)
            self.assertEqual(plan["entryPath"], "mock.html")
            self.assertEqual(plan["files"], [{
                "path": "mock.html",
                "size": 9,
                "sha256": hashlib.sha256(b"<p>hi</p>").hexdigest(),
                "mediaType": "text/html; charset=utf-8",
            }])

    def test_directory_skips_dotfiles_and_needs_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "index.html").write_text("x")
            (root / "assets/app.js").write_text("x")
            (root / ".DS_Store").write_text("x")
            plan = build(root, None)
            self.assertEqual([f["path"] for f in plan["files"]], ["assets/app.js", "index.html"])
            with self.assertRaises(SystemExit):
                build(root, "missing.html")

    def test_media_types(self):
        self.assertEqual(media_type(Path("a.js")), "text/javascript; charset=utf-8")
        self.assertEqual(media_type(Path("a.svg")), "image/svg+xml; charset=utf-8")
        self.assertEqual(media_type(Path("a.png")), "image/png")
        self.assertEqual(media_type(Path("a.unknownext")), "application/octet-stream")


if __name__ == "__main__":
    unittest.main()
