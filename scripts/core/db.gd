extends Node
## Static game data. Everything is a Dictionary keyed by String id.
##
## CLASSES[id]: id,name,blurb,desc,color,starter,icon,resource,resource_desc,hotbar[10],start_gear{slot:item_id},role
## ABILITIES[id]: id,name,desc,icon,cls,level,cast,gcd,cd,mp,range,radius,color,potency,... (see comments below)
## ITEMS[id]: id,name,desc,icon,slot("head".."feet","weapon","use","junk"),model,rarity(0-3),ilvl,classes[] (empty = all),
##            stats{power,vitality,crit,haste},price,dye:[Color,Color],keep_hair
## MONSTERS[id], NPCS[id], QUESTS[id], SHOPS[id]: see below.

const SLOTS := ["weapon", "head", "body", "hands", "legs", "feet"]
const RARITY_NAMES := ["Common", "Uncommon", "Rare", "Epic"]
const RARITY_COLORS := [Color("d9d3c3"), Color("7fc97a"), Color("5aa2ee"), Color("c07bf0")]

const RACES := {
	"akropolitan": {"id": "akropolitan", "name": "Akropolitan", "desc": "Humans of the cliff city. Invented the column, then never stopped talking about it.",
		"skin": ["f1c9a5", "d9a176", "b57a4e", "8a5534", "5c3722", "f6dcc6"], "bonus": {"crit": 2}, "bonus_text": "+2 Critical"},
	"marmoreal": {"id": "marmoreal", "name": "Marmoreal", "desc": "Statues that got bored of standing. Cracks are mended with gold and worn with pride.",
		"skin": ["f0ece2", "cfd4d8", "d9c2b4", "8fa39a", "5b5f6b", "e8d9b5"], "bonus": {"vitality": 3}, "bonus_text": "+3 Vitality"},
	"fennari": {"id": "fennari", "name": "Fennari", "desc": "Fox-eared hill folk. Excellent hearing, selective listening.",
		"skin": ["f3cfae", "e0a878", "c1845a", "95603f", "6b4530", "f7e2d2"], "bonus": {"haste": 2}, "bonus_text": "+2 Haste"},
	"cindral": {"id": "cindral", "name": "Cindral", "desc": "Horned folk of cooled lava. Warm people. Do not hug on a wooden bridge.",
		"skin": ["4a3b3f", "6a4a44", "3a3f4c", "7d5648", "8c8079", "2c2a30"], "bonus": {"power": 2}, "bonus_text": "+2 Power"},
}

const CLASSES := {
	"vagabond": {"id": "vagabond", "name": "Vagabond", "starter": true, "color": Color("c9a66b"), "icon": "class_vagabond", "role": "Melee - becomes Samurai at level 10",
		"blurb": "A stick, a road, and no fixed address.", "desc": "Chain staff strikes into combos and build Grit. At level 10 the road ends at a sword, and you become a Samurai.",
		"resource": "Grit", "resource_desc": "Built by finishing combos. Spent on Second Wind and Road Dust.",
		"hotbar": ["staff_crack", "low_sweep", "skull_knock", "sling_stone", "second_wind", "road_dust", "stubborn", "", "", "potion"],
		"start_gear": {"weapon": "staff_branch", "body": "ragged_body", "legs": "ragged_legs", "feet": "ragged_feet"}},
	"samurai": {"id": "samurai", "name": "Samurai", "starter": false, "color": Color("e4574b"), "icon": "class_samurai", "role": "Melee - burst",
		"blurb": "The road was the training.", "desc": "Three-cut combos build Focus. Spend it on Dawn Draw, a single perfect cut.",
		"resource": "Focus", "resource_desc": "Built by cuts and by Still Water. Dawn Draw spends 50.",
		"hotbar": ["first_cut", "crosswind", "falling_petal", "dawn_draw", "wide_moon", "crane_step", "still_water", "second_wind", "sling_stone", "potion"],
		"start_gear": {"weapon": "katana_iron", "head": "ronin_head", "body": "ronin_body", "hands": "ronin_hands", "legs": "ronin_legs", "feet": "ronin_feet"}},
	"crackhead": {"id": "crackhead", "name": "Crackhead", "starter": true, "color": Color("9be15d"), "icon": "class_crackhead", "role": "Melee - buffs with a price",
		"blurb": "Five substances. Zero plans.", "desc": "Every few levels you find a new alchemical substance with a new power. Each high ends in a comedown, and too much Tweak at once puts you on the floor.",
		"resource": "Tweak", "resource_desc": "Every substance adds Tweak. It fades slowly. Reach 100 and you crash: stunned for 4 seconds.",
		"hotbar": ["pipe_smack", "nail_encore", "flail", "glimmer_rock", "pigeon_scream", "zoomdust", "moonmilk", "rust_nectar", "god_pebble", "potion"],
		"start_gear": {"weapon": "pipe_glass", "body": "tweaker_body", "legs": "tweaker_legs", "feet": "tweaker_feet"}},
	"dancer": {"id": "dancer", "name": "Default Dancer", "starter": true, "color": Color("4fd6e8"), "icon": "class_dancer", "role": "Ranged - spell chains",
		"blurb": "Every move is a spell. Some are also a cry for help.", "desc": "Each dance casts a spell and adds a step. After three steps, Drop the Beat unleashes a finisher that depends on what you danced.",
		"resource": "Hype", "resource_desc": "Built by dancing. At level 10, Encore spends 100 for the final dance.",
		"hotbar": ["noodle_legs", "elbow_storm", "drop_the_beat", "moon_shuffle", "lobster_groove", "victory_lap", "stage_dive", "encore", "", "potion"],
		"start_gear": {"weapon": "boombox_small", "body": "hype_body", "legs": "hype_legs", "feet": "hype_feet"}},
	"wizard": {"id": "wizard", "name": "Shadow Wizard Money Gang Affiliate", "short": "Shadow Wizard", "starter": true, "color": Color("a06bff"), "icon": "class_wizard", "role": "Ranged - heavy caster",
		"blurb": "Loves casting spells. Provisional member.", "desc": "Dark Flame hits hard and burns through mana. Cold Cash brings it back. Swap between them and never stand in the fire you did not make.",
		"resource": "Clout", "resource_desc": "Built by casting. Midnight Bankruptcy spends all 100.",
		"hotbar": ["shadow_bolt", "dark_flame", "cold_cash", "overdraft_hex", "money_rain", "repo_step", "love_casting", "velvet_ward", "midnight_bankruptcy", "potion"],
		"start_gear": {"weapon": "wand_bone", "head": "shadow_head", "body": "shadow_body", "legs": "shadow_legs", "feet": "shadow_feet"}},
}

