"""CLI tool and terminal editor theme renderers."""
from bruma.color import ensure_contrast, mix
from bruma.palette import ansi_list, variant_slug, variant_title
from bruma.textmate import CORE_SCOPES, tm_theme

BAT_SCOPES = (
    ("muted", "comment, punctuation.definition.comment, markup.quote", "italic"),
    *CORE_SCOPES[1:2],
    ("type", "entity.name.type, entity.name.class, support.type, support.class, storage.type", None),
    *CORE_SCOPES[3:4],
    ("accentAlt", "entity.name.tag, entity.other.attribute-name, variable.parameter, meta.decorator", None),
    ("success", "string, markup.inserted, markup.inline.raw", None),
    ("warning", "constant.numeric, constant.character.escape, support.constant, markup.changed", None),
    *CORE_SCOPES[7:8],
    ("info", "markup.underline.link", "underline"),
    ("foreground", "markup.bold", "bold"),
    ("foreground", "markup.italic", "italic"),
)


def bat_theme(variant):
    ui, roles = variant["ui"], variant["semantic"]
    bg = ui["background"]
    return tm_theme(
        variant_title(variant),
        variant,
        extra_base={
            "lineHighlight": mix(bg, roles["border"], 0.22),
            "gutterForeground": roles["muted"],
            "invisibles": roles["border"],
        },
        scope_rules=BAT_SCOPES,
    )


def delta_gitconfig(variant):
    ui, roles = variant["ui"], variant["semantic"]
    title, mode = variant_title(variant), variant["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    added = mix(bg, roles["success"], 0.16)
    added_emph = mix(bg, roles["success"], 0.32)
    removed = mix(bg, roles["error"], 0.16)
    removed_emph = mix(bg, roles["error"], 0.32)
    hunk_bg = mix(bg, roles["accent"], 0.12)
    hunk_fg = ensure_contrast(roles["accent"], (bg, hunk_bg), 4.5)
    lines = [
        f"# {title} theme for git-delta",
        "[delta]",
        f"\t{mode} = true",
        f'\tsyntax-theme = "{title}"',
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
        f'\thunk-header-style = "{hunk_fg}" "{hunk_bg}" bold',
        f'\thunk-header-decoration-style = "{roles["border"]}" box',
        f'\tfile-style = "{fg}" bold',
        f'\tfile-decoration-style = "{roles["border"]}" ul',
        f'\tblame-palette = "{bg}" "{mix(bg, roles["border"], 0.22)}" "{mix(bg, roles["border"], 0.40)}"',
        "",
    ]
    return "\n".join(lines)


def fzf_shell(variant):
    ui, ansi, roles = variant["ui"], variant["ansi"], variant["semantic"]
    title = variant_title(variant)
    bg, fg = ui["background"], ui["foreground"]
    bg_plus = mix(bg, roles["border"], 0.35)
    surfaces = (bg, bg_plus)

    def text_color(color):
        return ensure_contrast(color, surfaces, 4.5)

    colors = [
        f"bg:{bg}",
        f"bg+:{bg_plus}",
        f"fg:{fg}",
        f"fg+:{fg}",
        f"gutter:{bg}",
        f"hl:{text_color(roles['accent'])}",
        f"hl+:{text_color(ansi['brightBlue'])}",
        f"info:{text_color(roles['muted'])}",
        f"prompt:{text_color(roles['accent'])}",
        f"pointer:{text_color(roles['accentAlt'])}",
        f"marker:{text_color(roles['success'])}",
        f"spinner:{text_color(roles['warning'])}",
        f"header:{text_color(roles['muted'])}",
        f"border:{roles['border']}",
        f"label:{text_color(roles['muted'])}",
        f"query:{fg}",
    ]
    return (
        f"# {title} theme for fzf\n"
        f'export FZF_DEFAULT_OPTS="${{FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }}'
        f'--color={",".join(colors)}"\n'
    )


def tmux_conf(variant):
    ui, roles = variant["ui"], variant["semantic"]
    title = variant_title(variant)
    bg, fg = ui["background"], ui["foreground"]
    status_bg = mix(bg, roles["border"], 0.22)
    status_muted = ensure_contrast(roles["muted"], status_bg, 4.5)
    status_warning = ensure_contrast(roles["warning"], status_bg, 4.5)
    status_accent = ensure_contrast(roles["accent"], status_bg, 4.5)
    return "\n".join([
        f"# {title} theme for tmux",
        f'set -g status-style "bg={status_bg},fg={fg}"',
        f'set -g status-left-style "bg={roles["accent"]},fg={bg},bold"',
        f'set -g status-right-style "bg={status_bg},fg={status_muted}"',
        f'set -g window-status-style "bg={status_bg},fg={status_muted}"',
        f'set -g window-status-current-style "bg={bg},fg={fg},bold"',
        f'set -g window-status-activity-style "bg={status_bg},fg={status_warning}"',
        f'set -g pane-border-style "fg={roles["border"]}"',
        f'set -g pane-active-border-style "fg={roles["accent"]}"',
        f'set -g message-style "bg={status_bg},fg={fg}"',
        f'set -g message-command-style "bg={status_bg},fg={status_accent}"',
        f'set -g mode-style "bg={ui["selection"]},fg={fg}"',
        f'set -g clock-mode-colour "{roles["accent"]}"',
        "",
    ])


def starship_toml(variant):
    ui, ansi, roles = variant["ui"], variant["ansi"], variant["semantic"]
    title = variant_title(variant)
    name = variant_slug(variant).replace("-", "_")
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
        f"# {title} palette for Starship",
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


def nvim_lua(variant):
    ui, roles = variant["ui"], variant["semantic"]
    ansi = ansi_list(variant)
    title, mode = variant_title(variant), variant["appearance"]
    slug = variant_slug(variant)
    bg, fg = ui["background"], ui["foreground"]
    surface = mix(bg, roles["border"], 0.22)
    surface_high = mix(bg, roles["border"], 0.40)
    added = mix(bg, roles["success"], 0.16)
    removed = mix(bg, roles["error"], 0.16)
    changed = mix(bg, roles["accent"], 0.14)
    changed_text = mix(bg, roles["accent"], 0.28)
    search_bg = mix(bg, roles["warning"], 0.28)
    inc_bg = mix(bg, roles["accent"], 0.35)
    syntax_surfaces = (bg, surface)

    def syn(color):
        return ensure_contrast(color, syntax_surfaces, 4.5)

    muted_surface = syn(roles["muted"])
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
