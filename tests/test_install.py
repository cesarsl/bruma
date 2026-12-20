import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bruma.install import APPS, main
from bruma.palette import ROOT


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.enterContext(patch.dict(os.environ, {"HOME": temp.name}, clear=True))
        self.enterContext(patch("sys.stdout", new_callable=io.StringIO))
        self.enterContext(patch("sys.stderr", new_callable=io.StringIO))

    def links(self):
        return {p: p.readlink() for p in self.home.rglob("*") if p.is_symlink()}

    def test_round_trip(self):
        with patch("shutil.which", return_value="batcat"), patch(
            "subprocess.check_output", return_value=f"{self.home}/bat config\n"
        ):
            main(["--dry-run", *APPS])
            self.assertEqual(list(self.home.iterdir()), [])
            main(list(APPS))
            links = self.links()
            self.assertEqual(len(links), 16)
            self.assertIn(self.home / "bat config/themes/Bruma Light.tmTheme", links)
            self.assertTrue(all(path.is_file() for path in links))
            main(list(APPS))
            main(["--dry-run", "--uninstall", *APPS])
            self.assertEqual(self.links(), links)
            main(["--uninstall", *APPS])
            main(["--uninstall", *APPS])
            self.assertFalse(self.links())

    def test_custom_paths_and_selection(self):
        os.environ.update(CODEX_HOME=str(self.home / "custom dir"),
                          XDG_CONFIG_HOME=str(self.home / "xdg"), NVIM_APPNAME="editor")
        main(["codex", "nvim", "codex"])
        links = self.links()
        self.assertEqual(len(links), 4)
        self.assertEqual(links[self.home / "custom dir/themes/bruma-dark.tmTheme"],
                         ROOT / "codex/bruma-dark.tmTheme")
        self.assertIn(self.home / "xdg/editor/colors/bruma-light.lua", links)

    def test_blocked_directory_stops_the_whole_install(self):
        (self.home / ".codex").write_text("custom")
        with self.assertRaises(SystemExit):
            main(["zed", "codex"])
        self.assertFalse((self.home / ".config").exists())

    def test_conflict_preserves_files_and_foreign_links(self):
        themes = self.home / ".config/ghostty/themes"
        themes.mkdir(parents=True)
        dark, light = themes / "Bruma Dark", themes / "Bruma Light"
        dark.write_text("custom")
        light.symlink_to(self.home / "other clone")
        with self.assertRaises(SystemExit):
            main(["zed", "ghostty"])
        self.assertFalse((self.home / ".config/zed").exists())
        main(["--uninstall", "ghostty"])
        self.assertEqual(dark.read_text(), "custom")
        self.assertEqual(light.readlink(), self.home / "other clone")
