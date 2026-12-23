class_name Cosmetics
## Everything that changes how you look and nothing that changes how strong you are. Built into DB.COSMETICS.
const KINDS := ["outfit", "hair", "haircolor", "eyes", "head", "back", "aura", "weapon", "dye", "pet", "mount", "title"]
const PRICE := {"gold": [120, 350, 900, 2400], "stardust": [6, 14, 28, 50]}

static func build(db) -> Dictionary:
	var c := {}
	var add := func(id: String, kind: String, nm: String, rar: int, cur: String, desc := "", extra := {}):
		var d := {"id": id, "kind": kind, "name": nm, "desc": desc, "rarity": rar, "currency": cur, "price": PRICE[cur][rar] if PRICE.has(cur) else 0, "icon": "cos_" + id, "model": id, "source": "Boutique" if cur != "none" else "Earned"}
		d.merge(extra, true)
		c[id] = d
	# full outfits
	add.call("yukata", "outfit", "Festival Yukata", 2, "stardust", "For fireworks, or for causing them.")
	add.call("techwear", "outfit", "Rooftop Techwear", 2, "stardust", "Forty pockets. No idea what is in thirty of them.")
	add.call("royal", "outfit", "Heir Apparent", 3, "stardust", "You are not royalty. The coat disagrees.")
	add.call("cafe", "outfit", "Table for One", 1, "none", "Madame Chroma's idea of a starter outfit.", {"source": "Quest: First Impressions"})
	add.call("intern_look", "outfit", "Magical Overtime", 2, "gold", "Business sparkle.", {"model": "intern"})
	add.call("grill_look", "outfit", "Lord of the Patio", 2, "gold", "Smells of victory and rosemary.", {"model": "grill"})
	add.call("ronin_look", "outfit", "Lone Blade", 2, "stardust", "The road, tailored.", {"model": "ronin"})
	add.call("shadow_look", "outfit", "Provisional Wizard", 1, "gold", "Hat included. Chain on loan.", {"model": "shadow"})
	add.call("hype_look", "outfit", "Front Row", 1, "gold", "Loud in every light.", {"model": "hype"})
	add.call("kolossus_look", "outfit", "Load-Bearing", 3, "none", "Worn by the thing you broke.", {"model": "kolossus", "source": "Defeat Kolossus"})
	add.call("eclipse_look", "outfit", "Total Eclipse", 3, "none", "Blocks out the competition.", {"model": "eclipse", "source": "Defeat Mnemon"})
	add.call("skylander_look", "outfit", "Cloud Nine", 2, "gold", "Nine is the cheap one.", {"model": "skylander"})
	add.call("longcoat", "outfit", "Oxblood Longcoat", 2, "gold", "Buttons on both sides, for people who cannot decide.")
	add.call("blackguard", "outfit", "The Blackguard", 3, "stardust", "Forged for a villain who then took up gardening.")
	add.call("swim", "outfit", "Kallisto Cove", 1, "gold", "For the beach, or for making a point in a dungeon.")
	# hair
	var hn := ["Short Notice", "Long Story", "High Ground", "Double Trouble", "Clean Cut", "Final Form", "Slow Braid", "Half Decided", "Cloud Puffs", "Left Unsaid", "Needlework", "Undertow", "Swept Away", "Straight Answer", "Halfway There", "Howl"]
	for i in 16:
		add.call("hair_%02d" % (i + 1), "hair", hn[i], 0 if i < 6 else 1, "none" if i < 6 else "gold", "", {"value": i + 1, "source": "Known from the start" if i < 6 else "Boutique", "free": i < 6})
	for d in [["hc_starlight", "Starlight", "d9dce4", 1], ["hc_sakura", "Sakura", "c98a92", 1], ["hc_ocean", "Deep Ocean", "22405f", 1], ["hc_ember", "Ember", "a83a16", 1], ["hc_mint", "Sea Mist", "7f9f92", 1], ["hc_royal", "Royal Violet", "4a2c6e", 2], ["hc_gold", "Solid Gold", "c9a04a", 2], ["hc_void", "The Void", "0b0a0e", 2], ["hc_cherry", "Cherry Cola", "4a0f18", 1], ["hc_sky", "Clear Sky", "7f9db4", 1]]:
		add.call(d[0], "haircolor", d[1], d[3], "gold", "", {"color": d[2]})
	for d in [["ec_ruby", "Ruby", "ff3b5c", 1], ["ec_sun", "Sunlit", "ffc53a", 1], ["ec_ice", "Ice", "8fe6ff", 1], ["ec_leaf", "New Leaf", "6fe05a", 1], ["ec_violet", "Twilight", "a86bff", 1], ["ec_white", "Blank Page", "f2f0ff", 2]]:
		add.call(d[0], "eyes", d[1], d[3], "gold", "", {"color": d[2]})
	# worn on the head
	for d in [["glasses_round", "Reading Between Lines", 0, "gold"], ["shades_star", "Future Too Bright", 1, "gold"], ["cat_ears", "Not a Cat", 1, "gold"], ["flower_crown", "Quiet Laurel", 1, "gold"], ["headphones", "Do Not Disturb", 1, "gold"], ["mask_fox", "Festival Fox", 2, "stardust"], ["crown_tiny", "Small Kingdom", 2, "stardust"], ["horns_neon", "Old Trouble", 2, "stardust"], ["halo_gold", "Benefit of the Doubt", 3, "none"]]:
		add.call(d[0], "head", d[1], d[2], d[3], "", {"source": "Quest: Overdue"} if d[0] == "halo_gold" else {})
	add.call("grill_hat", "head", "Chef's Visor", 1, "none", "Commands respect within three metres.", {"model": "", "gear_head": "grill_head", "source": "Quest: Secret Ingredient"})
	# backs
	for d in [["frog_pack", "Everything I Own", 1, "gold", "Contains a bedroll, a lantern and regret."], ["cape_star", "Night Watch Cape", 2, "gold", "Heavy wool. Billows on request."], ["wings_paper", "Clockwork Wings", 2, "stardust", "Wind before use."], ["balloon_bunch", "Lift Assist", 1, "stardust", "A folded glider. Technically a safety device."], ["sword_huge", "Compensation", 2, "stardust", "You cannot use it. You can barely stand."], ["wings_feather", "Storm Saint's Wings", 3, "none", "A gift from Aello."], ["wings_neon", "Nightwing Membranes", 3, "stardust", "They hum in the dark."]]:
		add.call(d[0], "back", d[1], d[2], d[3], d[4], {"source": "Quest: Final Encore"} if d[0] == "wings_feather" else {})
	# auras: drawn by Aura
	for d in [["aura_petals", "Falling Petals", 1, "gold", "e8d8d4"], ["aura_notes", "Fireflies", 1, "gold", "d8e88a"], ["aura_snow", "Cold Personality", 1, "gold", "dff2ff"], ["aura_embers", "Smouldering", 2, "gold", "ff7a3c"], ["aura_coins", "Liquid Assets", 2, "stardust", "ffcf4d"], ["aura_stars", "Stargazer", 2, "stardust", "9fb8ff"], ["aura_lightning", "Static Issue", 3, "stardust", "8fe8ff"], ["aura_shadow", "Edge", 3, "stardust", "7a3cff"], ["aura_power", "Barely Contained", 3, "stardust", "ffe27a"], ["aura_ink", "Unfinished", 3, "none", "e8e4ff"]]:
		add.call(d[0], "aura", d[1], d[2], d[3], "", {"color": d[4], "source": "Defeat Mnemon"} if d[0] == "aura_ink" else {"color": d[4]})
	# weapon looks: only shown when the class can hold them
	for w in db.WEAPONS:
		var it: Array = db.WEAPONS[w]
		if not c.has("w_" + it[4]):
			add.call("w_" + it[4], "weapon", it[0], it[5], "none", "Unlocked by owning the weapon.", {"model": it[4], "classes": it[1], "source": "Obtain the weapon", "icon": it[4]})
	for d in [["dye_white", "Bone White", "c9c1b0"], ["dye_black", "Ink Black", "111115"], ["dye_red", "Oxblood", "4a1216"], ["dye_blue", "Harbour Blue", "1d3350"], ["dye_teal", "Deep Teal", "173c3c"], ["dye_green", "Olive", "3b4028"], ["dye_yellow", "Old Straw", "a08a4a"], ["dye_orange", "Terracotta", "8a4224"], ["dye_pink", "Dusty Rose", "9a6066"], ["dye_violet", "Bishop Violet", "35203f"], ["dye_sky", "Storm Grey", "6c7681"], ["dye_brown", "Tobacco", "4a3020"], ["dye_gold", "Gilded", "a87c34"], ["dye_mint", "Lichen", "7a8a72"]]:
		add.call(d[0], "dye", d[1], 0 if d[0] != "dye_gold" else 2, "gold", "Colours the main cloth of what you wear.", {"color": d[2]})
	for d in [["pet_mochi", "Mochi", 1, "none", "Asleep in most situations.", "Quest: Picnic at Altitude"], ["pet_sprout", "Sprout", 1, "gold", "Photosynthesises at you."], ["pet_owlet", "Professor Hoo", 2, "stardust", "Has notes on your technique."], ["pet_ember", "Ember", 3, "stardust", "A very small dragon with very large plans."], ["pet_kolossling", "Kolossling", 2, "none", "It is not angry yet.", "Defeat Kolossus"], ["pet_moth", "Lantern Moths", 2, "stardust", "A pair. They will not be separated, and neither will you and the lamp."], ["pet_cat", "Palace Cat", 2, "gold", "The collar is real gold. The affection is on loan."]]:
		add.call(d[0], "pet", d[1], d[2], d[3], d[4], {"source": d[5]} if d.size() > 5 else {})
	for d in [["mount_stag", "Bronze Stag", 2, "gold", "Unlocks riding with G. Clanks."], ["mount_swan", "Black War Swan", 2, "stardust", "Trained for battle. Prefers bread."], ["mount_broom", "Executive Broom", 2, "stardust", "Affiliates only. Nobody checks."], ["mount_cloud", "Storm Serpent", 3, "none", "It puts you back when you fall.", "Quest: Final Encore"], ["mount_nightwing", "Nightwing", 3, "stardust", "It eats lamplight. Please walk it regularly."], ["mount_airship", "Two-Seat Sky Launch", 3, "gold", "The second seat is for whoever has to read the map."]]:
		add.call(d[0], "mount", d[1], d[2], d[3], d[4], {"source": d[5]} if d.size() > 5 else {})
	for d in [["title_newcomer", "No Appointments", "Known from the start"], ["title_finisher", "The One Who Finished", "Quest: To Be Continued"], ["title_sommelier", "Jar Sommelier", "Quest: Jar Diplomacy"], ["title_overtime", "Paid in Exposure", "Quest: Other Duties as Assigned"], ["title_event", "Ecological Event", "Achievement"], ["title_untouchable", "Untouchable", "Achievement"], ["title_mainchar", "Main Character", "Achievement"], ["title_keeper", "Keeper", "Achievement"], ["title_hats", "Of Many Hats", "Achievement"], ["title_nohit", "Not a Scratch", "Achievement"], ["title_icon", "Style Icon", "Achievement"], ["title_gravity", "Friend of Gravity", "Achievement"]]:
		add.call(d[0], "title", d[1], 1, "none", "", {"source": d[2], "icon": "title", "free": d[0] == "title_newcomer"})
	return c
