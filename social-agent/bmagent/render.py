"""Turn planned days into finished files: reel.mp4 + cover.jpg, carousel slides,
or mixed carousels (video and photo slides), plus caption.txt."""

import json
import math
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import paths
from .brand import COLORS, DEFAULT_NEXT_STEP, NAME, NEXT_STEPS, TAGLINE

FPS = 30
REEL = (1080, 1920)
FEED = (1080, 1350)
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AAC = ["-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"]


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode:
        raise RuntimeError(f"ffmpeg failed: {' '.join(map(str, cmd[:12]))}...\n{r.stderr.decode()[-1500:]}")
    return r


# ---------------------------------------------------------------- text
def font(name, size, var=None):
    f = ImageFont.truetype(str(paths.FONTS / name), size)
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def balanced(draw, text, f, maxw):
    """Wrap, then narrow the box until the lines are as even as possible."""
    lines = wrap(draw, text, f, maxw)
    if len(lines) < 2:
        return lines
    w = maxw
    while w > maxw * 0.45:
        trial = wrap(draw, text, f, w - 10)
        if len(trial) > len(lines):
            break
        w -= 10
        lines = trial
    return lines


# Overlay font styles. A day can pick one with "font"; render_day sets TEXT_FONT.
TEXT_FONTS = {
    "oswald": ("Oswald.ttf", "Regular", 1.0),          # thin condensed, the 1M view reel look
    "garamond": ("CormorantGaramond-MediumItalic.ttf", None, 1.3),  # the website's serif italic
    "gloock": ("Gloock-Regular.ttf", None, 1.0),       # bold editorial serif
    "caveat": ("Caveat.ttf", "Bold", 1.4),             # handwritten marker, personal
    "dmserif": ("DMSerifDisplay-Italic.ttf", None, 1.05),  # chunky soft serif italic
    "playfair": ("PlayfairDisplay-Italic.ttf", "SemiBold Italic", 0.95),  # classic holiday-card italic
    "fraunces": ("Fraunces.ttf", "SemiBold", 0.95),    # warm rounded serif
    "box": ("Manrope.ttf", "Bold", 0.9),               # TikTok native: black text on white boxes (box_layer)
    "manrope": ("Manrope.ttf", "Bold", 0.9),           # clean rounded sans
}
TEXT_FONT = "oswald"


def text_layer(size, text, top=0.17, big=False, scrim=False):
    """Thin white condensed text in the upper third with a soft shadow, the
    same look as the 1M view reel. Returns an RGBA image."""
    W, H = size
    if TEXT_FONT == "box":
        return box_layer(size, text, top, big)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    scrim = scrim or (bool(text) and TEXT_FONT == "garamond")   # thin serif needs a soft fade behind it
    if scrim:
        g = Image.new("L", (1, 256))
        for y in range(256):
            g.putpixel((0, y), int(130 * max(0, 1 - y / 255) ** 1.6))
        mask = Image.new("L", size, 0)
        band = g.resize((W, int(H * 0.55)))
        if top > 0.5:   # text sits low: darken from the bottom up instead
            mask.paste(band.transpose(Image.FLIP_TOP_BOTTOM), (0, H - band.size[1]))
        else:
            mask.paste(band, (0, 0))
        layer = Image.composite(Image.new("RGBA", size, (0, 0, 0, 255)), layer, mask)
    if not text:
        return layer
    d = ImageDraw.Draw(layer)
    fname, fvar, scale = TEXT_FONTS.get(TEXT_FONT, TEXT_FONTS["oswald"])
    sz = int(W * (0.083 if big else 0.072) * scale)
    while True:
        f = font(fname, sz, fvar)
        lines = [ln for part in text.split("\n") for ln in balanced(d, part, f, W * 0.82)]
        if len(lines) <= 4 or sz < 40:
            break
        sz -= 4
    lh = int(sz * 1.16)
    y0 = int(H * top)
    # Two soft shadows: a wide glow for bright skies and a tight one for crisp edges.
    for blur, alpha, dy in ((16, 150, 2), (3, 170, 2)):
        shadow = Image.new("RGBA", size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        for i, ln in enumerate(lines):
            x = (W - d.textlength(ln, font=f, features=["lnum"])) / 2
            sd.text((x, y0 + i * lh + dy), ln, font=f, fill=(0, 0, 0, alpha), stroke_width=4 if blur > 5 else 0, features=["lnum"])
        layer = Image.alpha_composite(layer, shadow.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(layer)
    for i, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=f, features=["lnum"])) / 2
        d.text((x, y0 + i * lh), ln, font=f, fill=(255, 255, 255, 255), features=["lnum"])
    return layer


