import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bruma.color import contrast, ensure_contrast
from bruma.package import package_files
from bruma.palette import ROOT, check_palette, computed_wcag, iter_variants, load_palette
from bruma.render import main as render_main
from bruma.render import output_paths, render_all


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

    def test_contrast_between_light_and_dark_surfaces(self):
        surfaces = ("#000000", "#ffffff")
        for color in ("#666666", "#888888"):
            adjusted = ensure_contrast(color, surfaces)
            for surface in surfaces:
                self.assertGreaterEqual(contrast(adjusted, surface), 4.5)

    def test_impossible_contrast_raises(self):
        with self.assertRaisesRegex(ValueError, "7:1"):
            ensure_contrast("#777777", ("#000000", "#ffffff"), 7)

    def test_schema_declares_author_and_package_includes_all_modules(self):
        schema = json.loads((ROOT / "palette.schema.json").read_bytes())
        self.assertIn("author", schema["required"])
        self.assertEqual(set(self.palette), set(schema["properties"]))
        bundled = set(package_files(self.palette))
        for output in output_paths(self.palette):
            self.assertIn(output, bundled)
        for module in (ROOT / "bruma").glob("*.py"):
            self.assertIn(module.relative_to(ROOT).as_posix(), bundled)

    def test_render_check_passes(self):
        render_main(["--check"])

    def test_invalid_fields_report_their_paths(self):
        cases = (
            ("name", "../outside"),
            ("name", "Bruma\n"),
            ("version", "../1.0.0"),
            ("appearance", "light"),
            ("light.appearance", "dark"),
            ("light.ui", []),
            ("light.ui.cursor", "#abc"),
            ("ansi.red", "#gg0000"),
            ("semantic.accent", 123),
            ("light.semantic.unknown", "#ffffff"),
            ("wcag.foregroundOnSelection", True),
        )
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "palette.json"
            for field, value in cases:
                with self.subTest(field=field, value=value):
                    data = copy.deepcopy(self.palette)
                    *parents, key = field.split(".")
                    target = data
                    for parent in parents:
                        target = target[parent]
                    target[key] = value
                    source.write_text(json.dumps(data))
                    with self.assertRaises(ValueError) as error:
                        load_palette(source)
                    self.assertIn(f"palette.{field}:", str(error.exception))

    def test_missing_field_stops_render_before_writes(self):
        del self.palette["light"]["ansi"]["brightBlue"]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "palette.json"
            source.write_text(json.dumps(self.palette))
            with (
                patch("bruma.render.load_palette", lambda: load_palette(source)),
                patch("bruma.render.render_all") as render,
            ):
                with self.assertRaisesRegex(SystemExit, "palette.light.ansi.brightBlue: missing"):
                    render_main([])
                render.assert_not_called()

    def test_duplicate_export_paths_are_rejected(self):
        duplicate = (lambda data: "ghostty/Bruma Dark", lambda data: "")
        with patch("bruma.render.MULTI_TARGETS", (duplicate,)):
            for operation in (output_paths, render_all):
                with self.subTest(operation=operation.__name__):
                    with self.assertRaisesRegex(ValueError, "Duplicate output path: ghostty/Bruma Dark"):
                        operation(self.palette)
