"""Shared TextMate (.tmTheme) plist builder for Codex CLI and bat."""
import plistlib

CORE_SCOPES = (
    ("muted", "comment, punctuation.definition.comment", "italic"),
    ("keyword", "keyword, storage, constant.language", None),
    ("type", "entity.name.type, support.type, support.class, storage.type", None),
    ("accent", "entity.name.function, variable.function, support.function, markup.heading", None),
    ("accentAlt", "entity.name.tag, entity.other.attribute-name, variable.parameter", None),
    ("success", "string, markup.inserted", None),
    ("warning", "constant.numeric, constant.character.escape, markup.changed", None),
    ("error", "invalid, markup.deleted", None),
)


def tm_theme(name, variant, *, extra_base=None, scope_rules=CORE_SCOPES):
    ui, roles = variant["ui"], variant["semantic"]
    base_settings = {
        "background": ui["background"],
        "foreground": ui["foreground"],
        "selection": ui["selection"],
        "caret": ui["cursor"],
    }
    if extra_base:
        base_settings.update(extra_base)
    settings = [{"settings": base_settings}]
    for role, scope, font_style in scope_rules:
        color = ui["foreground"] if role == "foreground" else roles[role]
        style = {"foreground": color}
        if font_style:
            style["fontStyle"] = font_style
        settings.append({"scope": scope, "settings": style})
    return plistlib.dumps({"name": name, "settings": settings}).decode()
