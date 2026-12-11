#!/usr/bin/env python3
"""Highlight-Cover + 'Client Win'-Story-Vorlage + Slides als Stories (1080x1920).
usage:
  python3 tools/story_kit.py covers OUTDIR
  python3 tools/story_kit.py win CATEGORY OUTFILE [spec.json]   # ohne spec = leere Vorlage mit Platzhaltern
  python3 tools/story_kit.py slides INDIR OUTDIR                # 1080x1350-Slides -> Stories
spec.json: {"who": "...", "goal": "...", "did": "...", "result_big": "...", "result_small": "..."}
CATEGORY: home | invest | health | pension | loan
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
BG1, BG2 = (8, 18, 40), (16, 42, 92)
YEL = (255, 208, 0); WHITE = (255, 255, 255); SUB = (178, 192, 220); LINE = (255, 255, 255, 40)
I = "/usr/share/fonts/opentype/inter/Inter-"
def F(w, s): return ImageFont.truetype(f"{I}{w}.otf", s)
HERE = os.path.dirname(os.path.abspath(__file__))

def bg(glow=(540, 820)):
    im = Image.new("RGB", (W, H), BG1); d = ImageDraw.Draw(im)
    for y in range(H):
        t = 1 - min(1, abs(y / H - .5) * 2)
        d.line([(0, y), (W, y)], fill=tuple(int(BG1[k] + (BG2[k] - BG1[k]) * t) for k in range(3)))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse((glow[0] - 420, glow[1] - 380, glow[0] + 420, glow[1] + 380), fill=(255, 208, 0, 38))
    return Image.alpha_composite(im.convert("RGBA"), gl.filter(ImageFilter.GaussianBlur(160))).convert("RGB")

def logo(im, x, y, h):
    lg = Image.open(os.path.join(HERE, "logo_ar_white.png"))
    lg = lg.resize((int(lg.width * h / lg.height), h), Image.LANCZOS); im.paste(lg, (int(x), int(y)), lg)
    return lg.width

# ---------- icons (line style, centred at cx,cy, size s) ----------
def ic_house(d, cx, cy, s, w):
    r = s / 2
    d.line([(cx - r, cy - r * .05), (cx, cy - r * .85), (cx + r, cy - r * .05)], fill=YEL, width=w, joint="curve")
    d.line([(cx - r * .72, cy - r * .25), (cx - r * .72, cy + r * .8), (cx + r * .72, cy + r * .8), (cx + r * .72, cy - r * .25)], fill=YEL, width=w, joint="curve")
def ic_home(d, cx, cy, s, w):
    ic_house(d, cx, cy, s, w); r = s / 2
    f = F("Black", int(s * .42)); t = "€"; d.text((cx - d.textlength(t, font=f) / 2, cy - r * .2), t, font=f, fill=YEL)
def ic_invest(d, cx, cy, s, w):
    ic_house(d, cx - s * .12, cy + s * .08, s * .8, w); r = s / 2
    pts = [(cx - r * .55, cy + r * .45), (cx - r * .1, cy + r * .05), (cx + r * .2, cy + r * .3), (cx + r * .85, cy - r * .55)]
    d.line(pts, fill=WHITE, width=w, joint="curve")
    d.polygon([(cx + r * .95, cy - r * .7), (cx + r * .55, cy - r * .62), (cx + r * .88, cy - r * .3)], fill=WHITE)
def ic_health(d, cx, cy, s, w):
    r = s / 2; pts = []
    for k in range(0, 361, 4):
        t = math.radians(k); x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 17, cy - y * r / 17 - r * .05))
    d.line(pts, fill=YEL, width=w, joint="curve")
    a = r * .32; b = r * .1
    d.rectangle((cx - b, cy - a - r * .05, cx + b, cy + a - r * .05), fill=WHITE); d.rectangle((cx - a, cy - b - r * .05, cx + a, cy + b - r * .05), fill=WHITE)
def ic_pension(d, cx, cy, s, w):
    r = s / 2
    for k in range(3):
        y = cy + r * .7 - k * r * .32
        d.ellipse((cx - r * .62, y - r * .14, cx + r * .62, y + r * .14), outline=YEL, width=w)
    d.line([(cx, cy - r * .3), (cx, cy - r * .95)], fill=WHITE, width=w)
    d.chord((cx - r * .55, cy - r * 1.05, cx + r * .05, cy - r * .55), 90, 360, outline=WHITE, width=w)
    d.chord((cx - r * .05, cy - r * 1.2, cx + r * .6, cy - r * .7), 180, 450, outline=WHITE, width=w)
def ic_qa(d, cx, cy, s, w):
    r = s / 2
    d.rounded_rectangle((cx - r, cy - r * .75, cx + r, cy + r * .45), int(r * .3), outline=YEL, width=w)
    d.polygon([(cx - r * .45, cy + r * .4), (cx - r * .5, cy + r * .9), (cx - r * .05, cy + r * .42)], fill=YEL)
    f = F("Black", int(s * .55)); t = "?"; d.text((cx - d.textlength(t, font=f) / 2, cy - r * .78), t, font=f, fill=WHITE)
def ic_video(d, cx, cy, s, w):
    r = s / 2
    d.rounded_rectangle((cx - r, cy - r * .5, cx + r * .4, cy + r * .5), int(r * .16), outline=YEL, width=w)
    d.polygon([(cx + r * .5, cy), (cx + r, cy - r * .42), (cx + r, cy + r * .42)], outline=YEL, width=w)
    d.polygon([(cx - r * .42, cy - r * .25), (cx - r * .42, cy + r * .25), (cx, cy)], fill=WHITE)

def ic_loan(d, cx, cy, s, w):
    r = s / 2
    d.rounded_rectangle((cx - r, cy - r * .55, cx + r * .7, cy + r * .55), int(r * .14), outline=YEL, width=w)
    d.line([(cx - r, cy - r * .2), (cx + r * .7, cy - r * .2)], fill=YEL, width=w)
    d.ellipse((cx + r * .25, cy + r * .05, cx + r * 1.05, cy + r * .85), fill=BG1, outline=WHITE, width=w)
    f = F("Black", int(s * .3)); t = "€"; d.text((cx + r * .65 - d.textlength(t, font=f) / 2, cy + r * .08), t, font=f, fill=WHITE)

COVERS = [("how", ic_video), ("home", ic_home), ("invest", ic_invest), ("health", ic_health), ("pension", ic_pension), ("qa", ic_qa), ("loan", ic_loan)]
CAT = {"home": ("HOME LOAN", ic_home), "invest": ("INVESTMENT PROPERTY", ic_invest),
       "health": ("PRIVATE HEALTH INSURANCE", ic_health), "pension": ("PENSION", ic_pension), "loan": ("PERSONAL LOAN", ic_loan)}

def covers(out):
    os.makedirs(out, exist_ok=True)
    for name, fn in COVERS:
        im = bg(glow=(540, 960)); d = ImageDraw.Draw(im, "RGBA")
        d.ellipse((540 - 330, 960 - 330, 540 + 330, 960 + 330), outline=(255, 208, 0, 90), width=6)
        fn(d, 540, 960, 340, 22)
        im.save(f"{out}/cover_{name}.png")

def wrap(d, text, f, maxw):
    out, line = [], ""
    for w in text.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out

def win(cat, outfile, spec=None):
    label, fn = CAT[cat]
    ph = spec is None
    spec = spec or {"who": "[Job, age, city]", "goal": "[What the client wanted]", "did": "[What we did – product, amount]",
                    "result_big": "[€ result]", "result_small": "[per month / per year / saved]"}
    im = bg(glow=(540, 1120)); d = ImageDraw.Draw(im, "RGBA"); X = 90
    logo(im, X, 250, 70)
    # label pill with icon
    y = 380; f = F("ExtraBold", 34); t = f"CLIENT WIN · {label}"
    tw = d.textlength(t, font=f); pw = tw + 150
    d.rounded_rectangle((X, y, X + pw, y + 84), 42, fill=(255, 208, 0, 30), outline=(255, 208, 0, 150), width=3)
    d.ellipse((X + 18, y + 14, X + 74, y + 70), fill=YEL)
    d.line([(X + 33, y + 43), (X + 43, y + 54), (X + 60, y + 31)], fill=BG1, width=6)
    d.text((X + 96, y + 22), t, font=f, fill=WHITE)
    fn(d, W - X - 60, 288, 100, 8)
    # card
    cy = 520
    fb = F("Black", 120 if len(spec["result_big"]) <= 10 else 88)
    n = sum(len(wrap(d, spec[k], F("Bold", 44), W - 2 * X - 100)) for k in ("who", "goal", "did"))
    nsm = len(wrap(d, spec["result_small"], F("SemiBold", 38), W - 2 * X - 100))
    end = cy + 50 + 3 * (44 + 40) + n * 56 + 40 + int(fb.size * 1.15) + nsm * 50 + 50
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((X, cy, W - X, end), 36, fill=(255, 255, 255, 16), outline=LINE, width=2)
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")); d = ImageDraw.Draw(im, "RGBA")
    yy = cy + 50
    for head, key in [("WHO", "who"), ("GOAL", "goal"), ("WHAT WE DID", "did")]:
        d.text((X + 50, yy), head, font=F("Bold", 28), fill=SUB); yy += 44
        for l in wrap(d, spec[key], F("Bold", 44), W - 2 * X - 100):
            d.text((X + 50, yy), l, font=F("Bold", 44), fill=WHITE if not ph else (255, 255, 255, 150)); yy += 56
        yy += 30; d.line((X + 50, yy - 14, W - X - 50, yy - 14), fill=LINE, width=2); yy += 10
    d.text((X + 50, yy), "RESULT", font=F("Bold", 28), fill=SUB); yy += 40
    fb = F("Black", 120 if len(spec["result_big"]) <= 10 else 88)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((X + 46, yy), spec["result_big"], font=fb, fill=(255, 208, 0, 140))
    im.paste(Image.alpha_composite(im.convert("RGBA"), gl.filter(ImageFilter.GaussianBlur(24))).convert("RGB")); d = ImageDraw.Draw(im, "RGBA")
    d.text((X + 46, yy), spec["result_big"], font=fb, fill=YEL); yy += int(fb.size * 1.15)
    for l in wrap(d, spec["result_small"], F("SemiBold", 38), W - 2 * X - 100):
        d.text((X + 50, yy), l, font=F("SemiBold", 38), fill=WHITE); yy += 50
    # CTA
    by = max(end + 40, 1380); t = "Free 15-min video call → link in bio"; f = F("ExtraBold", 36); tw = d.textlength(t, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, by, W / 2 + tw / 2 + 40, by + 90), 45, fill=YEL)
    d.text((W / 2 - tw / 2, by + 24), t, font=f, fill=BG1)
    f = F("Medium", 22); fy = by + 112
    for fine in ([spec["fine"]] if spec.get("fine") else []) + ["Real client, shared anonymously with permission. Individual result – yours may differ."]:
        for l in wrap(d, fine, f, W - 140):
            d.text((W / 2 - d.textlength(l, font=f) / 2, fy), l, font=f, fill=SUB); fy += 32
    im.save(outfile)

def slides(indir, outdir):
    os.makedirs(outdir, exist_ok=True)
    for fn in sorted(os.listdir(indir)):
        if not fn.endswith(".png"): continue
        sl = Image.open(os.path.join(indir, fn)).convert("RGB")
        im = bg(glow=(540, 960)); im.paste(sl, (0, (H - 1350) // 2))
        im.save(os.path.join(outdir, fn.replace("slide", "story")))

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "covers": covers(a[2])
    elif a[1] == "win": win(a[2], a[3], json.load(open(a[4])) if len(a) > 4 else None)
    elif a[1] == "slides": slides(a[2], a[3])
