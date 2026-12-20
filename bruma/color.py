"""Shared color math, normalization, and WCAG contrast helpers."""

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
    color = normalize_hex(color)
    if all(contrast(color, surface) >= minimum for surface in surfaces):
        return color

    anchor = min(surfaces, key=lambda surface: contrast(color, surface))
    pole = (
        "#000000"
        if contrast("#000000", anchor) >= contrast("#ffffff", anchor)
        else "#ffffff"
    )
    low, high = 0.0, 1.0
    best = pole
    for _ in range(16):
        mid = (low + high) / 2
        candidate = mix(color, pole, mid)
        if all(contrast(candidate, surface) >= minimum for surface in surfaces):
            best = candidate
            high = mid
        else:
            low = mid
    return best
