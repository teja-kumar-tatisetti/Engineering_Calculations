"""
Script to generate the Pythagoras Professional logo programmatically.
Run once: python assets/create_logo.py
"""
from PIL import Image, ImageDraw, ImageFont
import math
import os

def create_pythagoras_logo(output_path: str, size: int = 200):
    """Generate the Pythagoras logo - teal triangle with white P, navy background."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Navy background circle
    navy = (10, 36, 99)
    teal = (0, 168, 168)
    white = (255, 255, 255)

    # Draw navy rounded square background
    margin = 4
    draw.rounded_rectangle([margin, margin, size - margin, size - margin],
                            radius=size // 8, fill=navy)

    # Draw large teal triangle (Pythagoras triangle motif)
    cx = size // 2
    top_y = int(size * 0.12)
    bot_y = int(size * 0.88)
    left_x = int(size * 0.10)
    right_x = int(size * 0.90)

    # Main triangle
    triangle = [(cx, top_y), (left_x, bot_y), (right_x, bot_y)]
    draw.polygon(triangle, fill=teal)

    # Inner white smaller triangle (cutout style)
    inner_margin = int(size * 0.12)
    inner_triangle = [
        (cx, top_y + inner_margin * 1.2),
        (left_x + inner_margin, bot_y - inner_margin * 0.5),
        (right_x - inner_margin, bot_y - inner_margin * 0.5),
    ]
    draw.polygon(inner_triangle, fill=white)

    # Center teal small triangle
    center_margin = int(size * 0.22)
    center_triangle = [
        (cx, top_y + center_margin * 1.8),
        (left_x + center_margin, bot_y - center_margin * 0.6),
        (right_x - center_margin, bot_y - center_margin * 0.6),
    ]
    draw.polygon(center_triangle, fill=teal)

    # Save
    img.save(output_path, "PNG")
    print(f"Logo saved to {output_path}")


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output = os.path.join(script_dir, "pythagoras_logo.png")
    create_pythagoras_logo(output, size=200)
