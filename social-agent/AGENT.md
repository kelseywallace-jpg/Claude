# Playbook for Claude: running the Brown Mountain social agent

Kelsey drops raw footage. You turn it into one finished post a day. Follow these
steps in order every time. Brand facts and voice rules are in `bmagent/brand.py`.

## 1. Ingest

```
cd social-agent
python3 agent.py ingest "<folder Kelsey gave you>"
```

This probes every photo and video, splits long videos into separate shots,
scores sharpness, light and shake, drops burst duplicates and screenshots, and
writes contact sheets of everything not yet tagged to `work/sheets/`.

## 2. Tag (this is your job, not a script's)

Open every sheet in `work/sheets/` with the Read tool and look at it. For each id:

```
python3 agent.py tag <id> [<id> ...] --tags creek,tubing,joy [--hero] [--faces] [--skip] [--note "..."]
```

- Tags must come from `TAGS` in `bmagent/brand.py`. Only tag what you can see.
  A scene that says "Kayaks" only gets footage tagged `kayak`, so a wrong tag
  puts a false claim on screen.
- `--hero` for scroll stoppers (big laughs, the canoe at dusk, aerials).
- `--faces` when guests are identifiable up close. The post gets a reminder to
  get permission.
- `--skip` for screenshots, pocket video, blurry, dark, title cards, anything
  private (receipts, paperwork, kids in swimsuits up close, someone's car tag).
- Add `calm` to slow quiet shots and `joy` to high energy ones. The unplug
  reels depend on `calm`.
- Run `python3 agent.py untagged` until it says 0.

## 3. Plan

```
python3 agent.py plan --start YYYY-MM-DD --days 30
```

Weekly rhythm: reel, carousel, reel, combo, reel, carousel, reel (by weekday).
The planner never reuses a photo or clip within 10 days or a template within
14, and it never fills a specific scene with a stand in. Days it cannot fill
honestly are marked NEEDS MORE FOOTAGE, and it prints a shot list. Pass that
shot list to Kelsey in plain words ("Grab 10 seconds of someone floating past
on a tube").

`work/plan.json` is editable. You can change on screen text or a caption there
before rendering. Run `python3 agent.py check` after editing templates.

## 4. Render and review

```
python3 agent.py render --since YYYY-MM-DD
```

Each day lands in `out/<date>_<template>/`: `reel.mp4` + `cover.jpg`, or
`slides/01.jpg ...` (combos mix `.mp4` and `.jpg` slides), plus `caption.txt`
and `post.json`. `out/index.html` shows the whole calendar.

Before you hand anything over, look at it: pull a frame strip with
`ffmpeg -i reel.mp4 -vf "fps=1/1.5,scale=216:384,tile=8x2" -frames:v 1 strip.jpg`
and Read it. Check that every scene matches its words, nothing is cropped off
a face, and text is readable.

## 5. Report to Kelsey

Tell her straight: how many days are ready, which ones need her eyes (the
`checks` in `post.json`), and the short shot list. Do not oversell.

## Voice rules (non negotiable)

- No em dashes or en dashes. Ever. `voice.py` swaps any that slip in.
- Warm, excited, real. Things a person would actually say. No "nestled",
  "unforgettable", "breathtaking" and the rest of `BANNED_PHRASES`.
- Only claim what is in `FACTS`. New fact? Ask Kelsey first, then add it.
- The formula that got 1M views: name what couples expect, then show what they
  don't think about.

## What this does not do (be honest about it)

- It does not post. Instagram only accepts automated posts through the Meta
  API with media at a public URL. Kelsey schedules in Meta Business Suite,
  which also lets her add music.
- It does not add music. Business accounts can only use Instagram's
  commercial sound library, and that is chosen in the app.

## After Kelsey posts something

Add it to `work/plan.json` as a day with `"status": "posted"` and its clip ids in
`slots`, so the planner treats those clips as recently used and does not rerun them.

## Every post tells people what to do next

Every post ends with a next step, so viewers know how to lock in dates. The
renderer adds it on its own: a cream end card on reels (3 seconds), a last
slide on carousels and combos, and a line above the hashtags in the caption.
The wording lives in `NEXT_STEPS` in `bmagent/brand.py`:

- `wedding` (the default): click Weddings on brownmountainbeach.com. That page is
  the wedding guide (pricing and what's included), and Availability shows open dates.
- `stay`: Book Your Stay Now on brownmountainbeach.com.

A template that sells a stay instead of a wedding sets `"next_step": "stay"`.
`agent.py check` fails if a template names a next step that does not exist.
Instagram captions cannot hold links, so always name the website and the button.

## Sound like Kelsey (read before writing anything)

Kelsey said generic copy is "too AI. Not personal. Not telling our story." Before
writing captions or on-screen text, read the sources listed at the top of
`VOICE` in `bmagent/brand.py`: the Brown Mountain Brain (section 2, How we sound),
the 2028 wedding guide in Venue Operations, The Art of Hospitality transcript and
her Who We Are page. Anything from 2026 is obsolete; never use it.

Write as Kelsey, first person. Sell the creek and the feeling first, then the
practical bits, then the next step. Use her real lines. Never type a price.
