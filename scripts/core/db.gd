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

var CLASSES := {
	"vagabond": {"id": "vagabond", "name": "Vagabond", "starter": true, "color": Color("c9a66b"), "icon": "class_vagabond", "role": "Melee - becomes Samurai at level 10",
		"blurb": "A stick, a road, and no fixed address.", "desc": "Chain staff strikes into combos and build Grit. At level 10 the road ends at a sword, and you become a Samurai.",
		"resource": "Grit", "resource_desc": "Built by finishing combos. Spent on Second Wind and Road Dust.",
		"hotbar": ["staff_crack", "low_sweep", "skull_knock", "sling_stone", "second_wind", "road_dust", "stubborn", "", "", "potion"],
		"hotbar2": ["", "", "", "", "", "", "", "", "", ""],
		"start_gear": {"weapon": "staff_branch", "body": "ragged_body", "legs": "ragged_legs", "feet": "ragged_feet"}},
	"samurai": {"id": "samurai", "name": "Samurai", "starter": false, "color": Color("e4574b"), "icon": "class_samurai", "role": "Melee - burst",
		"blurb": "The road was the training.", "desc": "Three-cut combos build Focus. Spend it on Dawn Draw, a single perfect cut.",
		"resource": "Focus", "resource_desc": "Built by cuts and by Still Water. Dawn Draw spends 50.",
		"hotbar": ["first_cut", "crosswind", "falling_petal", "dawn_draw", "wide_moon", "crane_step", "still_water", "second_wind", "sling_stone", "potion"],
		"hotbar2": ["swallow_return", "petal_storm", "perfect_stance", "thousand_cuts", "", "", "", "", "", ""],
		"start_gear": {"weapon": "katana_iron", "head": "ronin_head", "body": "ronin_body", "hands": "ronin_hands", "legs": "ronin_legs", "feet": "ronin_feet"}},
	"crackhead": {"id": "crackhead", "name": "Crackhead", "starter": true, "color": Color("9be15d"), "icon": "class_crackhead", "role": "Melee - buffs with a price",
		"blurb": "Five substances. Zero plans.", "desc": "Every few levels you find a new alchemical substance with a new power. Each high ends in a comedown, and too much Tweak at once puts you on the floor.",
		"resource": "Tweak", "resource_desc": "Every substance adds Tweak. It fades slowly. Reach 100 and you crash: stunned for 4 seconds.",
		"hotbar": ["pipe_smack", "nail_encore", "flail", "glimmer_rock", "pigeon_scream", "zoomdust", "moonmilk", "rust_nectar", "god_pebble", "potion"],
		"hotbar2": ["cart_ram", "astral_gravy", "group_discount", "whole_bag", "", "", "", "", "", ""],
		"start_gear": {"weapon": "pipe_glass", "body": "tweaker_body", "legs": "tweaker_legs", "feet": "tweaker_feet"}},
	"dancer": {"id": "dancer", "name": "Default Dancer", "starter": true, "color": Color("4fd6e8"), "icon": "class_dancer", "role": "Ranged - spell chains",
		"blurb": "Every move is a spell. Some are also a cry for help.", "desc": "Each dance casts a spell and adds a step. After three steps, Drop the Beat unleashes a finisher that depends on what you danced.",
		"resource": "Hype", "resource_desc": "Built by dancing. At level 10, Encore spends 100 for the final dance.",
		"hotbar": ["noodle_legs", "elbow_storm", "drop_the_beat", "moon_shuffle", "lobster_groove", "victory_lap", "stage_dive", "encore", "", "potion"],
		"hotbar2": ["gravity_slide", "mosh_pit", "autotune", "festival_season", "", "", "", "", "", ""],
		"start_gear": {"weapon": "boombox_small", "body": "hype_body", "legs": "hype_legs", "feet": "hype_feet"}},
	"wizard": {"id": "wizard", "name": "Shadow Wizard Money Gang Affiliate", "short": "Shadow Wizard", "starter": true, "color": Color("a06bff"), "icon": "class_wizard", "role": "Ranged - heavy caster",
		"blurb": "Loves casting spells. Provisional member.", "desc": "Dark Flame hits hard and burns through mana. Cold Cash brings it back. Swap between them and never stand in the fire you did not make.",
		"resource": "Clout", "resource_desc": "Built by casting. Midnight Bankruptcy spends all 100.",
		"hotbar": ["shadow_bolt", "dark_flame", "cold_cash", "overdraft_hex", "money_rain", "repo_step", "love_casting", "velvet_ward", "midnight_bankruptcy", "potion"],
		"hotbar2": ["compound_interest", "shadow_loan", "umbral_audit", "hostile_takeover", "", "", "", "", "", ""],
		"start_gear": {"weapon": "wand_bone", "head": "shadow_head", "body": "shadow_body", "legs": "shadow_legs", "feet": "shadow_feet"}},
	"magical": {"id": "magical", "name": "Magical Intern", "starter": true, "color": Color("ff8fc0"), "icon": "class_magical", "role": "Ranged - bursts, heals, transforms",
		"blurb": "Saves the world. Unpaid.", "desc": "Sparkle at things from a distance, bank Overtime, then transform and hit like a promotion. The best self-healing of any class.",
		"resource": "Overtime", "resource_desc": "Built by working. Transformation Sequence spends all 100.",
		"hotbar": ["star_memo", "sparkle_invoice", "glitter_sheet", "ribbon_binding", "coffee_break", "reply_all", "emergency_cape", "unpaid_overtime", "transformation", "potion"],
		"hotbar2": ["heart_laser", "motivational_poster", "deadline", "quarterly_miracle", "", "", "", "", "", ""],
		"start_gear": {"weapon": "wand_star", "body": "intern_body", "legs": "intern_legs", "feet": "intern_feet"}},
	"grill": {"id": "grill", "name": "Grillmaster", "starter": true, "color": Color("ff7a3c"), "icon": "class_grill", "role": "Tank - counters and fire",
		"blurb": "Nobody touches the thermostat.", "desc": "Takes a beating, answers with a spatula. Combos build Heat, and Heat becomes fire. The hardest class to put down.",
		"resource": "Heat", "resource_desc": "Built by combos and by being hit. Spent on Grease Fire and Propane.",
		"hotbar": ["spatula_slap", "flip_it", "medium_rare", "tongs_throw", "apron_authority", "grease_fire", "dad_joke", "cold_one", "propane", "potion"],
		"hotbar2": ["charcoal_dash", "thermostat", "smoke_screen", "summer_cookout", "", "", "", "", "", ""],
		"start_gear": {"weapon": "spatula_iron", "body": "grill_body", "legs": "grill_legs", "feet": "grill_feet"}},
}

