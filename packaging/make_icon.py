#!/usr/bin/env python3
"""Generate the packaging icons from the program's own picture.

The picture the person supplied (assets/chimera-craft.jpg, 1024x1024)
is the program icon everywhere:
  - Windows .exe icon:        assets/chimera-craft.ico (embedded by build.rs)
  - Windows installer (.msi) shortcuts/uninstall icon:
                                packaging/windows/chimeracraft.ico
  - Linux menu/installer icon: packaging/linux/chimeracraft.png (512x512)

Earlier packaging icons used a different generated play-button picture,
so installer shortcuts showed different artwork from the program itself.
This script derives both packaging icons from the same source picture
so they always match. Run it from anywhere:

    python packaging/make_icon.py
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "assets", "chimera-craft.jpg")
LINUX_OUT = os.path.join(HERE, "linux", "chimeracraft.png")
WINDOWS_OUT = os.path.join(HERE, "windows", "chimeracraft.ico")

# Standard Windows icon sizes; 256 is the largest a .ico frame can be.
ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def main():
    img = Image.open(SRC).convert("RGBA")
    if img.size != (1024, 1024):
        print(f"warning: source picture is {img.size}, expected square 1024x1024")

    os.makedirs(os.path.dirname(LINUX_OUT), exist_ok=True)
    linux = img.resize((512, 512), Image.LANCZOS)
    linux.save(LINUX_OUT)
    print("wrote", LINUX_OUT, linux.size)

    os.makedirs(os.path.dirname(WINDOWS_OUT), exist_ok=True)
    img.save(WINDOWS_OUT, format="ICO", sizes=ICO_SIZES)
    print("wrote", WINDOWS_OUT, ICO_SIZES)


if __name__ == "__main__":
    main()