def box_layer(size, text, top=0.17, big=False):
    """Native TikTok caption look: black words on white rounded boxes, one per line."""
    W, H = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    if not text:
        return layer
    d = ImageDraw.Draw(layer)
    sz = int(W * (0.056 if big else 0.05))
    f = font("Manrope.ttf", sz, "Bold")
    lines = [ln for part in text.split("\n") for ln in balanced(d, part, f, W * 0.78)]
    pad_x, pad_y = int(sz * 0.45), int(sz * 0.22)
    lh = int(sz * 1.18) + 2 * pad_y - 6
    y0 = int(H * top)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, features=["lnum"])
        x = (W - tw) / 2
        y = y0 + i * lh
        d.rounded_rectangle([x - pad_x, y - pad_y, x + tw + pad_x, y + sz * 1.18 + pad_y], radius=int(sz * 0.3), fill=(255, 255, 255, 245))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, features=["lnum"])
        d.text(((W - tw) / 2, y0 + i * lh + sz * 0.02), ln, font=f, fill=(0, 0, 0, 255), features=["lnum"])
    return layer


# ---------------------------------------------------------------- images
def focus_x(im, crop_frac):
    """Where to crop a wide shot: the busiest, sharpest stretch of the frame
    (usually the people), pulled a little toward the middle."""
    import numpy as np
    g = np.asarray(im.convert("L").resize((200, 120)), dtype=np.float32)
    energy = np.abs(np.diff(g, axis=1)).sum(axis=0) + np.abs(np.diff(g, axis=0))[:, :-1].sum(axis=0)
    n = len(energy)
    win = max(1, int(round(n * crop_frac)))
    best, bx = -1, (n - win) / 2
    for x in range(0, n - win + 1):
        centre_pull = 1 - 0.35 * abs((x + win / 2) / n - 0.5)
        e = energy[x:x + win].sum() * centre_pull
        if e > best:
            best, bx = e, x
    return bx / n


def cover_fit(im, size, focus_y=0.45, left=None):
    """left: where the crop starts, 0 to 1 across the photo, when the automatic pick cuts someone off."""
    W, H = size
    s = max(W / im.width, H / im.height)
    nw, nh = max(W, round(im.width * s)), max(H, round(im.height * s))
    fx = left if left is not None else focus_x(im, W / nw) if nw > W * 1.05 else None
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int(fx * nw) if fx is not None else (nw - W) // 2
    x = min(max(0, x), nw - W)
    y = int(min(max(0, nh * focus_y - H / 2), nh - H))
    return im.crop((x, y, x + W, y + H))


def still_of(item, start, tmp: Path) -> Image.Image:
    if item["kind"] == "photo":
        return Image.open(item["render"]).convert("RGB")
    f = tmp / f"still_{item['id']}_{start}.jpg"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{item.get('t0', 0) + start + 0.3:.2f}", "-i", item["src"], "-frames:v", "1", "-q:v", "2", str(f)])
    return Image.open(f).convert("RGB")



# The website's look: warm off-white, Cormorant Garamond, olive and brown ink,
# photos with a soft wavy edge and a hand drawn wavy rule (brownmountainbeach.com, Dec 2026).
SITE = {"paper": (255, 250, 246), "olive": (78, 84, 28), "ink": (69, 69, 43),
        "brown": (96, 67, 40), "rule": (166, 157, 80)}


def wavy_rule(d, cx, y, width, color, amp=5, period=46, thick=3):
    pts = [(cx - width / 2 + x, y + amp * math.sin(2 * math.pi * x / period)) for x in range(0, int(width) + 1, 2)]
    d.line(pts, fill=color, width=thick, joint="curve")


