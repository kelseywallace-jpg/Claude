"""Post templates: reels, carousels and combos (mixed video and photo carousels).

Each scene or slide lists the tags it wants, best match first. The planner fills
each one with the best unused photo or clip from the camera roll.

Scene tuple: (on screen text, [tags], seconds)
Slide dict for carousels and combos:
    {"style": "photo" | "video" | "card" | "list", "text": str, "tags": [...],
     "body": str (card), "items": [...] (list), "dur": seconds (video)}

Copy rules live in brand.py. No em dashes. Only claims from brand.FACTS.
"""

R, C, X = "reel", "carousel", "combo"

TEMPLATES = [
    # ------------------------------------------------------------------ REELS
    {"id": "after", "kind": R, "pillar": "multiday", "name": "But what about the after?",
     "why": "Beat for beat copy of the 1M view reel structure.",
     "scenes": [
         ("Your ceremony will be magical", ["ceremony"], 2.4),
         ("But what about the after?", ["couple", "canoe"], 2.6),
         ("The in between", ["tubing", "group"], 2.2),
         ("The night time", ["bonfire", "night"], 2.4),
         ("The day before", ["group", "creek"], 2.2),
         ("Because it's not just the ceremony that makes the memories.", ["tubing", "creek"], 3.4),
     ],
     "caption": "The wedding is not just the walk down the aisle. It's the day before, the in between, the late nights by the fire, and the people who were there for all of it.\n\nSend this to the person you're marrying.",
     "tags": ["#weddingweekend", "#mountainwedding"]},

    {"id": "dayone", "kind": R, "pillar": "stressfree", "name": "Day one of your wedding weekend",
     "why": "Shows the setup team, which no other venue post talks about.",
     "scenes": [
         ("Day one of your wedding weekend", ["arrival", "scenery"], 2.4),
         ("Y'all pull in", ["arrival", "group"], 2.0),
         ("Our team helps you get organized", ["setup", "staff"], 2.4),
         ("and puts up all your stuff", ["setup", "decor"], 2.4),
         ("while you're in the river", ["tubing", "creek"], 2.4),
         ("or in the hot tub", ["hot_tub", "yurt"], 2.4),
         ("That's how day one should feel.", ["couple", "calm"], 3.0),
     ],
     "caption": "Day one is not supposed to be you hanging string lights and stressing over chairs. You pull in, our team helps you get organized and gets to work for you, and you go get in the river.\n\nThis is how a wedding weekend should start.",
     "tags": ["#weddingplanning", "#weddingweekend"]},

    {"id": "included", "kind": R, "pillar": "included", "name": "Wait, that's included?",
     "why": "Fast cuts. Answers the questions couples DM about.",
     "scenes": [
         ("Things couples ask us: is that extra?", ["joy", "group"], 2.6),
         ("Tubes? Included.", ["tubing"], 1.5),
         ("Kayaks? Included.", ["kayak"], 1.5),
         ("Canoes? Included.", ["canoe"], 1.5),
         ("Paddleboards? Included.", ["paddleboard"], 1.5),
         ("Bartenders? Included.", ["bar"], 1.5),
         ("Cleanup? Included.", ["cleanup", "staff", "reception"], 1.5),
         ("Farewell breakfast? Included.", ["breakfast"], 1.6),
         ("Honeymoon cottage? On us.", ["honeymoon_cottage", "cottage", "couple"], 2.8),
     ],
     "caption": "We get these questions every week, so here you go. Tubes, kayaks, canoes and paddleboards are included. So are your bartenders, your cleanup team and a farewell breakfast for everyone staying on site. And the honeymoon cottage? That one is on us.\n\nSave this for when you start comparing venues.",
     "tags": ["#weddingvenue", "#weddingbudget"]},

    {"id": "slow", "kind": R, "pillar": "unplug", "name": "Time slows down", "audio": "natural", "slow": True,
     "why": "Quiet, slow motion, creek sounds. The feeling, not the features.",
     "scenes": [
         ("POV: you haven't checked your phone in three days", ["calm", "creek"], 3.2),
         ("No inbox. No traffic. No rush.", ["creek", "scenery"], 2.6),
         ("Just the sound of the creek", ["creek", "calm"], 2.8),
         ("and the people you love most", ["group", "candid"], 3.0),
         ("This is what it feels like when time slows down.", ["couple", "sunset"], 3.4),
     ],
     "caption": "There's no WiFi in the cabins and nobody misses it. Days on the creek, no rush, and every person you love in one place.\n\nThis is what being present at your own wedding looks like.",
     "tags": ["#unplugged", "#slowliving"]},

    {"id": "farm", "kind": R, "pillar": "farm", "name": "Checking in at Brown Mountain",
     "why": "Playful and different. Nobody expects a farm at a wedding venue.",
     "scenes": [
         ("Checking in at most venues:", ["arrival", "scenery"], 2.4),
         ("Here's your key.", ["cottage", "yurt"], 2.0),
         ("Checking in at Brown Mountain:", ["arrival", "farm"], 2.4),
         ("Here's your key. And your animal feed.", ["feeding", "animals"], 2.8),
         ("Go say hi to the farm crew", ["animals", "farm"], 2.6),
         ("Then the river is all yours", ["tubing", "creek"], 3.0),
     ],
     "caption": "When you check in, you get your key and a bag of animal feed. Go say hi to the animals, walk around the farm, then head down to the river. Not a bad way to start a wedding weekend.",
     "tags": ["#farmlife", "#weddingweekend"]},

    {"id": "stress", "kind": R, "pillar": "stressfree", "name": "The day before your wedding",
     "why": "Pivot formula aimed at the stress every couple is dreading.",
     "scenes": [
         ("Most couples spend the day before their wedding", ["scenery", "decor"], 2.6),
         ("setting up chairs", ["setup"], 1.8),
         ("hauling decor", ["setup", "decor"], 1.8),
         ("worrying about cleanup", ["reception", "cleanup"], 2.0),
         ("Ours spend it here.", ["tubing", "creek", "hot_tub"], 2.6),
         ("Our team handles setup, the bar and cleanup.", ["staff", "bar", "setup"], 2.8),
         ("You just get to be there.", ["couple", "calm"], 3.0),
     ],
     "caption": "Setup, bartenders and cleanup are all included, so the day before your wedding can actually be fun. Float the river. Sit in the hot tub. Hang out with the people who came for you.",
     "tags": ["#stressfreewedding", "#weddingplanning"]},

    {"id": "stay85", "kind": R, "pillar": "stay", "name": "Everyone in one place",
     "why": "85 sleep on site is a big deal. Lead with the feeling.",
     "scenes": [
         ("What if everyone you love stayed in one place?", ["group", "aerial"], 3.0),
         ("85 people sleep on site", ["cottage", "yurt", "aerial"], 2.6),
         ("Riverfront yurts with their own hot tubs", ["yurt", "hot_tub"], 2.8),
         ("Cottages right on the creek", ["cottage", "creek"], 2.4),
         ("No shuttles. Nobody leaving early.", ["night", "bonfire"], 2.6),
         ("Just your people, all weekend long.", ["group", "joy"], 3.0),
     ],
     "caption": "We sleep 85 people on site, so your people wake up together, spend the day on the creek together and end the night around the fire together. Nobody has to catch a shuttle back to a hotel.",
     "tags": ["#weddingweekend", "#ncwedding"]},

    {"id": "honeymoon", "kind": R, "pillar": "honeymoon", "name": "Your honeymoon starts here",
     "why": "Romance side of the brand. The comped cottage is a real differentiator.",
     "scenes": [
         ("Your honeymoon starts before the wedding is even over", ["couple", "sunset"], 3.0),
         ("The honeymoon cottage is on us", ["honeymoon_cottage", "couple"], 2.8),
         ("Right here on the creek", ["creek", "scenery"], 2.4),
         ("Wake up married", ["breakfast", "fog", "cottage"], 2.4),
         ("and take your time.", ["couple", "calm"], 3.0),
     ],
     "caption": "Every couple gets the honeymoon cottage, on us. Wake up married, make some coffee and listen to the creek for a while. Nowhere to be.",
     "tags": ["#honeymoon", "#mountainwedding"]},

    {"id": "farewell", "kind": R, "pillar": "farewell", "name": "Nobody wants it to end",
     "why": "Emotional ending. Farewell breakfast is included for everyone on site.",
     "scenes": [
         ("Nobody ever wants the weekend to end", ["group", "candid"], 2.8),
         ("So we end it with breakfast", ["breakfast"], 2.4),
         ("for everyone staying on site", ["breakfast", "group"], 2.4),
         ("One more round of hugs", ["joy", "group"], 2.4),
         ("One more cup of coffee by the creek", ["breakfast", "creek"], 2.6),
         ("That's how a wedding should end.", ["couple", "scenery"], 3.0),
     ],
     "caption": "Our farewell breakfast is included for everyone staying on site. One more cup of coffee, one more round of hugs, and then everybody heads home already talking about it.",
     "tags": ["#weddingweekend", "#ncwedding"]},

    {"id": "guests", "kind": R, "pillar": "multiday", "name": "What your guests will remember",
     "why": "Same pivot formula told from the guest side. Shareable to friend groups.",
     "scenes": [
         ("Your guests are coming for the wedding", ["ceremony"], 2.4),
         ("But this is what they'll talk about", ["joy", "group"], 2.6),
         ("The river days", ["tubing", "creek"], 2.2),
         ("The bonfires", ["bonfire"], 2.2),
         ("The breakfast after", ["breakfast"], 2.2),
         ("That's what they'll remember.", ["group", "candid"], 3.0),
     ],
     "caption": "Your guests show up for the ceremony. They leave talking about the river days, the bonfires and the breakfast where nobody wanted to go home.",
     "tags": ["#weddingguest", "#weddingweekend"]},

    {"id": "engaged", "kind": R, "pillar": "multiday", "name": "You just got engaged",
     "why": "Engagement season hook. One of the best share rates this year.",
     "scenes": [
         ("You just got engaged...", ["couple", "joy"], 2.6),
         ("and everyone is already asking about the date", ["group"], 2.8),
         ("Before you book a venue for one rushed day", ["ceremony", "reception"], 2.8),
         ("Picture a whole weekend on the creek", ["creek", "tubing"], 2.6),
         ("Your people. Your pace.", ["group", "candid"], 2.4),
         ("More than a wedding. A memory.", ["couple", "sunset"], 3.0),
     ],
     "caption": "Congrats! Before you lock in a venue, picture a whole weekend on the creek with your favorite people. Days on the water, bonfires at night and time to actually soak it all in.\n\nSend this to your fiance.",
     "tags": ["#justengaged", "#engaged"]},

    {"id": "adventure", "kind": R, "pillar": "adventure", "name": "Your wedding weekend, but make it an adventure",
     "why": "Fast cuts of everything on site. Good with upbeat audio.",
     "scenes": [
         ("Your wedding weekend, but make it an adventure", ["joy", "tubing"], 2.8),
         ("Tubing", ["tubing"], 1.4),
         ("Kayaking", ["kayak"], 1.4),
         ("Canoeing", ["canoe"], 1.4),
         ("Paddleboarding", ["paddleboard"], 1.4),
         ("Swimming hole", ["swimming"], 1.4),
         ("Then you get married.", ["ceremony"], 2.6),
         ("Where adventure meets romance", ["couple", "sunset"], 3.0),
     ],
     "caption": "Tubing, kayaking, canoeing, paddleboarding, the swimming hole... and then you get married. All the gear is included, so your people can spend the whole weekend on the water.",
     "tags": ["#adventurouslove", "#riverlife"]},

    {"id": "timeline", "kind": R, "pillar": "multiday", "name": "What a multi day wedding looks like",
     "why": "Day by day walk through. Answers 'why multiple days?' (pinned post did 18.8K).",
     "scenes": [
         ("This is what a multi day wedding looks like", ["aerial", "scenery"], 2.8),
         ("Day 1: y'all arrive and our team sets up", ["arrival", "setup"], 2.8),
         ("Day 2: river day", ["tubing", "kayak", "creek"], 2.4),
         ("Day 3: you say I do", ["ceremony"], 2.6),
         ("Every night: fire on the beach", ["bonfire", "night"], 2.6),
         ("Last morning: breakfast with everyone", ["breakfast"], 2.6),
         ("More than a wedding. A memory.", ["couple", "sunset"], 3.0),
     ],
     "caption": "One day goes by way too fast. Our weddings are multiple days so you actually get time with the people who came for you. Day one our team sets up, then it's river days, bonfires on the beach, your ceremony, and a farewell breakfast before everyone heads home.",
     "tags": ["#multidaywedding", "#weddingweekend"]},

    {"id": "present", "kind": R, "pillar": "unplug", "name": "Most couples don't remember their wedding",
     "why": "Names a real fear (it all goes by in a blur) then shows the fix.",
     "scenes": [
         ("Most couples say their wedding went by in a blur", ["reception", "dancing"], 3.0),
         ("Ours get to slow down", ["calm", "creek"], 2.4),
         ("A morning on the river", ["canoe", "kayak", "paddleboard"], 2.4),
         ("An afternoon in the hot tub", ["hot_tub"], 2.4),
         ("A night by the fire", ["bonfire"], 2.4),
         ("Be present. Be real. Remember all of it.", ["couple", "candid"], 3.2),
     ],
     "caption": "A wedding goes by in a blur when it's all crammed into one day. Spread it out over a few days on the creek and you actually get to be there for it.",
     "tags": ["#bepresent", "#weddingweekend"]},

    {"id": "winter", "kind": R, "pillar": "seasons", "name": "Who says creek weddings are just for summer?",
     "why": "Winter footage. Names what people assume, then shows the cozy side.",
     "scenes": [
         ("Who says creek weddings are just for summer?", ["couple", "creek"], 3.4),
         ("Just the two of you on the rocks", ["couple", "creek"], 3.6),
         ("Vows by the water", ["ceremony"], 3.0),
         ("Then everybody comes inside to warm up", ["reception", "decor"], 3.2),
         ("Candles, greenery and a whole lot of twinkle lights", ["decor"], 3.2),
         ("A seat at the table for everyone you love", ["decor", "reception"], 3.0),
         ("Just married.", ["couple", "reception"], 3.6),
         ("A weekend no one wanted to end", ["night", "group"], 3.4),
     ],
     "caption": "Christmas and your wedding, all in one. You're here for four days with everyone you love, so it feels more like a holiday vacation than a wedding day. A quiet moment on the rocks, vows by the water, then everybody heads inside to warm up by candlelight.\n\nWould you get married here at Christmas?",
     "tags": ["#winterwedding", "#mountainwedding"]},

    {"id": "winter_weekend", "kind": R, "pillar": "seasons", "name": "A winter wedding weekend at Brown Mountain",
     "why": "The whole cozy weekend: mornings by the fire, the donkeys, the hot tub, then the wedding.",
     "scenes": [
         ("Who says creek weddings are just for summer?", ["couple", "creek"], 3.0),
         ("Slow mornings by the fire", ["fireplace"], 2.8),
         ("Coffee and nowhere to be", ["breakfast"], 2.2),
         ("Saying good morning to the donkeys", ["animals", "feeding"], 3.0),
         ("A hot tub looking right at the creek", ["hot_tub"], 3.0),
         ("Vows by the water", ["ceremony"], 3.0),
         ("Then everybody comes inside to warm up", ["reception", "decor"], 2.8),
         ("Candles, greenery and a whole lot of twinkle lights", ["decor"], 2.8),
         ("Just married.", ["couple", "reception"], 3.2),
         ("A weekend no one wanted to end", ["night", "group"], 3.2),
     ],
     "caption": "Christmas and your wedding, all in one. You're here for four days with everyone you love, so it feels more like a holiday vacation than a wedding day. Slow mornings by the fire, saying good morning to the donkeys, the hot tub looking out at the creek, then vows by the water and a warm room full of candlelight.\n\nWould you get married here at Christmas?",
     "tags": ["#christmaswedding", "#winterwedding"]},

    {"id": "winter_creek", "kind": R, "pillar": "stay", "next_step": "stay", "name": "What does winter look like at the creek?",
     "why": "Winter getaway for couples, framed as a gift from the family. Kelsey's own voice, then the offer.",
     "scenes": [
         ("What does winter look like at the creek?", ["animals", "snow"], 2.7),
         ("Maybe the holidays are hard this year", ["yurt"], 2.6),
         ("Maybe you just need a break", ["hot_tub"], 2.4),
         ("Or there's something big to celebrate", ["cottage"], 2.8),
         ("Coffee and nowhere to be", ["breakfast"], 1.7),
         ("Farm animal cuddles waiting for you", ["animals", "snow"], 1.7),
         ("(and don't worry, we supply the feed!)", ["animals", "snow"], 1.9),
         ("A little gift from our family to yours", ["cottage"], 2.3),
         ("I can't wait to see you on the creek", ["fireplace"], 1.9),
         ("Weeknights 30% off. Weekends 15% off.", ["fireplace"], 1.9),
     ],
     "caption": "What does winter look like at the creek? It's quiet. It's a fire going in your cabin, coffee with nowhere to be, and the hot tub with the creek right there.\n\nMaybe the holidays are hard this year. Maybe it's been a long year and you just need a break. Or maybe there's something big to celebrate. Whatever it is, our family wants to give you this. Time to snuggle up, unplug and just be together.\n\nAnd of course there are s'mores, and farm animal cuddles waiting for you (and don't worry, we supply the feed!)\n\nWeeknights are 30% off and weekends are 15% off through January 31. I can't wait to see you on the creek!",
     "tags": ["#couplesgetaway", "#wintergetaway", "#wncmountains"]},

    # -------------------------------------------------------------- CAROUSELS
    {"id": "c_included", "kind": C, "pillar": "included", "name": "Everything that's included",
     "why": "Save worthy list post. Saves tell Instagram it is valuable.",
     "slides": [
         {"style": "photo", "text": "Everything that comes with a Brown Mountain wedding weekend", "tags": ["aerial", "scenery", "creek"]},
         {"style": "photo", "text": "Tubes, kayaks, canoes and paddleboards", "tags": ["tubing", "kayak", "canoe", "paddleboard"]},
         {"style": "photo", "text": "A team that sets up for you on day one", "tags": ["setup", "staff", "decor"]},
         {"style": "photo", "text": "Your bartenders", "tags": ["bar", "reception"]},
         {"style": "photo", "text": "Cleanup, handled", "tags": ["staff", "cleanup", "reception"]},
         {"style": "photo", "text": "A honeymoon cottage, on us", "tags": ["honeymoon_cottage", "cottage", "couple"]},
         {"style": "photo", "text": "Farewell breakfast for everyone staying on site", "tags": ["breakfast"]},
         {"style": "card", "text": "Save this for when you start comparing venues.", "body": "Where adventure meets romance"},
     ],
     "caption": "Here's everything that comes with your wedding weekend at Brown Mountain. Save this one for when you start comparing venues.",
     "tags": ["#weddingvenue", "#weddingbudget"]},

    {"id": "c_days", "kind": C, "pillar": "multiday", "name": "Your wedding, day by day",
     "why": "Explainer. Makes the multi day idea concrete.",
     "slides": [
         {"style": "photo", "text": "Your wedding, day by day", "tags": ["aerial", "scenery", "couple"]},
         {"style": "photo", "text": "Day 1. Y'all roll in, grab your animal feed and our team gets to work setting up.", "tags": ["arrival", "feeding", "setup"]},
         {"style": "photo", "text": "Day 2. River day. Tubes, kayaks, canoes and paddleboards are all included.", "tags": ["tubing", "kayak", "canoe"]},
         {"style": "photo", "text": "Day 3. You say I do. The bar and cleanup are covered.", "tags": ["ceremony"]},
         {"style": "photo", "text": "Every night. Fire on the beach.", "tags": ["bonfire", "night"]},
         {"style": "photo", "text": "Last morning. Farewell breakfast with everyone.", "tags": ["breakfast"]},
         {"style": "card", "text": "Not one rushed day. A whole weekend.", "body": "Send this to the person you're marrying."},
     ],
     "caption": "This is what a wedding weekend looks like here. Not one rushed day, a few days on the creek with everyone you love.",
     "tags": ["#multidaywedding", "#weddingweekend"]},

    {"id": "c_wont", "kind": C, "pillar": "stressfree", "name": "Things you won't do the day before your wedding",
     "why": "Playful list. Relatable and shareable.",
     "slides": [
         {"style": "photo", "text": "Things you won't be doing the day before your wedding", "tags": ["calm", "creek", "scenery"]},
         {"style": "list", "text": "You won't be...", "items": ["Setting up chairs", "Hanging lights", "Hunting down a bartender", "Worrying about cleanup"]},
         {"style": "photo", "text": "You WILL be floating the river", "tags": ["tubing"]},
         {"style": "photo", "text": "and sitting in a hot tub", "tags": ["hot_tub"]},
         {"style": "photo", "text": "and feeding the farm animals", "tags": ["feeding", "animals"]},
         {"style": "photo", "text": "and hanging out with your people", "tags": ["group", "bonfire"]},
         {"style": "card", "text": "Our team handles the rest.", "body": "Setup, bartenders and cleanup are all included."},
     ],
     "caption": "Our team handles setup, the bar and cleanup, so the day before your wedding can be the fun part.",
     "tags": ["#stressfreewedding", "#weddingplanning"]},

    {"id": "c_why", "kind": C, "pillar": "multiday", "name": "Why we do weddings over four days (Kelsey's story)",
     "why": "Kelsey telling her own story: her family, the creek, healing, and why that became four day weddings.",
     "slides": [
         {"style": "photo", "text": "Hey y'all, it's Kelsey.", "tags": ["reception", "decor"]},
         {"style": "photo", "text": "My family came to this creek looking for a different sort of life.", "tags": ["reception", "decor"]},
         {"style": "photo", "text": "What we found was healing. Slow mornings, the sound of the creek, our people all around us.", "tags": ["decor", "group"]},
         {"style": "photo", "text": "Now I get to watch couples find that too, with everyone they love.", "tags": ["couple", "candid"]},
         {"style": "photo", "text": "That's why we don't do 8 rushed hours. We do four days.", "tags": ["reception", "decor"]},
         {"style": "card", "text": "Come in, set your things down, and let the creek do the rest.", "body": ""},
     ],
     "caption": "Hey y'all, it's Kelsey. Grab a cup of coffee with me for a second.\n\nMy family came to this creek looking for a different sort of life. No cell service, just the creek, slow mornings and late nights at the fire with s'mores. And somewhere in all of that, we found healing.\n\nNow I get to watch couples find that same thing with ALL the people they love. That's why our weddings aren't 8 rushed hours. They're four days of simply being together. Walks to the farm to see the sweetest animals, long talks by the fire, and our team taking care of the setup and cleanup so you get to actually be in it.\n\nIt's a unique concept, I know! But I promise you, it's worth it. We count it a true joy to share this slice of heaven with you.",
     "tags": ["#multidaywedding", "#weddingweekend"]},

    {"id": "c_present", "kind": C, "pillar": "unplug", "name": "How to actually be present at your wedding",
     "why": "Helpful advice post. Built for saves and shares.",
     "slides": [
         {"style": "photo", "text": "How to actually be present at your own wedding", "tags": ["couple", "calm"]},
         {"style": "list", "text": "Our best advice", "items": ["Spread it over a few days", "Let someone else set up", "Plan nothing the morning of", "Put your phone in a drawer", "Get in the river"]},
         {"style": "photo", "text": "Spread it over a few days", "tags": ["group", "creek"]},
         {"style": "photo", "text": "Let someone else set up", "tags": ["setup", "staff"]},
         {"style": "photo", "text": "Put your phone down. The creek is better.", "tags": ["creek", "calm"]},
         {"style": "card", "text": "Send this to someone planning a wedding.", "body": "Where adventure meets romance"},
     ],
     "caption": "Our honest advice for actually being there for your own wedding. Spread it out, hand off the setup, and get in the river.",
     "tags": ["#weddingtips", "#bepresent"]},

    {"id": "c_farm", "kind": C, "pillar": "farm", "name": "Meet the farm",
     "why": "Fun and unexpected. Great for kids and families on the guest list.",
     "slides": [
         {"style": "photo", "text": "Did you know there's a farm at Brown Mountain?", "tags": ["animals", "farm"]},
         {"style": "photo", "text": "When you check in, you get animal feed", "tags": ["feeding", "arrival"]},
         {"style": "photo", "text": "Go say hi to the animals", "tags": ["animals"]},
         {"style": "photo", "text": "Take a walk around the farm", "tags": ["farm", "scenery"]},
         {"style": "card", "text": "Then head down to the river.", "body": "Where adventure meets romance"},
     ],
     "caption": "Your wedding weekend comes with a farm. Grab your animal feed at check in and go say hi.",
     "tags": ["#farmlife", "#familywedding"]},

    {"id": "c_stay", "kind": C, "pillar": "stay", "name": "Where everyone sleeps",
     "why": "Answers the lodging question with real photos.",
     "slides": [
         {"style": "photo", "text": "Where does everyone sleep? Right here.", "tags": ["aerial", "cottage", "yurt"]},
         {"style": "photo", "text": "85 people sleep on site", "tags": ["cottage", "group"]},
         {"style": "photo", "text": "Riverfront yurts, each with its own hot tub", "tags": ["yurt", "hot_tub"]},
         {"style": "photo", "text": "Cottages on the creek", "tags": ["cottage", "creek"]},
         {"style": "photo", "text": "And the honeymoon cottage is on us", "tags": ["honeymoon_cottage", "couple"]},
         {"style": "card", "text": "No shuttles. No hotels. Just your people.", "body": "Where adventure meets romance"},
     ],
     "caption": "We sleep 85 on site between the riverfront yurts and the cottages, and the honeymoon cottage is on us.",
     "tags": ["#weddingweekend", "#ncwedding"]},

    {"id": "c_drive", "kind": C, "pillar": "destination", "name": "A destination wedding, no plane ticket",
     "why": "Charlotte is your top follower city.",
     "slides": [
         {"style": "photo", "text": "A destination wedding without the plane tickets", "tags": ["scenery", "aerial"]},
         {"style": "photo", "text": "1 hour 30 minutes from Charlotte", "tags": ["creek", "scenery"]},
         {"style": "photo", "text": "1 hour 15 minutes from Asheville", "tags": ["scenery", "fog"]},
         {"style": "photo", "text": "On Wilson Creek, right by Pisgah National Forest", "tags": ["creek", "hiking"]},
         {"style": "card", "text": "All the feels of a destination wedding.", "body": "Send this to your Charlotte friends."},
     ],
     "caption": "All the feels of a destination wedding, and nobody needs a plane ticket. We're 1 hour 30 minutes from Charlotte and 1 hour 15 minutes from Asheville.",
     "tags": ["#charlottewedding", "#ashevillewedding"]},

    # ---------------------------------------------------------- COMBOS (mixed)
    {"id": "x_weekend", "kind": X, "pillar": "multiday", "name": "A wedding weekend in 6 slides",
     "why": "Video hook on slide one, photos after. Carousels with video get replayed.",
     "slides": [
         {"style": "video", "text": "A wedding weekend in 6 slides", "tags": ["tubing", "joy", "creek"], "dur": 5},
         {"style": "photo", "text": "Day one, our team sets up", "tags": ["setup", "arrival"]},
         {"style": "photo", "text": "River day", "tags": ["tubing", "kayak", "canoe"]},
         {"style": "photo", "text": "The ceremony", "tags": ["ceremony"]},
         {"style": "video", "text": "The bonfire", "tags": ["bonfire", "night"], "dur": 4},
         {"style": "photo", "text": "Farewell breakfast", "tags": ["breakfast"]},
     ],
     "caption": "A whole wedding weekend on Wilson Creek, in six slides. Which day would you want to relive?",
     "tags": ["#weddingweekend", "#multidaywedding"]},

    {"id": "x_river", "kind": X, "pillar": "adventure", "name": "River day",
     "why": "Real footage of the gear in use.",
     "slides": [
         {"style": "video", "text": "River day at your wedding", "tags": ["tubing", "creek"], "dur": 5},
         {"style": "photo", "text": "Kayaks, included", "tags": ["kayak"]},
         {"style": "photo", "text": "Canoes, included", "tags": ["canoe"]},
         {"style": "photo", "text": "Paddleboards, included", "tags": ["paddleboard"]},
         {"style": "video", "text": "Bring a swimsuit. We have the rest.", "tags": ["swimming", "tubing", "joy"], "dur": 4},
     ],
     "caption": "Tubes, kayaks, canoes and paddleboards are all included, so river day is the easiest thing you'll plan all year.",
     "tags": ["#riverlife", "#adventurewedding"]},

    {"id": "x_real", "kind": X, "pillar": "unplug", "name": "Real moments, not posed ones",
     "why": "Candid footage from the camera roll is the point here.",
     "slides": [
         {"style": "video", "text": "Real moments, not posed ones", "tags": ["candid", "joy"], "dur": 5},
         {"style": "photo", "text": "", "tags": ["candid", "group"]},
         {"style": "photo", "text": "", "tags": ["candid", "couple"]},
         {"style": "video", "text": "", "tags": ["candid", "calm", "creek"], "dur": 4},
         {"style": "card", "text": "This is what happens when nobody's in a rush.", "body": "Where adventure meets romance"},
     ],
     "caption": "No shot list, no schedule, just people being together on the creek. This is our favorite kind of footage.",
     "tags": ["#bepresent", "#candidmoments"]},

    {"id": "x_checkin", "kind": X, "pillar": "farm", "name": "Check in to checkout",
     "why": "The full guest journey, farm to farewell breakfast.",
     "slides": [
         {"style": "video", "text": "Check in to checkout at Brown Mountain", "tags": ["arrival", "scenery"], "dur": 4},
         {"style": "photo", "text": "Grab your animal feed", "tags": ["feeding", "animals"]},
         {"style": "photo", "text": "Drop your bags", "tags": ["yurt", "cottage"]},
         {"style": "video", "text": "Get in the river", "tags": ["tubing", "creek"], "dur": 4},
         {"style": "photo", "text": "Get married", "tags": ["ceremony"]},
         {"style": "photo", "text": "Breakfast before you go", "tags": ["breakfast"]},
     ],
     "caption": "From the animal feed at check in to the farewell breakfast on the way out. This is the whole weekend.",
     "tags": ["#weddingweekend", "#farmlife"]},
    {"id": "x_story", "kind": X, "pillar": "multiday", "name": "Their wedding, start to finish",
     "why": "Walks one real wedding in order. Works with any single wedding's footage.",
     "slides": [
         {"style": "video", "text": "Their wedding at Brown Mountain, start to finish", "tags": ["couple", "creek"], "dur": 5},
         {"style": "video", "text": "Vows by the creek", "tags": ["ceremony"], "dur": 3},
         {"style": "video", "text": "The room", "tags": ["decor", "reception"], "dur": 4},
         {"style": "video", "text": "The entrance", "tags": ["reception", "joy"], "dur": 4},
         {"style": "video", "text": "The rest of the night", "tags": ["night", "candid", "group"], "dur": 4},
         {"style": "card", "text": "Which part would you want to relive?", "body": "Where adventure meets romance"},
     ],
     "caption": "One wedding, start to finish. A moment on the rocks, vows by the creek, and a room full of candlelight and the people they love.",
     "tags": ["#weddingday", "#winterwedding"]},
]

# Weekly rhythm. Reels reach new people (68K of last month's views came from
# reels, mostly non followers), carousels earn saves from followers.
WEEK = [R, C, R, X, R, C, R]

FALLBACK_TAGS = ["scenery", "candid", "couple", "calm", "joy", "group"]

# Mood tags. A scene that only asks for these can borrow any pretty shot.
# A scene that names a real thing (kayaks, the bar, the farm) only gets
# footage that actually shows it, so posts never show one thing and say another.
SOFT_TAGS = {"scenery", "calm", "joy", "candid", "group", "couple"}


def next_step_of(t):
    """Which call to action a template ends with: "wedding" unless it says otherwise."""
    from .brand import DEFAULT_NEXT_STEP
    return t.get("next_step", DEFAULT_NEXT_STEP)


def by_id(tid):
    for t in TEMPLATES:
        if t["id"] == tid:
            return t
    raise KeyError(tid)
