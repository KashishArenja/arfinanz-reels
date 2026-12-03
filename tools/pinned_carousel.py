#!/usr/bin/env python3
"""Angepinntes Karussell 'How does a meeting with us work?' (7 Slides, 1080x1350).
usage: python3 tools/pinned_carousel.py OUTDIR [photo_cover] [profile_screenshot] [photo_slide6]  ("-" = Platzhalter)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
BG1, BG2 = (8, 18, 40), (14, 38, 84)
YEL = (255, 208, 0); WHITE = (255, 255, 255); SUB = (178, 192, 220); CARD = (255, 255, 255, 16); LINE = (255, 255, 255, 40)
I = "/usr/share/fonts/opentype/inter/Inter-"
def F(w, s): return ImageFont.truetype(f"{I}{w}.otf", s)
N = 7
X = 80

def base(i, glow=(780, 380)):
    im = Image.new("RGB", (W, H), BG1)
    g = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):
        t = y / H; gd.line([(0, y), (W, y)], fill=tuple(int(BG1[k] + (BG2[k] - BG1[k]) * (1 - abs(t - .45) * 1.6 if abs(t - .45) < .6 else 0)) for k in range(3)))
    im = Image.blend(im, g, .9)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((glow[0] - 380, glow[1] - 300, glow[0] + 380, glow[1] + 300), fill=(255, 208, 0, 34))
    im = Image.alpha_composite(im.convert("RGBA"), gl.filter(ImageFilter.GaussianBlur(140))).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    # logo
    lg = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_ar_white.png"))
    lh = 62; lg = lg.resize((int(lg.width * lh / lg.height), lh), Image.LANCZOS)
    im.paste(lg, (X, 52), lg)
    # progress footer
    y = 1262; d.line((X, y, W - X, y), fill=(255, 255, 255, 50), width=3)
    d.line((X, y, X + (W - 2 * X) * i / N, y), fill=YEL, width=3)
    d.ellipse((X + (W - 2 * X) * i / N - 7, y - 7, X + (W - 2 * X) * i / N + 7, y + 7), fill=YEL)
    f = F("SemiBold", 22)
    d.text((X, y + 20), "arfinanz.de", font=f, fill=SUB)
    pg = f"{i:02d} / {N:02d}"; d.text((W / 2 - d.textlength(pg, font=f) / 2, y + 20), pg, font=f, fill=SUB)
    d.text((W - X - d.textlength("@arfinanz", font=f), y + 20), "@arfinanz", font=f, fill=SUB)
    if i < N:
        s = "SWIPE →"; d.text((W - X - d.textlength(s, font=F("Bold", 22)), 72), s, font=F("Bold", 22), fill=SUB)
    return im

def tag(d, y, text, center=False):
    f = F("Bold", 30); w = d.textlength(text, font=f) + 76
    x = W / 2 - w / 2 if center else X
    d.rounded_rectangle((x, y, x + w, y + 64), 32, fill=(255, 208, 0, 26), outline=(255, 208, 0, 120), width=2)
    d.ellipse((x + 26, y + 27, x + 36, y + 37), fill=YEL)
    d.text((x + 50, y + 13), text, font=f, fill=WHITE)
    return y + 96

def title(d, y, lines, size=92, center=False, gap=1.08, x0=X):
    """lines: list of lists of (text, color)"""
    f = F("ExtraBold", size)
    for segs in lines:
        w = sum(d.textlength(t, font=f) for t, _ in segs)
        x = W / 2 - w / 2 if center else x0
        for t, c in segs:
            d.text((x, y), t, font=f, fill=c); x += d.textlength(t, font=f)
        y += int(size * gap)
    return y

def wrap(d, text, f, maxw):
    out, line = [], ""
    for w in text.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out

def para(d, y, text, size=38, color=SUB, center=False, maxw=W - 2 * X, bold_prefix=None):
    f = F("Medium", size)
    for l in wrap(d, text, f, maxw):
        x = W / 2 - d.textlength(l, font=f) / 2 if center else X
        d.text((x, y), l, font=f, fill=color); y += int(size * 1.35)
    return y

def card(im, box):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle(box, 28, fill=CARD, outline=LINE, width=2)
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"))

def check(d, x, y, r=20):
    d.ellipse((x, y, x + 2 * r, y + 2 * r), outline=YEL, width=3)
    d.line((x + r * .55, y + r * 1.05, x + r * .9, y + r * 1.4, x + r * 1.5, y + r * .65), fill=YEL, width=4)

def chip(d, x, y, text, size=28):
    f = F("Bold", size); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((x, y, x + w, y + 60), 30, outline=LINE, width=2, fill=(255, 255, 255, 12))
    d.ellipse((x + 24, y + 25, x + 34, y + 35), fill=YEL); d.text((x + 46, y + 13), text, font=f, fill=WHITE)
    return x + w + 16

def placeholder(im, box, label):
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle(box, 30, outline=(255, 208, 0, 160), width=4, fill=(255, 255, 255, 10))
    f = F("Bold", 34); d.text(((box[0] + box[2]) / 2 - d.textlength(label, font=f) / 2, (box[1] + box[3]) / 2 - 20), label, font=f, fill=YEL)

def paste_fit(im, path, box, radius=30, cy=None):
    p = Image.open(path).convert("RGBA"); bw, bh = box[2] - box[0], box[3] - box[1]
    s = max(bw / p.width, bh / p.height); p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    l = (p.width - bw) // 2; t = 0 if p.height > bh else (p.height - bh) // 2
    if cy is not None and p.height > bh: t = max(0, min(p.height - bh, int(p.height * cy - bh / 2)))
    p = p.crop((l, t, l + bw, t + bh))
    m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius, fill=255)
    im.paste(p, box[:2], m)

def s1(photo):
    im = base(1, glow=(540, 420)); d = ImageDraw.Draw(im, "RGBA")
    box = (X, 140, W - X, 680)
    if photo: paste_fit(im, photo, box)
    else: placeholder(im, box, "PHOTO: KASHISH & MAYUR")
    y = title(d, 720, [[("How does a", WHITE)], [("meeting ", WHITE), ("with us", YEL)], [("work?", WHITE)]], size=96)
    y = para(d, y + 18, "4 steps. 100% on video. €0 for you.", 40, WHITE)
    y = para(d, y + 2, "In English, Hindi or German.", 34)
    return im

def s2():
    im = base(2, glow=(540, 560)); d = ImageDraw.Draw(im, "RGBA")
    y = title(d, 190, [[("Our advice", WHITE)], [("costs you", WHITE)]], 88, center=True)
    f = F("Black", 300); t = "€0"
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((W / 2 - d.textlength(t, font=f) / 2, y - 30), t, font=f, fill=(255, 208, 0, 150))
    im.paste(Image.alpha_composite(im.convert("RGBA"), gl.filter(ImageFilter.GaussianBlur(28))).convert("RGB")); d = ImageDraw.Draw(im, "RGBA")
    d.text((W / 2 - d.textlength(t, font=f) / 2, y - 30), t, font=f, fill=YEL); y += 320
    y = para(d, y, "Really 100% free. The banks and insurers pay us – not you.", 36, WHITE, center=True, maxw=820)
    card(im, (X, 980, W - X, 1200)); d = ImageDraw.Draw(im, "RGBA")
    steps = ["Call", "Plan", "Meeting", "Done"]; xs = [X + 110 + k * 240 for k in range(4)]
    d.line((xs[0], 1060, xs[-1], 1060), fill=(255, 208, 0, 140), width=4)
    for k, (x, s) in enumerate(zip(xs, steps), 1):
        d.ellipse((x - 38, 1022, x + 38, 1098), fill=BG1, outline=YEL, width=4)
        n = str(k); f = F("Bold", 36); d.text((x - d.textlength(n, font=f) / 2, 1038), n, font=f, fill=WHITE)
        f = F("SemiBold", 32); d.text((x - d.textlength(s, font=f) / 2, 1120), s, font=f, fill=SUB)
    return im

def s3():
    im = base(3); d = ImageDraw.Draw(im, "RGBA")
    y = tag(d, 210, "STEP 1 / 4")
    y = title(d, y, [[("Your free ", WHITE), ("video call", YEL)]], 84)
    y = para(d, y + 10, "Book a time in our bio – we send you the video link. We talk about your situation and where we can help.", 36, maxw=900)
    card(im, (X, y + 50, W - X, y + 640)); d = ImageDraw.Draw(im, "RGBA"); cy = y + 100
    # camera icon
    d.ellipse((X + 40, cy, X + 200, cy + 160), fill=YEL)
    d.rounded_rectangle((X + 78, cy + 55, X + 140, cy + 105), 10, fill=BG1); d.polygon([(X + 140, cy + 80), (X + 168, cy + 60), (X + 168, cy + 100)], fill=BG1)
    f = F("Black", 140); d.text((X + 240, cy - 22), "15", font=f, fill=WHITE); d.text((X + 240 + d.textlength("15 ", font=f), cy - 22), "min.", font=f, fill=YEL)
    d.text((X + 245, cy + 130), "VIDEO CALL · FREE", font=F("Bold", 32), fill=SUB)
    d.line((X + 40, cy + 210, W - X - 40, cy + 210), fill=LINE, width=2)
    d.text((X + 40, cy + 240), "FOR EXAMPLE", font=F("Bold", 28), fill=SUB)
    x, ry = X + 40, cy + 296
    for c in ["HOME LOAN", "INVESTMENT PROPERTY", "PRIVATE HEALTH INSURANCE", "PENSION", "INSURANCE"]:
        w = d.textlength(c, font=F("Bold", 28)) + 70
        if x + w > W - X - 30: x, ry = X + 40, ry + 76
        x = chip(d, x, ry, c)
    return im

def s4():
    im = base(4); d = ImageDraw.Draw(im, "RGBA")
    y = tag(d, 170, "STEP 2 / 4", center=True)
    y = title(d, y, [[("We build", WHITE)], [("your plan.", YEL)]], 92, center=True)
    y = para(d, y + 6, "Exactly what you need – nothing more.", 36, center=True)
    rows = [("Buying a home?", "Home loan comparison"), ("Investment property?", "Property & financing plan"),
            ("Private health insurance?", "Private vs. public comparison"), ("Insurance?", "Insurance check"), ("Pension?", "Your pension plan")]
    card(im, (X, y + 40, W - X, y + 40 + 40 + len(rows) * 116)); d = ImageDraw.Draw(im, "RGBA"); cy = y + 76
    for k, (a, b) in enumerate(rows):
        check(d, X + 40, cy + 14)
        d.text((X + 110, cy - 6), a, font=F("Medium", 28), fill=SUB)
        d.text((X + 110, cy + 30), b, font=F("Bold", 40), fill=WHITE)
        cy += 116
        if k < len(rows) - 1: d.line((X + 40, cy - 22, W - X - 40, cy - 22), fill=LINE, width=2)
    return im

def s5():
    im = base(5, glow=(800, 700)); d = ImageDraw.Draw(im, "RGBA")
    y = tag(d, 200, "STEP 3 / 4")
    y = title(d, y, [[("We walk you", WHITE)], [("through it.", YEL)]], 92)
    y = para(d, y + 6, "On video. We adjust your plan until it fits your life.", 36, maxw=880)
    d.line((X, y + 50, W - X, y + 50), fill=LINE, width=2)
    y = tag(d, y + 100, "STEP 4 / 4")
    d.text((X, y), "YOU SAY", font=F("Bold", 30), fill=SUB)
    f = F("Black", 130); d.text((X - 6, y + 40), "“Fits me.”", font=f, fill=YEL)
    y += 230
    d.line((X + 4, y + 6, X + 4, y + 140), fill=YEL, width=6)
    title(d, y + 6, [[("… then we set it up", WHITE)], [("together.", WHITE)]], 58, gap=1.15, x0=X + 36)
    return im

def s6(photo2=None):
    im = base(6, glow=(300, 700)); d = ImageDraw.Draw(im, "RGBA")
    box = (X, 140, W - X, 400)
    if photo2: paste_fit(im, photo2, box, cy=0.45)
    else: placeholder(im, box, "PHOTO 2")
    d = ImageDraw.Draw(im, "RGBA")
    y = title(d, 440, [[("We stay ", WHITE), ("by your side.", YEL)]], 76)
    y = para(d, y + 4, "You get our number. New job, baby, new home? Just text us.", 36, maxw=900)
    card(im, (X, y + 36, W - X, y + 560)); d = ImageDraw.Draw(im, "RGBA"); cy = y + 70
    d.text((X + 40, cy), "WHY EXPATS CHOOSE US", font=F("Bold", 28), fill=SUB); cy += 56
    for n, t in [("~350", "expats supported in Germany"), ("~700", "banks we compare"), ("~100", "insurers we compare")]:
        d.text((X + 40, cy), n, font=F("Black", 80), fill=YEL)
        d.text((X + 300, cy + 26), t, font=F("SemiBold", 36), fill=WHITE); cy += 108
    d.text((X + 40, cy + 14), "Independent – not tied to any bank or insurer.", font=F("Medium", 30), fill=SUB)
    return im

def s7(profile):
    im = base(7, glow=(540, 500)); d = ImageDraw.Draw(im, "RGBA")
    y = title(d, 170, [[("Your free", WHITE)], [("video call", YEL)]], 100, center=True)
    y = para(d, y + 10, "Tap @arfinanz at the top, then the booking link in our bio.", 38, WHITE, center=True, maxw=860)
    box = (X + 60, y + 30, W - X - 60, y + 532)
    if profile:
        paste_fit(im, profile, box, radius=26)
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle(box, 26, outline=(255, 255, 255, 60), width=2)
        ly = box[1] + 474; d.rounded_rectangle((box[0] + 22, ly - 30, box[0] + 560, ly + 30), 30, outline=YEL, width=4)
        t = "TAP HERE"; f = F("ExtraBold", 28); tw = d.textlength(t, font=f)
        px = box[2] - 24 - tw - 40; d.rounded_rectangle((px, ly - 28, box[2] - 24, ly + 28), 28, fill=YEL)
        d.text((px + 20, ly - 17), t, font=f, fill=BG1)
        d.line((box[0] + 580, ly, px - 14, ly), fill=YEL, width=4); d.polygon([(box[0] + 572, ly), (box[0] + 592, ly - 12), (box[0] + 592, ly + 12)], fill=YEL)
    else: placeholder(im, box, "SCREENSHOT: INSTAGRAM PROFILE")
    d = ImageDraw.Draw(im, "RGBA"); by = box[3] + 50
    t = "BOOK YOUR FREE CALL"; f = F("ExtraBold", 40); w = d.textlength(t, font=f) + 150
    d.rounded_rectangle((W / 2 - w / 2, by, W / 2 + w / 2, by + 96), 48, fill=YEL)
    d.ellipse((W / 2 - w / 2 + 18, by + 18, W / 2 - w / 2 + 78, by + 78), fill=BG1)
    d.text((W / 2 - w / 2 + 34, by + 22), "↗", font=F("Bold", 40), fill=YEL)
    d.text((W / 2 - w / 2 + 110, by + 24), t, font=f, fill=BG1)
    return im

def main():
    out = sys.argv[1]; photo = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
    prof = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    photo2 = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    os.makedirs(out, exist_ok=True)
    for k, im in enumerate([s1(photo), s2(), s3(), s4(), s5(), s6(photo2), s7(prof)], 1):
        im.convert("RGB").save(f"{out}/slide_{k:02d}.png")

if __name__ == "__main__":
    main()