var ABILITIES := {}
var ITEMS := {}

## status id -> icon,name,good and modifiers: dmg, taken, speed, haste, dot, hot (fraction of max hp per second), stun, invuln, instant, after (status applied on expiry)
const STATUSES := {
	"stubborn": {"name": "Stubborn", "icon": "stubborn", "good": true, "taken": 0.6},
	"still_water": {"name": "Still Water", "icon": "still_water", "good": true, "taken": 0.3},
	"glimmer": {"name": "Glimmer", "icon": "glimmer_rock", "good": true, "haste": 0.3, "after": ["comedown", 6.0]},
	"zoom": {"name": "Zoomies", "icon": "zoomdust", "good": true, "speed": 1.45, "echo": 0.35, "after": ["comedown", 6.0]},
	"moonmilk": {"name": "Moonmilk", "icon": "moonmilk", "good": true, "hot": 0.04, "taken": 0.7, "after": ["comedown", 5.0]},
	"rust": {"name": "Rust Nectar", "icon": "rust_nectar", "good": true, "dmg": 1.6, "dot": 0.02, "after": ["comedown", 8.0]},
	"god": {"name": "Seeing God", "icon": "god_pebble", "good": true, "dmg": 1.8, "invuln": true, "haste": 0.3, "speed": 1.2, "after": ["big_comedown", 10.0]},
	"comedown": {"name": "Comedown", "icon": "comedown", "good": false, "dmg": 0.8, "speed": 0.85},
	"big_comedown": {"name": "Existential Dread", "icon": "comedown", "good": false, "dmg": 0.6, "speed": 0.75},
	"crashed": {"name": "Crashed", "icon": "crashed", "good": false, "stun": true},
	"slow": {"name": "Slowed", "icon": "slow", "good": false, "speed": 0.5},
	"stun": {"name": "Stunned", "icon": "stun", "good": false, "stun": true},
	"hex": {"name": "Overdraft", "icon": "overdraft_hex", "good": false, "dot_flat": true},
	"petals": {"name": "Open Wound", "icon": "falling_petal", "good": false, "dot_flat": true},
	"love": {"name": "Love Casting Spells", "icon": "love_casting", "good": true, "instant": true},
	"ward": {"name": "Velvet Ward", "icon": "velvet_ward", "good": true, "taken": 0.5},
	"hyped": {"name": "Hyped", "icon": "victory_lap", "good": true, "dmg": 1.15, "hot": 0.015},
	"enraged": {"name": "Enraged", "icon": "enraged", "good": true, "dmg": 1.35, "haste": 0.2},
	"mark": {"name": "Broke", "icon": "you_got_change", "good": false, "taken": 1.15},
}

const MONSTERS := {
	"grove_boar": {"id": "grove_boar", "name": "Grove Boar", "hp": 1.0, "dmg": 1.0, "speed": 4.6, "r": 0.6, "h": 1.0, "reach": 1.6, "aggro": 0.0,
		"special": {"name": "Olive Rush", "shape": "line", "size": 9.0, "width": 2.4, "cast": 1.8, "mult": 2.2, "cd": 11.0}, "drops": ["grove", "junk_tusk"]},
	"amphora_crab": {"id": "amphora_crab", "name": "Amphora Crab", "hp": 1.15, "dmg": 0.9, "speed": 3.4, "r": 0.6, "h": 1.0, "reach": 1.6, "aggro": 0.0,
		"special": {"name": "Uncork", "shape": "cone", "size": 6.0, "width": 90.0, "cast": 2.0, "mult": 2.0, "cd": 10.0}, "drops": ["hoplite", "junk_shard"]},
	"bronze_cicada": {"id": "bronze_cicada", "name": "Bronze Cicada", "hp": 0.85, "dmg": 1.0, "speed": 5.2, "r": 0.5, "h": 1.4, "reach": 2.0, "aggro": 9.0,
		"special": {"name": "Unbearable Noise", "shape": "circle", "size": 5.0, "cast": 2.2, "mult": 2.2, "cd": 12.0}, "drops": ["hoplite", "junk_wing"]},
	"frost_ram": {"id": "frost_ram", "name": "Frost Ram", "hp": 1.15, "dmg": 1.0, "speed": 5.0, "r": 0.8, "h": 1.5, "reach": 2.0, "aggro": 0.0,
		"special": {"name": "Right of Way", "shape": "line", "size": 12.0, "width": 3.0, "cast": 1.8, "mult": 2.4, "cd": 10.0}, "drops": ["frost", "junk_horn"]},
	"snow_harpy": {"id": "snow_harpy", "name": "Snow Harpy", "hp": 0.95, "dmg": 1.1, "speed": 5.4, "r": 0.7, "h": 1.8, "reach": 2.2, "aggro": 11.0,
		"special": {"name": "Cold Shoulder", "shape": "cone", "size": 8.0, "width": 100.0, "cast": 2.0, "mult": 2.2, "cd": 10.0}, "drops": ["frost", "junk_feather"]},
	"marble_sentinel": {"id": "marble_sentinel", "name": "Marble Sentinel", "hp": 1.5, "dmg": 1.25, "speed": 3.6, "r": 0.9, "h": 2.4, "reach": 2.6, "aggro": 10.0,
		"special": {"name": "Pose Dramatically", "shape": "circle", "size": 6.5, "cast": 2.6, "mult": 2.8, "cd": 12.0}, "drops": ["frost", "hoplite", "junk_marble"]},
	"kolossus": {"id": "kolossus", "name": "Kolossus, the Unfinished", "boss": true, "hp": 11.0, "dmg": 1.7, "speed": 3.8, "r": 2.2, "h": 7.0, "reach": 5.0, "aggro": 16.0,
		"special": {"name": "Load-Bearing Slam", "shape": "circle", "size": 10.0, "cast": 3.0, "mult": 2.3, "cd": 9.0}, "drops": ["kolossus"]},
}

