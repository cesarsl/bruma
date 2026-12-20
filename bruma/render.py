"""Declarative target registry and CLI renderer for Bruma themes."""
import argparse

from bruma.agents import claude, codex, pi_theme
from bruma.cli import bat_theme, delta_gitconfig, fzf_shell, nvim_lua, starship_toml, tmux_conf
from bruma.palette import ROOT, check_palette, iter_variants, load_palette, variant_slug, variant_title
from bruma.terminals import ghostty, herdr, iterm, opencode, palette_svg
from bruma.zed import zed

VARIANT_TARGETS = (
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


def output_paths(palette):
    paths = [
        path_fn(variant)
        for _, variant in iter_variants(palette)
        for path_fn, _ in VARIANT_TARGETS
    ]
    paths.extend(path_fn(palette) for path_fn, _ in MULTI_TARGETS)
    return paths


def render_all(palette):
    outputs = {}
    for _, variant in iter_variants(palette):
        for path_fn, renderer in VARIANT_TARGETS:
            outputs[path_fn(variant)] = renderer(variant)
    for path_fn, renderer in MULTI_TARGETS:
        outputs[path_fn(palette)] = renderer(palette)
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render Bruma theme exports.")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    palette = load_palette()
    try:
        check_palette(palette)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    stale = []
    for filename, content in render_all(palette).items():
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
