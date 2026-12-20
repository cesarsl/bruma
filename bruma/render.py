"""Declarative target registry and CLI renderer for Bruma themes."""
import argparse

from bruma.agents import claude, codex, pi_theme
from bruma.cli import bat_theme, delta_gitconfig, fzf_shell, starship_toml, tmux_conf
from bruma.nvim import nvim_lua
from bruma.palette import ROOT, check_palette, iter_variants, load_palette, variant_slug, variant_title
from bruma.preview import preview_svg
from bruma.terminals import ghostty, herdr, iterm, opencode, palette_svg
from bruma.zed import zed

VARIANT_TARGETS = (
    (lambda v: f"assets/preview-{v['appearance']}.svg", preview_svg),
    (lambda v: f"assets/palette-{v['appearance']}.svg", palette_svg),
    (lambda v: f"ghostty/{variant_title(v)}", ghostty),
    (lambda v: f"iterm/{variant_title(v)}.itermcolors", iterm),
    (lambda v: f"herdr-app/{variant_slug(v)}.json", herdr),
    (lambda v: f"codex/{variant_slug(v)}.tmTheme", codex),
    (lambda v: f"claude/{variant_slug(v)}.json", claude),
    (lambda v: f"pi/{variant_slug(v)}.json", pi_theme),
    (lambda v: f"bat/{variant_title(v)}.tmTheme", bat_theme),
    (lambda v: f"delta/{variant_slug(v)}.gitconfig", delta_gitconfig),
    (lambda v: f"fzf/{variant_slug(v)}.sh", fzf_shell),
    (lambda v: f"tmux/{variant_slug(v)}.conf", tmux_conf),
    (lambda v: f"starship/{variant_slug(v)}.toml", starship_toml),
    (lambda v: f"nvim/colors/{variant_slug(v)}.lua", nvim_lua),
)

MULTI_TARGETS = (
    (lambda p: f"opencode/{p['name'].lower()}.json", opencode),
    (lambda p: f"zed/{p['name'].lower()}.json", zed),
)


def _targets(palette):
    """Resolve each output once, rejecting collisions before writing files."""
    seen = set()
    groups = [(variant, VARIANT_TARGETS) for _, variant in iter_variants(palette)]
    groups.append((palette, MULTI_TARGETS))
    for data, targets in groups:
        for path_fn, renderer in targets:
            path = path_fn(data)
            if path in seen:
                raise ValueError(f"Duplicate output path: {path}")
            seen.add(path)
            yield path, renderer, data


def output_paths(palette):
    return [path for path, _, _ in _targets(palette)]


def render_all(palette):
    return {path: renderer(data) for path, renderer, data in _targets(palette)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render Bruma theme exports.")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    try:
        palette = load_palette()
        check_palette(palette)
        outputs = render_all(palette)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    stale = []
    for filename, content in outputs.items():
        path = ROOT / filename
        encoded = content.encode("utf-8")
        if args.check:
            if not path.exists() or path.read_bytes() != encoded:
                stale.append(filename)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(encoded)
    if stale:
        raise SystemExit("Run make render to update: " + ", ".join(stale))


if __name__ == "__main__":
    main()