const NPCS := {
	"captain_ione": {"id": "captain_ione", "name": "Captain Ione", "title": "City Watch", "look": {"race": "akropolitan", "build": 0.4, "height": 1.02, "hair": 2, "skin": "b57a4e", "hair_color": "2b1c18", "eye_color": "6b8f5a", "accent": "b8893c"}, "gear": "hoplite", "no_head": true,
		"lines": ["Eyes open, stranger. Akropolis has stood a thousand years, mostly by not looking down."]},
	"merchant_pallas": {"id": "merchant_pallas", "name": "Pallas", "title": "Merchant", "shop": "pallas", "look": {"race": "fennari", "build": 0.8, "height": 0.96, "hair": 3, "skin": "e0a878", "hair_color": "c25a24", "eye_color": "e0b040", "accent": "3c7a78"}, "gear": "grove", "no_head": true,
		"lines": ["Everything here fell off a cart. I pushed the cart, but still."]},
	"old_kostas": {"id": "old_kostas", "name": "Old Kostas", "title": "Tavern Regular", "anim": "sit", "look": {"race": "akropolitan", "build": 0.9, "height": 0.95, "hair": 4, "skin": "d9a176", "hair_color": "cfcac0", "eye_color": "5a7d9a", "accent": "7a4a3a"}, "gear": "ragged",
		"lines": ["I come here for the view. The view is the wine."]},
	"sage_theano": {"id": "sage_theano", "name": "Sage Theano", "title": "Class Mentor", "look": {"race": "marmoreal", "build": 0.1, "height": 1.05, "hair": 1, "skin": "f0ece2", "hair_color": "e6d7a8", "eye_color": "d9a62e", "accent": "d9a62e"}, "gear": "shadow", "no_head": true, "dye": ["ece4d2", "4a7f86"],
		"lines": ["Growth is slow. I was a doorstop for two centuries."]},
	"guard_south": {"id": "guard_south", "name": "Gate Guard Damon", "title": "South Gate", "look": {"race": "cindral", "build": 0.9, "height": 1.06, "hair": 1, "skin": "6a4a44", "hair_color": "1d1a1c", "eye_color": "ff9a3c", "accent": "ff7a2c"}, "gear": "hoplite",
		"lines": ["South is olives. The olives are fine. It is what lives between them."]},
	"guard_north": {"id": "guard_north", "name": "Gate Guard Phoebe", "title": "North Gate", "look": {"race": "fennari", "build": 0.3, "height": 1.0, "hair": 1, "skin": "c1845a", "hair_color": "e9e2d6", "eye_color": "6fb1d6", "accent": "8fc4e0"}, "gear": "hoplite",
		"lines": ["North is snow, rams and a view. Go up at level 5 or come down much faster."]},
	"dj_orpheus": {"id": "dj_orpheus", "name": "DJ Orpheus", "title": "Do Not Look Back", "anim": "dance_1", "look": {"race": "cindral", "build": 0.2, "height": 1.0, "hair": 3, "skin": "3a3f4c", "hair_color": "e04fb0", "eye_color": "4fe0d0", "accent": "e04fb0"}, "gear": "hype",
		"lines": ["My last gig went to hell. Great crowd, though."]},
	"scout_lykos": {"id": "scout_lykos", "name": "Scout Lykos", "title": "Northern Camp", "look": {"race": "akropolitan", "build": 0.6, "height": 1.04, "hair": 4, "skin": "8a5534", "hair_color": "3a2a22", "eye_color": "8fb3c9", "accent": "6f8fa3"}, "gear": "frost", "no_head": true,
		"lines": ["You get used to the cold. That is the first sign you should leave."]},
}

