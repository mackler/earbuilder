"""Render two original text-free tote illustrations using Python 3 and Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

def render(colors, filename):
    canvas = Image.new("RGB", (480, 230), "#f7f3e9")
    pen = ImageDraw.Draw(canvas)
    for x, color, emblem in zip((120, 360), colors, ("moon", "star")):
        pen.arc((x-33, 20, x+33, 105), 180, 360, fill="#473d38", width=9)
        pen.rounded_rectangle((x-82, 60, x+82, 204), 14, fill=color, outline="#473d38", width=4)
        if emblem == "moon":
            pen.ellipse((x-35, 94, x+35, 164), fill="#fff1b3")
            pen.ellipse((x-13, 85, x+48, 148), fill=color)
        else:
            points = [(0,-38),(10,-12),(38,-12),(16,6),(24,36),(0,18),(-24,36),(-16,6),(-38,-12),(-10,-12)]
            pen.polygon([(x+dx,132+dy) for dx,dy in points], fill="#fff1b3")
    canvas.save(Path(__file__).with_name(filename))

if __name__ == "__main__":
    render(("#cb4249", "#326cb1"), "bags.png")
    render(("#326cb1", "#cb4249"), "bags-swapped.png")