var ABILITIES := {}
var ITEMS := {}
var COSMETICS := {}
var OBJECTS := Story.OBJECTS
var CHAPTERS := Story.CHAPTERS
var ACHIEVEMENTS := Story.ACHIEVEMENTS

## status id -> icon,name,good and modifiers: dmg, taken, speed, haste, dot, hot (fraction of max hp per second), stun, invuln, instant, after (status applied on expiry)
var STATUSES := {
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
	"stance": {"name": "Perfect Stance", "icon": "perfect_stance", "good": true, "dmg": 1.25, "haste": 0.1},
	"gravy": {"name": "Astral Gravy", "icon": "astral_gravy", "good": true, "echo": 0.6, "after": ["comedown", 6.0]},
	"autotune": {"name": "Autotuned", "icon": "autotune", "good": true, "haste": 0.4},
	"audit": {"name": "Audited", "icon": "umbral_audit", "good": false, "taken": 1.2},
	"overtime": {"name": "Unpaid Overtime", "icon": "unpaid_overtime", "good": true, "haste": 0.25},
	"transformed": {"name": "Transformed", "icon": "transformation", "good": true, "dmg": 1.55, "haste": 0.25, "hot": 0.03, "speed": 1.15},
	"motivated": {"name": "Motivated", "icon": "motivational_poster", "good": true, "dmg": 1.2, "taken": 0.85},
	"deadline": {"name": "Deadline", "icon": "deadline", "good": false, "dot_flat": true, "taken": 1.1},
	"apron": {"name": "Apron of Authority", "icon": "apron_authority", "good": true, "taken": 0.5, "thorns": 0.6},
	"thermostat": {"name": "Do Not Touch", "icon": "thermostat", "good": true, "invuln": true},
	"burning": {"name": "Grease Fire", "icon": "grease_fire", "good": false, "dot_flat": true},
	"dodge": {"name": "Dodge", "icon": "dodge", "good": true, "invuln": true, "hidden": true},
	"mounted": {"name": "Riding", "icon": "mount", "good": true, "speed": 1.75, "hidden": true},
	"inked": {"name": "Inked", "icon": "inked", "good": false, "speed": 0.7, "dot": 0.012},
	"mark": {"name": "Broke", "icon": "you_got_change", "good": false, "taken": 1.15},
}