## objectives: {type: kill|talk, target, count, text}
const QUESTS := {
	"mq1": {"id": "mq1", "name": "Pork Problems", "main": true, "level": 1, "giver": "captain_ione", "turn_in": "captain_ione", "after": "", "xp": 160, "gold": 40, "rewards": ["choice_head"],
		"intro": ["You there! You have the look of someone with no appointments.", "Boars are eating the olive harvest south of the wall. No olives, no oil. No oil, no lamps, no salad, no civilisation.", "Go out the south gate and thin the herd. Four should send a message."],
		"active": "Boars. South gate. The large hairy ones with branches for teeth.", "outro": ["Four boars. Civilisation is safe until lunch.", "Take this for your head. It has already saved one person, briefly."],
		"objectives": [{"type": "kill", "target": "grove_boar", "count": 4, "text": "Defeat Grove Boars"}]},
	"mq2": {"id": "mq2", "name": "Vintage Crustaceans", "main": true, "level": 2, "giver": "captain_ione", "turn_in": "captain_ione", "after": "mq1", "xp": 380, "gold": 60, "rewards": ["choice_hands"],
		"intro": ["Next problem. The ruins are full of antique jars. The jars are full of crabs.", "The museum wants the jars. Nobody wants the crabs. Defeat four."],
		"active": "Follow the south road to the ruins. If a jar walks, it is not a jar.", "outro": ["The curator wept. I think it was joy.", "These should keep your fingers attached."],
		"objectives": [{"type": "kill", "target": "amphora_crab", "count": 4, "text": "Defeat Amphora Crabs"}]},
	"mq3": {"id": "mq3", "name": "Noise Complaint", "main": true, "level": 3, "giver": "captain_ione", "turn_in": "captain_ione", "after": "mq2", "xp": 620, "gold": 90, "rewards": ["choice_weapon"],
		"intro": ["Have you slept since you got here? Neither has anyone else.", "Bronze cicadas. Somebody built them as garden ornaments, and somebody made them loud. Silence five."],
		"active": "Far end of the groves. Follow the headache.", "outro": ["Listen to that. Nothing. Beautiful.", "The smith heard you, or rather, finally heard anything. This is from him."],
		"objectives": [{"type": "kill", "target": "bronze_cicada", "count": 5, "text": "Defeat Bronze Cicadas"}]},
	"mq4": {"id": "mq4", "name": "Up Where It Hurts", "main": true, "level": 4, "giver": "captain_ione", "turn_in": "scout_lykos", "after": "mq3", "xp": 700, "gold": 90, "rewards": [],
		"intro": ["Our scout in the northern pass has stopped sending reports. His last one just said 'big'.", "Go through the north gate and find Lykos."],
		"active": "North gate, then up. Lykos has a camp by the road.", "outro": ["You came from the city? On purpose?", "I wrote 'big' because my hand was shaking. Sit. Let me explain the hand."],
		"objectives": [{"type": "talk", "target": "scout_lykos", "count": 1, "text": "Find Scout Lykos in the northern pass"}]},
	"mq5": {"id": "mq5", "name": "Right of Way", "main": true, "level": 5, "giver": "scout_lykos", "turn_in": "scout_lykos", "after": "mq4", "xp": 1500, "gold": 140, "rewards": ["choice_body"],
		"intro": ["First, the road. Frost rams own it, and they do not yield.", "Clear five and we can move higher."],
		"active": "Rams charge in a straight line. Be somewhere that is not on it.", "outro": ["Quiet road. I had forgotten what it sounds like.", "Put this on. Your knees are the wrong colour."],
		"objectives": [{"type": "kill", "target": "frost_ram", "count": 5, "text": "Defeat Frost Rams"}]},
	"mq6": {"id": "mq6", "name": "Statue of Limitations", "main": true, "level": 7, "giver": "scout_lykos", "turn_in": "scout_lykos", "after": "mq5", "xp": 2600, "gold": 200, "rewards": ["choice_legs"],
		"intro": ["The harpies nest above. Past them the old sculptor's yard, where the statues walk.", "They guard something he never finished. Break through both."],
		"active": "Harpies hit in a cone. Sentinels strike a pose, then strike you.", "outro": ["So it is true. The big one is awake.", "Take these, and eat something first."],
		"objectives": [{"type": "kill", "target": "snow_harpy", "count": 4, "text": "Defeat Snow Harpies"}, {"type": "kill", "target": "marble_sentinel", "count": 4, "text": "Defeat Marble Sentinels"}]},
	"mq7": {"id": "mq7", "name": "The Unfinished", "main": true, "level": 10, "giver": "scout_lykos", "turn_in": "captain_ione", "after": "mq6", "xp": 0, "gold": 1000, "rewards": ["kolossus_head_e"],
		"intro": ["Kolossus. A thousand years of marble, and the sculptor quit before he gave it a purpose. It has been furious ever since.", "Be level 10 before you try. Watch the ground: when it glows, leave."],
		"active": "Top of the pass. You cannot miss it. It cannot miss you either.", "outro": ["You broke Kolossus. The council has decided to call it 'renovation'.", "Akropolis stands because of you. Try not to touch any columns on the way out."],
		"objectives": [{"type": "kill", "target": "kolossus", "count": 1, "text": "Defeat Kolossus, the Unfinished"}]},
	"sq1": {"id": "sq1", "name": "Liquid Assets", "main": false, "level": 2, "giver": "old_kostas", "turn_in": "old_kostas", "after": "mq1", "xp": 260, "gold": 80, "rewards": ["potion", "potion", "potion"],
		"intro": ["Those crabs? They live in jars. You know what was in the jars before the crabs?", "Rescue three. For science. Bring a cup."],
		"active": "Mind the lid when you tip them.", "outro": ["Two hundred years old and tastes of crab. Magnificent.", "Here. These are the healthy kind."],
		"objectives": [{"type": "kill", "target": "amphora_crab", "count": 3, "text": "Liberate wine from Amphora Crabs"}]},
	"sq2": {"id": "sq2", "name": "Sampling Rights", "main": false, "level": 6, "giver": "dj_orpheus", "turn_in": "dj_orpheus", "after": "mq4", "xp": 900, "gold": 150, "rewards": ["hype_feet_r"],
		"intro": ["I need a scream for the drop. Not a sad one. A cold one.", "Harpies, friend. Get me four good takes."],
		"active": "If it gives you goosebumps, that is the take.", "outro": ["That one! Hear that? That is the summer.", "Wear these. They squeak in B flat."],
		"objectives": [{"type": "kill", "target": "snow_harpy", "count": 4, "text": "Record Snow Harpies"}]},
}

