"""Make the 1200 x 630 picture shown when a ReCCoS link is shared (WhatsApp, Facebook, Telegram).

Usage (from the repository root):
    python tools/make_share_image.py --version 2.0 \
        --title "Research Colloquium in Computer Sciences 2027" \
        --date "14.01.2027" --venue "Dewan Seri Semarak, UiTM Cawangan Perlis" \
        --out assets/img/2/share.png

Then set share_image: /assets/img/2/share.png for that edition in _data/editions.yml.
Leave out --version for a general ReCCoS card. Uses Segoe UI on Windows; pass
--font-dir to use another folder containing a regular and a bold .ttf.

Needs: pip install pillow
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont

S = 2                      # draw at 2x, then downscale for smooth edges
W, H = 1200, 630
NAVY, NAVY2 = (19, 26, 90), (30, 40, 120)
GLOW, ONNAVY, SOFT, WHITE = (143, 211, 255), (201, 211, 255), (230, 236, 255), (255, 255, 255)


def font(dirpath, names, size):
    for n in names:
        p = os.path.join(dirpath, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size * S)
    return ImageFont.load_default(size * S)


def hexagon(cx, cy, r):
    return [(cx, cy - r), (cx + .866 * r, cy - .5 * r), (cx + .866 * r, cy + .5 * r),
            (cx, cy + r), (cx - .866 * r, cy + .5 * r), (cx - .866 * r, cy - .5 * r)]


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width * S or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="")
    ap.add_argument("--title", default="Research Colloquium in Computer Sciences")
    ap.add_argument("--date", default="")
    ap.add_argument("--venue", default="")
    ap.add_argument("--eyebrow", default="FSKM · UiTM CAWANGAN PERLIS")
    ap.add_argument("--url", default="reccos-uitm.github.io")
    ap.add_argument("--font-dir", default="C:/Windows/Fonts")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    reg = ["segoeui.ttf", "DejaVuSans.ttf"]
    semi = ["seguisb.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"]
    bold = ["segoeuib.ttf", "DejaVuSans-Bold.ttf"]

    img = Image.new("RGB", (W * S, H * S), NAVY)
    px = img.load()
    for y in range(H * S):                      # soft diagonal gradient
        for x in range(0, W * S, 4):
            t = min(1, max(0, (x / (W * S)) * .55 + (y / (H * S)) * .45))
            c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
            for dx in range(4):
                if x + dx < W * S:
                    px[x + dx, y] = c

    # Hexagon and circuit motif from the site header, on both sides. Everything that matters
    # stays inside the centre 630 x 630 square, because WhatsApp crops previews to a square.
    art = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    k = 2.5 * S
    line = (*GLOW, 60)
    for ox, oy, flip in [(930 * S, -40 * S, False), (270 * S, 250 * S, True)]:
        def P(x, y):
            return (ox - x * k if flip else ox + x * k - 200 * S, oy + y * k)
        for cx, cy, r in [(80, 60, 40), (149.3, 60, 40), (149.3, 60, 24), (114.6, 120, 40)]:
            d.polygon([P(x, y) for x, y in hexagon(cx, cy, r)], outline=line, width=3 * S)
        d.line([P(0, 150), P(40, 150), P(58, 132), P(80, 132)], fill=line, width=3 * S)
        for x, y in [(80, 132), (80, 60)]:
            px_, py_ = P(x, y); rr = 5 * k / 2
            d.ellipse([px_ - rr, py_ - rr, px_ + rr, py_ + rr], fill=(*GLOW, 100))
    img.paste(art, (0, 0), art)

    d = ImageDraw.Draw(img)
    mid = W * S / 2
    # logo mark + name, centred as one group
    fl = font(a.font_dir, semi, 30)
    gw = 52 * S + 14 * S + d.textlength("ReCCoS", font=fl)
    gx = mid - gw / 2
    cx, cy, r = gx + 26 * S, 70 * S, 24 * S
    d.polygon(hexagon(cx, cy, r), outline=GLOW, width=4 * S)
    d.ellipse([cx - 8 * S, cy - 8 * S, cx + 8 * S, cy + 8 * S], fill=GLOW)
    d.text((gx + 66 * S, 70 * S), "ReCCoS", font=fl, fill=WHITE, anchor="lm")

    y = 150 * S
    d.text((mid, y), a.eyebrow, font=font(a.font_dir, semi, 22), fill=ONNAVY, anchor="ma")
    y += 40 * S

    big = font(a.font_dir, bold, 100)
    word = "ReCCoS " if a.version else "ReCCoS"
    bw = d.textlength(word, font=big) + (d.textlength(a.version, font=big) if a.version else 0)
    bx = mid - bw / 2
    d.text((bx, y), word, font=big, fill=WHITE, anchor="la")
    if a.version:
        d.text((bx + d.textlength(word, font=big), y), a.version, font=big, fill=GLOW, anchor="la")
    y += 130 * S

    ft = font(a.font_dir, reg, 36)
    for ln in wrap(d, a.title, ft, 600):
        d.text((mid, y), ln, font=ft, fill=SOFT, anchor="ma")
        y += 46 * S

    info = [s for s in (a.date, a.venue) if s]
    if info:
        y += 22 * S
        fi = font(a.font_dir, semi, 24)
        lines = info if len(info) == 1 or d.textlength("  ·  ".join(info), font=fi) > 560 * S else ["  ·  ".join(info)]
        pad, lh = 24 * S, 34 * S
        tw = max(d.textlength(l, font=fi) for l in lines)
        hgt = lh * len(lines) + 20 * S
        x1 = mid - (tw + pad * 2) / 2
        d.rounded_rectangle([x1, y, x1 + tw + pad * 2, y + hgt], radius=min(hgt // 2, 28 * S), fill=WHITE)
        for i, l in enumerate(lines):
            d.text((mid, y + 10 * S + lh * i + lh / 2), l, font=fi, fill=NAVY, anchor="mm")

    d.text((mid, (H - 34) * S), a.url, font=font(a.font_dir, reg, 22), fill=ONNAVY, anchor="ms")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    img.resize((W, H), Image.LANCZOS).save(a.out, optimize=True)
    print(f"{a.out}: {W}x{H}, {os.path.getsize(a.out) // 1024} KB")


if __name__ == "__main__":
    sys.exit(main())
