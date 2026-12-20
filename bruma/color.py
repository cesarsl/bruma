"""Shared color math, normalization, and WCAG contrast helpers."""

DIFF_TINT = 0.16

NORMAL = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")
ANSI = NORMAL + tuple("bright" + name.title() for name in NORMAL)


def normalize_hex(color):
    return color.lower()


def rgb(color):
    return bytes.fromhex(color.lstrip("#"))


def mix(start, end, amount):
    return "#" + bytes(
        round(a + (b - a) * amount) for a, b in zip(rgb(start), rgb(end))
    ).hex()


def luminance(color):
    channels = (c / 255 for c in rgb(color))
    return sum(
        weight * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        for weight, c in zip((0.2126, 0.7152, 0.0722), channels)
    )


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def ensure_contrast(color, surfaces, minimum=4.5):
    """Shift color toward black or white just enough to clear minimum contrast."""
    if isinstance(surfaces, str):
        surfaces = (surfaces,)
    surfaces = tuple(surfaces)
    color = normalize_hex(color)
    if all(contrast(color, surface) >= minimum for surface in surfaces):
        return color

    # A mix can pass between two surfaces even if neither endpoint passes.
    # Once we cross a failing surface's threshold, moving farther in the
    # same direction can only increase contrast against that surface.
    options = []
    for pole in ("#000000", "#ffffff"):
        candidate = color
        amount = 0.0
        while True:
            failing = next(
                (s for s in surfaces if contrast(candidate, s) < minimum), None
            )
            if failing is None:
                options.append((amount, candidate))
                break
            if contrast(pole, failing) < minimum:
                break

            low, high = amount, 1.0
            for _ in range(20):
                mid = (low + high) / 2
                if contrast(mix(color, pole, mid), failing) >= minimum:
                    high = mid
                else:
                    low = mid
            amount = high
            candidate = mix(color, pole, amount)

    if not options:
        raise ValueError(
            f"Cannot adjust {color} toward black or white to reach "
            f"{minimum}:1 contrast on {', '.join(surfaces)}"
        )
    return min(options)[1]
