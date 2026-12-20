"""CLI tool theme renderers."""
from bruma.color import DIFF_TINT, ensure_contrast, mix
from bruma.palette import variant_slug, variant_title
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


def delta_backgrounds(variant):
    bg, roles = variant["ui"]["background"], variant["semantic"]
    added = mix(bg, roles["success"], DIFF_TINT)
    added_emph = mix(bg, roles["success"], 0.32)
    removed = mix(bg, roles["error"], DIFF_TINT)
    removed_emph = mix(bg, roles["error"], 0.32)
    return added, added_emph, removed, removed_emph


def bat_colors(variant):
    ui, roles = variant["ui"], variant["semantic"]
    bg = ui["background"]
    # Delta uses bat's syntax foregrounds on its own diff backgrounds.
    highlight = mix(bg, roles["border"], 0.22)
    surfaces = (bg, highlight, *delta_backgrounds(variant))
    return {
        role: ensure_contrast(roles[role], surfaces)
        for role, _, _ in BAT_SCOPES if role != "foreground"
    }


def bat_theme(variant):
    ui, roles = variant["ui"], variant["semantic"]
    highlight = mix(ui["background"], roles["border"], 0.22)
    return tm_theme(
        variant_title(variant),
        {**variant, "semantic": {**roles, **bat_colors(variant)}},
        extra_base={
            "lineHighlight": highlight,
            "gutterForeground": roles["muted"],
            "invisibles": roles["border"],
        },
        scope_rules=BAT_SCOPES,
    )


def delta_gitconfig(variant):
    ui, roles = variant["ui"], variant["semantic"]
    title, mode = variant_title(variant), variant["appearance"]
    bg, fg = ui["background"], ui["foreground"]
    added, added_emph, removed, removed_emph = delta_backgrounds(variant)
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
