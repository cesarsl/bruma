import json
import plistlib
import unittest
from xml.etree import ElementTree

from render import ANSI, ROOT, luminance, mix


def read(name):
    return json.loads((ROOT / name).read_bytes())


def contrast(a, b):
    low, high = sorted(map(luminance, (a, b)))
    return (high + .05) / (low + .05)


class Themes(unittest.TestCase):
    def test_exports(self):
        palette = read("palette.json")
        opencode = read("opencode/bruma.json")
        for mode, variant in (("dark", palette), ("light", palette["light"])):
            with self.subTest(mode=mode):
                colors = [variant["ansi"][key] for key in ANSI]
                bg = variant["ui"]["background"]
                self.assertGreaterEqual(contrast(variant["ui"]["cursor"], bg), 3)
                for role, color in variant["semantic"].items():
                    if role != "border":
                        self.assertGreaterEqual(contrast(color, bg), 4.5, role)
                self.assertEqual(read(f"herdr-app/bruma-{mode}.json")["ansi"], colors)
                self.assertEqual(opencode[mode]["hue"]["gray"]["900"].lower(), bg.lower())
                ElementTree.parse(ROOT / f"assets/palette-{mode}.svg")
                name = "Bruma " + mode.title()
                ghostty = (ROOT / "ghostty" / name).read_text().splitlines()
                preset = plistlib.loads((ROOT / f"iterm/{name}.itermcolors").read_bytes())
                for i, color in enumerate(colors):
                    self.assertIn(f"palette = {i}={color}", ghostty)
                    rgb = preset[f"Ansi {i} Color"]
                    channels = bytes(round(rgb[c + " Component"] * 255) for c in ("Red", "Green", "Blue"))
                    self.assertEqual(channels.hex(), color[1:].lower())

    def test_zed_syntax(self):
        themes = read("zed/bruma.json")["themes"]
        self.assertEqual([t["appearance"] for t in themes], ["dark", "light"])
        for theme in themes:
            style = theme["style"]
            selection = style["players"][0]["selection"]
            alpha = int(selection[7:], 16) / 255
            for key in ("editor.background", "editor.active_line.background"):
                bg = style[key]
                selected = mix(bg, selection[:7], alpha)
                for name, token in style["syntax"].items():
                    for surface in (bg, selected):
                        self.assertGreaterEqual(contrast(token["color"], surface), 4.5,
                                                (theme["name"], name, surface))

    def test_coding_agents(self):
        palette = read("palette.json")
        for mode, variant in (("dark", palette), ("light", palette["light"])):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                name = "Bruma " + mode.title()
                path = ROOT / f"codex/bruma-{mode}.tmTheme"
                codex = plistlib.loads(path.read_bytes())
                self.assertEqual(codex["name"], name)
                base, *rules = codex["settings"]
                self.assertEqual(base["settings"]["background"], ui["background"])
                for rule in rules:
                    self.assertTrue(rule["scope"])
                    self.assertGreaterEqual(contrast(rule["settings"]["foreground"],
                                                     ui["background"]), 4.5)

                claude = read(f"claude/bruma-{mode}.json")
                self.assertEqual(claude["base"], mode)
                self.assertEqual(claude["name"], name)
                tokens = claude["overrides"]
                for value in tokens.values():
                    self.assertRegex(value, r"^#[0-9a-fA-F]{6}$")
                for key in ("diffAddedWord", "diffRemovedWord", "userMessageBackground",
                            "selectionBg"):
                    self.assertGreaterEqual(contrast(tokens["text"], tokens[key]), 4.5, key)

                pi = read(f"pi/bruma-{mode}.json")
                self.assertEqual(pi["name"], "bruma-" + mode)
                self.assertEqual(pi["appearance"], mode)
                self.assertEqual(pi["export"]["pageBg"], ui["background"])
                colors = pi["colors"]
                for key, color in colors.items():
                    if key.startswith(("syntax", "toolDiff")) or key in ("text", "toolOutput"):
                        for panel, bg in colors.items():
                            if panel.endswith("Bg"):
                                self.assertGreaterEqual(contrast(color, bg), 4.5, (key, panel))
