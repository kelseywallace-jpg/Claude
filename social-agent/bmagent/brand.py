"""Brand facts, voice rules, colors and tag vocabulary for Brown Mountain Beach Resort.

Every claim a post makes must come from FACTS below. If something is not here,
ask Kelsey before putting it in a post.
"""

NAME = "Brown Mountain Beach Resort"
TAGLINE = "Where adventure meets romance"
HANDLE = "@brownmountainbeach"

# Confirmed by Kelsey (Dec 2026) unless marked otherwise.
FACTS = {
    "location": "On Wilson Creek near Pisgah National Forest, Western North Carolina",
    "drive": "1 hour 30 minutes from Charlotte, 1 hour 15 minutes from Asheville",
    "multiday": "Weddings are multiple days, not one rushed day (Thursday to Sunday or Monday to Wednesday packages)",
    "setup_team": "On day one a whole team helps you organize, puts up your stuff and gets to work for you",
    "honeymoon": "The honeymoon cottage is comped",
    "sleeps": "85 people sleep on site",
    "farm": "There is a farm. At check in you get animal feed and can go see the animals and walk around",
    "gear": "Tubes, kayaks, canoes and stand up paddleboards are all included",
    "team": "The wedding team, cleanup and bartenders are included",
    "farewell": "Farewell breakfast on the last day is included for everyone staying on site",
    "yurts": "Riverfront yurts, each with its own hot tub",
    "bonfires": "Bonfires on the beach",
    "wifi": "WiFi only around the Rock Pavilion, not in the cabins or yurts",
    "christmas": "December weddings feel like Christmas and a wedding together: four days on site, like a holiday vacation",
    # Time sensitive. Kelsey said this on 2026-12-14. Check with her before reusing.
    "smores": "Stays come with s'mores (Kelsey, Dec 14, 2026).",
    "winter_weeknights": "As of Dec 14, 2026: weeknights are 30% off and weekends 15% off through Jan 31, 2027 (15% weeknight discount plus a 15% winter deal). Expires; check before reusing.",
    "dec2027_open": "As of Dec 14, 2026: 2 weekends still available in December 2027",
}

# Voice rules. The checker in voice.py enforces the mechanical ones.
VOICE = [
    "Sound like Kelsey: warm, excited, real. Talk like a person, not an ad.",
    "No em dashes or en dashes. Use a period or a comma.",
    "Nothing over the top that a human would never say.",
    "Short lines on screen. One idea per line.",
    "Name what couples expect, then show what they don't think about (the 1M reel formula).",
    "Only claim things listed in FACTS.",
]

BANNED_PHRASES = [
    "nestled", "unforgettable", "elevate", "dream come true", "magical experience",
    "breathtaking", "tapestry", "unparalleled", "seamless", "curated", "bespoke",
    "look no further", "embark", "picture-perfect", "say goodbye to",
]

# Every post ends by telling people exactly what to do next to lock in dates.
# Instagram captions cannot hold clickable links, so point to the website by name
# and say which button to press. Checked against brownmountainbeach.com Dec 14, 2026.
WEBSITE = "brownmountainbeach.com"
NEXT_STEPS = {
    "wedding": {
        "title": "Is your date still open?",
        "body": "Pricing and open dates at brownmountainbeach.com",
        "caption": "Want to see pricing and if your date is open? Go to brownmountainbeach.com and click Weddings. Our wedding guide with pricing and everything that's included is right there, and Availability shows which dates are still open.",
    },
    "stay": {
        "title": "Come stay on the creek",
        "body": "See open dates and book at brownmountainbeach.com",
        "caption": "To see open dates and book your stay, go to brownmountainbeach.com and click Book Your Stay Now.",
    },
}
DEFAULT_NEXT_STEP = "wedding"

# Instagram now says 3 to 5 hashtags work best. Core plus up to two per post.
CORE_HASHTAGS = ["#brownmountainbeach", "#ncwedding", "#adventurewedding"]

COLORS = {
    "cream": (246, 241, 231),
    "creek": (31, 59, 54),
    "gold": (240, 168, 48),
    "ink": (28, 30, 29),
    "white": (255, 255, 255),
}

# What Claude tags each photo or clip with after looking at the contact sheets.
TAGS = {
    # water and adventure
    "creek": "Wilson Creek itself, water, rocks, river views",
    "tubing": "people on tubes or floats",
    "kayak": "kayaks",
    "canoe": "canoes",
    "paddleboard": "stand up paddleboards",
    "swimming": "swimming hole, jumping in, swimming",
    "beach": "the sandy beach area",
    "hiking": "trails, woods, walking in the forest",
    # stays
    "yurt": "riverfront yurts",
    "hot_tub": "hot tubs",
    "cottage": "cottages and cabins",
    "honeymoon_cottage": "the honeymoon cottage specifically",
    "arrival": "cars pulling in, unloading, check in, welcome",
    # farm
    "farm": "the farm, barn, fences, pastures",
    "animals": "farm animals",
    "feeding": "people feeding the animals",
    # wedding
    "setup": "team setting up chairs, decor, tables, lights",
    "decor": "decor and detail shots",
    "ceremony": "the ceremony",
    "reception": "reception, dinner, tables",
    "bar": "bar, bartenders, drinks",
    "toast": "toasts and speeches",
    "dancing": "dancing",
    "getting_ready": "getting ready",
    "couple": "the couple together",
    "group": "friends and family together, groups",
    "kids": "kids playing",
    "dogs": "dogs",
    "bonfire": "bonfires and fire pits",
    "night": "night shots, string lights, stars",
    "breakfast": "breakfast, coffee, brunch, farewell breakfast",
    "fireplace": "fireplaces and cozy indoor fires",
    "snow": "snow on the ground or falling",
    "food": "food and drinks",
    "cleanup": "team cleaning up or breaking down",
    "staff": "the Brown Mountain team at work",
    # feeling and scenery
    "scenery": "mountains, trees, landscape, wide views",
    "sunset": "golden hour and sunsets",
    "fog": "fog and misty mornings",
    "aerial": "drone or overhead shots",
    "calm": "slow, quiet, peaceful moment (good for unplug posts)",
    "joy": "big laughs, hugs, high energy (good for hooks)",
    "candid": "real unposed moments",
}

# Flags Claude can add alongside tags.
FLAGS = {
    "hero": "a scroll stopping shot, use first or last",
    "skip": "do not use (screenshot, blurry, private, pocket video, bad framing)",
    "faces": "identifiable guests up close (only post if you have permission)",
}