def site_card(size, title, body="", photo=None, focus_y=0.5):
    """Closing slide in the website's style: photo up top with a wavy bottom edge,
    then her line in Cormorant italic on warm paper."""
    W, H = size
    im = Image.new("RGB", size, SITE["paper"])
    d = ImageDraw.Draw(im)
    top = 0
    if photo is not None:
        ph = int(H * 0.46)
        pic = cover_fit(photo, (W, ph), focus_y)
        mask = Image.new("L", (W, ph), 0)
        md = ImageDraw.Draw(mask)
        edge = [(x, ph - 34 + 16 * math.sin(2 * math.pi * x / (W * 0.9) + 0.6)) for x in range(0, W + 1, 4)]
        md.polygon([(0, 0), (W, 0)] + edge[::-1], fill=255)
        im.paste(pic.convert("RGB"), (0, 0), mask)
        top = ph - 10
    tall = H > W * 1.5
    sz = (128 if tall else 96) if photo is None else (104 if tall else 84)
    while True:
        tf = font("CormorantGaramond-MediumItalic.ttf", sz)
        lines = [ln for part in title.split("\n") for ln in balanced(d, part, tf, W * 0.80)]
        if len(lines) <= (4 if photo is None else 3) or sz <= 60:
            break
        sz -= 4
    lh = int(sz * 1.12)
    bsz = 56 if tall and photo is None else (50 if tall else 44)
    bf = font("CormorantGaramond-Medium.ttf", bsz)
    blines = balanced(d, body, bf, W * 0.74) if body else []
    total = len(lines) * lh + (70 + len(blines) * int(bsz * 1.25) if blines else 0)
    room_top, room_bot = top + 40, H - 150
    y = room_top + (room_bot - room_top - total) / 2
    for ln in lines:
        d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill=SITE["ink"])
        y += lh
    if blines:
        wavy_rule(d, W / 2, y + 30, 220, SITE["rule"])
        y += 70
        for ln in blines:
            d.text(((W - d.textlength(ln, font=bf)) / 2, y), ln, font=bf, fill=SITE["brown"])
            y += int(bsz * 1.25)
    ff = font("CormorantGaramond-Medium.ttf", 30)
    spaced = " ".join(NAME.upper())   # letterspaced, like the site's small caps
    d.text(((W - d.textlength(spaced, font=ff)) / 2, H - 100), spaced, font=ff, fill=SITE["olive"])
    return im

def card(size, title, body="", items=None):
    W, H = size
    im = Image.new("RGB", size, COLORS["cream"])
    d = ImageDraw.Draw(im)
    ink, gold = COLORS["creek"], COLORS["gold"]
    if items:
        tf = font("Gloock-Regular.ttf", 76)
        y = int(H * 0.14)
        for ln in wrap(d, title, tf, W * 0.8):
            d.text((W * 0.1, y), ln, font=tf, fill=ink)
            y += 92
        d.rectangle([W * 0.1, y + 18, W * 0.1 + 120, y + 24], fill=gold)
        y += 80
        bf = font("Manrope.ttf", 48, "SemiBold")
        for it in items:
            d.ellipse([W * 0.1, y + 18, W * 0.1 + 18, y + 36], fill=gold)
            for j, ln in enumerate(wrap(d, it, bf, W * 0.72)):
                d.text((W * 0.1 + 44, y), ln, font=bf, fill=ink)
                y += 62
            y += 34
    else:
        sz = 92
        while True:
            tf = font("Gloock-Regular.ttf", sz)
            lines = balanced(d, title, tf, W * 0.8)
            # Two short sentences read best one per line.
            sents = [x.strip() for x in title.replace(". ", ".\n").split("\n") if x.strip()]
            if 1 < len(sents) <= 3:
                if all(d.textlength(x, font=tf) <= W * 0.84 for x in sents):
                    lines = sents
                    break
                if sz > 68:
                    sz -= 6
                    continue
            if len(lines) <= 4 or sz <= 56:
                break
            sz -= 6
        lh = int(sz * 1.18)
        bf = font("Manrope.ttf", 42, "SemiBold")
        blines = balanced(d, body, bf, W * 0.78) if body else []
        total = len(lines) * lh + (60 + len(blines) * 56 if blines else 0)
        y = (H - total) / 2 - 40
        for ln in lines:
            d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill=ink)
            y += lh
        if blines:
            d.rectangle([W / 2 - 60, y + 22, W / 2 + 60, y + 28], fill=gold)
            y += 60
            for ln in blines:
                d.text(((W - d.textlength(ln, font=bf)) / 2, y), ln, font=bf, fill=ink)
                y += 56
    ff = font("Manrope.ttf", 26, "Bold")
    foot = NAME.upper()
    d.text(((W - d.textlength(foot, font=ff)) / 2, H - 90), foot, font=ff, fill=ink)
    return im


