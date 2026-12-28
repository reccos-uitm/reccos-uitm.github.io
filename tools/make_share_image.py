"""Make the 1200 x 630 picture shown when a ReCCoS link is shared (WhatsApp, Facebook, Telegram).

The card shows the edition's logo on a light background, with the date and venue below.

Usage (from the repository root):
    python tools/make_share_image.py --logo assets/img/reccos2-logo.png \
        --date "14.01.2027" --venue "Dewan Seri Semarak, UiTM Cawangan Perlis" \
        --out assets/img/2/share.png

Then set share_image: /assets/img/2/share.png for that edition in _data/editions.yml.
For the general card use --logo assets/img/reccos-logo.png --subtitle "Research Colloquium
in Computer Sciences". Uses Segoe UI on Windows; --font-dir points to another font folder.

Needs: pip install pillow
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont

S = 2                       # draw at 2x, then downscale for smooth edges
W, H = 1200, 630
PURPLE, NAVY, GOLD = (72, 35, 122), (27, 38, 84), (168, 116, 27)
MUTED, LINE = (89, 98, 127), (226, 221, 240)


def font(dirpath, names, size):
    for n in names:
        p = os.path.join(dirpath, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size * S)
    return ImageFont.load_default(size * S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logo", required=True, help="logo with a transparent background")
    ap.add_argument("--subtitle", default="", help="line under the logo, if the logo has none")
    ap.add_argument("--date", default="")
    ap.add_argument("--venue", default="")
    ap.add_argument("--eyebrow", default="FAKULTI SAINS KOMPUTER DAN MATEMATIK · UiTM CAWANGAN PERLIS")
    ap.add_argument("--url", default="reccos-uitm.github.io")
    ap.add_argument("--logo-width", type=int, default=760)
    ap.add_argument("--font-dir", default="C:/Windows/Fonts")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    reg = ["segoeui.ttf", "DejaVuSans.ttf"]
    semi = ["seguisb.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"]

    # light background: white fading to a soft lavender, with thin circuit traces in the corners
    img = Image.new("RGB", (W * S, H * S), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for y in range(H * S):
        t = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=(int(255 - 10 * t), int(255 - 12 * t), int(255 - 3 * t)))
    tr = (220, 210, 238)
    for sx, sy, fx, fy in [(0, 0, 1, 1), (W * S, H * S, -1, -1)]:
        for k, off in enumerate((40, 70, 100)):
            o = off * S
            pts = [(sx + fx * 0, sy + fy * o), (sx + fx * (150 + 30 * k) * S, sy + fy * o),
                   (sx + fx * (190 + 30 * k) * S, sy + fy * (o + 40 * S)), (sx + fx * (300 + 30 * k) * S, sy + fy * (o + 40 * S))]
            d.line(pts, fill=tr, width=3 * S)
            ex, ey = pts[-1]
            d.ellipse([ex - 7 * S, ey - 7 * S, ex + 7 * S, ey + 7 * S], outline=tr, width=3 * S)

    mid = W * S / 2
    y = 70 * S
    d.text((mid, y), a.eyebrow, font=font(a.font_dir, semi, 20), fill=MUTED, anchor="ma")
    y += 52 * S

    logo = Image.open(a.logo).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    lw = a.logo_width * S
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, (int(mid - lw / 2), y), logo)
    y += lh + 26 * S

    if a.subtitle:
        d.text((mid, y), a.subtitle.upper(), font=font(a.font_dir, reg, 30), fill=NAVY, anchor="ma")
        y += 56 * S

    info = "  ·  ".join(s for s in (a.date, a.venue) if s)
    if info:
        y += 14 * S
        fi = font(a.font_dir, semi, 28)
        tw = d.textlength(info, font=fi)
        pad, hgt = 30 * S, 62 * S
        x1 = mid - (tw + pad * 2) / 2
        d.rounded_rectangle([x1, y, x1 + tw + pad * 2, y + hgt], radius=hgt // 2, fill=PURPLE)
        d.text((mid, y + hgt / 2), info, font=fi, fill=(255, 255, 255), anchor="mm")

    d.line([(mid - 40 * S, (H - 62) * S), (mid + 40 * S, (H - 62) * S)], fill=GOLD, width=3 * S)
    d.text((mid, (H - 28) * S), a.url, font=font(a.font_dir, reg, 22), fill=MUTED, anchor="ms")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    img.resize((W, H), Image.LANCZOS).save(a.out, optimize=True)
    print(f"{a.out}: {W}x{H}, {os.path.getsize(a.out) // 1024} KB")


if __name__ == "__main__":
    sys.exit(main())
