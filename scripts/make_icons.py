"""Draw the integration's brand icons (an own, neutral design; no third-party logos).

    python scripts/make_icons.py

Needs Pillow. Writes icon.png (256 px) and icon@2x.png (512 px) to the brand folder.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

BRAND = Path(__file__).parent.parent / "custom_components" / "playstation_plus" / "brand"
TOP = (37, 99, 235)  # blue
BOTTOM = (76, 29, 149)  # violet
PAPER = (255, 255, 255)
DARK = (30, 27, 75)
PLUS = (251, 191, 36)  # amber


def draw(size: int) -> Image.Image:
    """A calendar page with a game pad on it, and a plus."""
    scale = 4  # draw large, then shrink for smooth edges
    s = size * scale
    gradient = Image.new("RGB", (1, s))
    for y in range(s):
        t = y / (s - 1)
        gradient.putpixel(
            (0, y), tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM, strict=True))
        )
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=s * 0.22, fill=255)
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    image.paste(gradient.resize((s, s)), (0, 0), mask)

    d = ImageDraw.Draw(image)
    u = s / 100  # one percent of the icon

    def box(x0: float, y0: float, x1: float, y1: float, radius: float, fill: object) -> None:
        d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), radius=radius * u, fill=fill)

    # The calendar page with its two rings.
    box(16, 24, 80, 84, 8, PAPER)
    box(16, 24, 80, 38, 8, DARK)
    d.rectangle((16 * u, 31 * u, 80 * u, 38 * u), fill=DARK)
    box(29, 17, 34, 30, 2.5, PAPER)
    box(62, 17, 67, 30, 2.5, PAPER)
    # The pad: a body with two grips, a cross and two buttons.
    box(27, 49, 69, 67, 9, DARK)
    d.ellipse((25 * u, 53 * u, 40 * u, 77 * u), fill=DARK)
    d.ellipse((56 * u, 53 * u, 71 * u, 77 * u), fill=DARK)
    box(33, 56.5, 43, 59.5, 1, PAPER)
    box(36.5, 53, 39.5, 63, 1, PAPER)
    d.ellipse((54 * u, 53 * u, 58.5 * u, 57.5 * u), fill=PAPER)
    d.ellipse((59.5 * u, 58 * u, 64 * u, 62.5 * u), fill=PAPER)
    # The plus, on a disc that sets it apart from the page.
    d.ellipse((62 * u, 62 * u, 94 * u, 94 * u), fill=PLUS)
    box(75.5, 68, 80.5, 88, 1.5, DARK)
    box(68, 75.5, 88, 80.5, 1.5, DARK)

    return image.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    """Write both sizes."""
    BRAND.mkdir(parents=True, exist_ok=True)
    draw(256).save(BRAND / "icon.png")
    draw(512).save(BRAND / "icon@2x.png")
    print(f"icons written to {BRAND}")


if __name__ == "__main__":
    main()