# ---------------------------------------------------------------- video
def video_segment(item, start, dur, size, text, out: Path, tmp: Path, big=False,
                  slow=False, natural=False, top=0.17, scrim=False, held=False):
    W, H = size
    png = tmp / f"txt_{out.stem}.png"
    text_layer(size, text, top=top, big=big, scrim=scrim).save(png)
    src_len = dur / 2 if slow else dur
    start = item.get("t0", 0) + start
    aspect = item["w"] / max(1, item["h"])
    pre = ("setpts=2.0*PTS," if item.get("fps", 30) >= 50 else "minterpolate=fps=60:mi_mode=mci,setpts=2.0*PTS,") if slow else ""
    if aspect > (W / H) * 1.6:   # wide shot: slow pan across instead of a hard center crop
        crop = f"scale=-2:{H},crop={W}:{H}:x='(iw-ow)*(0.3+0.4*t/{dur:.2f})':y=0"
    elif aspect > W / H * 1.05:   # wider than the frame: crop toward the subject
        fr = tmp / f"probe_{out.stem}.jpg"
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{start + src_len / 2:.2f}", "-i", item["src"], "-frames:v", "1", str(fr)])
        sw = H * aspect
        fx = focus_x(Image.open(fr), W / sw)
        crop = f"scale=-2:{H},crop={W}:{H}:x='min(iw-ow,max(0,{fx:.4f}*iw))':y=0"
    else:
        crop = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    fade = "" if held else ",fade=in:st=0.1:d=0.3:alpha=1"   # held: same line as the last shot, no re-fade
    vf = f"[0:v]{pre}fps={FPS},{crop},setsar=1[v];[1:v]format=rgba{fade}[t];[v][t]overlay=0:0,format=yuv420p[vo]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-t", f"{src_len + 0.1:.2f}", "-i", item["src"],
           "-loop", "1", "-t", f"{dur:.2f}", "-i", str(png)]
    if natural and item.get("audio"):
        af = ("atempo=0.5," if slow else "") + f"volume=0.9,afade=in:d=0.25,afade=out:st={max(0, dur - 0.3):.2f}:d=0.3"
        vf += f";[0:a]{af},aresample=48000[ao]"
        amap = "[ao]"
    else:
        cmd += ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = "2:a"
    cmd += ["-filter_complex", vf, "-map", "[vo]", "-map", amap, "-t", f"{dur:.2f}", *X264, *AAC, str(out)]
    sh(cmd)


def photo_segment(img: Image.Image, dur, size, text, out: Path, big=False, zoom_in=True, top=0.17, held=False, left=None):
    """Smooth Ken Burns push on a still, drawn frame by frame for sub pixel motion."""
    W, H = size
    base = cover_fit(img, (int(W * 1.12), int(H * 1.12)), left=left)
    BW, BH = base.size
    txt = text_layer(size, text, top=top, big=big)
    n = int(round(dur * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
           "-map", "0:v", "-map", "1:a", "-t", f"{dur:.2f}", *X264, *AAC, str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        pr = i / max(1, n - 1)
        pr = pr * pr * (3 - 2 * pr) * 0.6 + pr * 0.4   # gentle ease
        z = 1 + 0.09 * (pr if zoom_in else 1 - pr)
        cw, ch = BW / z, BH / z
        cx, cy = BW / 2, BH * 0.47
        x0 = min(max(0.0, cx - cw / 2), BW - cw)
        y0 = min(max(0.0, cy - ch / 2), BH - ch)
        box = (x0, y0, x0 + cw, y0 + ch)
        fr = base.transform((W, H), Image.EXTENT, box, Image.BICUBIC).convert("RGBA")
        a = 1.0 if held else min(1.0, max(0.0, (i / FPS - 0.1) / 0.3))
        if a > 0:
            t = txt if a >= 1 else Image.blend(Image.new("RGBA", size, (0, 0, 0, 0)), txt, a)
            fr = Image.alpha_composite(fr, t)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    err = p.stderr.read()
    if p.wait():
        raise RuntimeError(err.decode()[-1500:])


def still_segment(img: Image.Image, dur, out: Path, tmp: Path):
    """A held still (the next steps card) with silent audio so it concats cleanly."""
    png = tmp / f"still_{out.stem}.png"
    img.convert("RGB").save(png)
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{dur:.2f}", "-i", str(png),
        "-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", f"fps={FPS},format=yuv420p,fade=in:st=0:d=0.25", "-map", "0:v", "-map", "1:a",
        "-t", f"{dur:.2f}", *X264, *AAC, str(out)])


