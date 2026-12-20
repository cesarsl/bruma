"""Render installable themes from Bruma's two explicit palette variants."""
import argparse
import json
import plistlib
from pathlib import Path

from agent_themes import claude, codex, pi_theme
from cli_themes import bat_theme, delta_gitconfig, fzf_shell, nvim_lua, starship_toml, tmux_conf
from zed_theme import zed_variant

ROOT = Path(__file__).resolve().parent
NORMAL = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
ANSI = NORMAL + ["bright" + name.title() for name in NORMAL]


def rgb(color):
    return bytes.fromhex(color[1:])


def mix(start, end, amount):
    return "#" + bytes(round(a + (b - a) * amount)
                       for a, b in zip(rgb(start), rgb(end))).hex()


def ghostty(ui, ansi):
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


def iterm(ui, ansi):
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


def herdr(ui, ansi, roles):
    return {**ui, "ansi": ansi, "colors": {
        "accent": roles["accent"], "accent_foreground": ui["background"],
        "ring": roles["accentAlt"], "border": roles["border"],
        "muted": roles["muted"], "working": roles["info"],
        "blocked": roles["error"], "done": roles["success"], "idle": roles["muted"],
    }}


def opencode_mode(p):
    ui, ansi, roles = p["ui"], p["ansi"], p["semantic"]
    bg, fg = ui["background"], ui["foreground"]

    # Steps 200 and 400 anchor emphasis and normal text; 900 is the canvas.
    def scale(normal, bright):
        steps = [mix(bright, fg, .45), bright, mix(bright, normal, .5), normal]
        steps.extend(mix(normal, bg, weight) for weight in (.3, .6, .82, .91, 1))
        return {str(i * 100): color for i, color in enumerate(steps, 1)}

    hues = {}
    for name in NORMAL[1:7]:
        key = "purple" if name == "magenta" else name
        hues[key] = scale(ansi[name], ansi["bright" + name.title()])
    hues["orange"] = scale(mix(ansi["red"], ansi["yellow"], .5),
                           mix(ansi["brightRed"], ansi["brightYellow"], .5))
    gray = scale(roles["muted"], fg)
    gray["500"] = roles["border"]
    for step, weight in (("600", .65), ("700", .4), ("800", .22)):
        gray[step] = mix(bg, roles["border"], weight)
    hues.update(gray=gray, neutral="$hue.gray", interactive="$hue.blue", accent="$hue.cyan")
    return {"hue": hues, "background": {"selection": ui["selection"]},
            "syntax": {"keyword": roles["keyword"], "type": roles["type"]}}


def opencode(variants):
    fg, bg = "$hue.gray.200", "$hue.gray.900"
    text = {"base": fg, "muted": "$hue.gray.400", "selection": fg,
            "formfield": {"base": fg}, "action": {}, "feedback": {}}
    background = {
        "base": bg, "raised": {"base": "$hue.gray.800", "high": "$hue.gray.700",
                               "max": "$hue.gray.600"},
        "formfield": {"base": "$hue.gray.800", "$focused": "$hue.gray.700"},
        "action": {}, "feedback": {},
    }
    for action, hue in zip(("primary", "secondary", "destructive"), ("blue", "gray", "red")):
        text["action"][action] = {"base": f"$hue.{hue}.200", "$focused": bg,
                                  "$selected": bg, "$pressed": bg}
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
            "text": {"added": "$hue.green.200", "removed": "$hue.red.200",
                     "context": fg, "hunkHeader": "$hue.blue.200"},
            "background": {"added": "$hue.green.800", "removed": "$hue.red.800", "context": bg},
            "highlight": {"added": "$hue.green.700", "removed": "$hue.red.700"},
            "lineNumber": {"text": "$hue.gray.300", "background": {
                "added": "$hue.green.800", "removed": "$hue.red.800"}},
        },
        "syntax": {"comment": "$hue.gray.400", "keyword": "$hue.purple.400",
                   "function": "$hue.blue.400", "variable": fg, "string": "$hue.green.400",
                   "number": "$hue.yellow.400", "type": "$hue.cyan.400",
                   "operator": "$hue.cyan.200", "punctuation": "$hue.gray.300"},
        "markdown": {"text": fg, "heading": "$hue.purple.200", "link": "$hue.blue.400",
                     "linkText": "$hue.cyan.400", "code": "$hue.green.400",
                     "blockQuote": "$hue.gray.400", "emphasis": "$hue.yellow.400",
                     "strong": fg, "horizontalRule": "$hue.gray.500", "listItem": "$hue.blue.200",
                     "listEnumeration": "$hue.yellow.400", "image": "$hue.purple.400",
                     "imageText": "$hue.cyan.400", "codeBlock": fg},
    }
    return {"$schema": "https://opencode.ai/theme.json", "base": base,
            **{mode: opencode_mode(p) for mode, p in variants.items()}}