const SHOPS := {"pallas": {"id": "pallas", "name": "Pallas' Honest Goods", "items": ["potion", "tonic", "hoplite_head", "hoplite_body", "hoplite_hands", "hoplite_legs", "hoplite_feet", "grove_head", "grove_body", "staff_bronze", "pipe_bent", "mic_ribbon", "tome_shadow"]}}

const SETS := {
	"ragged": ["Roadworn", ["vagabond", "samurai"], 1, ["8a6b4a", "5d6b52"]], "ronin": ["Dawnless", ["vagabond", "samurai"], 20, ["2a2d3f", "a83232"]],
	"tweaker": ["Restless", ["crackhead"], 1, ["7f8f4a", "6a4f73"]], "hype": ["Front Row", ["dancer"], 1, ["f2efe6", "2fb9cc"]], "shadow": ["Midnight", ["wizard"], 1, ["2b2144", "6d3fc0"]],
	"hoplite": ["Bronze Watch", [], 6, ["a33b32", "e8dcc0"]], "grove": ["Olivewood", [], 8, ["5e7040", "8a5f3a"]], "frost": ["Rimefell", [], 14, ["dfe8ee", "4d7f9e"]], "kolossus": ["Kolossal", [], 26, ["e9e3d5", "c99a35"]],
}
const PIECES := {
	"head": {"ragged": "Straw Hat", "ronin": "Kabuto", "tweaker": "Beanie", "hype": "Visor", "shadow": "Affiliate's Hat", "hoplite": "Helm", "grove": "Crown", "frost": "Hood", "kolossus": "Visage"},
	"body": {"ragged": "Tunic", "ronin": "Do-Maru", "tweaker": "Three Jackets", "hype": "Chiton Hoodie", "shadow": "Robe and Chain", "hoplite": "Cuirass", "grove": "Jerkin", "frost": "Pelt Coat", "kolossus": "Bastion"},
	"hands": {"ragged": "Wraps", "ronin": "Kote", "tweaker": "Odd Mittens", "hype": "Sweatbands", "shadow": "Ringed Gloves", "hoplite": "Bracers", "grove": "Vinewraps", "frost": "Mitts", "kolossus": "Fists"},
	"legs": {"ragged": "Trousers", "ronin": "Hakama", "tweaker": "Found Trousers", "hype": "Track Pants", "shadow": "Trousers", "hoplite": "Pteruges", "grove": "Breeches", "frost": "Leggings", "kolossus": "Pillars"},
	"feet": {"ragged": "Sandals", "ronin": "Waraji", "tweaker": "One Shoe and a Sandal", "hype": "Winged Sneakers", "shadow": "Curled Boots", "hoplite": "Greaves", "grove": "Treads", "frost": "Snowboots", "kolossus": "Plinths"},
}
## [name, classes, ilvl, power, model, rarity, price]
const WEAPONS := {
	"staff_branch": ["A Decent Stick", ["vagabond"], 1, 5, "staff_branch", 0, 5], "staff_bronze": ["Bronzeshod Staff", ["vagabond"], 7, 13, "staff_bronze", 1, 160],
	"katana_iron": ["Roadsend", ["samurai"], 20, 34, "katana_iron", 2, 400], "katana_dawn": ["Dawn, Unsheathed", ["samurai"], 28, 48, "katana_dawn", 3, 900],
	"pipe_glass": ["Conversation Piece", ["crackhead"], 1, 5, "pipe_glass", 0, 5], "pipe_bent": ["Plumber's Regret", ["crackhead"], 7, 13, "pipe_bent", 1, 160], "bat_nail": ["Negotiator", ["crackhead"], 20, 34, "bat_nail", 2, 400], "bat_nail_e": ["Negotiator, Final Offer", ["crackhead"], 28, 48, "bat_nail", 3, 900],
	"boombox_small": ["Portable Nuisance", ["dancer"], 1, 5, "boombox_small", 0, 5], "mic_ribbon": ["Ribbon Mic", ["dancer"], 7, 13, "mic_ribbon", 1, 160], "boombox_gold": ["The Neighbours' Problem", ["dancer"], 20, 34, "boombox_gold", 2, 400], "boombox_gold_e": ["Evacuation Notice", ["dancer"], 28, 48, "boombox_gold", 3, 900],
	"wand_bone": ["Starter Wand (Probation)", ["wizard"], 1, 5, "wand_bone", 0, 5], "tome_shadow": ["Ledger of Shadows", ["wizard"], 7, 13, "tome_shadow", 1, 160], "staff_moon": ["Full Membership", ["wizard"], 20, 34, "staff_moon", 2, 400], "staff_moon_e": ["Executive Membership", ["wizard"], 28, 48, "staff_moon", 3, 900],
}
const WEAPON_TIERS := {"vagabond": ["staff_branch", "staff_bronze", "staff_bronze", "katana_dawn"], "samurai": ["katana_iron", "katana_iron", "katana_iron", "katana_dawn"], "crackhead": ["pipe_glass", "pipe_bent", "bat_nail", "bat_nail_e"], "dancer": ["boombox_small", "mic_ribbon", "boombox_gold", "boombox_gold_e"], "wizard": ["wand_bone", "tome_shadow", "staff_moon", "staff_moon_e"]}
const JUNK := {"junk_tusk": ["Olive-Branch Tusk", 6], "junk_shard": ["Painted Shard", 8], "junk_wing": ["Bronze Wing", 12], "junk_horn": ["Ice Horn", 18], "junk_feather": ["Rude Feather", 20], "junk_marble": ["Someone's Nose", 30]}
const RARE_NAMES := ["", "Fine ", "Heroic ", "Mythic "]