def next_step_key(day):
    if day.get("next_step"):
        return day["next_step"]
    try:
        from .templates import by_id, next_step_of
        return next_step_of(by_id(day.get("template", "")))
    except KeyError:
        return DEFAULT_NEXT_STEP


def with_next_step(caption: str, step: dict) -> str:
    """Put the next steps line just above the hashtags, once."""
    if step["caption"] in caption or "brownmountainbeach.com" in caption:
        return caption   # already says where to go next
    paras = caption.rstrip().split("\n\n")
    tags = [paras.pop()] if paras and paras[-1].lstrip().startswith("#") else []
    return "\n\n".join(paras + [step["caption"]] + tags)


def concat(parts, out: Path, tmp: Path):
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
        "-movflags", "+faststart", str(out)])


# ---------------------------------------------------------------- posts
def as_reel(day, lib):
    """The same story as a carousel, cut as a 9:16 reel for Instagram Reels and TikTok.
    Text sits high or mid frame, clear of TikTok's caption and buttons at the bottom."""
    items = lib["items"]
    slots = []
    for i, sl in enumerate(s for s in day["slots"] if s.get("style") != "card" and s.get("item")):
        it = items[sl["item"]]
        top = 0.62 if sl.get("text_top", 0.17) > 0.5 else 0.17
        if it["kind"] == "video":
            dur = min(float(sl.get("dur", 3.0)), max(1.0, (2 if sl.get("slow") else 1) * (it["dur"] - sl.get("start", 0) - 0.2)))
        else:
            dur = 3.0 if i == 0 else 2.6
        slots.append({"item": sl["item"], "start": sl.get("start", 0), "dur": round(dur, 2), "text": sl.get("text", ""), "text_top": top, "slow": sl.get("slow", False)})
    if slots and not day.get("end_card", True) and slots[-1]["dur"] < 3.5:
        slots[-1]["dur"] = 3.5   # no end card after it, so give the last line time to read
    card = next((s for s in day["slots"] if s.get("style") == "card"), None)
    return dict(day, kind="reel", template=day.get("template", "empty") + "_reel", slots=slots,
                end_title=card["text"] if card else None,
                end_item=card.get("item") if card else None,
                end_start=card.get("start", 0) if card else 0,
                end_focus=card.get("focus_y", 0.5) if card else 0.5)


def folder_for(day):
    return paths.OUT / f"{day['date']}_{day.get('template', 'empty')}"


