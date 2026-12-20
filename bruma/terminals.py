"""Terminal, desktop app, OpenCode, and palette swatch renderers."""
import json
import plistlib

from bruma.color import NORMAL, ensure_contrast, mix, rgb
from bruma.palette import ansi_list, iter_variants, variant_title


def as_json(data):
    return json.dumps(data, indent=2) + "\n"


def ghostty(variant):
    ui = variant["ui"]
    ansi = ansi_list(variant)
    lines = [
        f"background = {ui['background']}",
        f"foreground = {ui['foreground']}",
        f"cursor-color = {ui['cursor']}",
        f"cursor-text = {ui['background']}",
        f"selection-background = {ui['selection']}",
        f"selection-foreground = {ui['foreground']}",
    ]
    lines.extend(f"palette = {i}={color}" for i, color in enumerate(ansi))
    return "\n".join(lines) + "\n"


def iterm(variant):
    ui = variant["ui"]
    ansi = ansi_list(variant)
    colors = {
        "Background": ui["background"], "Foreground": ui["foreground"],
        "Bold": ansi[15], "Cursor": ui["cursor"], "Cursor Text": ui["background"],
        "Selection": ui["selection"], "Selected Text": ui["foreground"],
        "Link": ansi[4],
    }
    colors.update({f"Ansi {i}": color for i, color in enumerate(ansi)})
    preset = {}
    for key, color in colors.items():
        preset[key + " Color"] = {
            "Color Space": "sRGB", "Alpha Component": 1.0,
            **{channel + " Component": value / 255
               for channel, value in zip(("Red", "Green", "Blue"), rgb(color))},
        }
    return plistlib.dumps(preset).decode()


def herdr(variant):
    ui, roles = variant["ui"], variant["semantic"]
    ansi = ansi_list(variant)
    return as_json({**ui, "ansi": ansi, "colors": {
        "accent": roles["accent"], "accent_foreground": ui["background"],
        "ring": roles["accentAlt"], "border": roles["border"],
        "muted": roles["muted"], "working": roles["info"],
        "blocked": roles["error"], "done": roles["success"], "idle": roles["muted"],
    }})


def _opencode_mode(variant):
    ui, ansi, roles = variant["ui"], variant["ansi"], variant["semantic"]
    bg, fg = ui["background"], ui["foreground"]

    # Steps 200 and 400 anchor emphasis and normal text; 900 is the canvas.
    def scale(normal, bright):
        steps = [mix(bright, fg, 0.45), bright, mix(bright, normal, 0.5), normal]
        steps.extend(mix(normal, bg, weight) for weight in (0.3, 0.6, 0.82, 0.91, 1))
        return {str(i * 100): color for i, color in enumerate(steps, 1)}

    hues = {}
    for name in NORMAL[1:7]:
        key = "purple" if name == "magenta" else name
        hues[key] = scale(ansi[name], ansi["bright" + name.title()])
    hues["orange"] = scale(
        mix(ansi["red"], ansi["yellow"], 0.5),
        mix(ansi["brightRed"], ansi["brightYellow"], 0.5),
    )
    gray = scale(roles["muted"], fg)
    gray["500"] = roles["border"]
    for step, weight in (("600", 0.65), ("700", 0.4), ("800", 0.22)):
        gray[step] = mix(bg, roles["border"], weight)
    # Keep muted text readable on canvas and raised surfaces in light mode.
    gray["400"] = ensure_contrast(gray["400"], (bg, gray["800"], gray["700"]), 4.5)
    gray["300"] = ensure_contrast(gray["300"], (bg, gray["800"], gray["700"]), 4.5)
    hues.update(gray=gray, neutral="$hue.gray", interactive="$hue.blue", accent="$hue.cyan")
    return {
        "hue": hues,
        "background": {"selection": ui["selection"]},
        "syntax": {
            "comment": gray["400"],
            "keyword": roles["keyword"],
            "function": roles["accent"],
            "variable": fg,
            "string": roles["success"],
            "number": roles["warning"],
            "type": roles["type"],
            "operator": ansi["brightCyan"],
            "punctuation": gray["300"],
        },
    }


