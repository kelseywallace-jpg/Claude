#!/usr/bin/env python3
"""Brown Mountain social media agent.

  python3 agent.py ingest ~/CameraRoll        scan footage, build contact sheets
  python3 agent.py untagged                   list items Claude still needs to tag
  python3 agent.py tag p_1a2b v_3c4d --tags creek,tubing [--hero] [--faces] [--skip] [--note "..."]
  python3 agent.py plan --start 2026-12-15 --days 30
  python3 agent.py render [--date 2026-12-15]
  python3 agent.py review                     build out/index.html to look everything over
  python3 agent.py status
  python3 agent.py check                      voice check every template
"""

import argparse
import datetime as dt
import sys

from bmagent import paths, voice
from bmagent.brand import FLAGS, TAGS


def cmd_ingest(a):
    from bmagent.ingest import ingest
    ingest(a.folder, a.limit)


def cmd_untagged(a):
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    tags = paths.load_json(paths.TAGS, {})
    todo = [v for v in lib["items"].values() if v["id"] not in tags and not v.get("dupe_of") and not v.get("screenshot")]
    print(f"{len(todo)} untagged of {len(lib['items'])}")
    for v in todo:
        print(v["id"], v["kind"], v["name"])


def cmd_tag(a):
    tags = paths.load_json(paths.TAGS, {})
    new = [t.strip() for t in (a.tags or "").split(",") if t.strip()]
    bad = [t for t in new if t not in TAGS]
    if bad:
        sys.exit(f"Unknown tags: {bad}. Allowed: {', '.join(TAGS)}")
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    for iid in a.ids:
        if iid not in lib["items"]:
            print(f"skipping unknown id {iid}")
            continue
        t = tags.setdefault(iid, {"tags": []})
        t["tags"] = sorted(set(t["tags"]) | set(new)) if a.add else new
        for f in FLAGS:
            if getattr(a, f):
                t[f] = True
        if a.note:
            t["note"] = a.note
    paths.save_json(paths.TAGS, tags)
    print(f"tagged {len(a.ids)}")


def cmd_plan(a):
    from bmagent.plan import make_plan, summary
    start = a.start or (dt.date.today() + dt.timedelta(days=1)).isoformat()
    print(summary(make_plan(start, a.days)))


def cmd_render(a):
    from bmagent.render import render_day
    from bmagent.review import build
    plan = paths.load_json(paths.PLAN, {"days": []})
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    days = [d for d in plan["days"] if (not a.date or d["date"] == a.date) and (not a.since or d["date"] >= a.since)]
    for d in days:
        if d.get("status") != "planned":
            continue
        print(f"rendering {d['date']} {d['kind']} {d['name']}", flush=True)
        out = render_day(d, lib)
        print(f"   -> {out}")
        if d["kind"] == "carousel" and d.get("reel", True):
            from bmagent.render import as_reel
            out = render_day(as_reel(d, lib), lib)
            print(f"   -> {out} (reel for Instagram and TikTok)")
    print(f"review page: {build()}")


def cmd_review(a):
    from bmagent.review import build
    print(build())


def cmd_status(a):
    lib = paths.load_json(paths.LIBRARY, {"items": {}})
    tags = paths.load_json(paths.TAGS, {})
    plan = paths.load_json(paths.PLAN, {"days": []})
    items = lib["items"].values()
    print(f"library: {sum(v['kind'] == 'photo' for v in items)} photos, {sum(v['kind'] == 'video' for v in items)} videos, "
          f"{sum(1 for v in items if v.get('dupe_of'))} duplicates, {len(tags)} tagged")
    from collections import Counter
    c = Counter(t for v in tags.values() if not v.get("skip") for t in v.get("tags", []))
    print("tags:", ", ".join(f"{k} {n}" for k, n in c.most_common()))
    planned = [d for d in plan["days"] if d.get("status") == "planned"]
    print(f"plan: {len(planned)} posts planned, {len(plan['days']) - len(planned)} days need footage")


def cmd_check(a):
    from bmagent.templates import TEMPLATES
    bad = 0
    for t in TEMPLATES:
        lines = [t["caption"]] + [s[0] for s in t.get("scenes", [])] + \
                [s.get("text", "") + " " + s.get("body", "") + " " + " ".join(s.get("items", [])) for s in t.get("slides", [])]
        for ln in lines:
            for p in voice.problems(ln):
                bad += 1
                print(f"{t['id']}: {p}: {ln[:60]}")
        for s in t.get("scenes", []) + t.get("slides", []):
            tg = s[1] if isinstance(s, tuple) else s.get("tags", [])
            for x in tg:
                if x not in TAGS:
                    bad += 1
                    print(f"{t['id']}: unknown tag {x}")
    from bmagent.brand import NEXT_STEPS
    from bmagent.templates import next_step_of
    for t in TEMPLATES:
        if next_step_of(t) not in NEXT_STEPS:
            bad += 1
            print(f"{t['id']}: unknown next_step {next_step_of(t)}")
    for k, st in NEXT_STEPS.items():
        for ln in st.values():
            for p in voice.problems(ln):
                bad += 1
                print(f"next step {k}: {p}: {ln[:60]}")
    print("all templates pass" if not bad else f"{bad} problems")
    sys.exit(1 if bad else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("ingest"); s.add_argument("folder"); s.add_argument("--limit", type=int); s.set_defaults(f=cmd_ingest)
    s = sp.add_parser("untagged"); s.set_defaults(f=cmd_untagged)
    s = sp.add_parser("tag"); s.add_argument("ids", nargs="+"); s.add_argument("--tags", default="")
    s.add_argument("--add", action="store_true", help="add to existing tags instead of replacing")
    for f in FLAGS:
        s.add_argument(f"--{f}", action="store_true")
    s.add_argument("--note"); s.set_defaults(f=cmd_tag)
    s = sp.add_parser("plan"); s.add_argument("--start"); s.add_argument("--days", type=int, default=30); s.set_defaults(f=cmd_plan)
    s = sp.add_parser("render"); s.add_argument("--date"); s.add_argument("--since"); s.set_defaults(f=cmd_render)
    s = sp.add_parser("review"); s.set_defaults(f=cmd_review)
    s = sp.add_parser("status"); s.set_defaults(f=cmd_status)
    s = sp.add_parser("check"); s.set_defaults(f=cmd_check)
    a = p.parse_args()
    paths.ensure()
    a.f(a)


if __name__ == "__main__":
    main()
