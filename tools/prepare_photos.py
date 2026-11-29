"""Resize event photos for the ReCCoS gallery and strip their metadata.

Usage:
    python prepare_photos.py SOURCE_DIR --edition 1 --out SITE_DIR [--order 2,1,3,...]

For each photo in SOURCE_DIR (jpg, jpeg, png, webp, heic is not supported) writes:
    SITE_DIR/assets/img/<edition>/gallery/reccos<edition>-NN.webp     max 1600 px wide
    SITE_DIR/assets/img/<edition>/gallery/reccos<edition>-NN-t.webp   480 px wide thumbnail

Photos are re-encoded without EXIF, so phone GPS positions and device details
are not published. Smaller photos are never enlarged.
"""
import argparse, os, sys
from PIL import Image, ImageOps

EXT = (".jpg", ".jpeg", ".png", ".webp")


def save(im, path, width, quality):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=quality, method=6)  # no exif= argument, so none is written
    return os.path.getsize(path), im.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--edition", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--order", help="comma-separated file stems in gallery order")
    a = ap.parse_args()
    files = [f for f in os.listdir(a.src) if f.lower().endswith(EXT)]
    if a.order:
        stems = a.order.split(",")
        files = sorted(files, key=lambda f: stems.index(os.path.splitext(f)[0]) if os.path.splitext(f)[0] in stems else len(stems))
    else:
        files.sort()
    out = os.path.join(a.out, "assets", "img", a.edition, "gallery")
    os.makedirs(out, exist_ok=True)
    total = 0
    for i, f in enumerate(files, 1):
        im = ImageOps.exif_transpose(Image.open(os.path.join(a.src, f))).convert("RGB")
        base = os.path.join(out, f"reccos{a.edition}-{i:02d}")
        n1, s1 = save(im, base + ".webp", 1600, 80)
        n2, s2 = save(im, base + "-t.webp", 480, 72)
        total += n1 + n2
        print(f"{f:>10} -> {os.path.basename(base)}.webp {s1[0]}x{s1[1]} {n1 // 1024} KB, thumb {n2 // 1024} KB")
    print(f"{len(files)} photos, {total // 1024} KB in {out}")


if __name__ == "__main__":
    sys.exit(main())