def luminance(color):
    channels = [c / 255 for c in rgb(color)]
    return sum(w * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
               for w, c in zip((.2126, .7152, .0722), channels))


def check_contrast(mode, ui, ansi):
    def require(a, b, floor):
        low, high = sorted((luminance(a), luminance(b)))
        if (high + .05) / (low + .05) < floor:
            raise SystemExit(f"{mode}: {a} on {b} below {floor}:1")

    for color in ansi[1:8]:
        require(color, ui["background"], 7 if mode == "dark" else 4.5)
    for color in ansi[9:] + [ui["foreground"]]:
        require(color, ui["background"], 7)
    require(ui["selection"], ui["background"], 3)
    require(ui["foreground"], ui["selection"], 4.5)


def as_json(data):
    return json.dumps(data, indent=2) + "\n"


def palette_svg(name, ui, ansi, roles):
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


def render(palette):
    variants = {"dark": palette, "light": palette["light"]}
    for mode, p in variants.items():
        ui = p["ui"]
        ansi = [p["ansi"][name] for name in ANSI]
        check_contrast(mode, ui, ansi)
        name = f"Bruma {mode.title()}"
        yield f"assets/palette-{mode}.svg", palette_svg(name, ui, ansi, p["semantic"])
        yield f"ghostty/{name}", ghostty(ui, ansi)
        yield f"iterm/{name}.itermcolors", iterm(ui, ansi)
        yield f"herdr-app/bruma-{mode}.json", as_json(herdr(ui, ansi, p["semantic"]))
        yield f"codex/bruma-{mode}.tmTheme", codex(p)
        yield f"claude/bruma-{mode}.json", as_json(claude(p, mix))
        yield f"pi/bruma-{mode}.json", as_json(pi_theme(p, mix))
        yield f"bat/{name}.tmTheme", bat_theme(p, mix)
        yield f"delta/bruma-{mode}.gitconfig", delta_gitconfig(p, mix)
        yield f"fzf/bruma-{mode}.sh", fzf_shell(p, mix)
        yield f"tmux/bruma-{mode}.conf", tmux_conf(p, mix)
        yield f"starship/bruma-{mode}.toml", starship_toml(p)
        yield f"nvim/colors/bruma-{mode}.lua", nvim_lua(p, ansi, mix)
    yield "opencode/bruma.json", as_json(opencode(variants))
    yield "zed/bruma.json", as_json({
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": palette["name"],
        "author": "César Liedke",
        "themes": [zed_variant(p, NORMAL, mix) for p in variants.values()],
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    palette = json.loads((ROOT / "palette.json").read_text())
    stale = []
    for filename, content in dict(render(palette)).items():
        path = ROOT / filename
        if args.check:
            if not path.exists() or path.read_bytes() != content.encode():
                stale.append(filename)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode())
    if stale:
        raise SystemExit("Run make render to update: " + ", ".join(stale))
