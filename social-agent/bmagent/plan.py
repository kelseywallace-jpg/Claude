"""Build a posting calendar: pick a template per day and fill every scene or
slide with the best matching, least used photo or clip from the camera roll."""

import datetime as dt
import math
from collections import Counter

import numpy as np

from . import paths, voice
from .brand import CORE_HASHTAGS
from .templates import FALLBACK_TAGS, SOFT_TAGS, TEMPLATES, WEEK

REUSE_DAYS = 10        # same photo or clip will not repeat inside this window
TEMPLATE_GAP = 21      # prefer templates not used in this window
REPEAT_MIN = 14        # never repeat a template sooner than this


def usable(lib, tags):
    out = {}
    for iid, v in lib["items"].items():
        t = tags.get(iid)
        if not t or t.get("skip") or v.get("dupe_of") or v.get("screenshot"):
            continue
        out[iid] = dict(v, tagset=set(t.get("tags", [])), hero=bool(t.get("hero")),
                        faces=bool(t.get("faces")), note=t.get("note", ""))
    # quality as a 0..1 percentile of sharpness within each kind
    for kind in ("photo", "video"):
        vals = sorted(v.get("sharp", 0) for v in out.values() if v["kind"] == kind)
        for v in out.values():
            if v["kind"] == kind and vals:
                v["q"] = sum(1 for x in vals if x <= v.get("sharp", 0)) / len(vals)
    return out


def slots_of(t):
    if t["kind"] == "reel":
        return [{"style": "scene", "text": s[0], "tags": s[1], "dur": s[2]} for s in t["scenes"]]
    return [dict(s) for s in t["slides"]]


def need_seconds(t, slot):
    if slot["style"] == "scene":
        return slot["dur"] / (2 if t.get("slow") else 1)
    if slot["style"] == "video":
        return float(slot.get("dur", 4))
    return 0


def match(item, slot, t, first_or_last):
    if slot["style"] in ("card", "list"):
        return None
    wanted = slot["tags"]
    best = 0.0
    for i, tag in enumerate(wanted):
        if tag in item["tagset"]:
            # A real match (ceremony, kayak, decor) beats a mood match (calm, couple).
            best = max(best, (0.7 if tag in SOFT_TAGS else 1.0) - 0.12 * i)
    if not best:
        if set(wanted) <= SOFT_TAGS and any(tag in item["tagset"] for tag in FALLBACK_TAGS):
            best = 0.25
        else:
            return None
    s = best + 0.25 * item.get("q", 0.5)
    if slot["style"] == "video" and item["kind"] != "video":
        return None
    if slot["style"] == "scene":
        s += 0.35 if item["kind"] == "video" else 0
        if t.get("slow") and item["kind"] == "video" and item.get("fps", 30) >= 50:
            s += 0.2
    if slot["style"] == "photo":
        s += 0.15 if item["kind"] == "photo" else 0
    if item["kind"] == "video" and item.get("dur", 0) < 0.7 * need_seconds(t, slot):
        return None
    if first_or_last and item["hero"]:
        s += 0.3
    if slot["tags"] and slot["tags"][0] in ("calm",) and "joy" in item["tagset"]:
        s -= 0.2
    return s


def best_window(item, seconds, used):
    """Start time of the sharpest, steadiest, well lit stretch of a clip."""
    frames = item.get("frames") or []
    fps = item.get("sample_fps", 2)
    dur = item.get("dur", 0)
    if not frames or dur <= seconds + 0.6:
        return 0.0
    a = np.array(frames, dtype=float)
    sharp = np.log1p(a[:, 0])
    sharp = (sharp - sharp.min()) / (np.ptp(sharp) or 1)
    light = 1 - np.clip(np.abs(a[:, 1] - 120) / 120, 0, 1)
    shake = np.clip(a[:, 2] / 25, 0, 1)
    score = sharp * 0.55 + light * 0.3 - shake * 0.35
    n = max(1, int(math.ceil(seconds * fps)))
    best, best_t = -9, 0.3
    for i in range(0, max(1, len(score) - n)):
        st = i / fps
        if st < 0.3 or st + seconds > dur - 0.3:
            continue
        if any(st < e and st + seconds > s for s, e in used):
            continue
        m = float(score[i:i + n].mean())
        if m > best:
            best, best_t = m, st
    return round(best_t, 2)


