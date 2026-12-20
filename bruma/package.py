"""Bundle validated exports and documentation without local tooling or caches."""
from zipfile import ZIP_DEFLATED, ZipFile

from bruma.palette import ROOT, load_palette
from bruma.render import output_paths


def package_files(palette):
    return [
        "LICENSE",
        "README.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "palette.json",
        "palette.schema.json",
        "Makefile",
        "requirements-dev.txt",
        *sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "bruma").glob("*.py")),
        *sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "tests").glob("*.py")),
        *sorted(
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "assets" / "screenshots").glob("*.png")
        ),
        *output_paths(palette),
    ]


def main():
    palette = load_palette()
    prefix = f"{palette['name'].lower()}-{palette['version']}"
    target = ROOT / "dist" / f"{prefix}.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name in package_files(palette):
            archive.write(ROOT / name, f"{prefix}/{name}")
    print(target)


if __name__ == "__main__":
    main()