var MONSTERS := {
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
	"kolossus": {"id": "kolossus", "name": "Kolossus, the Unfinished", "boss": true, "hp": 15.0, "dmg": 1.7, "speed": 3.8, "r": 2.2, "h": 7.0, "reach": 5.0, "aggro": 16.0,
		"special": {"name": "Load-Bearing Slam", "shape": "circle", "size": 10.0, "cast": 3.0, "mult": 2.3, "cd": 9.0}, "drops": ["kolossus"]},
	"cloud_ray": {"id": "cloud_ray", "name": "Cloud Ray", "hp": 1.05, "dmg": 1.0, "speed": 6.0, "r": 0.9, "h": 1.6, "reach": 2.4, "aggro": 0.0,
		"special": {"name": "Free Ride", "shape": "line", "size": 14.0, "width": 3.4, "cast": 1.7, "mult": 2.3, "cd": 9.0}, "drops": ["skylander"]},
	"paper_wasp": {"id": "paper_wasp", "name": "Paper Wasp", "hp": 0.8, "dmg": 1.15, "speed": 6.4, "r": 0.5, "h": 1.5, "reach": 2.0, "aggro": 10.0,
		"special": {"name": "Paper Cut", "shape": "cone", "size": 7.0, "width": 70.0, "cast": 1.4, "mult": 2.0, "cd": 8.0}, "drops": ["skylander"]},
	"sakura_treant": {"id": "sakura_treant", "name": "Sakura Treant", "hp": 1.6, "dmg": 1.2, "speed": 3.4, "r": 1.1, "h": 3.0, "reach": 3.0, "aggro": 0.0,
		"special": {"name": "Falling Season", "shape": "scatter", "size": 3.6, "cast": 2.2, "mult": 2.1, "cd": 10.0}, "drops": ["skylander"]},
	"storm_fox": {"id": "storm_fox", "name": "Storm Fox", "hp": 1.1, "dmg": 1.25, "speed": 7.2, "r": 0.7, "h": 1.4, "reach": 2.2, "aggro": 12.0,
		"special": {"name": "Arrives As Lightning", "shape": "circle", "size": 5.5, "cast": 1.6, "mult": 2.2, "cd": 8.0, "leap": true}, "drops": ["skylander"]},
	"eclipse_knight": {"id": "eclipse_knight", "name": "Eclipse Knight", "hp": 1.5, "dmg": 1.3, "speed": 4.6, "r": 0.9, "h": 2.4, "reach": 3.0, "aggro": 11.0,
		"special": {"name": "Unfinished Business", "shape": "cone", "size": 9.0, "width": 110.0, "cast": 1.9, "mult": 2.4, "cd": 9.0}, "drops": ["eclipse", "skylander"]},
	"clock_jester": {"id": "clock_jester", "name": "Clock Jester", "hp": 1.1, "dmg": 1.3, "speed": 6.2, "r": 0.6, "h": 1.8, "reach": 2.2, "aggro": 11.0,
		"special": {"name": "Any Second Now", "shape": "donut", "size": 9.0, "inner": 3.2, "cast": 2.0, "mult": 2.4, "cd": 9.0}, "drops": ["eclipse", "skylander"]},
	"ink_wraith": {"id": "ink_wraith", "name": "Ink Wraith", "hp": 1.2, "dmg": 1.2, "speed": 5.0, "r": 0.7, "h": 2.0, "reach": 2.6, "aggro": 12.0,
		"special": {"name": "Spilled", "shape": "scatter", "size": 3.8, "cast": 1.9, "mult": 1.9, "cd": 8.0, "status": ["inked", 8.0]}, "drops": ["eclipse", "skylander"]},
	"kassandros": {"id": "kassandros", "name": "Kassandros", "boss": true, "duel": true, "npc": "rival_kassandros", "hp": 6.5, "dmg": 1.15, "speed": 6.6, "r": 0.5, "h": 1.8, "reach": 2.6, "aggro": 30.0, "title": "The Better One, He Says",
		"moves": [{"name": "Silver Line", "shape": "line", "size": 15.0, "width": 2.6, "cast": 1.3, "mult": 1.9, "cd": 5.0, "anim": "iaijutsu", "dash": true}, {"name": "Crescent Boast", "shape": "cone", "size": 8.0, "width": 130.0, "cast": 1.5, "mult": 1.8, "cd": 5.0, "anim": "attack_3"}, {"name": "Everyone Look At Me", "shape": "circle", "size": 8.0, "cast": 2.0, "mult": 2.0, "cd": 5.0, "anim": "ultimate", "phase": 1}],
		"special": {}, "drops": ["skylander"]},
	"aello": {"id": "aello", "name": "Aello, the Storm Idol", "boss": true, "hp": 12.0, "dmg": 1.55, "speed": 5.0, "r": 1.6, "h": 4.0, "reach": 4.4, "aggro": 17.0, "title": "She Cannot Stop Singing",
		"moves": [{"name": "Drop the Bass", "shape": "circle", "size": 11.0, "cast": 2.6, "mult": 2.2, "cd": 7.0, "anim": "slam"}, {"name": "High Note", "shape": "line", "size": 26.0, "width": 5.0, "cast": 2.0, "mult": 2.1, "cd": 6.0, "anim": "attack"}, {"name": "Crowd Work", "shape": "donut", "size": 18.0, "inner": 5.0, "cast": 2.6, "mult": 2.2, "cd": 7.0, "anim": "sweep"}, {"name": "Lightning Show", "shape": "rain", "size": 4.2, "count": 8, "cast": 2.0, "mult": 1.9, "cd": 6.0, "anim": "special", "phase": 1}, {"name": "Key Change", "shape": "cross", "size": 24.0, "width": 5.0, "cast": 2.4, "mult": 2.2, "cd": 6.0, "anim": "special", "phase": 1}],
		"special": {}, "drops": ["skylander"]},
	"mnemon": {"id": "mnemon", "name": "Mnemon, the Sculptor", "boss": true, "hp": 13.0, "dmg": 1.6, "speed": 2.6, "r": 2.2, "h": 6.0, "reach": 6.0, "aggro": 19.0, "title": "Who Never Finishes",
		"moves": [{"name": "First Draft", "shape": "circle", "size": 11.0, "cast": 2.4, "mult": 2.1, "cd": 6.0, "anim": "slam"}, {"name": "Six Hands", "shape": "fan", "size": 26.0, "width": 24.0, "count": 6, "cast": 2.4, "mult": 2.1, "cd": 6.0, "anim": "sweep"}, {"name": "Negative Space", "shape": "donut", "size": 24.0, "inner": 6.0, "cast": 2.6, "mult": 2.3, "cd": 6.0, "anim": "special"}, {"name": "Revisions", "shape": "rain", "size": 4.6, "count": 10, "cast": 1.9, "mult": 1.8, "cd": 5.0, "anim": "chisel", "phase": 1, "repeat": 2}, {"name": "Cross It All Out", "shape": "cross", "size": 32.0, "width": 6.0, "cast": 2.2, "mult": 2.3, "cd": 5.0, "anim": "chisel", "phase": 1}, {"name": "Start Over", "shape": "circle", "size": 17.0, "cast": 3.4, "mult": 3.2, "cd": 8.0, "anim": "slam", "phase": 2}],
		"special": {}, "drops": ["eclipse"]},
}

