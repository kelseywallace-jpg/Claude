"""Scan a camera roll folder: probe every photo and video, score quality,
drop duplicates, and build contact sheets that Claude looks at to tag content."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from . import paths

VIDEO_EXT = {".mov", ".mp4", ".m4v", ".avi", ".mts", ".3gp"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}
SCREEN_RATIOS = (19.5 / 9, 16 / 9, 4 / 3, 2.16, 2.17)

try:  # iPhone photos are HEIC. pillow-heif reads them if installed.
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF = True
except Exception:
    HEIF = False


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def file_id(p: Path, kind: str) -> str:
    st = p.stat()
    h = hashlib.sha1(f"{p.name}|{st.st_size}".encode()).hexdigest()[:8]
    return f"{kind[0]}_{h}"


def probe(p: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(p)])
    if r.returncode:
        return {}
    return json.loads(r.stdout or b"{}")


def video_meta(p: Path) -> dict | None:
    info = probe(p)
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    if not vs:
        return None
    v = vs[0]
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    rot = int(v.get("tags", {}).get("rotate", rot))
    if abs(rot) % 180 == 90:
        w, h = h, w
    num, _, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    dur = float(info.get("format", {}).get("duration") or v.get("duration") or 0)
    tags = info.get("format", {}).get("tags", {})
    return {
        "w": w, "h": h, "fps": round(fps, 2), "dur": round(dur, 2),
        "audio": any(s.get("codec_type") == "audio" for s in info.get("streams", [])),
        "taken": tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time", ""),
    }


def frame_scores(p: Path, dur: float):
    """Sample small grayscale frames and score sharpness, brightness and motion."""
    fps = 2 if dur <= 180 else 1
    S = 128
    r = run(["ffmpeg", "-v", "error", "-t", "600", "-i", str(p), "-vf",
             f"fps={fps},scale={S}:{S},format=gray", "-f", "rawvideo", "-"])
    buf = np.frombuffer(r.stdout, dtype=np.uint8)
    n = buf.size // (S * S)
    if not n:
        return fps, []
    frames = buf[: n * S * S].reshape(n, S, S).astype(np.float32)
    out, prev = [], None
    for f in frames:
        lap = (-4 * f[1:-1, 1:-1] + f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:])
        motion = float(np.abs(f - prev).mean()) if prev is not None else 0.0
        out.append([round(float(lap.var()), 1), round(float(f.mean()), 1), round(motion, 2)])
        prev = f
    return fps, out


def sharpness(img: Image.Image) -> float:
    g = np.asarray(img.convert("L").resize((256, 256)), dtype=np.float32)
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:])
    return round(float(lap.var()), 1)


def dhash(img: Image.Image) -> int:
    g = np.asarray(img.convert("L").resize((9, 8)), dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def load_photo(p: Path) -> Image.Image | None:
    try:
        im = Image.open(p)
        exif = im.getexif()
        im = ImageOps.exif_transpose(im)
        im.load()
        im.info["_exif"] = exif
        return im.convert("RGB")
    except Exception:
        pass
    # Fallback: let ffmpeg decode (covers HEIC when pillow-heif is missing on some builds).
    tmp = paths.CACHE / f"_decode_{os.getpid()}.png"
    r = run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-frames:v", "1", str(tmp)])
    if r.returncode or not tmp.exists():
        return None
    im = Image.open(tmp).convert("RGB")
    tmp.unlink(missing_ok=True)
    return im


def photo_entry(p: Path, pid: str) -> dict | None:
    im = load_photo(p)
    if im is None:
        return None
    exif = im.info.get("_exif") or {}
    make = str(exif.get(271, "") or "").strip()
    taken = str(exif.get(306, "") or "")
    w, h = im.size
    ratio = max(w, h) / max(1, min(w, h))
    screenshot = (not make) and p.suffix.lower() == ".png" and any(abs(ratio - r) < 0.03 for r in SCREEN_RATIOS)
    # Normalized copy for rendering: upright, sRGB jpg, long edge 2400.
    norm = paths.CACHE / f"{pid}.jpg"
    if not norm.exists():
        c = im.copy()
        c.thumbnail((2400, 2400), Image.LANCZOS)
        c.save(norm, quality=92)
    return {
        "w": w, "h": h, "taken": taken, "camera": make,
        "sharp": sharpness(im), "bright": round(float(np.asarray(im.convert("L").resize((64, 64))).mean()), 1),
        "dhash": dhash(im), "screenshot": screenshot, "render": str(norm),
    }


def cuts(p: Path, dur: float) -> list:
    """Times where the shot changes (edited footage, or long clips that wander)."""
    r = run(["ffmpeg", "-v", "info", "-t", "600", "-i", str(p), "-an", "-vf",
             "scale=192:-2,select='gt(scene,0.32)',showinfo", "-f", "null", "-"])
    ts = []
    for ln in r.stderr.decode(errors="ignore").splitlines():
        if "pts_time:" in ln:
            try:
                ts.append(float(ln.split("pts_time:")[1].split()[0]))
            except ValueError:
                pass
    return sorted(t for t in ts if 0.5 < t < dur - 0.5)


def shots_of(dur: float, cut_times: list, max_len=15.0, min_len=1.2) -> list:
    edges = [0.0] + cut_times + [dur]
    shots = []
    for a, b in zip(edges, edges[1:]):
        if b - a < min_len:
            if shots:
                shots[-1] = (shots[-1][0], b)
            continue
        n = max(1, int((b - a) // max_len) + (1 if (b - a) % max_len > 4 else 0))
        step = (b - a) / n
        shots += [(a + k * step, a + (k + 1) * step) for k in range(n)]
    return [(round(a, 2), round(b, 2)) for a, b in shots] or [(0.0, dur)]


def video_thumbs(p: Path, dur: float, vid: str, n=4, height=200, t0=0.0):
    """Grab n frames across the clip for the contact sheet."""
    outs = []
    for i in range(n):
        t = t0 + max(0.0, dur * (0.08 + 0.84 * i / max(1, n - 1)))
        f = paths.THUMBS / f"{vid}_{i}.jpg"
        if not f.exists():
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1",
                 "-vf", f"scale=-2:{height}", str(f)])
        if f.exists():
            outs.append(str(f))
    return outs


def ingest(folder: str, limit: int | None = None) -> dict:
    paths.ensure()
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    items = lib["items"]
    root = Path(folder).expanduser().resolve()
    files = sorted(f for f in root.rglob("*") if f.is_file() and not f.name.startswith("."))
    files = [f for f in files if f.suffix.lower() in VIDEO_EXT | PHOTO_EXT]
    if limit:
        files = files[:limit]
    new = 0
    for i, f in enumerate(files, 1):
        kind = "video" if f.suffix.lower() in VIDEO_EXT else "photo"
        iid = file_id(f, kind)
        if any((k == iid or v.get("parent") == iid) and Path(v["src"]).exists() for k, v in items.items()):
            continue
        print(f"[{i}/{len(files)}] {f.name}", flush=True)
        if kind == "video":
            m = video_meta(f)
            if not m or m["dur"] < 1.0:
                continue
            fps, scores = frame_scores(f, m["dur"])
            shots = shots_of(m["dur"], cuts(f, m["dur"]))
            for k, (t0, t1) in enumerate(shots):
                sid = iid if len(shots) == 1 else f"{iid}_{k + 1}"
                fr = scores[int(t0 * fps):int(t1 * fps)] or scores
                if fr is not scores and fr:
                    fr = [list(fr[0][:2]) + [0.0]] + fr[1:]   # no fake motion at the cut
                sm = dict(m, dur=round(t1 - t0, 2), t0=t0, sample_fps=fps, frames=fr,
                          sharp=round(float(np.median([x[0] for x in fr])), 1) if fr else 0,
                          bright=round(float(np.median([x[1] for x in fr])), 1) if fr else 0,
                          shake=round(float(np.median([x[2] for x in fr])), 2) if fr else 0,
                          thumbs=video_thumbs(f, t1 - t0, sid, t0=t0),
                          id=sid, kind="video", src=str(f), name=f.name + (f" shot {k + 1}" if len(shots) > 1 else ""))
                if len(shots) > 1:
                    sm["parent"] = iid
                items[sid] = sm
                new += 1
            continue
        else:
            if f.suffix.lower() in {".heic", ".heif"} and not HEIF:
                print("   (HEIC without pillow-heif, trying ffmpeg)")
            m = photo_entry(f, iid)
            if not m:
                continue
            th = paths.THUMBS / f"{iid}_0.jpg"
            if not th.exists():
                im = Image.open(m["render"])
                im.thumbnail((400, 200))
                im.save(th, quality=85)
            m["thumbs"] = [str(th)]
        m.update({"id": iid, "kind": kind, "src": str(f), "name": f.name})
        items[iid] = m
        new += 1
        if new % 25 == 0:
            paths.save_json(paths.LIBRARY, lib)
    mark_duplicates(items)
    paths.save_json(paths.LIBRARY, lib)
    sheets = make_sheets(items)
    print(f"\n{new} new, {len(items)} total in library. {len(sheets)} contact sheets in {paths.SHEETS}")
    return lib


def mark_duplicates(items: dict):
    """Burst shots and near copies: keep the sharpest, mark the rest."""
    photos = [v for v in items.values() if v["kind"] == "photo" and "dhash" in v]
    photos.sort(key=lambda v: -v.get("sharp", 0))
    kept = []
    for v in photos:
        v.pop("dupe_of", None)
        for k in kept:
            if bin(v["dhash"] ^ k["dhash"]).count("1") <= 5:
                v["dupe_of"] = k["id"]
                break
        else:
            kept.append(v)


def _font(size, bold=False):
    f = ImageFont.truetype(str(paths.FONTS / "Manrope.ttf"), size)
    try:
        f.set_variation_by_name("Bold" if bold else "Medium")
    except Exception:
        pass
    return f


def make_sheets(items: dict, per_sheet=10) -> list:
    """Contact sheets: one row per item, labeled with its id, for Claude to tag."""
    tags = paths.load_json(paths.TAGS, {})
    todo = [v for v in sorted(items.values(), key=lambda v: (v.get("taken") or "", v["name"]))
            if not v.get("dupe_of") and not v.get("screenshot") and v["id"] not in tags]
    for old in paths.SHEETS.glob("sheet_*.jpg"):
        old.unlink()
    W, RH, LW = 1500, 210, 270
    out = []
    for s in range(0, len(todo), per_sheet):
        chunk = todo[s:s + per_sheet]
        sheet = Image.new("RGB", (W, RH * len(chunk)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for r, v in enumerate(chunk):
            y = r * RH
            d.text((12, y + 14), v["id"], font=_font(30, True), fill=(240, 168, 48))
            if v["kind"] == "video":
                line = f"VIDEO {v['dur']:.0f}s {v['fps']:.0f}fps"
                line2 = f"{v['w']}x{v['h']}" + (" sound" if v.get("audio") else "")
            else:
                line, line2 = "PHOTO", f"{v['w']}x{v['h']}"
            d.text((12, y + 56), line, font=_font(22), fill=(230, 230, 230))
            d.text((12, y + 84), line2, font=_font(20), fill=(170, 170, 170))
            t = tags.get(v["id"])
            if t:
                d.text((12, y + 116), "tagged", font=_font(20), fill=(120, 200, 140))
            x = LW
            for th in v.get("thumbs", []):
                try:
                    im = Image.open(th)
                except Exception:
                    continue
                im.thumbnail((400, RH - 10))
                if x + im.width > W:
                    break
                sheet.paste(im, (x, y + 5))
                x += im.width + 6
            d.line([(0, y + RH - 1), (W, y + RH - 1)], fill=(60, 60, 60))
        f = paths.SHEETS / f"sheet_{s // per_sheet + 1:03d}.jpg"
        sheet.save(f, quality=82)
        out.append(str(f))
    return out
