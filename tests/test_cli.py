import plistlib
import re
import tomllib
import unittest

from bruma.color import ANSI, contrast
from bruma.palette import ROOT, iter_variants, load_palette, variant_slug, variant_title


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

    def test_bat_syntax_on_highlight_and_delta_diffs(self):
        for mode, variant in iter_variants(self.palette):
            bat = plistlib.loads((ROOT / f"bat/{variant_title(variant)}.tmTheme").read_bytes())
            delta = (ROOT / f"delta/{variant_slug(variant)}.gitconfig").read_text()
            surfaces = {"highlight": bat["settings"][0]["settings"]["lineHighlight"]}
            for sign in ("plus", "minus"):
                for suffix in ("", "-emph", "-non-emph"):
                    key = f"{sign}{suffix}-style"
                    match = re.search(rf'{key} = syntax "(#[0-9a-f]{{6}})"', delta)
                    self.assertIsNotNone(match, (mode, key))
                    surfaces[key] = match.group(1)
            for rule in bat["settings"]:
                fg = rule["settings"]["foreground"]
                for key, bg in surfaces.items():
                    with self.subTest(mode=mode, scope=rule.get("scope"), surface=key):
                        self.assertGreaterEqual(contrast(fg, bg), 4.5)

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

                surfaces = ("Normal", "CursorLine", "DiffAdd", "DiffDelete", "DiffChange", "DiffText")
                syntax_groups = (
                    "Comment", "Constant", "String", "Character", "Number", "Boolean",
                    "Float", "Identifier", "Function", "Statement", "Conditional",
                    "Repeat", "Label", "Operator", "Keyword", "Exception", "PreProc",
                    "Include", "Define", "Macro", "Type", "StorageClass", "Structure",
                    "Special", "SpecialChar", "Tag", "Delimiter",
                )
                for name in syntax_groups:
                    fg = groups[name]["fg"]
                    for surface in surfaces:
                        bg = groups[surface]["bg"]
                        self.assertGreaterEqual(contrast(fg, bg), 4.5, (name, surface))

                skip_fg_bg = {"Cursor", "FloatBorder", "VertSplit", "WinSeparator"}
                for name, attrs in groups.items():
                    if name in skip_fg_bg:
                        continue
                    if "fg" in attrs and "bg" in attrs:
                        self.assertGreaterEqual(
                            contrast(attrs["fg"], attrs["bg"]), 4.5, name
                        )
