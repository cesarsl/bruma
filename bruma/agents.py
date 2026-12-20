"""Interactive coding agent theme renderers (Codex CLI, Claude Code, Pi)."""
from bruma.color import ensure_contrast, mix
from bruma.palette import variant_slug, variant_title
from bruma.terminals import as_json
from bruma.textmate import tm_theme


def codex(variant):
    return tm_theme(variant_title(variant), variant)


def claude(variant):
    ui, roles = variant["ui"], variant["semantic"]
    bg, mode = ui["background"], variant["appearance"]
    tokens = {
        "text": ui["foreground"], "inverseText": bg, "selectionBg": ui["selection"],
    }
    user_bg = mix(bg, roles["accent"], 0.10)
    user_hover_bg = mix(bg, roles["accent"], 0.16)
    accent = ensure_contrast(roles["accent"], (bg, user_bg, user_hover_bg), 4.5)
    role_colors = {**roles, "accent": accent}
    for role, keys in (
        ("accent", "claude suggestion promptBorder briefLabelClaude rate_limit_fill"),
        ("accentAlt", "planMode ide briefLabelYou"),
        ("keyword", "permission remember merged autoAccept effortUltra"),
        ("muted", "inactive"),
        ("border", "subtle rate_limit_empty"),
        ("success", "success bashBorder"),
        ("error", "error"),
        ("warning", "warning fastMode"),
    ):
        tokens.update(dict.fromkeys(keys.split(), role_colors[role]))
    for key, role in (("diffAdded", "success"), ("diffRemoved", "error")):
        for suffix, weight in (("", 0.16), ("Dimmed", 0.08), ("Word", 0.32)):
            tokens[key + suffix] = mix(bg, roles[role], weight)
    tokens.update({
        "userMessageBackground": user_bg,
        "userMessageBackgroundHover": user_hover_bg,
        "bashMessageBackgroundColor": mix(bg, roles["success"], 0.10),
        "memoryBackgroundColor": mix(bg, roles["keyword"], 0.10),
        "composerSidebarBackground": mix(bg, roles["muted"], 0.06),
    })
    return as_json({"name": variant_title(variant), "base": mode, "overrides": tokens})


def pi_theme(variant):
    ui, roles = variant["ui"], variant["semantic"]
    bg, mode = ui["background"], variant["appearance"]
    panel_bgs = {}
    for key, role in (
        ("selectedBg", "accent"), ("userMessageBg", "accent"),
        ("customMessageBg", "keyword"), ("toolPendingBg", "muted"),
        ("toolSuccessBg", "success"), ("toolErrorBg", "error"),
        ("searchMatchBg", "warning"),
    ):
        panel_bgs[key] = mix(bg, roles[role], 0.18 if key == "selectedBg" else 0.12)

    all_surfaces = (bg, *panel_bgs.values())
    colors = {}
    for color, keys in (
        (ui["foreground"], ("text userMessageText customMessageText toolTitle searchMatchText "
         "mdCodeBlock syntaxVariable")),
        (roles["accent"], "accent border mdLink syntaxFunction thinkingLow"),
        (roles["accentAlt"], "syntaxType thinkingMinimal"),
        (roles["keyword"], ("borderAccent customMessageLabel mdCode mdListBullet syntaxKeyword "
         "syntaxOperator thinkingMedium")),
        (roles["success"], "success toolDiffAdded syntaxString bashMode"),
        (roles["warning"], "warning mdHeading syntaxNumber thinkingXhigh"),
        (roles["error"], "error toolDiffRemoved thinkingMax"),
        (roles["muted"], ("muted dim thinkingText toolOutput mdLinkUrl mdCodeBlockBorder mdQuote "
         "mdQuoteBorder mdHr toolDiffContext syntaxComment syntaxPunctuation scrollbarThumb")),
        (roles["border"], "borderMuted scrollbarTrack thinkingOff"),
        (variant["ansi"]["brightMagenta"], "thinkingHigh"),
    ):
        if color not in (ui["foreground"], roles["border"]):
            color = ensure_contrast(color, all_surfaces, 4.5)
        colors.update(dict.fromkeys(keys.split(), color))
    colors.update(panel_bgs)
    return as_json({
        "$schema": "https://pi.dev/schemas/theme.schema.json",
        "name": variant_slug(variant),
        "appearance": mode,
        "colors": colors,
        "export": {
            "pageBg": bg,
            "cardBg": colors["toolPendingBg"],
            "infoBg": colors["searchMatchBg"],
        },
    })