var NPCS := {
	"captain_ione": {"id": "captain_ione", "name": "Captain Ione", "title": "City Watch", "look": {"race": "akropolitan", "build": 0.25, "height": 1.02, "hair": 15, "skin": "b57a4e", "hair_color": "1c1512", "eye_color": "6b7a55", "accent": "b8893c", "sex": "f", "face": 5, "mark": 3}, "gear": "hoplite", "no_head": true,
		"lines": ["Eyes open, stranger. Akropolis has stood a thousand years, mostly by not looking down."]},
	"merchant_pallas": {"id": "merchant_pallas", "name": "Pallas", "title": "Merchant", "shop": "pallas", "look": {"race": "fennari", "build": 0.35, "height": 0.96, "hair": 6, "skin": "e0a878", "hair_color": "7a3c1c", "eye_color": "b08a3a", "accent": "3c7a78", "sex": "m", "face": 4, "hair_tip": "c9a36a"}, "gear": "grove", "no_head": true,
		"lines": ["Everything here fell off a cart. I pushed the cart, but still."]},
	"old_kostas": {"id": "old_kostas", "name": "Old Kostas", "title": "Tavern Regular", "anim": "sit_ground", "look": {"race": "akropolitan", "build": 0.70, "height": 0.95, "hair": 13, "skin": "d9a176", "hair_color": "b9b4aa", "eye_color": "5a7d9a", "accent": "7a4a3a", "sex": "m", "face": 2}, "gear": "ragged",
		"lines": ["I come here for the view. The view is the wine."]},
	"sage_theano": {"id": "sage_theano", "name": "Sage Theano", "title": "Class Mentor", "look": {"race": "marmoreal", "build": 0.00, "height": 1.05, "hair": 2, "skin": "f0ece2", "hair_color": "d9cda6", "eye_color": "b8893a", "accent": "d9a62e", "sex": "f", "face": 5, "mark": 6}, "gear": "shadow", "no_head": true, "dye": ["ece4d2", "4a7f86"],
		"lines": ["Growth is slow. I was a doorstop for two centuries."]},
	"guard_south": {"id": "guard_south", "name": "Gate Guard Damon", "title": "South Gate", "look": {"race": "cindral", "build": 0.70, "height": 1.06, "hair": 8, "skin": "6a4a44", "hair_color": "141214", "eye_color": "ff9a3c", "accent": "ff7a2c", "sex": "m", "face": 2, "hair_tip": "ff7a2c"}, "gear": "hoplite",
		"lines": ["South is olives. The olives are fine. It is what lives between them."]},
	"guard_north": {"id": "guard_north", "name": "Gate Guard Phoebe", "title": "North Gate", "look": {"race": "fennari", "build": 0.20, "height": 1.0, "hair": 7, "skin": "c1845a", "hair_color": "d8d2c6", "eye_color": "6f98b0", "accent": "8fc4e0", "sex": "f", "face": 3}, "gear": "hoplite",
		"lines": ["North is snow, rams and a view. Go up at level 5 or come down much faster."]},
	"dj_orpheus": {"id": "dj_orpheus", "name": "DJ Orpheus", "title": "Do Not Look Back", "anim": "dance_1", "look": {"race": "cindral", "build": 0.10, "height": 1.0, "hair": 10, "skin": "3a3f4c", "hair_color": "16121c", "eye_color": "4fb0a8", "accent": "e04fb0", "sex": "m", "face": 3, "mark": 7, "hair_tip": "9a2f74"}, "gear": "hype",
		"lines": ["My last gig went to hell. Great crowd, though."]},
	"scout_lykos": {"id": "scout_lykos", "name": "Scout Lykos", "title": "Northern Camp", "look": {"race": "akropolitan", "build": 0.30, "height": 1.04, "hair": 16, "skin": "8a5534", "hair_color": "2a1e18", "eye_color": "8fa3b0", "accent": "6f8fa3", "sex": "m", "face": 6, "mark": 3}, "gear": "frost", "no_head": true,
		"lines": ["You get used to the cold. That is the first sign you should leave."]},
}

