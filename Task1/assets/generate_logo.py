"""
Generates the official Pythagoras Engineering Consultancy & Services logo.
Teal triangle with 3 interlocking curved arrows, navy text.
Run once: python assets/generate_logo.py
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont

def create_logo(output_path: str, width: int = 800, height: int = 240):
    img = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    TEAL  = (0, 190, 190)
    NAVY  = (15, 36, 99)
    WHITE = (255, 255, 255)

    # ── Triangle icon (left side) ──────────────────────────────────────
    icon_cx, icon_cy = 110, 120
    tri_size = 95

    # Outer triangle vertices (equilateral, pointing up)
    def tri_pts(cx, cy, size):
        h = size * math.sqrt(3) / 2
        return [
            (cx,        cy - h * 0.67),
            (cx - size, cy + h * 0.33),
            (cx + size, cy + h * 0.33),
        ]

    pts = tri_pts(icon_cx, icon_cy, tri_size)
    draw.polygon(pts, fill=TEAL)

    # ── Three interlocking arrow-swirl segments inside ─────────────────
    # We draw three stylised curved arrows as white shapes inside the triangle
    # using simplified polygon shapes that approximate the logo's interlocking motif

    cx, cy = icon_cx, icon_cy + 8

    def rotated(points, angle_deg, about=(0, 0)):
        a = math.radians(angle_deg)
        ox, oy = about
        result = []
        for x, y in points:
            rx = (x - ox) * math.cos(a) - (y - oy) * math.sin(a) + ox
            ry = (x - ox) * math.sin(a) + (y - oy) * math.cos(a) + oy
            result.append((rx, ry))
        return result

    # One arrow blade (approximately)
    r_out = tri_size * 0.55
    r_in  = tri_size * 0.25
    blade = [
        (cx,             cy - r_out),
        (cx + r_out*0.3, cy - r_out*0.55),
        (cx + r_in*0.5,  cy - r_in*0.3),
        (cx,             cy - r_in*0.1),
        (cx - r_in*0.5,  cy - r_in*0.3),
        (cx - r_out*0.3, cy - r_out*0.55),
    ]

    for angle in [0, 120, 240]:
        blade_r = rotated(blade, angle, about=(cx, cy))
        draw.polygon(blade_r, fill=WHITE)

    # Central small hexagon to complete the interlocking look
    hex_r = tri_size * 0.14
    hex_pts = []
    for i in range(6):
        a = math.radians(i * 60)
        hex_pts.append((cx + hex_r * math.cos(a), cy + hex_r * math.sin(a)))
    draw.polygon(hex_pts, fill=TEAL)

    # ── Text block (right side) ────────────────────────────────────────
    text_x = 235
    # Try loading a bold font; fall back to default
    try:
        font_title    = ImageFont.truetype("arialbd.ttf",  62)
        font_subtitle = ImageFont.truetype("arial.ttf",    22)
        font_tagline  = ImageFont.truetype("arial.ttf",    19)
    except OSError:
        try:
            font_title    = ImageFont.truetype("DejaVuSans-Bold.ttf", 62)
            font_subtitle = ImageFont.truetype("DejaVuSans.ttf",       22)
            font_tagline  = ImageFont.truetype("DejaVuSans.ttf",       19)
        except OSError:
            font_title    = ImageFont.load_default()
            font_subtitle = font_title
            font_tagline  = font_title

    draw.text((text_x, 42),  "PYTHAGORAS",                    font=font_title,    fill=NAVY)
    draw.text((text_x, 118), "ENGINEERING CONSULTANCY & SERVICES", font=font_subtitle, fill=NAVY)
    draw.text((text_x, 152), "INNOVATION FOR BETTER",         font=font_tagline,  fill=NAVY)

    img.save(output_path, "PNG")
    print(f"Logo saved → {output_path}")


if __name__ == "__main__":
    here   = os.path.dirname(os.path.abspath(__file__))
    output = os.path.join(here, "pythagoras_logo.png")
    create_logo(output)
    # Also save a square icon version (64×64) for sidebar
    icon_out = os.path.join(here, "pythagoras_icon.png")

    from PIL import Image as _Img
    img = _Img.open(output).convert("RGBA")
    # Crop the icon region (left 240px of the banner)
    icon = img.crop((0, 0, 240, 240)).resize((64, 64), _Img.LANCZOS)
    icon.save(icon_out, "PNG")
    print(f"Icon  saved → {icon_out}")