func _init() -> void:
	_items()
	_abilities()

func _items() -> void:
	for s in SETS:
		var d: Array = SETS[s]
		for slot in 5:
			var sl: String = SLOTS[slot + 1]
			for r in 4:
				var id := "%s_%s%s" % [s, sl, ["", "_u", "_r", "_e"][r]]
				var il: int = d[2] + r * 3
				var w: float = {"head": 0.8, "body": 1.3, "hands": 0.7, "legs": 1.0, "feet": 0.7}[sl]
				var st := {"vitality": maxi(1, roundi((1.5 + il * 0.42) * w)), "power": roundi((0.4 + il * 0.2) * w)}
				if r >= 1: st["crit"] = roundi(r * w + il * 0.05)
				if r >= 2: st["haste"] = roundi(r * w * 0.8)
				var c1 := Color(d[3][0]); var c2 := Color(d[3][1])
				if r == 1: c1 = c1.lerp(Color("4f7a4a"), 0.45)
				elif r == 2: c1 = c1.lerp(Color("2f5fa8"), 0.5); c2 = c2.lightened(0.15)
				elif r == 3: c1 = c1.lerp(Color("5a2a86"), 0.5); c2 = c2.lerp(Color("e8b84a"), 0.5)
				ITEMS[id] = {"id": id, "name": "%s%s %s" % [RARE_NAMES[r], d[0], PIECES[sl][s]], "desc": "", "icon": "%s_%s" % [s, sl], "slot": sl, "set": s, "model": "%s_%s" % [s, sl],
					"rarity": r, "ilvl": il, "classes": d[1], "stats": st, "price": roundi((10 + il * 9) * w * (1.0 + r * 0.6)), "dye": [c1, c2], "keep_hair": s in ["tweaker", "hype", "grove", "ragged"] and sl == "head"}
	ITEMS["ragged_feet"]["desc"] = "The left one has seen things."
	ITEMS["shadow_body"]["desc"] = "The chain is on loan."
	ITEMS["tweaker_body"]["desc"] = "Each jacket believes it is the only one."
	for id in WEAPONS:
		var w: Array = WEAPONS[id]
		ITEMS[id] = {"id": id, "name": w[0], "desc": "", "icon": w[4], "slot": "weapon", "model": w[4], "rarity": w[5], "ilvl": w[2], "classes": w[1], "stats": {"power": w[3], "crit": w[5] * 2}, "price": w[6], "dye": [Color.WHITE, Color.WHITE], "keep_hair": true}
	for id in JUNK:
		ITEMS[id] = {"id": id, "name": JUNK[id][0], "desc": "Pallas will buy it. Pallas buys anything.", "icon": id, "slot": "junk", "model": "", "rarity": 0, "ilvl": 1, "classes": [], "stats": {}, "price": JUNK[id][1] * 2, "dye": [], "keep_hair": true}
	ITEMS["potion"] = {"id": "potion", "name": "Red Drink", "desc": "Restores 40% HP. Tastes red.", "icon": "potion", "slot": "use", "model": "", "rarity": 0, "ilvl": 1, "classes": [], "stats": {}, "price": 24, "dye": [], "keep_hair": true}
	ITEMS["tonic"] = {"id": "tonic", "name": "Blue Drink", "desc": "Restores 50% MP. Used from the inventory.", "icon": "tonic", "slot": "use", "model": "", "rarity": 0, "ilvl": 1, "classes": [], "stats": {}, "price": 24, "dye": [], "keep_hair": true}

