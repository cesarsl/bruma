"""Map Bruma's palette to CLI tools and terminal editors."""
import plistlib


def bat_theme(p, mix):
    ui, roles = p["ui"], p["semantic"]
    bg = ui["background"]
    settings = [{"settings": {
        "background": bg,
        "foreground": ui["foreground"],
        "selection": ui["selection"],
        "caret": ui["cursor"],
        "lineHighlight": mix(bg, roles["border"], .22),
        "gutterForeground": roles["muted"],
        "invisibles": roles["border"],
    }}]
    for role, scope, font_style in (
        ("muted", "comment, punctuation.definition.comment, markup.quote", "italic"),
        ("keyword", "keyword, storage, constant.language", None),
        ("type", "entity.name.type, entity.name.class, support.type, support.class, storage.type", None),
        ("accent", "entity.name.function, variable.function, support.function, markup.heading", None),
        ("accentAlt", "entity.name.tag, entity.other.attribute-name, variable.parameter, meta.decorator", None),
        ("success", "string, markup.inserted, markup.inline.raw", None),
        ("warning", "constant.numeric, constant.character.escape, support.constant, markup.changed", None),
        ("error", "invalid, markup.deleted", None),
        ("info", "markup.underline.link", "underline"),
        ("foreground", "markup.bold", "bold"),
        ("foreground", "markup.italic", "italic"),
    ):
        color = ui["foreground"] if role == "foreground" else roles[role]
        style = {"foreground": color}
        if font_style:
            style["fontStyle"] = font_style
        settings.append({"scope": scope, "settings": style})
    return plistlib.dumps({
        "name": "Bruma " + p["appearance"].title(),
        "settings": settings,
    }).decode()


