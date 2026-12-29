"""Job-vs-job reel (inspo: own 'Germany vs India – Doctor' reel, 36.8k).
usage: python3 tools/vs_reel.py clip.mov spec.json out.mp4
spec = {"left": "NURSE 👩‍⚕️", "right": "SOFTWARE DEV 💻", "left_style": "white"|"orange",
        "right_style": ..., "mid": "in Germany 🇩🇪", "mid_y": 640,
        "rows": [["€46,350", "Salary / year", "€75,610"], ...], "row_y": 930,
        "cta": "Comment HOME 👇", "cta2": "Free home-buying guide",
        "start": 0.0, "dur": 5.1}
Top labels sit above the heads, rows over the bodies. Everything is centred on x=540 (Kashish 14.12.)."""
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, "/home/claude/arfinanz-reels/tools")
import make_reel as MR

W, H = 1080, 1920
F7 = "/home/claude/arfinanz-reels/tools/fonts/BarlowCondensed-700.ttf"
F = lambda s: ImageFont.truetype(F7, int(s))
D0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
STY = {"white": ((248, 248, 246), (12, 12, 12)), "orange": ((226, 160, 80), (255, 255, 255)),
       "yellow": ((255, 208, 0), (12, 12, 12)), "red": ((228, 0, 43), (255, 255, 255))}


def tw(t, f):
    return MR.rich_len(D0, t, f)


def box(img, cx, y, text, size, style="white", pad=(26, 14), minw=0, shadow=True):
    f = F(size); w = max(tw(text, f) + 2 * pad[0], minw); h = int(size * 1.05) + 2 * pad[1]
    bg, fg = STY[style]
    b = Image.new("RGBA", (int(w), int(h)), bg + (252,))
    MR.rich_draw(b, ((w - tw(text, f)) / 2, pad[1] - size * 0.08), text, f, fg + (255,))
    x = int(cx - w / 2)
    if shadow:
        sh = Image.new("RGBA", (b.width + 30, b.height + 30), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", b.size, (0, 0, 0, 90)), (15, 20)); sh = sh.filter(ImageFilter.GaussianBlur(8))
        img.alpha_composite(sh, (x - 15, y - 15))
    img.alpha_composite(b, (x, y))
    return w, h


def build(s):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # top: left label | VS | right label – symmetric around the image centre (Kashish 14.12.: alles mittig)
    ts = s.get("title_size", 70); CX = W // 2
    while tw(s["left"], F(ts)) + tw(s["right"], F(ts)) + 4 * 30 + 80 > W - 60 and ts > 40:
        ts -= 2
    wl = tw(s["left"], F(ts)) + 60; wr = tw(s["right"], F(ts)) + 60; g = 40
    lw, lh = box(img, CX - g - wl / 2, 262, s["left"], ts, s.get("left_style", "white"), pad=(30, 22))
    rw, rh = box(img, CX + g + wr / 2, 262, s["right"], ts, s.get("right_style", "orange"), pad=(30, 22))
    box(img, CX, 262 + max(lh, rh) - 30, "VS", 64, "white", pad=(22, 18))
    if s.get("mid"):
        _, mh = box(img, CX, s.get("mid_y", 640), s["mid"], s.get("mid_size", 50), "white", pad=(22, 12))
        if s.get("mid2"):  # optional second hook line directly below (29.12.)
            box(img, CX, s.get("mid_y", 640) + mh, s["mid2"], s.get("mid2_size", 50),
                s.get("mid2_style", "yellow"), pad=(22, 12), shadow=False)
    # rows: left value | label | right value, all inside x 40..850
    y = s.get("row_y", 930); rh_ = s.get("row_h", 78); gap = s.get("row_gap", 14)
    cxL, cxM, cxR = CX - 275, CX, CX + 275
    for lv, lab, rv in s["rows"]:
        ls = 52
        while tw(lab, F(ls)) > 268 and ls > 30:
            ls -= 2
        box(img, cxM, y - 6 + (52 - ls) // 2, lab, ls, "white", pad=(16, 12 + (52 - ls) // 2), minw=290)
        for cx, v in ((cxL, lv), (cxR, rv)):
            vs = 44
            while tw(v, F(vs)) > 236 and vs > 28:
                vs -= 2
            box(img, cx, y + 4 + (44 - vs) // 2, v, vs, "white", pad=(12, 10 + (44 - vs) // 2), minw=250)
        y += rh_ + gap
    if s.get("cta"):
        y += 4
        _, h1 = box(img, CX, y, s["cta"], 60, "yellow", pad=(28, 8))
        y += h1
        if s.get("cta2"):
            _, h2 = box(img, CX, y, s["cta2"], 42, "yellow", pad=(22, 6), shadow=False)
            y += h2
    assert y <= 1450, f"layout too tall: {y}"
    return img


def main(clip, spec_p, out):
    s = json.load(open(spec_p))
    ov = build(s); ovp = out.replace(".mp4", "_ov.png"); ov.save(ovp)
    dur = s.get("dur", 5.1); st = s.get("start", 0.0)
    vf = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
          f"trim=0:{dur},setpts=PTS-STARTPTS[bg];[bg][1:v]overlay=0:0,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-i", clip, "-i", ovp,
                    "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", vf, "-map", "[v]", "-map", "2:a", "-t", str(dur),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2.5", "-i", out, "-frames:v", "1", "-vf", "scale=540:-1",
                    out.replace(".mp4", "_check.jpg")], check=True)
    print("ok", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
