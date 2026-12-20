"""Illustrate the same small code change in the editor, diff and prompt."""
from xml.sax.saxutils import escape

from bruma.cli import bat_colors, delta_backgrounds
from bruma.nvim import highlights
from bruma.palette import variant_title


def preview_svg(variant):
    ui, roles = variant["ui"], variant["semantic"]
    fg, bg = ui["foreground"], ui["background"]
    groups = highlights(variant)
    syntax = bat_colors(variant)
    added, plus, removed, minus = delta_backgrounds(variant)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="440" '
        'viewBox="0 0 520 440" role="img" aria-labelledby="title desc">',
        f'<title id="title">{variant_title(variant)} application samples</title>',
        '<desc id="desc">Neovim Python syntax, a delta diff changing the greeting '
        'from Hello to Welcome, and a Starship prompt.</desc>',
        f'<rect width="520" height="440" rx="16" fill="{bg}"/>',
        f'<g font-family="monospace" font-size="17" xml:space="preserve" fill="{fg}">',
    ]

    def row(y, *tokens, x=24):
        spans = "".join(f'<tspan fill="{color}">{escape(text)}</tspan>' for color, text in tokens)
        parts.append(f'<text x="{x}" y="{y}">{spans}</text>')

    def section(y, name, detail):
        parts.append(f'<text x="24" y="{y}" font-family="sans-serif" font-weight="bold">{name}</text>')
        parts.append(f'<text x="496" y="{y}" text-anchor="end" font-size="14" '
                     f'fill="{roles["muted"]}">{detail}</text>')
        parts.append(f'<path d="M24 {y + 14}h472" stroke="{roles["border"]}"/>')

    def band(y, color):
        parts.append(f'<rect x="14" y="{y - 20}" width="492" height="28" rx="4" fill="{color}"/>')

    section(35, "Neovim", "greeting.py")
    band(164, groups["CursorLine"]["bg"])
    for i in range(4):
        row(80 + 28 * i, (fg if i == 3 else groups["LineNr"]["fg"], str(i + 1)))
    row(80, (groups["Comment"]["fg"], "# A greeting for the morning"), x=62)
    row(108, (groups["Keyword"]["fg"], "def "), (groups["Function"]["fg"], "greet"),
        (fg, "(name: "), (groups["Type"]["fg"], "str"), (fg, "):"), x=62)
    row(136, (fg, "    message = "), (groups["String"]["fg"], '"Welcome, "'), x=62)
    row(164, (groups["Keyword"]["fg"], "    return "), (fg, "message "),
        (groups["Operator"]["fg"], "+"), (fg, " name"), x=62)

    section(218, "delta", "greeting.py")
    for y, sign, word, base, emph in (
        (264, "-", "Hello", removed, minus), (294, "+", "Welcome", added, plus)
    ):
        band(y, base)
        # The changed word starts after 16 monospace characters.
        parts.append(f'<rect x="187" y="{y - 20}" width="{len(word) * 10.24:.2f}" '
                     f'height="28" fill="{emph}"/>')
        row(y, (syntax["error" if sign == "-" else "success"], sign),
            (fg, "    message = "), (syntax["success"], f'"{word}, "'))

    section(350, "Starship", "shell")
    row(394, (roles["accent"], "~/bruma "), (roles["keyword"], "main"))
    row(420, (roles["success"], "❯ "), (fg, "python greeting.py"))
    return "\n".join([*parts, "</g>", "</svg>", ""])
