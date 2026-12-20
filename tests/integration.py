"""Exercise the exported themes in real applications with an isolated home."""
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bruma.color import contrast, rgb
from bruma.palette import ROOT, iter_variants, load_palette, variant_slug, variant_title

DIFF = """diff --git a/sample.py b/sample.py
--- a/sample.py
+++ b/sample.py
@@ -1 +1 @@
-message = "hello world"
+message = "hello friend"
"""


def truecolor(color):
    return ";".join(map(str, rgb(color)))


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": temp.name,
            "LANG": "C.UTF-8",
            "TERM": "xterm-256color",
            "COLORTERM": "truecolor",
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
        }
        self.variants = iter_variants(load_palette())

    def command(self, *args, stdin=None, cwd=None):
        result = subprocess.run(
            args, input=stdin, text=True, capture_output=True,
            cwd=cwd or self.home, env=self.env, timeout=30,
        )
        self.assertEqual(result.returncode, 0, f"{args}\n{result.stderr}\n{result.stdout}")
        return result.stdout

    def install(self, app):
        self.command(sys.executable, "-m", "bruma.install", app, cwd=ROOT)

    def test_nvim(self):
        self.install("nvim")
        for mode, variant in self.variants:
            with self.subTest(mode=mode):
                slug = variant_slug(variant)
                bg = int(variant["ui"]["background"][1:], 16)
                output = self.command(
                    "nvim", "--headless", "-u", "NORC", "-i", "NONE",
                    f"+colorscheme {slug}",
                    "+lua io.write(vim.g.colors_name, ' ', vim.o.background, ' ', "
                    "vim.api.nvim_get_hl(0, {name='Normal'}).bg)",
                    "+qa!",
                )
                self.assertEqual(output.strip(), f"{slug} {mode} {bg}")

    def test_bat_and_delta(self):
        bat = shutil.which("bat") or "batcat"
        self.install("bat")
        themes = Path(self.command(bat, "--config-dir").strip()) / "themes"
        self.command(bat, "cache", "--build")
        available = self.command(bat, "--list-themes")
        for mode, variant in self.variants:
            with self.subTest(mode=mode):
                name = variant_title(variant)
                self.assertIn(name, available)
                settings = plistlib.loads((themes / f"{name}.tmTheme").read_bytes())["settings"]
                string = next(r["settings"]["foreground"] for r in settings
                              if "string" in r.get("scope", "").split(", "))
                config = ROOT / f"delta/{variant_slug(variant)}.gitconfig"
                self.command("git", "config", "--global", "include.path", config)
                output = self.command("delta", "--true-color", "always", "--paging", "never",
                                      stdin=DIFF)
                for word, sign in (("world", "minus"), ("friend", "plus")):
                    style = self.command("git", "config", f"delta.{sign}-emph-style")
                    bg = style.split()[-1]
                    line = next(line for line in output.splitlines() if word in line)
                    prefix = re.split(r"\x1b\[0?m", line.split(word)[0])[-1]
                    codes = re.findall(r"([34]8);2;(\d+;\d+;\d+)", prefix)
                    self.assertEqual(dict(codes), {"38": truecolor(string), "48": truecolor(bg)})
                    self.assertGreaterEqual(contrast(string, bg), 4.5)

    def test_fzf(self):
        for mode, variant in self.variants:
            with self.subTest(mode=mode):
                path = ROOT / f"fzf/{variant_slug(variant)}.sh"
                output = self.command(
                    "sh", "-ec", '. "$1"; : "${FZF_DEFAULT_OPTS:?}"; exec fzf --filter=bruma',
                    "sh", path, stdin="bruma\nother\n",
                )
                self.assertEqual(output.strip(), "bruma")

    def test_starship(self):
        for mode, variant in self.variants:
            with self.subTest(mode=mode):
                self.env["STARSHIP_CONFIG"] = str(ROOT / f"starship/{variant_slug(variant)}.toml")
                for status, role in (("0", "success"), ("1", "error")):
                    prompt = self.command("starship", "prompt", "--status", status)
                    self.assertIn("❯", prompt)
                    self.assertIn("38;2;" + truecolor(variant["semantic"][role]), prompt)

    def test_tmux(self):
        tmux = ("tmux", "-S", self.home / "socket", "-f", "/dev/null")
        self.command(*tmux, "new-session", "-d", "sleep 60")
        self.addCleanup(self.command, *tmux, "kill-server")
        for mode, variant in self.variants:
            with self.subTest(mode=mode):
                self.command(*tmux, "source-file", ROOT / f"tmux/{variant_slug(variant)}.conf")
                style = self.command(*tmux, "show-options", "-gv", "mode-style")
                self.assertIn("bg=" + variant["ui"]["selection"], style)
                self.assertIn("fg=" + variant["ui"]["foreground"], style)
