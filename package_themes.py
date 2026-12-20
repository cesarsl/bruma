"""Bundle the validated exports and documentation without local tooling or caches."""
import json
from zipfile import ZIP_DEFLATED, ZipFile

from render import ROOT, render


def main():
    palette = json.loads((ROOT / "palette.json").read_bytes())
    prefix = "bruma-" + palette["version"]
    target = ROOT / "dist" / (prefix + ".zip")
    target.parent.mkdir(exist_ok=True)
    files = [
        "LICENSE", "README.md", "CHANGELOG.md", "CONTRIBUTING.md",
        "palette.json", "palette.schema.json", "Makefile", "render.py", "zed_theme.py", "agent_themes.py",
        "cli_themes.py",
        "package_themes.py", "requirements-dev.txt", "tests/test_themes.py",
        "tests/validate_schema.py",
        "assets/screenshots/opencode-dark.png",
        "assets/screenshots/zed-dark.png", "assets/screenshots/zed-light.png",
        "assets/screenshots/ghostty-dark.png", "assets/screenshots/ghostty-light.png",
        *dict(render(palette)),
    ]
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(ROOT / name, f"{prefix}/{name}")
    print(target)


if __name__ == "__main__":
    main()
