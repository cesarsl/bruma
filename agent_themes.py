"""Map Bruma's palette to interactive coding agent themes."""
import plistlib


def codex(p):
    ui, roles = p["ui"], p["semantic"]
    settings = [{"settings": {
        "background": ui["background"], "foreground": ui["foreground"],
        "selection": ui["selection"], "caret": ui["cursor"],
    }}]
    for role, scope in (
        ("muted", "comment, punctuation.definition.comment"),
        ("keyword", "keyword, storage, constant.language"),
        ("type", "entity.name.type, support.type, support.class, storage.type"),
        ("accent", "entity.name.function, variable.function, support.function, markup.heading"),
        ("accentAlt", "entity.name.tag, entity.other.attribute-name, variable.parameter"),
        ("success", "string, markup.inserted"),
        ("warning", "constant.numeric, constant.character.escape, markup.changed"),
        ("error", "invalid, markup.deleted"),
    ):
        style = {"foreground": roles[role]}
        if role == "muted":
            style["fontStyle"] = "italic"
        settings.append({"scope": scope, "settings": style})
    return plistlib.dumps({
        "name": "Bruma " + p["appearance"].title(), "settings": settings,
    }).decode()


def claude(p, mix):
    ui, roles = p["ui"], p["semantic"]
    bg = ui["background"]
    tokens = {
        "text": ui["foreground"], "inverseText": bg, "selectionBg": ui["selection"],
    }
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
        tokens.update(dict.fromkeys(keys.split(), roles[role]))
    for key, role in (("diffAdded", "success"), ("diffRemoved", "error")):
        for suffix, weight in (("", .16), ("Dimmed", .08), ("Word", .32)):
            tokens[key + suffix] = mix(bg, roles[role], weight)
    for key, role, weight in (
        ("userMessageBackground", "accent", .10),
        ("userMessageBackgroundHover", "accent", .16),
        ("bashMessageBackgroundColor", "success", .10),
        ("memoryBackgroundColor", "keyword", .10),
        ("composerSidebarBackground", "muted", .06),
    ):
        tokens[key] = mix(bg, roles[role], weight)
    mode = p["appearance"]
    return {"name": "Bruma " + mode.title(), "base": mode, "overrides": tokens}


def pi_theme(p, mix):
    ui, roles = p["ui"], p["semantic"]
    bg, mode = ui["background"], p["appearance"]
    # Light text colors need extra contrast on tinted message and tool panels.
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
        (p["ansi"]["brightMagenta"], "thinkingHigh"),
    ):
        if mode == "light" and color not in (ui["foreground"], roles["border"]):
            color = mix(color, "#000000", .14)
        colors.update(dict.fromkeys(keys.split(), color))
    for key, role in (
        ("selectedBg", "accent"), ("userMessageBg", "accent"),
        ("customMessageBg", "keyword"), ("toolPendingBg", "muted"),
        ("toolSuccessBg", "success"), ("toolErrorBg", "error"),
        ("searchMatchBg", "warning"),
    ):
        colors[key] = mix(bg, roles[role], .18 if key == "selectedBg" else .12)
    return {
        "$schema": "https://pi.dev/schemas/theme.schema.json",
        "name": "bruma-" + mode, "appearance": mode, "colors": colors,
        "export": {"pageBg": bg, "cardBg": colors["toolPendingBg"],
                   "infoBg": colors["searchMatchBg"]},
    }
