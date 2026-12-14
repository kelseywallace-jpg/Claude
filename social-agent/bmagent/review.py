"""One page to look over every rendered post, copy captions, and spot checks."""

import html
import json

from . import paths
from .render import folder_for

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f6f1e7,#121816);--card:light-dark(#fff,#1b2421);--ink:light-dark(#1f3b36,#eef2ef);--soft:light-dark(#5b6b66,#a9b6b1);--gold:#f0a830}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:24px 16px 80px}h1{font:600 30px/1.1 Georgia,serif;margin:0 0 4px}
.sub{color:var(--soft);margin:0 0 24px}.day{background:var(--card);border-radius:16px;padding:18px;margin:0 0 18px}
.top{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:baseline}.date{font-weight:700}.kind{background:var(--gold);color:#2a1a00;border-radius:999px;padding:1px 10px;font-size:14px;font-weight:700}
.name{font:600 20px Georgia,serif}.why{color:var(--soft);font-size:14px;margin:4px 0 12px}
.media{display:flex;gap:10px;overflow-x:auto;padding-bottom:6px}.media img,.media video{height:340px;border-radius:10px;flex:none;background:#000}
pre{white-space:pre-wrap;font:15px/1.5 system-ui,sans-serif;background:light-dark(#eef4f2,#0f2420);border-radius:10px;padding:12px;margin:12px 0 8px}
button{font:600 15px system-ui;min-height:40px;padding:6px 16px;border-radius:999px;border:2px solid var(--ink);background:transparent;color:var(--ink);cursor:pointer}
.checks{color:#b3541e;font-size:14px;margin:8px 0 0;padding-left:18px}.empty{color:var(--soft)}
"""


def build():
    plan = paths.load_json(paths.PLAN, {"days": []})
    rows = []
    for d in plan["days"]:
        f = folder_for(d)
        if d.get("status") != "planned" or not f.exists():
            rows.append(f'<section class="day"><div class="top"><span class="date">{d["date"]}</span>'
                        f'<span class="empty">Not enough footage for this day yet.</span></div></section>')
            continue
        rel = f.name
        media = []
        if (f / "reel.mp4").exists():
            media.append(f'<video src="{rel}/reel.mp4" poster="{rel}/cover.jpg" controls playsinline preload="none"></video>')
        for s in sorted((f / "slides").glob("*")) if (f / "slides").exists() else []:
            if s.suffix == ".mp4":
                media.append(f'<video src="{rel}/slides/{s.name}" controls playsinline muted loop preload="metadata"></video>')
            else:
                media.append(f'<img src="{rel}/slides/{s.name}" alt="Slide {s.stem}" loading="lazy">')
        post = json.loads((f / "post.json").read_text())
        checks = post.get("checks", []) + [post.get("audio_note", "")]
        rows.append(f"""<section class="day"><div class="top"><span class="date">{d['date']}</span>
<span class="kind">{d['kind']}</span><span class="name">{html.escape(d['name'])}</span></div>
<p class="why">{html.escape(d.get('why', ''))}</p><div class="media">{''.join(media)}</div>
<pre>{html.escape(d['caption'])}</pre><button onclick="navigator.clipboard.writeText(this.previousElementSibling.textContent);this.textContent='Copied'">Copy caption</button>
<ul class="checks">{''.join(f'<li>{html.escape(c)}</li>' for c in checks if c)}</ul></section>""")
    shot = plan.get("shotlist") or []
    shot_html = f'<p class="sub">Footage that would unlock more posts: {html.escape(", ".join(shot))}</p>' if shot else ""
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brown Mountain posts</title><style>{CSS}</style></head><body><main>
<h1>Brown Mountain posting calendar</h1><p class="sub">One post a day. Watch it, copy the caption, add a song in Instagram, schedule it.</p>{shot_html}
{''.join(rows)}</main></body></html>"""
    out = paths.OUT / "index.html"
    out.write_text(page)
    return out
