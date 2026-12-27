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
    "arrival": "When guests pull up, our team helps them unload, then they are off with their people: grill out, play volleyball, swim, sit by the fire (Kelsey, Dec 27, 2026). Never say their people are already there waiting",
    "setup_team": "On day one a whole team helps you organize, puts up your stuff and gets to work for you",
    "honeymoon": "The honeymoon cottage is comped",
    "sleeps": "85 people sleep on site",
    "lodging": "Kelsey (Dec 18, 2026): 10 cabins and 10 yurts on site, sleeping up to 85",
    "yurt_sizes": "Kelsey (Dec 18, 2026): yurts sleep 2 to 8 people, depending on the size you choose",
    "grounds_map": "Kelsey (Dec 18, 2026): people can DM her for a map of the grounds to see the whole layout. She chose to send the map with the pricing breakdown: '2027 Map of Property.pdf' (Google Drive, in each couple's Resources folder). Prices go in DMs only, never in a public post.",
    "farm": "There is a farm. At check in you get animal feed and can go see the animals and walk around",
    "gear": "Tubes, kayaks, canoes and stand up paddleboards are all included",
    "team": "The wedding team, cleanup and bartenders are included",
    "farewell": "Farewell breakfast on the last day is included for everyone staying on site",
    "yurts": "Riverfront yurts, each with its own hot tub",
    "bonfires": "Bonfires on the beach",
    "wifi": "WiFi only around the Rock Pavilion, not in the cabins or yurts",
    "christmas": "December weddings feel like Christmas and a wedding together: four days on site, like a holiday vacation",
    "december_feel": "Kelsey (Dec 18, 2026): December on the creek gives a cozy Christmas feel without it being too cold. Say it her way; never state temperatures.",
    "photo_credit_ajawhite": "Jack & Kelsie's Dec 5, 2026 wedding photos are by @ajawhitephotography. Credit them on every post that uses them. Kelsey cleared the couple, their guests' kids and the L.L.Bean Bootmobile for posting (Dec 18, 2026).",
    # Time sensitive. Kelsey said this on 2026-12-14. Check with her before reusing.
    "smores": "Stays come with s'mores (Kelsey, Dec 14, 2026).",
    "cafe": "Opening this winter (2026-27, exact date not given yet): the new Resort Cafe, inside the resort, open 8:30am to 5pm, serving heartier meals. It does breakfast delivery, so guests can have breakfast without leaving their yurt. It makes a torched s'mores drink (Kelsey, Dec 15, 2026).",
    "picnic_basket": "Opening this winter alongside the Resort Cafe: The Picnic Basket. It is the resort check-in and a resting place for lovers of nature, first daters, adventurers, mountain hikers and kayakers, with grab and go food (Kelsey, Dec 15, 2026). Not yet confirmed: opening date, its hours, whether non-guests can stop in, and whether breakfast delivery reaches cottages too. Ask Kelsey before claiming any of these.",
    "winter_weeknights": "As of Dec 14, 2026: weeknights are 30% off and weekends 15% off through Jan 31, 2027 (15% weeknight discount plus a 15% winter deal). Expires; check before reusing.",
    "dec2027_open": "As of Dec 14, 2026: 2 weekends still available in December 2027",
}

# Voice rules. The checker in voice.py enforces the mechanical ones.
# Sources, read these before writing anything new (Kelsey's Google Drive):
#   "brownmountainbrain.md"        id 1cI7FFIc-ayYaxdBEM2ZUZHL_rrcxtoXaz1v0dTjMSEQ  (section 2, How we sound)
#   "2028 BMBR Wedding Guide.pdf"  in Venue Operations, id 1Ilo1t-6hois83O2lQtNZ2Edwlz90wrLh
#   "The Art of Hospitality.mp4"   id 1RkcjQ5iCW6gbVERku3O7S_9lIHbsz0Ku (transcript via Drive). Kelsey speaks
#                                  all of it except the short "my name is Leah" staff intro.
#   brownmountainbeach.com/who-we-are/ (her own writing and the "our why" video)
# Anything from 2026 (guide, prices, video) is obsolete. Do not use it.
VOICE = [
    "Write as Kelsey, first person, a person and not a business. She invites you to sit down before she sells anything.",
    "Sell the creek first: unplugging, being in nature, simply being together for several days. Feelings before facts.",
    "The why: life is hard, people are worn out, and they come to the creek to heal, unplug and reconnect with their people. "
    "Disconnect to reconnect. Hospitality with heart. People are never just a number here.",
    "Her real lines, use them: 'There's something about being completely unplugged, immersed in nature, and simply being together.' "
    "'Come in, set your things down, and let the creek do the rest.' 'It's a unique concept, I know!' "
    "'8 rushed hours, packed with stress and a blur of hellos and goodbyes.' 'Find your people and love them hard.' "
    "'Joy is in the details.' 'the farm with the sweetest animals' 'slow mornings with coffee and a walk to the farm' "
    "'late nights at the fire with s'mores' 'Hey! It's Kelsey, the one behind the screen.' 'this is why we do what we do here on the creek' 'don't worry' 'of course' 'y'all' 'See you on the Creek!'",
    "She writes the way she talks. Sentences can run into each other. Start with And, But, So, Now. Y'all is on brand.",
    "Warm and specific beats polished and general. If you would not say it out loud on the phone, do not type it.",
    "Never type a price in a post. Paint the weekend, the website carries the money.",
    "Never treat the weekday package as the budget option. It is the exact same thing, and weekdays tend to be intimate and so special.",
    "Never promise cell service. We do not have it and we are proud of it.",
    "No ad slogans, no 'Because X. Because Y.' lists, nothing that sounds like a brand deck.",
    "No em dashes or en dashes. Exclamation points are welcome, just do not stack them.",
    "Her family's story is part of Brown Mountain (Kelsey, Dec 15, 2026). Tell it in her words: the family came to the creek "
    "for rejuvenation, unplugging and a different sort of life, found healing there, and are the caretakers of this place. "
    "Use only what she has published on the Who We Are page or said directly. Ask her before sharing anything about her children.",
    "Only claim things listed in FACTS or the Brain. If it is not there, ask Kelsey.",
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
        "title": "Come see us on the creek",
        "body": "Open dates, pricing and tours at brownmountainbeach.com",
        "caption": "Want to see it for yourself? Go to brownmountainbeach.com and click Weddings. Open dates, pricing and tours are all right there (and don't worry, we can make the tour virtual too). Either way, I'll see you on the Creek!",
    },
    "stay": {
        "title": "Come stay on the creek",
        "body": "See open dates and book at brownmountainbeach.com",
        "caption": "To see open dates and book, go to brownmountainbeach.com and click Book Your Stay Now. I'll see you on the Creek!",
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
    "faces": "identifiable guests up close. Kelsey (Dec 18, 2026): assume everyone she films is OK being posted; guests know she is shooting",
}