## objectives: {type: kill|talk, target, count, text}
var QUESTS := {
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

var SHOPS := {"pallas": {"id": "pallas", "name": "Pallas' Honest Goods", "items": ["potion", "tonic", "hoplite_head", "hoplite_body", "hoplite_hands", "hoplite_legs", "hoplite_feet", "grove_head", "grove_body", "staff_bronze", "pipe_bent", "mic_ribbon", "tome_shadow"]}}

const SETS := {
	"ragged": ["Roadworn", ["vagabond", "samurai"], 1, ["3e1214", "3a2a1d"]], "ronin": ["Dawnless", ["vagabond", "samurai"], 20, ["16171c", "4a1217"]],
	"tweaker": ["Restless", ["crackhead"], 1, ["3a3122", "2b3326"]], "hype": ["Front Row", ["dancer"], 1, ["1b1a1e", "8d8472"]], "shadow": ["Midnight", ["wizard"], 1, ["121117", "241a33"]],
	"hoplite": ["Bronze Watch", [], 6, ["4a1614", "8a7a5c"]], "grove": ["Olivewood", [], 8, ["34391f", "35261a"]], "frost": ["Rimefell", [], 14, ["24303c", "4c453e"]], "kolossus": ["Kolossal", [], 26, ["9a948a", "2a2624"]],
	"intern": ["Business Magical", ["magical"], 1, ["1a1e2a", "4b1528"]], "grill": ["Patio", ["grill"], 1, ["3a2418", "1b1a1b"]],
	"skylander": ["Skyborne", [], 30, ["4b545f", "a8a294"]], "eclipse": ["Total Eclipse", [], 44, ["111014", "2a0f16"]],
}
const SET_GLOW := {"techwear": Color("c8502a"), "grill": Color("ff6a1c"), "hype": Color("3aa7b8"), "intern": Color("6f8fe0"), "frost": Color("7fb8d8"), "kolossus": Color("e0a840"), "skylander": Color("8fc4e8"), "eclipse": Color("ffb84a"), "tweaker": Color("8fbf3a")}
const PIECES := {
	"head": {"ragged": "Straw Hat", "ronin": "Kabuto", "tweaker": "Beanie", "hype": "Visor", "shadow": "Affiliate's Hat", "hoplite": "Helm", "grove": "Crown", "frost": "Hood", "kolossus": "Visage", "intern": "Ribbon Headset", "grill": "Visor", "skylander": "Plume", "eclipse": "Corona"},
	"body": {"ragged": "Tunic", "ronin": "Do-Maru", "tweaker": "Three Jackets", "hype": "Chiton Hoodie", "shadow": "Robe and Chain", "hoplite": "Cuirass", "grove": "Jerkin", "frost": "Pelt Coat", "kolossus": "Bastion", "intern": "Coat and Tie", "grill": "Armoured Apron", "skylander": "Cloud Silk", "eclipse": "Regalia"},
	"hands": {"ragged": "Wraps", "ronin": "Kote", "tweaker": "Odd Mittens", "hype": "Sweatbands", "shadow": "Ringed Gloves", "hoplite": "Bracers", "grove": "Vinewraps", "frost": "Mitts", "kolossus": "Fists", "intern": "One Glove", "grill": "Oven Gauntlets", "skylander": "Feather Cuffs", "eclipse": "Claws"},
	"legs": {"ragged": "Trousers", "ronin": "Hakama", "tweaker": "Found Trousers", "hype": "Track Pants", "shadow": "Trousers", "hoplite": "Pteruges", "grove": "Breeches", "frost": "Leggings", "kolossus": "Pillars", "intern": "Pressed Slacks", "grill": "Cargo Greaves", "skylander": "Sash Trousers", "eclipse": "Faulds"},
	"feet": {"ragged": "Sandals", "ronin": "Waraji", "tweaker": "One Shoe and a Sandal", "hype": "Winged Sneakers", "shadow": "Curled Boots", "hoplite": "Greaves", "grove": "Treads", "frost": "Snowboots", "kolossus": "Plinths", "intern": "Commuter Boots", "grill": "Sensible Shoes", "skylander": "Windwalkers", "eclipse": "Sabatons"},
}
## [name, classes, ilvl, power, model, rarity, price]
const WEAPONS := {
	"staff_branch": ["A Decent Stick", ["vagabond"], 1, 5, "staff_branch", 0, 5], "staff_bronze": ["Bronzeshod Staff", ["vagabond"], 7, 13, "staff_bronze", 1, 160],
	"katana_iron": ["Roadsend", ["samurai"], 20, 34, "katana_iron", 2, 400], "katana_dawn": ["Dawn, Unsheathed", ["samurai"], 28, 48, "katana_dawn", 3, 900],
	"pipe_glass": ["Conversation Piece", ["crackhead"], 1, 5, "pipe_glass", 0, 5], "pipe_bent": ["Plumber's Regret", ["crackhead"], 7, 13, "pipe_bent", 1, 160], "bat_nail": ["Negotiator", ["crackhead"], 20, 34, "bat_nail", 2, 400], "bat_nail_e": ["Negotiator, Final Offer", ["crackhead"], 28, 48, "bat_nail", 3, 900],
	"boombox_small": ["Portable Nuisance", ["dancer"], 1, 5, "boombox_small", 0, 5], "mic_ribbon": ["Ribbon Mic", ["dancer"], 7, 13, "mic_ribbon", 1, 160], "boombox_gold": ["The Neighbours' Problem", ["dancer"], 20, 34, "boombox_gold", 2, 400], "boombox_gold_e": ["Evacuation Notice", ["dancer"], 28, 48, "boombox_gold", 3, 900],
	"wand_bone": ["Starter Wand (Probation)", ["wizard"], 1, 5, "wand_bone", 0, 5], "tome_shadow": ["Ledger of Shadows", ["wizard"], 7, 13, "tome_shadow", 1, 160], "staff_moon": ["Full Membership", ["wizard"], 20, 34, "staff_moon", 2, 400], "staff_moon_e": ["Executive Membership", ["wizard"], 28, 48, "staff_moon", 3, 900],
	"wand_star": ["Company Wand", ["magical"], 1, 5, "wand_star", 0, 5], "wand_star_u": ["Wand of Mild Promotion", ["magical"], 7, 13, "wand_star", 1, 160], "wand_star_gold": ["Employee of the Month", ["magical"], 20, 34, "wand_star_gold", 2, 400], "wand_star_gold_e": ["Equity", ["magical"], 28, 48, "wand_star_gold", 3, 900],
	"spatula_iron": ["Trusty Spatula", ["grill"], 1, 5, "spatula_iron", 0, 5], "fork_trident": ["Long Fork", ["grill"], 7, 13, "fork_trident", 1, 160], "spatula_inferno": ["Well Done", ["grill"], 20, 34, "spatula_inferno", 2, 400], "spatula_inferno_e": ["Extremely Well Done", ["grill"], 28, 48, "spatula_inferno", 3, 900],
	"katana_storm": ["Skysplitter", ["samurai"], 40, 72, "katana_storm", 2, 1600], "katana_storm_e": ["The Last Word", ["samurai"], 52, 96, "katana_storm", 3, 3200],
	"pipe_comet": ["Comet, Hollowed", ["crackhead"], 40, 72, "pipe_comet", 2, 1600], "pipe_comet_e": ["Rock Bottom, Rock Top", ["crackhead"], 52, 96, "pipe_comet", 3, 3200],
	"boombox_nova": ["Nova System", ["dancer"], 40, 72, "boombox_nova", 2, 1600], "boombox_nova_e": ["The Drop Itself", ["dancer"], 52, 96, "boombox_nova", 3, 3200],
	"staff_eclipse": ["Umbral Portfolio", ["wizard"], 40, 72, "staff_eclipse", 2, 1600], "staff_eclipse_e": ["Founding Member", ["wizard"], 52, 96, "staff_eclipse", 3, 3200],
	"wand_supernova": ["Supernova", ["magical"], 40, 72, "wand_supernova", 2, 1600], "wand_supernova_e": ["Retirement Plan", ["magical"], 52, 96, "wand_supernova", 3, 3200],
	"spatula_sun": ["Midday", ["grill"], 40, 72, "spatula_sun", 2, 1600], "spatula_sun_e": ["The Actual Sun", ["grill"], 52, 96, "spatula_sun", 3, 3200],
}
const WEAPON_TIERS := {"vagabond": ["staff_branch", "staff_bronze", "staff_bronze", "staff_bronze", "staff_bronze", "staff_bronze"], "samurai": ["katana_iron", "katana_iron", "katana_iron", "katana_dawn", "katana_storm", "katana_storm_e"], "crackhead": ["pipe_glass", "pipe_bent", "bat_nail", "bat_nail_e", "pipe_comet", "pipe_comet_e"], "dancer": ["boombox_small", "mic_ribbon", "boombox_gold", "boombox_gold_e", "boombox_nova", "boombox_nova_e"], "wizard": ["wand_bone", "tome_shadow", "staff_moon", "staff_moon_e", "staff_eclipse", "staff_eclipse_e"], "magical": ["wand_star", "wand_star_u", "wand_star_gold", "wand_star_gold_e", "wand_supernova", "wand_supernova_e"], "grill": ["spatula_iron", "fork_trident", "spatula_inferno", "spatula_inferno_e", "spatula_sun", "spatula_sun_e"]}
const JUNK := {"junk_tusk": ["Olive-Branch Tusk", 6], "junk_shard": ["Painted Shard", 8], "junk_wing": ["Bronze Wing", 12], "junk_horn": ["Ice Horn", 18], "junk_feather": ["Rude Feather", 20], "junk_marble": ["Someone's Nose", 30]}
const RARE_NAMES := ["", "Fine ", "Heroic ", "Mythic "]

func _init() -> void:
	MONSTERS.merge(SocialData.BEASTS)
	NPCS.merge(Story.NPCS)
	QUESTS.merge(Story.QUESTS)
	SHOPS.merge(Story.SHOPS)
	for q in QUESTS: if QUESTS[q]["level"] >= 10 and not QUESTS[q].get("tuned", false): QUESTS[q] = QUESTS[q].duplicate(); QUESTS[q]["xp"] = roundi(QUESTS[q]["xp"] * 0.58); QUESTS[q]["tuned"] = true
	_items()
	_abilities()
	_abilities_high()
	COSMETICS = Cosmetics.build(self)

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
				if r == 1: c1 = c1.lerp(Color("2f4636"), 0.35)
				elif r == 2: c1 = c1.lerp(Color("1d3350"), 0.45); c2 = c2.lightened(0.08)
				elif r == 3: c1 = c1.lerp(Color("35183f"), 0.45); c2 = c2.lerp(Color("9a7a3a"), 0.5)
				ITEMS[id] = {"id": id, "name": "%s%s %s" % [RARE_NAMES[r], d[0], PIECES[sl][s]], "desc": "", "icon": "%s_%s" % [s, sl], "slot": sl, "set": s, "model": "%s_%s" % [s, sl],
					"rarity": r, "ilvl": il, "classes": d[1], "stats": st, "price": roundi((10 + il * 9) * w * (1.0 + r * 0.6)), "dye": [c1, c2], "keep_hair": s in ["blackguard", "yukata", "techwear", "royal", "cafe", "swim", "hype", "intern", "longcoat", "eclipse", "ragged", "ronin", "tweaker"] and sl == "head"}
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

func _abilities_high() -> void:
	var v := "samurai"; var c := "ff8a7a"
	_a("swallow_return", "Swallow Return", "Cut through your target and end up behind it. Resets your combo to Crosswind.", v, 12, {"gcd": false, "cd": 12.0, "potency": 260, "range": 12.0, "through": true, "sets_combo": "first_cut", "anim": "attack_2", "fx": "slash", "color": "cfe4ff"})
	_a("petal_storm", "Petal Storm", "Costs 30 Focus. Petals cut everything around the target and keep cutting.", v, 14, {"potency": 380, "res": -30, "range": 12.0, "shape": "target", "radius": 7.0, "target_status": ["petals", 12.0], "dot": 45, "anim": "attack_3", "fx": "petal", "color": "ffb7c5"})
	_a("perfect_stance", "Perfect Stance", "25% more damage and faster cuts for 15 seconds. Builds 30 Focus.", v, 16, {"gcd": false, "cd": 60.0, "res": 30, "self_status": ["stance", 15.0], "anim": "cheer", "fx": "buff", "color": "ffd98a"})
	_a("thousand_cuts", "A Thousand Cuts, Give or Take", "Costs 100 Focus. Nobody has counted. Nobody has had time.", v, 20, {"potency": 1700, "cast": 0.8, "res": -100, "range": 8.0, "shape": "target", "radius": 6.0, "hits": 8, "anim": "iaijutsu", "fx": "dawn", "color": "ff5a6e"})
	v = "crackhead"; c = "c6f06a"
	_a("cart_ram", "Borrowed Shopping Cart", "Ride it into the target and everyone behind the target.", v, 12, {"gcd": false, "cd": 16.0, "potency": 320, "range": 18.0, "dash": true, "shape": "target", "radius": 4.5, "target_status": ["stun", 1.5], "anim": "attack_3", "fx": "burst", "color": "b8c4d0"})
	_a("astral_gravy", "Astral Gravy", "Substance. Your hits echo for 60% for 10 s. You can see the echoes. They wave. +45 Tweak.", v, 14, {"gcd": false, "cd": 55.0, "res": 45, "self_status": ["gravy", 10.0], "anim": "consume", "fx": "drug", "color": "c78bff"})
	_a("group_discount", "Group Discount", "Ends any comedown, clears all Tweak and heals 20%.", v, 16, {"gcd": false, "cd": 60.0, "heal": 0.2, "sober": true, "anim": "cheer", "fx": "buff", "color": "9be15d"})
	_a("whole_bag", "The Whole Bag", "Every substance at once. No crash until later. Later is bad.", v, 20, {"gcd": false, "cd": 120.0, "all_highs": true, "anim": "consume", "fx": "drug", "color": "ffe66b"})
	v = "dancer"; c = "4fd6e8"
	_a("gravity_slide", "Gravity Slide", "Dance. Pulls everything near the target together.", v, 12, {"potency": 200, "gcd_len": 2.0, "range": 22.0, "shape": "target", "radius": 9.0, "pull": true, "step": "slide", "anim": "dance_3", "fx": "note", "color": "a58bff", "res": 8})
	_a("mosh_pit", "Mosh Pit", "Costs 40 Hype. You are the pit.", v, 14, {"potency": 460, "res": -40, "shape": "self", "radius": 8.0, "hits": 4, "anim": "dance_2", "fx": "moon", "color": "ff5cc8"})
	_a("autotune", "Autotune", "Dance 40% faster for 12 seconds.", v, 16, {"gcd": false, "cd": 60.0, "res": 20, "self_status": ["autotune", 12.0], "anim": "cheer", "fx": "buff", "color": "5ce8ff"})
	_a("festival_season", "Festival Season", "Costs 100 Hype. Fireworks, lasers, a line for the toilets.", v, 20, {"potency": 1900, "res": -100, "range": 22.0, "shape": "target", "radius": 11.0, "hits": 5, "anim": "dance_6", "fx": "drop", "color": "ffe45c"})
	v = "wizard"; c = "a06bff"
	_a("compound_interest", "Compound Interest", "Spreads your Hex to everything near the target.", v, 12, {"potency": 160, "mp": 600, "range": 25.0, "shape": "target", "radius": 8.0, "target_status": ["hex", 18.0], "dot": 55, "anim": "cast_release", "fx": "burst", "color": "9bff7a", "res": 10})
	_a("shadow_loan", "Shadow Loan", "Restores all MP. Costs 15% of your HP. Read the terms.", v, 14, {"gcd": false, "cd": 45.0, "mp_gain": 10000, "hp_cost": 0.15, "anim": "cheer", "fx": "buff", "color": "7a4fd0"})
	_a("umbral_audit", "Umbral Audit", "Hits an area. Audited targets take 20% more damage for 15 seconds.", v, 16, {"potency": 420, "cast": 1.8, "mp": 900, "range": 25.0, "shape": "target", "radius": 7.0, "target_status": ["audit", 15.0], "anim": "cast_release", "fx": "coinrain", "color": "ffd35c", "res": 20})
	_a("hostile_takeover", "Hostile Takeover", "Costs 100 Clout. The night buys everything in the area.", v, 20, {"potency": 2300, "cast": 2.6, "res": -100, "range": 25.0, "shape": "target", "radius": 10.0, "hits": 3, "anim": "cast_release", "fx": "drop", "color": "6a2cff"})
	# Magical Intern
	v = "magical"; c = "ff8fc0"
	_a("star_memo", "Star Memo", "A short, pointed note.", v, 1, {"potency": 155, "gcd_len": 2.2, "range": 24.0, "anim": "sparkle_cast", "fx": "star", "color": c, "res": 5})
	_a("sparkle_invoice", "Sparkle Invoice", "Combo: Star Memo. Payable at once.", v, 2, {"potency": 120, "gcd_len": 2.2, "combo": "star_memo", "combo_potency": 270, "range": 24.0, "anim": "attack_2", "fx": "star", "color": "ffd76a", "res": 9})
	_a("coffee_break", "Coffee Break", "Restores 30% HP. Four minutes, legally.", v, 3, {"gcd": false, "cd": 28.0, "heal": 0.3, "anim": "consume", "fx": "buff", "color": "d8a878"})
	_a("ribbon_binding", "Ribbon Binding", "Ties the target up in red tape. Slows it.", v, 4, {"potency": 190, "gcd_len": 2.2, "range": 24.0, "target_status": ["slow", 7.0], "anim": "sparkle_cast", "fx": "bolt", "color": "ff5a8a", "res": 8})
	_a("glitter_sheet", "Glitter Spreadsheet", "Fills every cell around the target.", v, 5, {"potency": 210, "cast": 1.2, "range": 24.0, "shape": "target", "radius": 6.0, "anim": "cast_release", "fx": "stars", "color": "9fe8ff", "res": 10})
	_a("reply_all", "Reply All", "A cone. Nobody asked. Everybody suffers.", v, 6, {"potency": 250, "shape": "cone", "radius": 11.0, "range": 11.0, "anim": "attack_3", "fx": "burst", "color": "ffb0e0", "res": 8})
	_a("emergency_cape", "Emergency Cape", "Leap back 9 m and take half damage for 5 seconds.", v, 7, {"gcd": false, "cd": 22.0, "blink": -9.0, "self_status": ["ward", 5.0], "anim": "jump", "fx": "buff", "color": c})
	_a("unpaid_overtime", "Unpaid Overtime", "Work 25% faster for 12 seconds. Builds 35 Overtime.", v, 8, {"gcd": false, "cd": 50.0, "res": 35, "self_status": ["overtime", 12.0], "anim": "cheer", "fx": "buff", "color": "ffd76a"})
	_a("transformation", "Transformation Sequence", "Costs 100 Overtime. For 18 seconds you are what the job advert promised: 55% more damage, faster, healing.", v, 10, {"gcd": false, "cd": 5.0, "res": -100, "self_status": ["transformed", 18.0], "anim": "transform", "fx": "transform", "color": c})
	_a("heart_laser", "Performance Review", "A beam straight through the target. Constructive.", v, 12, {"potency": 560, "cast": 1.8, "range": 26.0, "shape": "target", "radius": 3.0, "anim": "cast_release", "fx": "laser", "color": "ff5a9e", "res": 15})
	_a("motivational_poster", "Motivational Poster", "Hang in there: 20% more damage, 15% less taken, 15 seconds.", v, 14, {"gcd": false, "cd": 60.0, "self_status": ["motivated", 15.0], "anim": "cheer", "fx": "buff", "color": "7fe0a0"})
	_a("deadline", "Deadline", "Approaches over 15 seconds. The target takes 10% more damage from dread.", v, 16, {"potency": 150, "gcd_len": 2.2, "range": 24.0, "target_status": ["deadline", 15.0], "dot": 75, "anim": "sparkle_cast", "fx": "bolt", "color": "ff4a4a", "res": 10})
	_a("quarterly_miracle", "Quarterly Miracle", "Costs 60 Overtime. Falls from the sky, on target, under budget.", v, 20, {"potency": 1500, "cast": 1.6, "res": -60, "range": 26.0, "shape": "target", "radius": 9.0, "hits": 5, "anim": "ultimate", "fx": "stars", "color": "ffe27a"})
	# Grillmaster
	v = "grill"; c = "ff9a5c"
	_a("spatula_slap", "Spatula Slap", "Flat, firm, fair.", v, 1, {"potency": 145, "range": 3.6, "anim": "attack_1", "fx": "slash", "color": c, "res": 4})
	_a("flip_it", "Flip It", "Combo: Spatula Slap. Once per side.", v, 2, {"potency": 110, "combo": "spatula_slap", "combo_potency": 230, "range": 3.6, "anim": "attack_2", "fx": "slash", "color": c, "res": 10})
	_a("tongs_throw", "Tongs Throw", "Click them twice first. It is the law.", v, 3, {"potency": 120, "range": 20.0, "anim": "cast_release", "fx": "bolt", "color": "d0d4dc", "res": 5})
	_a("medium_rare", "Medium Rare", "Combo: Flip It. Builds 25 Heat and heals 4%.", v, 4, {"potency": 110, "combo": "flip_it", "combo_potency": 320, "range": 3.6, "heal": 0.04, "anim": "attack_3", "fx": "burst", "color": "ff5a3c", "res": 25})
	_a("apron_authority", "Apron of Authority", "Half damage for 10 seconds, and attackers burn themselves on you.", v, 5, {"gcd": false, "cd": 40.0, "self_status": ["apron", 10.0], "res": 10, "anim": "cheer", "fx": "buff", "color": "c8402f"})
	_a("grease_fire", "Grease Fire", "Costs 40 Heat. Sets everything around you alight.", v, 6, {"potency": 260, "shape": "self", "radius": 7.0, "res": -40, "target_status": ["burning", 10.0], "dot": 40, "anim": "attack_3", "fx": "firering", "color": "ff7a2c"})
	_a("dad_joke", "Dad Joke", "Stuns everything nearby for 3 seconds. Does not work on bosses. They have heard it.", v, 7, {"gcd": false, "cd": 35.0, "potency": 60, "shape": "self", "radius": 9.0, "target_status": ["stun", 3.0], "anim": "talk", "fx": "burst", "color": "fff1a8"})
	_a("cold_one", "A Cold One", "Restores 35% HP. Alcohol free. He is driving.", v, 8, {"gcd": false, "cd": 40.0, "heal": 0.35, "anim": "consume", "fx": "buff", "color": "8fd6ff"})
	_a("propane", "Propane", "Costs 50 Heat. And propane accessories.", v, 10, {"potency": 780, "res": -50, "range": 5.0, "shape": "target", "radius": 4.0, "anim": "shield_bash", "fx": "firering", "color": "4fb4ff"})
	_a("charcoal_dash", "Charcoal Dash", "Rush the target through your own smoke.", v, 12, {"gcd": false, "cd": 14.0, "potency": 240, "range": 20.0, "dash": true, "res": 10, "anim": "shield_bash", "fx": "slash", "color": "6a5a5a"})
	_a("thermostat", "Nobody Touches the Thermostat", "Invulnerable for 5 seconds.", v, 14, {"gcd": false, "cd": 90.0, "self_status": ["thermostat", 5.0], "anim": "cheer", "fx": "buff", "color": "ffe27a"})
	_a("smoke_screen", "Smoke Screen", "Everything nearby takes 15% more damage for 10 seconds and cannot find you.", v, 16, {"potency": 300, "shape": "self", "radius": 8.0, "target_status": ["mark", 10.0], "anim": "attack_3", "fx": "burst", "color": "9a9aa8", "res": 15})
	_a("summer_cookout", "Summer Cookout", "Costs 100 Heat. Feeds you. Ends them.", v, 20, {"potency": 1700, "res": -100, "shape": "self", "radius": 11.0, "hits": 4, "heal": 0.3, "anim": "ultimate", "fx": "firering", "color": "ff9a2c"})

## Limit Breaks: [name, shout, potency, radius, colour, fx]
const LIMITS := {
	"vagabond": ["Everything I Own", "It is one stick!", 2200, 8.0, "ffd98a", "burst"], "samurai": ["Horizon, Divided", "Look away.", 2800, 14.0, "ff5a6e", "dawn"],
	"crackhead": ["I Know a Shortcut", "Trust me!", 2600, 11.0, "9be15d", "drop"], "dancer": ["Encore of Encores", "One more song!", 2600, 13.0, "ff5cc8", "drop"],
	"wizard": ["We Own the Night", "Terms and conditions!", 2900, 13.0, "7a3cff", "drop"], "magical": ["Letter of Resignation", "Effective immediately!", 2700, 13.0, "ff8fc0", "stars"], "grill": ["Lid Off", "Stand back, kids!", 2400, 13.0, "ff7a2c", "firering"]}

func _a(id: String, nm: String, desc: String, cls: String, level: int, d: Dictionary) -> void:
	var a := {"id": id, "name": nm, "desc": desc, "icon": id, "cls": cls, "level": level, "cast": 0.0, "gcd": true, "gcd_len": 2.5, "cd": 0.0, "mp": 0, "range": 0.0, "radius": 0.0, "potency": 0,
		"shape": "single", "res": 0, "combo": "", "combo_potency": 0, "anim": "", "fx": "", "hits": 1, "heal": 0.0, "step": "", "also": []}
	a.merge(d, true)
	a["color"] = Color(a["color"])
	ABILITIES[id] = a