def opencode(palette):
    fg, bg = "$hue.gray.200", "$hue.gray.900"
    text = {
        "base": fg, "muted": "$hue.gray.400", "selection": fg,
        "formfield": {"base": fg}, "action": {}, "feedback": {},
    }
    background = {
        "base": bg,
        "raised": {"base": "$hue.gray.800", "high": "$hue.gray.700", "max": "$hue.gray.600"},
        "formfield": {"base": "$hue.gray.800", "$focused": "$hue.gray.700"},
        "action": {}, "feedback": {},
    }
    for action, hue in (("primary", "blue"), ("secondary", "gray"), ("destructive", "red")):
        text["action"][action] = {
            "base": f"$hue.{hue}.200", "$focused": bg, "$selected": bg, "$pressed": bg,
        }
        background["action"][action] = {
            "base": "transparent", "$hovered": f"$hue.{hue}.700",
            "$focused": f"$hue.{hue}.200", "$selected": f"$hue.{hue}.300",
            "$pressed": f"$hue.{hue}.400",
        }
    feedback = {"error": "red", "warning": "yellow", "success": "green", "info": "blue"}
    for role, hue in feedback.items():
        text["feedback"][role] = {"base": f"$hue.{hue}.200"}
        background["feedback"][role] = {"base": f"$hue.{hue}.800"}
    base = {
        "categorical": ["blue", "purple", "green", "cyan", "yellow", "red"],
        "text": text, "background": background, "border": {"base": "$hue.gray.500"},
        "scrollbar": {"base": "$hue.gray.400"},
        "diff": {
            "text": {
                "added": "$hue.green.200", "removed": "$hue.red.200",
                "context": fg, "hunkHeader": "$hue.blue.200",
            },
            "background": {"added": "$hue.green.800", "removed": "$hue.red.800", "context": bg},
            "highlight": {"added": "$hue.green.700", "removed": "$hue.red.700"},
            "lineNumber": {
                "text": "$hue.gray.300",
                "background": {"added": "$hue.green.800", "removed": "$hue.red.800"},
            },
        },
        # Base syntax keeps $hue.* fallbacks for schema compatibility; each mode overrides from semantic roles.
        "syntax": {
            "comment": "$hue.gray.400", "keyword": "$hue.purple.400",
            "function": "$hue.blue.400", "variable": fg, "string": "$hue.green.400",
            "number": "$hue.yellow.400", "type": "$hue.cyan.400",
            "operator": "$hue.cyan.200", "punctuation": "$hue.gray.300",
        },
        "markdown": {
            "text": fg, "heading": "$hue.purple.200", "link": "$hue.blue.400",
            "linkText": "$hue.cyan.400", "code": "$hue.green.400",
            "blockQuote": "$hue.gray.400", "emphasis": "$hue.yellow.400",
            "strong": fg, "horizontalRule": "$hue.gray.500", "listItem": "$hue.blue.200",
            "listEnumeration": "$hue.yellow.400", "image": "$hue.purple.400",
            "imageText": "$hue.cyan.400", "codeBlock": fg,
        },
    }
    return as_json({
        "$schema": "https://opencode.ai/theme.json",
        "base": base,
        **{mode: _opencode_mode(variant) for mode, variant in iter_variants(palette)},
    })


def palette_svg(variant):
    name = variant_title(variant)
    ui, roles = variant["ui"], variant["semantic"]
    ansi = ansi_list(variant)
    fg, bg = ui["foreground"], ui["background"]
    muted, border = roles["muted"], roles["border"]
    parts = [
        ('<svg xmlns="http://www.w3.org/2000/svg" width="920" height="332" '
         'viewBox="0 0 920 332" role="img" aria-labelledby="title desc">'),
        f'  <title id="title">{name}</title>',
        ('  <desc id="desc">Terminal colors with hex values. Normal ANSI colors '
         'are above their bright counterparts.</desc>'),
        f'  <rect width="920" height="332" rx="16" fill="{bg}"/>',
        f'  <g font-family="sans-serif" font-size="14" fill="{fg}">',
        f'    <text x="28" y="44" font-size="25" font-weight="bold">{name}</text>',
        (f'    <text x="892" y="42" text-anchor="end" fill="{muted}">'
         'ANSI 0–7  /  Bright 8–15</text>'),
    ]

    for i, key in enumerate(("background", "foreground", "cursor", "selection")):
        x = 28 + 219 * i
        color = ui[key]
        parts.extend([
            (f'    <rect x="{x}" y="68" width="40" height="40" rx="8" '
             f'fill="{color}" stroke="{border}"/>'),
            f'    <text x="{x + 52}" y="83">{key.title()}</text>',
            (f'    <text x="{x + 52}" y="105" font-family="monospace" '
             f'fill="{muted}">{color.upper()}</text>'),
        ])

    for i, label in enumerate(NORMAL):
        x = 28 + 110 * i
        parts.append(f'    <text x="{x + 47}" y="150" text-anchor="middle">{label.title()}</text>')
        for row in range(2):
            y = 163 + row * 80
            color = ansi[i + 8 * row]
            outline = f' stroke="{border}"' if i == 0 else ""
            parts.extend([
                (f'    <rect x="{x}" y="{y}" width="94" height="40" rx="7" '
                 f'fill="{color}"{outline}/>'),
                (f'    <text x="{x + 47}" y="{y + 61}" text-anchor="middle" '
                 f'font-family="monospace">{color.upper()}</text>'),
            ])
    return "\n".join([*parts, "  </g>", "</svg>", ""])