def fill(t, pool, recent_ids, clip_ranges):
    slots = slots_of(t)
    n = len(slots)
    options = []
    for k, slot in enumerate(slots):
        if slot["style"] in ("card", "list"):
            options.append(None)
            continue
        c = []
        for iid, it in pool.items():
            if iid in recent_ids:
                continue
            sc = match(it, slot, t, k in (0, n - 1))
            if sc is not None:
                c.append((sc, iid))
        if not c:
            return None, slot
        options.append(sorted(c, reverse=True))
    # Fill the scarcest scenes first so a common scene never steals the only
    # clip a specific scene could use.
    order = sorted((k for k in range(n) if options[k]), key=lambda k: len(options[k]))
    chosen, used_here = {}, set()
    for k in order:
        pick = next(((sc, iid) for sc, iid in options[k] if iid not in used_here), None)
        if not pick:
            return None, slots[k]
        chosen[k] = pick
        used_here.add(pick[1])
    total, filled = 0.0, []
    for k, slot in enumerate(slots):
        if k not in chosen:
            filled.append(dict(slot, item=None))
            continue
        sc, iid = chosen[k]
        total += sc
        it = pool[iid]
        rec = dict(slot, item=iid, kind=it["kind"], score=round(sc, 2))
        if it["kind"] == "video" and slot["style"] in ("scene", "video"):
            need = need_seconds(t, slot)
            if it["dur"] < need + 0.2:   # short phone clip: shorten the scene to fit
                slow = need < slot.get("dur", need)
                rec["dur"] = round((it["dur"] - 0.2) * (2 if slow else 1), 2)
                need = it["dur"] - 0.2
            rec["start"] = best_window(it, need, clip_ranges.get(iid, []))
        elif it["kind"] == "video":  # still frame for a photo slide
            rec["start"] = best_window(it, 0.5, clip_ranges.get(iid, []))
        filled.append(rec)
    return {"filled": filled, "score": total / max(1, n)}, None


def caption_for(t):
    tags = (CORE_HASHTAGS + t.get("tags", []))[:5]
    return voice.clean(t["caption"]) + "\n\n" + " ".join(tags)


def make_plan(start: str, days: int, kinds_override=None):
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    tags = paths.load_json(paths.TAGS, {})
    pool = usable(lib, tags)
    if not pool:
        raise SystemExit("Nothing tagged yet. Tag the contact sheets first (see AGENT.md).")
    plan = paths.load_json(paths.PLAN, {"days": []})
    d0 = dt.date.fromisoformat(start)
    keep = [d for d in plan["days"] if d["date"] < start]   # earlier days are history
    history = keep[:]
    missing = Counter()
    new_days = []
    for i in range(days):
        day = d0 + dt.timedelta(days=i)
        ds = day.isoformat()
        recent_ids, tpl_age, clip_ranges = set(), {}, {}
        for h in history:
            age = (day - dt.date.fromisoformat(h["date"])).days
            for sl in h.get("slots", []):
                if sl.get("item"):
                    if age < REUSE_DAYS:
                        recent_ids.add(sl["item"])
                    if "start" in sl:
                        clip_ranges.setdefault(sl["item"], []).append((sl["start"], sl["start"] + sl.get("dur", 3)))
            if h.get("template"):
                tpl_age[h["template"]] = min(age, tpl_age.get(h["template"], 999))
        prev_pillars = [h.get("pillar") for h in history[-2:]]
        week = kinds_override or WEEK
        want = week[day.weekday() % len(week)]
        choice = None
        # Fresh templates first, in today's format, then any format. Only repeat a
        # template (with different footage) once it has rested at least two weeks.
        # Fresh templates first; only repeat one (with different footage) after it has
        # rested two weeks. Today's format gets a head start, but a post that fits the
        # footage clearly better wins, which matters when a batch is small.
        for gap_days in (TEMPLATE_GAP, REPEAT_MIN):
            best = None
            for t in TEMPLATES:
                if tpl_age.get(t["id"], 999) < gap_days:
                    continue
                res, gap = fill(t, pool, recent_ids, clip_ranges)
                if not res:
                    missing.update(gap["tags"][:1])
                    continue
                sc = res["score"] + (0.25 if t["kind"] == want else 0) - (0.3 if t["pillar"] in prev_pillars else 0)
                if best is None or sc > best[0]:
                    best = (sc, t, res)
            if best:
                choice = best
                break
        if not choice:
            entry = {"date": ds, "status": "needs footage", "kind": want}
        else:
            _, t, res = choice
            checks = []
            for sl in res["filled"]:
                it = pool.get(sl.get("item") or "")
                if it and it["faces"]:
                    checks.append(f"{sl['item']} shows guests up close. Make sure you have their OK to post.")
            for line in [t["caption"]] + [s.get("text", "") for s in res["filled"]]:
                for p in voice.problems(line):
                    checks.append(f"Voice: '{line[:40]}' {p}")
            entry = {"date": ds, "status": "planned", "kind": t["kind"], "template": t["id"],
                     "name": t["name"], "pillar": t["pillar"], "why": t.get("why", ""),
                     "audio": t.get("audio", "none"), "slow": bool(t.get("slow")),
                     "caption": caption_for(t), "slots": res["filled"], "checks": checks}
        new_days.append(entry)
        history.append(entry)
    plan["days"] = keep + new_days
    plan["updated"] = dt.datetime.now().isoformat(timespec="seconds")
    plan["shotlist"] = [tag for tag, _ in missing.most_common(12)]
    paths.save_json(paths.PLAN, plan)
    return plan


def summary(plan) -> str:
    lines = []
    for d in plan["days"]:
        if d["status"] != "planned":
            lines.append(f"{d['date']}  {d['kind']:<8}  NEEDS MORE FOOTAGE")
            continue
        lines.append(f"{d['date']}  {d['kind']:<8}  {d['name']}")
    if plan.get("shotlist"):
        lines.append("\nFootage that would unlock more posts: " + ", ".join(plan["shotlist"]))
    return "\n".join(lines)