## Behaviour keys: potency, radius (AoE), shape(target|self|cone), combo(previous id), combo_potency, res(+gain/-cost), self/target:[status,secs],
## dot(potency per sec for flat dots), heal(% max hp), mp_gain, step(dance), dash, blink, finisher, anim, fx(slash|bolt|burst|beam|buff|note|coin|drop), hits
func _abilities() -> void:
	_a("potion", "Red Drink", "Drink a Red Drink from your bags. Restores 40% of max HP.", "", 1, {"gcd": false, "cd": 20.0, "heal": 0.4, "anim": "consume", "fx": "buff", "color": "e2453c", "item": "potion"})
	# Vagabond
	var v := "vagabond"; var c := "e0bd7c"
	_a("staff_crack", "Staff Crack", "A plain, honest hit.", v, 1, {"potency": 150, "range": 3.5, "anim": "attack_1", "fx": "slash", "color": c})
	_a("low_sweep", "Low Sweep", "Combo: Staff Crack. Much stronger in sequence.", v, 2, {"potency": 110, "combo": "staff_crack", "combo_potency": 240, "range": 3.5, "anim": "attack_2", "fx": "slash", "color": c, "res": 10})
	_a("skull_knock", "Skull Knock", "Combo: Low Sweep. Builds 25 Grit.", v, 4, {"potency": 110, "combo": "low_sweep", "combo_potency": 340, "range": 3.5, "anim": "attack_3", "fx": "burst", "color": "ffd98a", "res": 25})
	_a("sling_stone", "Sling Stone", "Throw a rock. Good for getting attention.", v, 3, {"potency": 120, "range": 22.0, "anim": "cast_release", "fx": "bolt", "color": "cbbfa8", "also": ["samurai"]})
	_a("second_wind", "Second Wind", "Restores 30% HP.", v, 5, {"gcd": false, "cd": 45.0, "heal": 0.3, "anim": "cheer", "fx": "buff", "color": "8fe388", "also": ["samurai"]})
	_a("road_dust", "Road Dust", "Costs 40 Grit. Hits everything near you and slows it.", v, 6, {"potency": 230, "shape": "self", "radius": 6.0, "res": -40, "target_status": ["slow", 6.0], "anim": "attack_3", "fx": "burst", "color": "d8b98a"})
	_a("stubborn", "Stubborn", "Take 40% less damage for 10 seconds.", v, 8, {"gcd": false, "cd": 50.0, "self_status": ["stubborn", 10.0], "anim": "cheer", "fx": "buff", "color": "c9a66b"})
	# Samurai
	v = "samurai"; c = "ff8a7a"
	_a("first_cut", "First Cut", "Opens the combo. Builds 5 Focus.", v, 10, {"potency": 200, "range": 3.8, "anim": "attack_1", "fx": "slash", "color": c, "res": 5})
	_a("crosswind", "Crosswind", "Combo: First Cut. Builds 10 Focus.", v, 10, {"potency": 140, "combo": "first_cut", "combo_potency": 300, "range": 3.8, "anim": "attack_2", "fx": "slash", "color": c, "res": 10})
	_a("falling_petal", "Falling Petal", "Combo: Crosswind. Leaves an open wound. Builds 20 Focus.", v, 10, {"potency": 140, "combo": "crosswind", "combo_potency": 400, "range": 3.8, "anim": "attack_3", "fx": "petal", "color": "ffb7c5", "res": 20, "target_status": ["petals", 12.0], "dot": 35})
	_a("dawn_draw", "Dawn Draw", "Costs 50 Focus. Sheathe, breathe, and end the argument.", v, 10, {"potency": 850, "cast": 1.3, "res": -50, "range": 6.0, "anim": "iaijutsu", "fx": "dawn", "color": "ffcf6b"})
	_a("wide_moon", "Wide Moon", "A full circle cut around you. Builds 10 Focus.", v, 10, {"potency": 190, "shape": "self", "radius": 6.0, "anim": "attack_3", "fx": "moon", "color": "cfe4ff", "res": 10})
	_a("crane_step", "Crane Step", "Rush to your target and strike.", v, 10, {"gcd": false, "cd": 15.0, "potency": 120, "range": 20.0, "dash": true, "anim": "attack_1", "fx": "slash", "color": "ffffff"})
	_a("still_water", "Still Water", "Take 70% less damage for 4 seconds. Builds 15 Focus.", v, 10, {"gcd": false, "cd": 25.0, "self_status": ["still_water", 4.0], "res": 15, "anim": "", "fx": "buff", "color": "8fd8ff"})
	# Crackhead
	v = "crackhead"; c = "c6f06a"
	_a("pipe_smack", "Pipe Smack", "Hit it with the nearest pipe.", v, 1, {"potency": 150, "range": 3.5, "anim": "attack_1", "fx": "slash", "color": c})
	_a("nail_encore", "And Another Thing", "Combo: Pipe Smack. You were not finished.", v, 2, {"potency": 110, "combo": "pipe_smack", "combo_potency": 270, "range": 3.5, "anim": "attack_2", "fx": "slash", "color": c, "hits": 2})
	_a("flail", "Flail", "Swing at everything, including things that are there.", v, 4, {"potency": 140, "shape": "self", "radius": 5.0, "anim": "attack_3", "fx": "burst", "color": c})
	_a("glimmer_rock", "Glimmer Rock", "Substance. 30% faster attacks for 12 s, then a comedown. +30 Tweak.", v, 1, {"gcd": false, "cd": 24.0, "res": 30, "self_status": ["glimmer", 12.0], "anim": "consume", "fx": "drug", "color": "7ff0ff"})
	_a("zoomdust", "Zoomdust", "Substance. Run 45% faster and every hit echoes for 35% for 10 s. +35 Tweak.", v, 3, {"gcd": false, "cd": 32.0, "res": 35, "self_status": ["zoom", 10.0], "anim": "consume", "fx": "drug", "color": "ff7ad9"})
	_a("moonmilk", "Moonmilk", "Substance. Heal over time and take 30% less damage for 10 s. +30 Tweak.", v, 5, {"gcd": false, "cd": 40.0, "res": 30, "self_status": ["moonmilk", 10.0], "anim": "consume", "fx": "drug", "color": "cfd6ff"})
	_a("rust_nectar", "Rust Nectar", "Substance. 60% more damage for 12 s, but it eats your HP. +40 Tweak.", v, 7, {"gcd": false, "cd": 48.0, "res": 40, "self_status": ["rust", 12.0], "anim": "consume", "fx": "drug", "color": "ff7a3c"})
	_a("god_pebble", "God Pebble", "Substance. Invulnerable, 80% more damage, faster in every way for 8 s. Then dread. +60 Tweak.", v, 10, {"gcd": false, "cd": 90.0, "res": 60, "self_status": ["god", 8.0], "anim": "consume", "fx": "drug", "color": "ffe66b"})
	_a("pigeon_scream", "Scream at Pigeons", "A cone of raw opinion. There are no pigeons. Target takes 15% more damage.", v, 6, {"potency": 210, "shape": "cone", "radius": 10.0, "range": 10.0, "anim": "cast_release", "fx": "burst", "color": "e9ffd0", "target_status": ["mark", 10.0]})
	# Dancer
	v = "dancer"; c = "4fd6e8"
	_a("noodle_legs", "Noodle Legs", "Dance. Lightning from boneless knees.", v, 1, {"potency": 150, "gcd_len": 2.0, "range": 22.0, "step": "noodle", "anim": "dance_1", "fx": "lightning", "color": "ffe45c", "res": 6})
	_a("elbow_storm", "Elbow Storm", "Dance. A gust that hits everything around the target.", v, 2, {"potency": 120, "gcd_len": 2.0, "range": 22.0, "shape": "target", "radius": 5.0, "step": "elbow", "anim": "dance_2", "fx": "note", "color": "8dffb0", "res": 6})
	_a("moon_shuffle", "Moon Shuffle", "Dance. Backwards, ice cold. Slows.", v, 4, {"potency": 140, "gcd_len": 2.0, "range": 22.0, "step": "moon", "anim": "dance_3", "fx": "bolt", "color": "9ad8ff", "target_status": ["slow", 5.0], "res": 6})
	_a("lobster_groove", "Lobster Groove", "Dance. Claws up. Things catch fire.", v, 6, {"potency": 175, "gcd_len": 2.0, "range": 22.0, "step": "lobster", "anim": "dance_4", "fx": "bolt", "color": "ff6a3c", "res": 8})
	_a("drop_the_beat", "Drop the Beat", "Needs 3 steps. All the same: huge hit. All different: big area hit and a heal. Otherwise: solid hit.", v, 3, {"potency": 420, "range": 22.0, "finisher": true, "anim": "cast_release", "fx": "drop", "color": "ff5cc8", "res": 15})
	_a("victory_lap", "Victory Lap", "Dance. Heals 25% and makes you Hyped: more damage, slow healing.", v, 5, {"gcd": false, "cd": 40.0, "heal": 0.25, "self_status": ["hyped", 15.0], "anim": "dance_5", "fx": "buff", "color": "ffd35c"})
	_a("stage_dive", "Stage Dive", "Leap 10 m backwards out of trouble.", v, 7, {"gcd": false, "cd": 18.0, "blink": -10.0, "anim": "jump", "fx": "note", "color": c})
	_a("encore", "Encore", "Costs 100 Hype. The final dance. Everyone in the area regrets coming.", v, 10, {"potency": 1100, "res": -100, "range": 22.0, "shape": "target", "radius": 9.0, "anim": "dance_6", "fx": "drop", "color": "ff5cc8"})
	# Wizard
	v = "wizard"; c = "a06bff"
	_a("shadow_bolt", "Shadow Bolt", "A reliable bolt of shadow. Builds 8 Clout.", v, 1, {"potency": 200, "cast": 1.8, "mp": 250, "range": 25.0, "anim": "cast_release", "fx": "bolt", "color": c, "res": 8})
	_a("dark_flame", "Dark Flame", "Heavy fire, heavier bill. Builds 15 Clout.", v, 2, {"potency": 330, "cast": 2.4, "mp": 1400, "range": 25.0, "anim": "cast_release", "fx": "fire", "color": "ff5a8a", "res": 15})
	_a("cold_cash", "Cold Cash", "Ice with interest. Restores 3000 MP.", v, 3, {"potency": 160, "cast": 1.8, "mp": 0, "mp_gain": 3000, "range": 25.0, "anim": "cast_release", "fx": "coin", "color": "7fe3ff", "res": 6})
	_a("overdraft_hex", "Hex of Overdraft", "The target loses HP over 18 seconds. Fees may apply.", v, 4, {"potency": 60, "mp": 500, "range": 25.0, "anim": "cast_release", "fx": "burst", "color": "9bff7a", "target_status": ["hex", 18.0], "dot": 40})
	_a("money_rain", "Money Rain", "Coins fall on everything near the target. Terminal velocity.", v, 5, {"potency": 230, "cast": 2.2, "mp": 1100, "range": 25.0, "shape": "target", "radius": 6.0, "anim": "cast_release", "fx": "coinrain", "color": "ffd35c", "res": 12})
	_a("repo_step", "Repo Step", "Blink 12 m forward. The ground you left is no longer yours.", v, 6, {"gcd": false, "cd": 20.0, "blink": 12.0, "anim": "", "fx": "buff", "color": c})
	_a("love_casting", "Love Casting Spells", "Your spells are instant for 9 seconds.", v, 7, {"gcd": false, "cd": 60.0, "self_status": ["love", 9.0], "anim": "cheer", "fx": "buff", "color": "ff7ad9"})
	_a("velvet_ward", "Velvet Ward", "Take 50% less damage for 8 seconds.", v, 8, {"gcd": false, "cd": 45.0, "self_status": ["ward", 8.0], "anim": "", "fx": "buff", "color": "7a4fd0"})
	_a("midnight_bankruptcy", "Midnight Bankruptcy", "Costs 100 Clout. Every debt comes due at once.", v, 10, {"potency": 1300, "cast": 3.0, "mp": 0, "res": -100, "range": 25.0, "shape": "target", "radius": 8.0, "anim": "cast_release", "fx": "drop", "color": "8a3cff"})

func _a(id: String, nm: String, desc: String, cls: String, level: int, d: Dictionary) -> void:
	var a := {"id": id, "name": nm, "desc": desc, "icon": id, "cls": cls, "level": level, "cast": 0.0, "gcd": true, "gcd_len": 2.5, "cd": 0.0, "mp": 0, "range": 0.0, "radius": 0.0, "potency": 0,
		"shape": "single", "res": 0, "combo": "", "combo_potency": 0, "anim": "", "fx": "", "hits": 1, "heal": 0.0, "step": "", "also": []}
	a.merge(d, true)
	a["color"] = Color(a["color"])
	ABILITIES[id] = a
