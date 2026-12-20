"""Zed editor, terminal, and syntax theme renderer."""
from bruma.color import NORMAL, ensure_contrast, mix
from bruma.palette import iter_variants, variant_title
from bruma.terminals import as_json


def _syntax_colors(ansi, roles, fg):
    groups = [
        (fg, "primary embedded variable property emphasis emphasis.strong"),
        (roles["muted"], "comment comment.doc hint predictive punctuation punctuation.delimiter"),
        (roles["keyword"], "keyword preproc operator selector.pseudo variable.special"),
        (roles["type"], "type constructor enum namespace tag string.special.symbol"),
        (roles["accent"], "function attribute link_uri selector title punctuation.list_marker"),
        (roles["accentAlt"], "link_text label string.special punctuation.special"),
        (roles["success"], "string text.literal diff.plus"),
        (roles["error"], "diff.minus"),
        (ansi["yellow"], "number boolean constant variant string.escape string.regex"),
        (ansi["brightBlue"], "variable.parameter"),
        (ansi["brightWhite"], "punctuation.bracket punctuation.markup"),
    ]
    syntax = {key: {"color": color} for color, keys in groups for key in keys.split()}
    syntax["comment"]["font_style"] = "italic"
    syntax["emphasis"]["font_style"] = "italic"
    syntax["emphasis.strong"]["font_weight"] = 700
    syntax["title"]["font_weight"] = 700
    return syntax


def zed_variant(variant):
    ui, ansi, roles = variant["ui"], variant["ansi"], variant["semantic"]
    bg, fg = ui["background"], ui["foreground"]
    accent, muted, border = roles["accent"], roles["muted"], roles["border"]
    panel = mix(bg, border, 0.20)
    raised = mix(bg, border, 0.35)
    hover = mix(bg, accent, 0.12)
    active = mix(bg, accent, 0.20)
    clear = bg + "00"
    style = {
        "background": bg, "surface.background": panel, "elevated_surface.background": raised,
        "border": border, "border.variant": raised, "border.focused": accent,
        "border.selected": accent, "border.disabled": raised, "border.transparent": clear,
        "pane_group.border": border, "pane.focused_border": accent,
        "panel.background": panel, "panel.focused_border": accent,
        "panel.indent_guide": border, "panel.indent_guide_hover": muted,
        "panel.indent_guide_active": accent,
        "status_bar.background": panel, "title_bar.background": panel,
        "title_bar.inactive_background": bg, "toolbar.background": bg,
        "tab_bar.background": panel, "tab.active_background": bg, "tab.inactive_background": panel,
        "link_text.hover": ansi["brightBlue"], "drop_target.background": accent + "33",
        "scrollbar.thumb.background": muted + "55", "scrollbar.thumb.hover_background": muted + "99",
        "scrollbar.thumb.border": clear, "scrollbar.track.background": clear,
        "scrollbar.track.border": clear, "search.match_background": roles["warning"] + "44",
        "editor.background": bg, "editor.foreground": fg, "editor.gutter.background": bg,
        "editor.subheader.background": panel, "editor.active_line.background": panel,
        "editor.highlighted_line.background": hover, "editor.line_number": muted,
        "editor.active_line_number": ansi["brightBlue"], "editor.invisible": border,
        "editor.indent_guide": border, "editor.indent_guide_active": muted,
        "editor.wrap_guide": border, "editor.active_wrap_guide": muted,
        "editor.document_highlight.read_background": accent + "26",
        "editor.document_highlight.write_background": roles["keyword"] + "33",
        "editor.document_highlight.bracket_background": roles["accentAlt"] + "44",
        "terminal.background": bg, "terminal.ansi.background": bg, "terminal.foreground": fg,
        "terminal.bright_foreground": ansi["brightWhite"], "terminal.dim_foreground": muted,
    }
    for key in ("text", "icon"):
        style[key] = fg
        style[key + ".accent"] = ansi["brightBlue"]
        style[key + ".muted"] = muted
        style[key + ".placeholder"] = muted
        style[key + ".disabled"] = mix(muted, bg, 0.30)
    for key in ("element", "ghost_element"):
        style[key + ".background"] = raised if key == "element" else clear
        style[key + ".hover"] = hover
        style[key + ".active"] = active
        style[key + ".selected"] = active
        style[key + ".disabled"] = panel
    for name in NORMAL:
        style["terminal.ansi." + name] = ansi[name]
        style["terminal.ansi.bright_" + name] = ansi["bright" + name.title()]
        style["terminal.ansi.dim_" + name] = mix(ansi[name], bg, 0.20)

    statuses = {
        "error": "error", "warning": "warning", "info": "info", "success": "success",
        "created": "success", "deleted": "error", "modified": "warning", "renamed": "accentAlt",
        "conflict": "keyword", "hint": "accentAlt", "predictive": "muted",
        "hidden": "muted", "ignored": "muted", "unreachable": "muted",
    }
    for key, role in statuses.items():
        style[key] = roles[role]
        style[key + ".background"] = roles[role] + "18"
        style[key + ".border"] = roles[role] + "66"

    # Zed keeps syntax colors on selected text, so use a translucent selection.
    mode = variant["appearance"]
    opacity = "60" if mode == "dark" else "50"
    selection = ui["selection"] + opacity
    style["players"] = [{
        "cursor": ui["cursor"], "background": ui["cursor"], "selection": selection,
    }]
    for name in ("blue", "magenta", "green", "yellow", "cyan", "red"):
        color = ansi[name]
        style["players"].append({"cursor": color, "background": color, "selection": color + "40"})
    style["syntax"] = _syntax_colors(ansi, roles, fg)
    alpha = int(opacity, 16) / 255
    surfaces = (bg, panel, mix(bg, ui["selection"], alpha), mix(panel, ui["selection"], alpha))
    for token in style["syntax"].values():
        if token["color"] != fg:
            token["color"] = ensure_contrast(token["color"], surfaces, 4.5)
    return {"name": variant_title(variant), "appearance": mode, "style": style}


def zed(palette):
    return as_json({
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": palette["name"],
        "author": palette["author"],
        "themes": [zed_variant(variant) for _, variant in iter_variants(palette)],
    })
