"""Neovim colorscheme renderer."""
from bruma.color import DIFF_TINT, ensure_contrast, mix
from bruma.palette import ansi_list, variant_slug, variant_title


def highlights(variant):
    ui, roles = variant["ui"], variant["semantic"]
    bg, fg = ui["background"], ui["foreground"]
    surface = mix(bg, roles["border"], 0.22)
    surface_high = mix(bg, roles["border"], 0.40)
    added = mix(bg, roles["success"], DIFF_TINT)
    removed = mix(bg, roles["error"], DIFF_TINT)
    changed = mix(bg, roles["accent"], 0.14)
    changed_text = mix(bg, roles["accent"], 0.28)
    search_bg = mix(bg, roles["warning"], 0.28)
    inc_bg = mix(bg, roles["accent"], 0.35)
    syntax_surfaces = (bg, surface, added, removed, changed, changed_text)

    def syn(color):
        return ensure_contrast(color, syntax_surfaces, 4.5)

    muted_surface = syn(roles["muted"])
    return {
        "Normal": {"fg": fg, "bg": bg},
        "NormalNC": {"fg": fg, "bg": bg},
        "NormalFloat": {"fg": fg, "bg": surface},
        "FloatBorder": {"fg": roles["border"], "bg": surface},
        "FloatTitle": {"fg": fg, "bg": surface, "bold": True},
        "Cursor": {"fg": bg, "bg": ui["cursor"]},
        "CursorLine": {"bg": surface},
        "CursorColumn": {"bg": surface},
        "ColorColumn": {"bg": surface},
        "LineNr": {"fg": roles["muted"]},
        "CursorLineNr": {"fg": fg, "bold": True},
        "SignColumn": {"fg": roles["muted"], "bg": bg},
        "VertSplit": {"fg": roles["border"]},
        "WinSeparator": {"fg": roles["border"]},
        "Visual": {"bg": ui["selection"], "fg": fg},
        "Search": {"bg": search_bg, "fg": fg},
        "IncSearch": {"bg": inc_bg, "fg": fg, "bold": True},
        "CurSearch": {"bg": inc_bg, "fg": fg, "bold": True},
        "MatchParen": {"bg": surface_high, "fg": fg, "bold": True},
        "StatusLine": {"fg": fg, "bg": surface},
        "StatusLineNC": {"fg": muted_surface, "bg": surface},
        "TabLine": {"fg": muted_surface, "bg": surface},
        "TabLineFill": {"bg": surface},
        "TabLineSel": {"fg": fg, "bg": bg, "bold": True},
        "Pmenu": {"fg": fg, "bg": surface},
        "PmenuSel": {"fg": fg, "bg": ui["selection"], "bold": True},
        "PmenuSbar": {"bg": surface},
        "PmenuThumb": {"bg": roles["muted"]},
        "Folded": {"fg": muted_surface, "bg": surface},
        "FoldColumn": {"fg": roles["muted"], "bg": bg},
        "NonText": {"fg": roles["border"]},
        "Whitespace": {"fg": roles["border"]},
        "SpecialKey": {"fg": roles["border"]},
        "Title": {"fg": roles["accent"], "bold": True},
        "Directory": {"fg": roles["accent"]},
        "ErrorMsg": {"fg": roles["error"], "bold": True},
        "WarningMsg": {"fg": roles["warning"], "bold": True},
        "MoreMsg": {"fg": roles["success"]},
        "Question": {"fg": roles["accentAlt"]},
        "ModeMsg": {"fg": fg, "bold": True},
        "DiffAdd": {"bg": added},
        "DiffChange": {"bg": changed},
        "DiffDelete": {"bg": removed},
        "DiffText": {"bg": changed_text},
        "Added": {"fg": roles["success"]},
        "Changed": {"fg": roles["warning"]},
        "Removed": {"fg": roles["error"]},
        "DiagnosticError": {"fg": roles["error"]},
        "DiagnosticWarn": {"fg": roles["warning"]},
        "DiagnosticInfo": {"fg": roles["info"]},
        "DiagnosticHint": {"fg": roles["accentAlt"]},
        "DiagnosticUnderlineError": {"undercurl": True, "sp": roles["error"]},
        "DiagnosticUnderlineWarn": {"undercurl": True, "sp": roles["warning"]},
        "DiagnosticUnderlineInfo": {"undercurl": True, "sp": roles["info"]},
        "DiagnosticUnderlineHint": {"undercurl": True, "sp": roles["accentAlt"]},
        "Comment": {"fg": syn(roles["muted"]), "italic": True},
        "Constant": {"fg": syn(roles["warning"])},
        "String": {"fg": syn(roles["success"])},
        "Character": {"fg": syn(roles["success"])},
        "Number": {"fg": syn(roles["warning"])},
        "Boolean": {"fg": syn(roles["keyword"])},
        "Float": {"fg": syn(roles["warning"])},
        "Identifier": {"fg": fg},
        "Function": {"fg": syn(roles["accent"])},
        "Statement": {"fg": syn(roles["keyword"])},
        "Conditional": {"fg": syn(roles["keyword"])},
        "Repeat": {"fg": syn(roles["keyword"])},
        "Label": {"fg": syn(roles["keyword"])},
        "Operator": {"fg": syn(roles["accentAlt"])},
        "Keyword": {"fg": syn(roles["keyword"])},
        "Exception": {"fg": syn(roles["error"])},
        "PreProc": {"fg": syn(roles["keyword"])},
        "Include": {"fg": syn(roles["keyword"])},
        "Define": {"fg": syn(roles["keyword"])},
        "Macro": {"fg": syn(roles["accent"])},
        "Type": {"fg": syn(roles["type"])},
        "StorageClass": {"fg": syn(roles["keyword"])},
        "Structure": {"fg": syn(roles["type"])},
        "Special": {"fg": syn(roles["accentAlt"])},
        "SpecialChar": {"fg": syn(roles["warning"])},
        "Tag": {"fg": syn(roles["accentAlt"])},
        "Delimiter": {"fg": syn(roles["muted"])},
        "Error": {"fg": roles["error"], "bold": True},
        "Todo": {"fg": roles["warning"], "bold": True},
    }


