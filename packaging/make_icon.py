#!/usr/bin/env python3
"""Generate packaging/linux/chimeracraft.png (512x512 app icon)."""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "linux", "chimeracraft.png")
S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
navy = (11, 42, 74, 255)
gold = (200, 144, 42, 255)
ice = (210, 229, 245, 255)
d.rounded_rectangle([16, 16, S - 16, S - 16], radius=96, fill=navy)
# gold ring with play triangle
cx, cy, r = S // 2, 215, 118
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=gold, width=14)
d.polygon([(cx - 38, cy - 62), (cx - 38, cy + 62), (cx + 72, cy)], fill=gold)
# waveform bars
heights = [36, 72, 110, 54, 130, 92, 36, 92, 130, 54, 110, 72, 36]
bw = 26
x0 = cx - len(heights) * bw // 2
for i, h in enumerate(heights):
    x = x0 + i * bw
    d.rounded_rectangle([x + 5, cy + 155 - h // 2, x + bw - 5, cy + 155 + h // 2],
                        radius=9, fill=ice)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print("wrote", OUT)
