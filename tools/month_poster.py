#!/usr/bin/env python3
"""Monats-Poster-Reel ("What changes in <MONTH> for expats!") – Stil wie Nov-Post (Kashish 02.12.).

usage: python3 tools/month_poster.py clip.mov spec.json out.mp4
spec: {"month": "DECEMBER", "bar": [..4 Begriffe..], "items": [{"title","tag","l1","l2","icon","hl":bool}],
       "footer": "...", "fine": "...", "start": 0.0, "dur": 5.1}
l1/l2 dürfen **fett-rot** Markierungen enthalten.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
RED = (200, 32, 47); DARK = (25, 25, 30); GREY = (90, 90, 98); YEL = (250, 205, 70)
INTER = "/usr/share/fonts/opentype/inter/"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
def F(w, s): return ImageFont.truetype(INTER + f"Inter-{w}.otf", s)

def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def rich(d, x, y, text, size, base=GREY):
    parts = re.split(r"(\*\*.+?\*\*)", text)
    for p in parts:
        if not p: continue
        bold = p.startswith("**")
        t = p.strip("*")
        f = F("Bold" if bold else "Medium", size)
        d.text((x, y), t, font=f, fill=RED if bold else base)
        x += d.textlength(t, font=f)
    return x

def flag(img, x, y, w, h):
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(20, 20, 20), (221, 0, 0), (255, 206, 0)]):
        d.rounded_rectangle((x, y + i * h // 3, x + w, y + (i + 1) * h // 3), radius=4, fill=c)

def poster(spec):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    X0, X1, Y0 = 60, 930, 262
    items = spec["items"]
    IH, GAP = 104, 8
    head = 180
    Y1 = Y0 + head + 56 + 16 + len(items) * (IH + GAP) + 84 + 40
    assert Y1 <= 1448, Y1
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((X0 + 6, Y0 + 10, X1 + 6, Y1 + 10), radius=10, fill=(0, 0, 0, 90))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((X0, Y0, X1, Y1), radius=10, fill=(244, 244, 246))
    # header
    flag(img, X0 + 30, Y0 + 60, 110, 66)
    d.text((X0 + 165, Y0 + 20), "WHAT CHANGES IN", font=F("Black", 36), fill=DARK)
    mf = F("Black", 84)
    d.text((X0 + 160, Y0 + 58), spec["month"], font=mf, fill=RED)
    mx = X0 + 160 + d.textlength(spec["month"], font=mf) + 14
    d.text((mx, Y0 + 112), "FOR", font=F("Black", 26), fill=DARK)
    d.text((mx, Y0 + 140), "EXPATS!", font=F("Black", 26), fill=DARK)
    # red bar
    by = Y0 + head
    d.rounded_rectangle((X0 + 22, by, X1 - 22, by + 50), radius=12, fill=RED)
    bf = F("ExtraBold", 19)
    txt = "   ·   ".join(spec["bar"])
    d.text(((X0 + X1) / 2 - d.textlength(txt, font=bf) / 2, by + 14), txt, font=bf, fill="white")
    y = by + 50 + 16
    for i, it in enumerate(items, 1):
        hl = it.get("hl")
        d.rounded_rectangle((X0 + 22, y, X1 - 22, y + IH), radius=10,
                            fill=(255, 248, 222) if hl else "white", outline=YEL if hl else (225, 225, 230), width=3 if hl else 2)
        d.rounded_rectangle((X0 + 40, y + 14, X0 + 86, y + 60), radius=6, fill=RED)
        nf = F("Black", 24); n = f"{i}."
        d.text((X0 + 63 - d.textlength(n, font=nf) / 2, y + 22), n, font=nf, fill="white")
        tf = F("ExtraBold", 29)
        d.text((X0 + 104, y + 10), it["title"], font=tf, fill=DARK)
        tx = X0 + 104 + d.textlength(it["title"], font=tf) + 12
        gf = F("Bold", 17); tw = d.textlength(it["tag"], font=gf)
        d.rounded_rectangle((tx, y + 16, tx + tw + 22, y + 42), radius=12, fill=YEL)
        d.text((tx + 11, y + 19), it["tag"], font=gf, fill=DARK)
        for k, line in enumerate((it["l1"], it["l2"])):
            ly = y + 52 + k * 25
            d.text((X0 + 106, ly), "→", font=F("Bold", 20), fill=RED)
            rich(d, X0 + 134, ly, line, 20)
        if it.get("icon"):
            e = emoji_img(it["icon"], 46)
            img.alpha_composite(e, (X1 - 22 - 26 - e.width, y + IH // 2 - e.height // 2))
        y += IH + GAP
    # footer
    fy = y + 4
    d.rounded_rectangle((X0 + 22, fy, X1 - 22, fy + 76), radius=12, fill="white", outline=RED, width=3)
    d.ellipse((X0 + 40, fy + 12, X0 + 92, fy + 64), fill=RED)
    d.text((X0 + 46, fy + 26), "A&R", font=F("Black", 17), fill="white")
    rich(d, X0 + 110, fy + 14, spec["footer"][0], 24, DARK)
    rich(d, X0 + 110, fy + 42, spec["footer"][1], 24, DARK)
    ff = F("Medium", 12)
    d.text(((X0 + X1) / 2 - d.textlength(spec["fine"], font=ff) / 2, fy + 90), spec["fine"], font=ff, fill=GREY)
    return img

def main(clip, spec_path, out):
    spec = json.load(open(spec_path))
    png = out.replace(".mp4", "_overlay.png")
    poster(spec).save(png)
    st, dur = spec.get("start", 0), spec.get("dur", 5.1)
    vf = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[bg];"
          "[bg][1:v]overlay=0:0,format=yuv420p[v]")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", str(st), "-t", str(dur), "-i", clip, "-i", png,
                           "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=44100:cl=stereo",
                           "-filter_complex", vf, "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "18",
                           "-preset", "veryfast", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out])
    print(out)

if __name__ == "__main__":
    main(*sys.argv[1:4])
