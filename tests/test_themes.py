import copy
import json
import plistlib
import re
import tomllib
import unittest
from xml.etree import ElementTree

from bruma.color import ANSI, contrast, ensure_contrast, mix
from bruma.package import package_files
from bruma.palette import (
    ROOT,
    ansi_list,
    check_palette,
    computed_wcag,
    iter_variants,
    load_palette,
    variant_slug,
    variant_title,
)
from bruma.render import main as render_main
from bruma.render import output_paths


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


class PaletteAndCoreTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_palette()

    def test_wcag_metadata_matches_computed(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                actual = computed_wcag(variant)
                for key, expected in actual.items():
                    self.assertEqual(variant["wcag"][key], expected, key)

    def test_check_palette_passes_and_rejects_low_contrast(self):
        check_palette(self.palette)
        broken = copy.deepcopy(self.palette)
        broken["ui"]["cursor"] = broken["ui"]["background"]
        with self.assertRaisesRegex(ValueError, "ui.cursor"):
            check_palette(broken)

    def test_ensure_contrast_shifts_minimally(self):
        self.assertEqual(ensure_contrast("#e1e1e1", "#141414", 4.5), "#e1e1e1")
        adjusted = ensure_contrast("#647274", ("#f4f4f4", "#dddddd"), 4.5)
        self.assertGreaterEqual(contrast(adjusted, "#f4f4f4"), 4.5)
        self.assertGreaterEqual(contrast(adjusted, "#dddddd"), 4.5)

    def test_schema_declares_author_and_package_includes_all_modules(self):
        schema = read_json("palette.schema.json")
        self.assertIn("author", schema["required"])
        self.assertEqual(set(self.palette), set(schema["properties"]))
        bundled = set(package_files(self.palette))
        for output in output_paths(self.palette):
            self.assertIn(output, bundled)
        for module in (ROOT / "bruma").glob("*.py"):
            self.assertIn(module.relative_to(ROOT).as_posix(), bundled)

    def test_render_check_passes(self):
        render_main(["--check"])


class TerminalAndEditorTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_palette()

    def test_palette_svgs(self):
        for mode, _ in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ElementTree.parse(ROOT / f"assets/palette-{mode}.svg")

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
                claude = read_json(f"claude/{variant_slug(variant)}.json")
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
                pi = read_json(f"pi/{variant_slug(variant)}.json")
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


class CliThemeTests(unittest.TestCase):
    def setUp(self):
        self.palette = load_palette()

    def test_bat(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                name = variant_title(variant)
                bat = plistlib.loads((ROOT / f"bat/{name}.tmTheme").read_bytes())
                self.assertEqual(bat["name"], name)
                base, *rules = bat["settings"]
                self.assertEqual(base["settings"]["background"], ui["background"])
                for rule in rules:
                    self.assertTrue(rule["scope"])
                    self.assertGreaterEqual(
                        contrast(rule["settings"]["foreground"], ui["background"]), 4.5
                    )

    def test_delta(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                name = variant_title(variant)
                delta = (ROOT / f"delta/{variant_slug(variant)}.gitconfig").read_text()
                self.assertIn(f'syntax-theme = "{name}"', delta)
                self.assertIn(f"{mode} = true", delta)
                match = re.search(r'hunk-header-style = "(#[0-9a-f]{6})" "(#[0-9a-f]{6})"', delta)
                self.assertIsNotNone(match)
                self.assertGreaterEqual(contrast(match.group(1), match.group(2)), 4.5)
                for key in ("minus", "plus", "zero"):
                    m = re.search(rf'line-numbers-{key}-style = "(#[0-9a-f]{{6}})"', delta)
                    self.assertIsNotNone(m)
                    self.assertGreaterEqual(contrast(m.group(1), ui["background"]), 4.5, key)

    def test_fzf(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                fzf = (ROOT / f"fzf/{variant_slug(variant)}.sh").read_text()
                match = re.search(r"--color=([^\"]+)", fzf)
                self.assertIsNotNone(match)
                colors = dict(item.split(":", 1) for item in match.group(1).split(","))
                self.assertEqual(colors["bg"], ui["background"])
                self.assertEqual(colors["fg"], ui["foreground"])
                for key in ("fg", "fg+", "hl", "hl+", "info", "prompt", "pointer",
                            "marker", "spinner", "header", "label", "query"):
                    for surface in ("bg", "bg+"):
                        self.assertGreaterEqual(
                            contrast(colors[key], colors[surface]), 4.5, (key, surface)
                        )

    def test_tmux(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                ui = variant["ui"]
                tmux = (ROOT / f"tmux/{variant_slug(variant)}.conf").read_text()
                self.assertIn(
                    f'mode-style "bg={ui["selection"]},fg={ui["foreground"]}"', tmux
                )
                for line in tmux.splitlines():
                    bg = re.search(r"bg=(#[0-9a-f]{6})", line)
                    fg = re.search(r"fg=(#[0-9a-f]{6})", line)
                    if bg and fg:
                        self.assertGreaterEqual(
                            contrast(fg.group(1), bg.group(1)), 4.5, line
                        )

    def test_starship(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                starship = tomllib.loads(
                    (ROOT / f"starship/{variant_slug(variant)}.toml").read_text()
                )
                pname = variant_slug(variant).replace("-", "_")
                self.assertEqual(starship["palette"], pname)
                self.assertEqual(
                    starship["palettes"][pname]["background"], variant["ui"]["background"]
                )
                for section in ("character", "directory", "git_branch", "git_status"):
                    self.assertIn(section, starship)

    def test_nvim(self):
        for mode, variant in iter_variants(self.palette):
            with self.subTest(mode=mode):
                slug = variant_slug(variant)
                nvim = (ROOT / f"nvim/colors/{slug}.lua").read_text()
                self.assertIn(f'vim.g.colors_name = "{slug}"', nvim)
                self.assertIn(f'vim.o.background = "{mode}"', nvim)
                for i, key in enumerate(ANSI):
                    self.assertIn(
                        f'vim.g.terminal_color_{i} = "{variant["ansi"][key]}"', nvim
                    )

                groups = {}
                for name, body in re.findall(r'hl\(0, "([^"]+)", \{ ([^}]+) \}\)', nvim):
                    if "link =" in body:
                        continue
                    attrs = dict(re.findall(r'(\w+) = "([^"]+)"', body))
                    groups[name] = attrs

                bg = groups["Normal"]["bg"]
                surface = groups["CursorLine"]["bg"]
                syntax_groups = (
                    "Comment", "Constant", "String", "Character", "Number", "Boolean",
                    "Float", "Identifier", "Function", "Statement", "Conditional",
                    "Repeat", "Label", "Operator", "Keyword", "Exception", "PreProc",
                    "Include", "Define", "Macro", "Type", "StorageClass", "Structure",
                    "Special", "SpecialChar", "Tag", "Delimiter",
                )
                for name in syntax_groups:
                    fg = groups[name]["fg"]
                    for surf in (bg, surface):
                        self.assertGreaterEqual(contrast(fg, surf), 4.5, (name, surf))

                skip_fg_bg = {"Cursor", "FloatBorder", "VertSplit", "WinSeparator"}
                for name, attrs in groups.items():
                    if name in skip_fg_bg:
                        continue
                    if "fg" in attrs and "bg" in attrs:
                        self.assertGreaterEqual(
                            contrast(attrs["fg"], attrs["bg"]), 4.5, name
                        )
