import json
import plistlib
import unittest
from xml.etree import ElementTree

from bruma.color import contrast, mix
from bruma.palette import ROOT, ansi_list, iter_variants, load_palette, variant_slug, variant_title


def read_json(rel_path):
    return json.loads((ROOT / rel_path).read_bytes())


def resolve_opencode_ref(mode_data, value):
    while isinstance(value, str) and value.startswith("$"):
        target = mode_data
        for part in value[1:].split("."):
            if part not in target:
                raise KeyError(f"Unresolved OpenCode reference: {value}")
            target = target[part]
        value = target
    return value


def iter_opencode_refs(node):
    if isinstance(node, dict):
        for val in node.values():
            yield from iter_opencode_refs(val)
    elif isinstance(node, list):
        for item in node:
            yield from iter_opencode_refs(item)
    elif isinstance(node, str) and node.startswith("$"):
        yield node


class TerminalAndEditorTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_palette()

    def test_palette_and_preview_svgs(self):
        for mode, _ in iter_variants(self.palette):
            with self.subTest(mode=mode):
                for kind in ("palette", "preview"):
                    ElementTree.parse(ROOT / f"assets/{kind}-{mode}.svg")

    def test_ghostty_and_iterm(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                colors = ansi_list(variant)
                name = variant_title(variant)
                ghostty = (ROOT / "ghostty" / name).read_text().splitlines()
                preset = plistlib.loads((ROOT / f"iterm/{name}.itermcolors").read_bytes())
                for i, color in enumerate(colors):
                    self.assertIn(f"palette = {i}={color}", ghostty)
                    rgb = preset[f"Ansi {i} Color"]
                    channels = bytes(
                        round(rgb[c + " Component"] * 255)
                        for c in ("Red", "Green", "Blue")
                    )
                    self.assertEqual(channels.hex(), color[1:])

    def test_herdr(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                data = read_json(f"herdr-app/{variant_slug(variant)}.json")
                self.assertEqual(data["ansi"], ansi_list(variant))
                self.assertGreaterEqual(
                    contrast(data["colors"]["accent_foreground"], data["colors"]["accent"]),
                    4.5,
                )

    def test_opencode(self):
        opencode = read_json("opencode/bruma.json")
        base = opencode["base"]
        refs = list(iter_opencode_refs(base))
        self.assertTrue(refs)
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                m = opencode[mode]
                self.assertEqual(m["hue"]["gray"]["900"], variant["ui"]["background"])
                for ref in refs:
                    resolve_opencode_ref(m, ref)
                for ref in iter_opencode_refs(m):
                    resolve_opencode_ref(m, ref)

                def check(fg_ref, bg_ref, label):
                    fg = resolve_opencode_ref(m, fg_ref)
                    bg = resolve_opencode_ref(m, bg_ref)
                    self.assertGreaterEqual(contrast(fg, bg), 4.5, (mode, label, fg, bg))

                check(base["text"]["base"], base["background"]["base"], "text.base")
                check(base["text"]["muted"], base["background"]["base"], "text.muted@base")
                check(base["text"]["muted"], base["background"]["raised"]["base"], "text.muted@raised.base")
                check(base["text"]["muted"], base["background"]["raised"]["high"], "text.muted@raised.high")
                for role in base["text"]["feedback"]:
                    check(
                        base["text"]["feedback"][role]["base"],
                        base["background"]["feedback"][role]["base"],
                        f"feedback.{role}",
                    )
                for key, fallback in base["syntax"].items():
                    self.assertIn(key, m["syntax"])
                    check(m["syntax"].get(key, fallback), base["background"]["base"], f"syntax.{key}")

    def test_zed_syntax(self):
        zed = read_json("zed/bruma.json")
        self.assertEqual(zed["author"], self.palette["author"])
        themes = zed["themes"]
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
                        self.assertGreaterEqual(
                            contrast(token["color"], surface),
                            4.5,
                            (theme["name"], name, surface),
                        )