def render_day(day, lib):
    global TEXT_FONT
    TEXT_FONT = day.get("font", "oswald")
    if day.get("status") != "planned":
        return None
    items = lib["items"]
    out = folder_for(day)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    step_key = next_step_key(day)
    step = NEXT_STEPS[step_key]
    day = dict(day, caption=with_next_step(day["caption"], step))
    with tempfile.TemporaryDirectory(dir=paths.WORK) as td:
        tmp = Path(td)
        slots = day["slots"]
        if day["kind"] != "reel" and day.get("end_card", True) and not any(step["body"] in (sl.get("text", "") + sl.get("body", "")) for sl in slots):
            if slots and slots[-1].get("style") == "card":
                # Closing card already there: put the next step under its line, no second card.
                slots = slots[:-1] + [dict(slots[-1], body=step["body"])]
            else:
                slots = slots + [{"style": "card", "text": step["title"], "body": step["body"]}]
        if day["kind"] == "reel":
            def segment(i):
                sl, it = slots[i], items[slots[i]["item"]]
                seg = tmp / f"seg_{i:02d}.mp4"
                text, top = sl["text"], sl.get("text_top", 0.17)
                # A line repeated on the next slot stays put across the cut, at the same size.
                held = i > 0 and bool(text) and text == slots[i - 1]["text"] and top == slots[i - 1].get("text_top", 0.17)
                big = i == 0 or (bool(text) and text == slots[0]["text"])
                if it["kind"] == "video":
                    video_segment(it, sl.get("start", 0), sl["dur"], REEL, text, seg, tmp, big=big,
                                  slow=sl.get("slow") or (day.get("slow") and it.get("fps", 30) >= 50) or False,
                                  natural=day.get("audio") == "natural", top=top, held=held)
                else:
                    photo_segment(still_of(it, 0, tmp), sl["dur"], REEL, text, seg, big=big, zoom_in=(i % 2 == 0), top=top, held=held, left=sl.get("left"))
                return seg
            with ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as pool:
                parts = list(pool.map(segment, range(len(slots))))
            if day.get("end_card", True):
                end = tmp / "seg_next.mp4"
                pic = still_of(items[day["end_item"]], day.get("end_start", 0), tmp) if day.get("end_item") else None
                still_segment(site_card(REEL, day.get("end_title") or step["title"], step["body"], pic, day.get("end_focus", 0.5)), 3.5, end, tmp)
                parts.append(end)
            concat(parts, out / "reel.mp4", tmp)
            first = items[slots[0]["item"]]
            cov = cover_fit(still_of(first, slots[0].get("start", 0), tmp), REEL).convert("RGBA")
            cov = Image.alpha_composite(cov, text_layer(REEL, slots[0]["text"], big=True))
            cov.convert("RGB").save(out / "cover.jpg", quality=92)
        else:
            sd = out / "slides"
            sd.mkdir()
            for i, sl in enumerate(slots, 1):
                st = sl["style"]
                big = i == 1
                if st == "card":
                    pic = still_of(items[sl["item"]], sl.get("start", 0), tmp) if sl.get("item") else None
                    site_card(FEED, sl["text"], sl.get("body", ""), pic, sl.get("focus_y", 0.5)).save(sd / f"{i:02d}.jpg", quality=93)
                elif st == "list":
                    card(FEED, sl["text"], items=sl.get("items", [])).save(sd / f"{i:02d}.jpg", quality=93)
                elif st == "video":
                    it = items[sl["item"]]
                    dur = min(float(sl.get("dur", 4)), max(1.0, it["dur"] - sl.get("start", 0) - 0.2))
                    video_segment(it, sl.get("start", 0), dur, FEED, sl["text"], sd / f"{i:02d}.mp4", tmp,
                                  big=big, top=0.1, scrim=bool(sl["text"]), slow=sl.get("slow", False))
                else:
                    it = items[sl["item"]]
                    im = cover_fit(still_of(it, sl.get("start", 0), tmp), FEED, sl.get("focus_y", 0.45)).convert("RGBA")
                    im = Image.alpha_composite(im, text_layer(FEED, sl["text"], top=sl.get("text_top", 0.09), big=big, scrim=bool(sl["text"])))
                    im.convert("RGB").save(sd / f"{i:02d}.jpg", quality=93)
    (out / "caption.txt").write_text(day["caption"] + "\n")
    (out / "post.json").write_text(json.dumps(
        {k: day[k] for k in ("date", "kind", "template", "name", "pillar", "why", "checks", "slots") if k in day}
        | {"next_step": step_key}
        | {"sources": {s["item"]: items[s["item"]]["name"] for s in day["slots"] if s.get("item")},
           "audio_note": "Add a song in the Instagram app before posting." if day.get("audio") != "natural"
           else "Uses the real creek sound from the clips. You can still add soft music in the app."},
        indent=1))
    return out
