import json
import plistlib
import unittest

from bruma.color import contrast
from bruma.palette import ROOT, iter_variants, load_palette, variant_slug, variant_title


class CodingAgentTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_palette()

    def test_codex(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                name = variant_title(variant)
                codex = plistlib.loads((ROOT / f"codex/{variant_slug(variant)}.tmTheme").read_bytes())
                self.assertEqual(codex["name"], name)
                base, *rules = codex["settings"]
                self.assertEqual(base["settings"]["background"], ui["background"])
                for rule in rules:
                    self.assertTrue(rule["scope"])
                    self.assertGreaterEqual(
                        contrast(rule["settings"]["foreground"], ui["background"]), 4.5
                    )

    def test_claude(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                claude = json.loads((ROOT / f"claude/{variant_slug(variant)}.json").read_bytes())
                self.assertEqual(claude["base"], mode)
                self.assertEqual(claude["name"], variant_title(variant))
                tokens = claude["overrides"]
                for value in tokens.values():
                    self.assertRegex(value, r"^#[0-9a-f]{6}$")
                for key in (
                    "diffAddedWord",
                    "diffRemovedWord",
                    "userMessageBackground",
                    "userMessageBackgroundHover",
                    "bashMessageBackgroundColor",
                    "memoryBackgroundColor",
                    "composerSidebarBackground",
                    "selectionBg",
                ):
                    self.assertGreaterEqual(contrast(tokens["text"], tokens[key]), 4.5, key)
                for bg_key in ("userMessageBackground", "userMessageBackgroundHover"):
                    self.assertGreaterEqual(
                        contrast(tokens["claude"], tokens[bg_key]), 4.5, bg_key
                    )

    def test_pi(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                pi = json.loads((ROOT / f"pi/{variant_slug(variant)}.json").read_bytes())
                self.assertEqual(pi["name"], variant_slug(variant))
                self.assertEqual(pi["appearance"], mode)
                self.assertEqual(pi["export"]["pageBg"], variant["ui"]["background"])
                colors = pi["colors"]
                for key, color in colors.items():
                    if key.startswith(("syntax", "toolDiff")) or key in ("text", "toolOutput"):
                        for panel, bg in colors.items():
                            if panel.endswith("Bg"):
                                self.assertGreaterEqual(
                                    contrast(color, bg), 4.5, (key, panel)
                                )
