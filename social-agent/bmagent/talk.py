"""Talking reels: Kelsey tells a story on camera, the video cuts away to footage
while the voice keeps going, and captions follow the words.

  python3 -m bmagent.talk spec.json out.mp4

Spec:
  sources  {name: path}            anything the visuals or voice use
  words    {name: whisper json}    word timestamps for each voice source
  mirror   [names]                 selfie clips recorded backwards, flip them
  look     {name: "eq=gamma=1.1"}  ffmpeg color filter for a clip (cuts can set one too)
  captions whisper json            optional, words timed on the finished voice track
                                   (render once, transcribe the result, render again)
  fixes    {"word": "WORD"}        caption spelling
  voice    [[name, in, out], ...]  kept speech; name null = silence of length out
  cuts     [{at: [name, t], ...}]  optional picture changes. Each covers source time
                                   t to `to` of that voice clip and shows
                                   show/start (other footage) or zoom [x, y, scale]
  titles   [{from, to, lines, top}]  seconds on the finished reel
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from .render import font, sh

W, H, FPS = 1080, 1920, 30


def layer(lines, top, size, name="Manrope.ttf", var="ExtraBold", gold=()):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(name, size, var)
    while max(d.textlength(ln, font=f) for ln in lines) > W * 0.84:
        size -= 3
        f = font(name, size, var)
    sh_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_im)
    put = []
    for i, ln in enumerate(lines):
        put.append(((W - d.textlength(ln, font=f)) / 2, H * top + i * size * 1.18, ln))
    for x, y, ln in put:
        sd.text((x, y + 3), ln, font=f, fill=(0, 0, 0, 230), stroke_width=6, stroke_fill=(0, 0, 0, 200))
    im = Image.alpha_composite(im, sh_im.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    for x, y, ln in put:
        for w in ln.split(" "):
            hot = w.strip(".,!?").lower() in gold
            d.text((x, y), w, font=f, fill=(255, 209, 102) if hot else (255, 255, 255))
            x += d.textlength(w + " ", font=f)
    return im


def build(spec, out):
    src, tmp = spec["sources"], Path(tempfile.mkdtemp())
    fr = lambda s: round(s * FPS)
    # Lay the voice on the timeline, in whole frames so sound and picture never drift.
    line, t = [], 0
    for name, a, b in spec["voice"]:
        n = fr(b - a) if name else fr(b)
        line.append((name, a, n, t))
        t += n
    total = t

    # Pictures: each voice piece shows the speaker unless a cut covers it.
    shots, flip = [], 0
    for name, a, n, t0 in line:
        flip ^= 1
        base = [0.5, 0.42, 1.0 if flip else 1.09]
        marks = []
        for c in spec["cuts"]:
            if name and c["at"][0] == name:
                s, e = max(0, fr(c["at"][1] - a)), min(n, fr(c["to"] - a))
                if e > s:
                    marks.append((s, e, c))
            elif not name and c["at"] == [None, t0 and "end"]:
                marks.append((0, n, c))
        p = 0
        for s, e, c in sorted(marks, key=lambda m: m[0]) + [(n, n, None)]:
            if s > p:
                shots.append((name, a + p / FPS, s - p, base, None))
            if c:
                if "show" in c:
                    shots.append((c["show"], c.get("start", 0), e - s, c.get("zoom", [0.5, 0.5, 1.0]), c.get("look")))
                else:
                    shots.append((name, a + s / FPS, e - s, c["zoom"], c.get("look")))
            p = e

    def shot(i):
        name, start, n, (x, y, z), look = shots[i]
        o = tmp / f"s{i:03d}.mp4"
        still = str(src[name]).lower().endswith((".jpg", ".jpeg", ".png"))
        fit = f"scale={round(W*z/2)*2}:{round(H*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos"
        vf = ("hflip," if name in spec.get("mirror", []) else "") + fit
        if still:
            vf += f",zoompan=z='1+0.0012*on':x='iw*{x}-iw/zoom*{x}':y='ih/2-ih/zoom/2':d=1:s={{}}:fps={FPS}"
            im = Image.open(src[name])
            k = max(W * z / im.width, H * z / im.height)
            vf = vf.format(f"{round(im.width*k/2)*2}x{round(im.height*k/2)*2}")
        vf += f",crop={W}:{H}:(iw-{W})*{x}:(ih-{H})*{y},fps={FPS}"
        look = look or spec.get("look", {}).get(name)
        if look:
            vf += "," + look
        inp = ["-loop", "1", "-framerate", str(FPS)] if still else ["-ss", f"{start:.3f}"]
        sh(["ffmpeg", "-v", "error", "-y", *inp, "-i", src[name], "-an", "-vf", vf + ",setsar=1,format=yuv420p,tpad=stop_mode=clone:stop=30",
            "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", str(o)])
        return o

    with ThreadPoolExecutor(4) as ex:
        parts = list(ex.map(shot, range(len(shots))))
    (tmp / "v.txt").write_text("".join(f"file '{p}'\n" for p in parts))

    # Voice: tiny fades hide the joins, each clip is matched in level first.
    inputs, fl, names = [], [], list(dict.fromkeys(n for n, *_ in line if n))
    for n in names:
        wav = tmp / f"{n}.wav"
        sh(["ffmpeg", "-v", "error", "-y", "-i", src[n], "-vn", "-ac", "1", "-ar", "48000", "-af",
            "highpass=f=85,afftdn=nr=10:nf=-45,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000", str(wav)])
        inputs += ["-i", str(wav)]
    for i, (name, a, n, _) in enumerate(line):
        d = n / FPS
        if name:
            fl.append(f"[{names.index(name)}:a]atrim={a}:{a+d},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03}:d=0.03,apad=whole_dur={d}[a{i}]")
        else:
            fl.append(f"anullsrc=r=48000:cl=mono,atrim=0:{d}[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(line))) + f"concat=n={len(line)}:v=0:a=1,acompressor=threshold=-20dB:ratio=2.5,loudnorm=I=-14:TP=-1.5,aresample=48000[a]")
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fl), "-map", "[a]", str(tmp / "a.wav")])

    # Captions, a few words at a time, from the words that were kept.
    caps, fixes = [], spec.get("fixes", {})
    voice = [(name, a, n, t0) for name, a, n, t0 in line if name]
    if spec.get("captions"):   # words timed on the finished voice track: nothing lost at the joins
        voice = [("captions", 0, total, 0)]
    for name, a, n, t0 in voice:
        ws = [w for s in json.load(open(spec["captions"] if name == "captions" else spec["words"][name]))["segments"] for w in s["words"]]
        cur = []
        for w in ws:
            if not a <= (w["start"] + w["end"]) / 2 < a + n / FPS:
                continue
            txt = w["word"].strip()
            txt = fixes.get(txt, txt)
            if not txt:
                continue
            at = max(t0, t0 + fr(w["start"] - a))
            if cur and (len(" ".join(c[1] for c in cur) + txt) > 19 or cur[-1][1][-1] in ".,?!"):
                caps.append((cur[0][0], " ".join(c[1] for c in cur)))
                cur = []
            cur.append((at, txt))
            end = fr(w["end"] - a)
        if cur:
            caps.append((cur[0][0], " ".join(c[1] for c in cur)))
            caps.append((min(t0 + n, t0 + end + 6), None))
    clean = []
    for c in caps:   # a clip end only clears the screen if nothing starts right there
        if clean and clean[-1][0] >= c[0]:
            clean.pop()
        clean.append(c)
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(tmp / "none.png")
    ev = sorted({0, total, *(c[0] for c in clean), *(fr(x[k]) for x in spec["titles"] for k in ("from", "to"))})
    txtlist = ""
    for i, (s, e) in enumerate(zip(ev, ev[1:])):
        cap = next((c[1] for c in reversed(clean) if c[0] <= s), None)
        im = Image.open(tmp / "none.png")
        if cap:
            im = Image.alpha_composite(im, layer([cap.rstrip(".,")], spec.get("caption_top", 0.735), 82, gold=spec.get("gold", [])))
        for tt in spec["titles"]:
            if fr(tt["from"]) <= s < fr(tt["to"]):
                im = Image.alpha_composite(im, layer(tt["lines"], tt["top"], tt.get("size", 92), "Gloock-Regular.ttf", None))
        im.save(tmp / f"c{i:03d}.png")
        txtlist += f"file '{tmp}/c{i:03d}.png'\nduration {(e-s)/FPS:.5f}\n"
    (tmp / "c.txt").write_text(txtlist + f"file '{tmp}/none.png'\n")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "v.txt"),
        "-f", "concat", "-safe", "0", "-i", str(tmp / "c.txt"), "-i", str(tmp / "a.wav"),
        "-filter_complex", f"[1:v]fps={FPS},format=rgba[c];[0:v][c]overlay=eof_action=pass,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a", "-frames:v", str(total), "-c:v", "libx264", "-preset", "fast", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    print(f"{total/FPS:.1f}s, {len(shots)} shots")
    for f0, c in clean:
        if c:
            print(f"{f0/FPS:6.2f} {c}")


if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