def nvim_lua(variant):
    ansi = ansi_list(variant)
    title, mode = variant_title(variant), variant["appearance"]
    slug = variant_slug(variant)
    groups = highlights(variant)
    links = {
        "@comment": "Comment",
        "@string": "String",
        "@number": "Number",
        "@boolean": "Boolean",
        "@keyword": "Keyword",
        "@function": "Function",
        "@function.call": "Function",
        "@method": "Function",
        "@type": "Type",
        "@type.builtin": "Type",
        "@variable": "Identifier",
        "@variable.parameter": "Special",
        "@operator": "Operator",
        "@punctuation": "Delimiter",
        "@tag": "Tag",
        "@tag.attribute": "Special",
        "@markup.heading": "Title",
        "@markup.raw": "String",
        "@markup.link": "Function",
        "@diff.plus": "Added",
        "@diff.minus": "Removed",
        "@diff.delta": "Changed",
    }

    def fmt(spec):
        items = [
            f"{k} = {'true' if v else 'false'}" if isinstance(v, bool) else f'{k} = "{v}"'
            for k, v in spec.items()
        ]
        return "{ " + ", ".join(items) + " }"

    lines = [
        f"-- {title} colorscheme for Neovim",
        'vim.cmd("hi clear")',
        'if vim.fn.exists("syntax_on") == 1 then vim.cmd("syntax reset") end',
        f'vim.o.background = "{mode}"',
        f'vim.g.colors_name = "{slug}"',
        "",
    ]
    for i, color in enumerate(ansi):
        lines.append(f'vim.g.terminal_color_{i} = "{color}"')
    lines.append("")
    lines.append("local hl = vim.api.nvim_set_hl")
    for group, spec in groups.items():
        lines.append(f'hl(0, "{group}", {fmt(spec)})')
    for group, target in links.items():
        lines.append(f'hl(0, "{group}", {{ link = "{target}" }})')
    return "\n".join(lines) + "\n"