def delta_gitconfig(p, mix):
    ui, roles = p["ui"], p["semantic"]
    mode = p["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    added = mix(bg, roles["success"], .16)
    added_emph = mix(bg, roles["success"], .32)
    removed = mix(bg, roles["error"], .16)
    removed_emph = mix(bg, roles["error"], .32)
    hunk_bg = mix(bg, roles["accent"], .12)
    lines = [
        f"# Bruma {mode.title()} theme for git-delta",
        "[delta]",
        f"\t{mode} = true",
        f'\tsyntax-theme = "Bruma {mode.title()}"',
        f'\tminus-style = syntax "{removed}"',
        f'\tminus-emph-style = syntax "{removed_emph}"',
        f'\tminus-non-emph-style = syntax "{removed}"',
        f'\tplus-style = syntax "{added}"',
        f'\tplus-emph-style = syntax "{added_emph}"',
        f'\tplus-non-emph-style = syntax "{added}"',
        f'\tline-numbers-left-style = "{roles["border"]}"',
        f'\tline-numbers-right-style = "{roles["border"]}"',
        f'\tline-numbers-minus-style = "{roles["error"]}"',
        f'\tline-numbers-plus-style = "{roles["success"]}"',
        f'\tline-numbers-zero-style = "{roles["muted"]}"',
        f'\thunk-header-style = "{roles["accent"]}" "{hunk_bg}" bold',
        f'\thunk-header-decoration-style = "{roles["border"]}" box',
        f'\tfile-style = "{fg}" bold',
        f'\tfile-decoration-style = "{roles["border"]}" ul',
        f'\tblame-palette = "{bg}" "{mix(bg, roles["border"], .22)}" "{mix(bg, roles["border"], .40)}"',
        "",
    ]
    return "\n".join(lines)


def fzf_shell(p, mix):
    ui, ansi, roles = p["ui"], p["ansi"], p["semantic"]
    mode = p["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    bg_plus = mix(bg, roles["border"], .35)
    colors = [
        f"bg:{bg}",
        f"bg+:{bg_plus}",
        f"fg:{fg}",
        f"fg+:{fg}",
        f"gutter:{bg}",
        f"hl:{roles['accent']}",
        f"hl+:{ansi['brightBlue']}",
        f"info:{roles['muted']}",
        f"prompt:{roles['accent']}",
        f"pointer:{roles['accentAlt']}",
        f"marker:{roles['success']}",
        f"spinner:{roles['warning']}",
        f"header:{roles['muted']}",
        f"border:{roles['border']}",
        f"label:{roles['muted']}",
        f"query:{fg}",
    ]
    return (
        f"# Bruma {mode.title()} theme for fzf\n"
        f'export FZF_DEFAULT_OPTS="${{FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }}'
        f'--color={",".join(colors)}"\n'
    )


def tmux_conf(p, mix):
    ui, roles = p["ui"], p["semantic"]
    mode = p["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    status_bg = mix(bg, roles["border"], .22)
    return "\n".join([
        f"# Bruma {mode.title()} theme for tmux",
        f'set -g status-style "bg={status_bg},fg={fg}"',
        f'set -g status-left-style "bg={roles["accent"]},fg={bg},bold"',
        f'set -g status-right-style "bg={status_bg},fg={roles["muted"]}"',
        f'set -g window-status-style "bg={status_bg},fg={roles["muted"]}"',
        f'set -g window-status-current-style "bg={bg},fg={fg},bold"',
        f'set -g window-status-activity-style "bg={status_bg},fg={roles["warning"]}"',
        f'set -g pane-border-style "fg={roles["border"]}"',
        f'set -g pane-active-border-style "fg={roles["accent"]}"',
        f'set -g message-style "bg={status_bg},fg={fg}"',
        f'set -g message-command-style "bg={status_bg},fg={roles["accent"]}"',
        f'set -g mode-style "bg={ui["selection"]},fg={fg}"',
        f'set -g clock-mode-colour "{roles["accent"]}"',
        "",
    ])


def starship_toml(p):
    ui, ansi, roles = p["ui"], p["ansi"], p["semantic"]
    mode = p["appearance"]
    name = f"bruma_{mode}"
    palette_entries = {
        "background": ui["background"],
        "foreground": ui["foreground"],
        "selection": ui["selection"],
        "muted": roles["muted"],
        "border": roles["border"],
        "accent": roles["accent"],
        "accent_alt": roles["accentAlt"],
        "error": roles["error"],
        "warning": roles["warning"],
        "success": roles["success"],
        "info": roles["info"],
        "keyword": roles["keyword"],
        "type": roles["type"],
        "red": ansi["red"],
        "green": ansi["green"],
        "yellow": ansi["yellow"],
        "blue": ansi["blue"],
        "magenta": ansi["magenta"],
        "cyan": ansi["cyan"],
    }
    lines = [
        f"# Bruma {mode.title()} palette for Starship",
        f'palette = "{name}"',
        "",
        "[character]",
        'success_symbol = "[❯](bold success)"',
        'error_symbol = "[❯](bold error)"',
        'vimcmd_symbol = "[❮](bold accent)"',
        "",
        "[directory]",
        'style = "bold accent"',
        'read_only_style = "error"',
        "",
        "[git_branch]",
        'style = "keyword"',
        "",
        "[git_status]",
        'style = "warning"',
        "",
        "[hostname]",
        'style = "accent_alt"',
        "",
        "[username]",
        'style_user = "muted"',
        'style_root = "bold error"',
        "",
        "[cmd_duration]",
        'style = "warning"',
        "",
        "[status]",
        'style = "error"',
        "",
        f"[palettes.{name}]",
    ]
    lines.extend(f'{key} = "{val}"' for key, val in palette_entries.items())
    return "\n".join(lines) + "\n"


def nvim_lua(p, ansi, mix):
    ui, roles = p["ui"], p["semantic"]
    mode = p["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    surface = mix(bg, roles["border"], .22)
    surface_high = mix(bg, roles["border"], .40)
    added = mix(bg, roles["success"], .16)
    removed = mix(bg, roles["error"], .16)
    changed = mix(bg, roles["accent"], .14)
    changed_text = mix(bg, roles["accent"], .28)
    search_bg = mix(bg, roles["warning"], .28)
    inc_bg = mix(bg, roles["accent"], .35)
    # Match Zed's subtle darker syntax shift in light mode on tinted lines.
    def syn(color):
        return mix(color, "#000000", .12) if mode == "light" else color

    groups = {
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
        "StatusLineNC": {"fg": roles["muted"], "bg": surface},
        "TabLine": {"fg": roles["muted"], "bg": surface},
        "TabLineFill": {"bg": surface},
        "TabLineSel": {"fg": fg, "bg": bg, "bold": True},
        "Pmenu": {"fg": fg, "bg": surface},
        "PmenuSel": {"fg": fg, "bg": ui["selection"], "bold": True},
        "PmenuSbar": {"bg": surface},
        "PmenuThumb": {"bg": roles["muted"]},
        "Folded": {"fg": roles["muted"], "bg": surface},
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
        items = []
        for k, v in spec.items():
            if isinstance(v, bool):
                items.append(f"{k} = {'true' if v else 'false'}")
            else:
                items.append(f'{k} = "{v}"')
        return "{ " + ", ".join(items) + " }"

    lines = [
        f"-- Bruma {mode.title()} colorscheme for Neovim",
        'vim.cmd("hi clear")',
        'if vim.fn.exists("syntax_on") == 1 then vim.cmd("syntax reset") end',
        f'vim.o.background = "{mode}"',
        f'vim.g.colors_name = "bruma-{mode}"',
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
