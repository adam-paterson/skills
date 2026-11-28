#!/usr/bin/env python3
"""Self-check for inline.py: python3 -I scripts/test_inline.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inline import MODULE_IMPORT, remote, safe  # noqa: E402


class InlineTest(unittest.TestCase):
    def test_finds_remote_scripts_and_stylesheets_only(self):
        html = """<script src="https://cdn.example/a.js"></script>
        <script type="module" src='https://cdn.example/b.mjs' defer></script>
        <link rel="stylesheet" href="https://cdn.example/c.css">
        <link href="https://cdn.example/d.css" rel=stylesheet>
        <link rel="icon" href="https://cdn.example/icon.svg">
        <img src="https://cdn.example/e.png"><script>inline()</script>"""
        self.assertEqual(remote(html), ["https://cdn.example/a.js", "https://cdn.example/b.mjs",
                                        "https://cdn.example/c.css", "https://cdn.example/d.css"])

    def test_escapes_closing_tags(self):
        self.assertEqual(safe('x="</script>"', "script"), 'x="<\\/script>"')
        self.assertEqual(safe("a{content:'</STYLE>'}", "style"), "a{content:'<\\/STYLE>'}")

    def test_detects_module_imports(self):
        self.assertTrue(MODULE_IMPORT.search('import"./chunk.js"'))
        self.assertTrue(MODULE_IMPORT.search("const m = await import('./x.js')"))
        self.assertTrue(MODULE_IMPORT.search('export{a}from"./y.js"'))
        self.assertFalse(MODULE_IMPORT.search("!function(){var importance=1}()"))


if __name__ == "__main__":
    unittest.main()
