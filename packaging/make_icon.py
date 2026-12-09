#!/usr/bin/env python3
"""Generate every program icon from the program's own picture.

The picture the person supplied (assets/chimera-craft.jpg, 1024x1024)
is the program icon everywhere:
  - Windows .exe icon:        assets/chimera-craft.ico (embedded by build.rs)
  - Windows installer (.msi) shortcuts/uninstall icon:
                                packaging/windows/chimeracraft.ico (same file)
  - Linux menu/installer icon: packaging/linux/chimeracraft.png (512x512)

Windows .ico layout (why the icon used to lose its picture):
Pillow writes EVERY size as a PNG-compressed frame. Windows only expects
PNG compression for the 256x256 frame; several parts of Windows (older
shell paths, the icon cache, .NET/System.Drawing, MSI shortcut icons)
show a blank or garbled icon when they read a PNG frame smaller than 256.
So this script writes the small sizes as classic 32-bit bitmaps (BGRA plus
an AND mask) and only the 256x256 frame as PNG, which is the layout
Microsoft recommends. It includes the in-between sizes (20, 40, 96) that
Windows asks for at 125%/150%/250% display scaling.

Run it from anywhere:

    python packaging/make_icon.py
"""
import io
import os
import struct

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "assets", "chimera-craft.jpg")
LINUX_OUT = os.path.join(HERE, "linux", "chimeracraft.png")
MAC_OUT = os.path.join(HERE, "macos", "chimeracraft.icns")
ICO_OUTS = [
    os.path.join(ROOT, "assets", "chimera-craft.ico"),
    os.path.join(HERE, "windows", "chimeracraft.ico"),
]

# Windows icon sizes (small icons at 100/125/150/200% scaling, large icons,
# Explorer views); 256 is the largest a .ico frame can be.
ICO_SIZES = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]

# Linux icon theme (hicolor) sizes.
LINUX_SIZES = [16, 24, 32, 48, 64, 128, 256, 512]


def bmp_frame(img):
    """A 32-bit BITMAPINFOHEADER + BGRA (bottom-up) + AND-mask icon frame."""
    w, h = img.size
    header = struct.pack(
        "<IiiHHIIiiII",
        40,      # header size
        w,
        h * 2,   # icon bitmaps count the XOR and AND halves
        1,       # planes
        32,      # bits per pixel
        0,       # BI_RGB
        0, 0, 0, 0, 0,
    )
    px = img.load()
    rows = []
    for y in range(h - 1, -1, -1):
        row = bytearray()
        for x in range(w):
            r, g, b, a = px[x, y]
            row += bytes((b, g, r, a))
        rows.append(bytes(row))
    mask_stride = ((w + 31) // 32) * 4
    mask_rows = []
    for y in range(h - 1, -1, -1):
        bits = bytearray(mask_stride)
        for x in range(w):
            if px[x, y][3] == 0:  # fully transparent -> masked out
                bits[x // 8] |= 0x80 >> (x % 8)
        mask_rows.append(bytes(bits))
    return header + b"".join(rows) + b"".join(mask_rows)


def png_frame(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def build_ico(src):
    frames = []
    for s in ICO_SIZES:
        im = src.resize((s, s), Image.LANCZOS)
        data = png_frame(im) if s >= 256 else bmp_frame(im)
        frames.append((s, data))
    out = bytearray(struct.pack("<HHH", 0, 1, len(frames)))
    offset = 6 + 16 * len(frames)
    for s, data in frames:
        dim = 0 if s >= 256 else s
        out += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    for _, data in frames:
        out += data
    return bytes(out)


def main():
    img = Image.open(SRC).convert("RGBA")
    if img.size != (1024, 1024):
        print(f"warning: source picture is {img.size}, expected square 1024x1024")

    os.makedirs(os.path.dirname(LINUX_OUT), exist_ok=True)
    linux = img.resize((512, 512), Image.LANCZOS)
    linux.save(LINUX_OUT)
    print("wrote", LINUX_OUT, linux.size)

    # The Linux icon theme: one picture per standard size, so docks, menus
    # and taskbars each get a sharp one (some ignore a lone 512x512).
    for s in LINUX_SIZES:
        path = os.path.join(HERE, "linux", "hicolor", f"{s}x{s}", "apps", "chimeracraft.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.resize((s, s), Image.LANCZOS).save(path, optimize=True)
    print("wrote the Linux icon theme,", LINUX_SIZES)

    # The macOS app icon.
    os.makedirs(os.path.dirname(MAC_OUT), exist_ok=True)
    img.save(MAC_OUT, format="ICNS")
    print("wrote", MAC_OUT)

    ico = build_ico(img)
    for path in ICO_OUTS:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(ico)
        print("wrote", path, f"{len(ico)} bytes, sizes {ICO_SIZES} (BMP below 256, PNG at 256)")


if __name__ == "__main__":
    main()
