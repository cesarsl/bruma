"""Palette loading, normalization, variant iteration, and WCAG validation."""
import json
from pathlib import Path

from bruma.color import ANSI, contrast, normalize_hex

ROOT = Path(__file__).resolve().parent.parent


def _normalize_variant(variant):
    normalized = dict(variant)
    for section in ("ansi", "ui", "semantic"):
        normalized[section] = {
            key: normalize_hex(color) for key, color in variant[section].items()
        }
    return normalized


def load_palette(path=None):
    source = ROOT / "palette.json" if path is None else Path(path)
    palette = json.loads(source.read_text(encoding="utf-8"))
    normalized = _normalize_variant(palette)
    normalized["light"] = _normalize_variant(palette["light"])
    return normalized


def iter_variants(palette):
    return (
        ("dark", palette),
        ("light", {"name": palette["name"], **palette["light"]}),
    )


def variant_title(variant):
    return f"{variant['name']} {variant['appearance'].title()}"


def variant_slug(variant):
    return f"{variant['name'].lower()}-{variant['appearance']}"


def ansi_list(variant):
    return [variant["ansi"][name] for name in ANSI]


def computed_wcag(variant):
    ui, ansi = variant["ui"], variant["ansi"]
    bg, fg, sel = ui["background"], ui["foreground"], ui["selection"]
    text_ansi = [contrast(ansi[name], bg) for name in ANSI[1:8]]
    bright_ansi = [contrast(ansi[name], bg) for name in ANSI[9:]]
    return {
        "minContrastTextAnsiOnBg": round(min(text_ansi), 2),
        "minContrastBrightTextAnsiOnBg": round(min(bright_ansi), 2),
        "foregroundOnBackground": round(contrast(fg, bg), 2),
        "selectionOnBackground": round(contrast(sel, bg), 2),
        "foregroundOnSelection": round(contrast(fg, sel), 2),
    }


def check_palette(palette):
    """Validate base palette, cursor, selection, and semantic contrast floors."""
    for mode, variant in iter_variants(palette):
        ui, ansi, roles = variant["ui"], variant["ansi"], variant["semantic"]
        bg, fg, sel = ui["background"], ui["foreground"], ui["selection"]

        def require(first, second, floor, label):
            ratio = contrast(first, second)
            if ratio < floor:
                raise ValueError(
                    f"{mode}: {label} ({first} on {second}) is {ratio:.2f}:1, "
                    f"below {floor}:1"
                )

        for name in ANSI[1:8]:
            require(ansi[name], bg, 7 if mode == "dark" else 4.5, f"ansi.{name}")
        for name in ANSI[9:]:
            require(ansi[name], bg, 7, f"ansi.{name}")
        require(fg, bg, 7, "ui.foreground")
        require(ui["cursor"], bg, 3, "ui.cursor")
        require(sel, bg, 3, "ui.selection")
        require(fg, sel, 4.5, "ui.foreground on ui.selection")
        for role, color in roles.items():
            if role != "border":
                require(color, bg, 4.5, f"semantic.{role}")
