extends Node
## Rules that must hold: classes, cosmetics, economy, saves. godot --headless res://tests/systems.tscn
var bad := 0
func ok(c: bool, t: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", t)
func _ready() -> void:
	Game.bot = true
	var P: String = Game.SAVE_PATH
	Game.start_new({"name": "T", "race": "cindral", "cls": "dancer"})
	var c: Dictionary = Game.char
	ok(Game.class_unlocked("dancer") and not Game.class_unlocked("wizard"), "only own class at start")
	ok(not Game.switch_class("wizard"), "locked class refuses")
	Game._unlock_starters()
	ok(not Game.class_unlocked("samurai"), "samurai is not a starter unlock")
	Game.add_xp(400)
	var lv: int = c["level"]; var weapon: int = c["equipment"]["weapon"]
	ok(lv >= 2, "xp gives levels")
	ok(Game.switch_class("wizard") and c["level"] == 1 and c["cls"] == "wizard", "wizard starts at 1")
	ok(Game.item(c["equipment"]["weapon"])["classes"] == ["wizard"], "wizard holds a wizard weapon")
	ok(Game.is_equipped(weapon) and not Game.sell(weapon), "gear of another class cannot be sold")
	ok(Game.switch_class("dancer") and c["level"] == lv and c["equipment"]["weapon"] == weapon, "dancer comes back as left")
	ok(not Game.can_equip(DB.ITEMS["wand_bone"]), "dancer cannot hold a wand")
	Game.switch_class("vagabond")
	while c["cls"] == "vagabond": Game.add_xp(300)
	ok(c["cls"] == "samurai" and c["level"] == 10, "vagabond becomes samurai at 10")
	Game.switch_class("vagabond"); Game.add_xp(99999)
	ok(c["level"] == 10 and c["cls"] == "vagabond", "vagabond caps at 10 and stays")
	Game.switch_class("samurai")
	for i in 60: Game.add_xp(99999)
	ok(c["level"] == 20, "samurai reaches 20")
	c["gold"] = 100000; c["stardust"] = 0
	ok(not Game.cos_buy("yukata"), "no stardust, no yukata")
	Game.add_stardust(5000)
	ok(Game.cos_buy("yukata") and not Game.cos_buy("yukata"), "buy once only")
	Game.cos_wear("yukata")
	ok(Game.appearance()["equipment"].get("body", {}).get("model", "") in ["yukata_body", ""], "outfit overrides armour look")
	var power: int = Game.total_stats()["power"]
	Game.cos_remove("outfit")
	ok(power == Game.total_stats()["power"], "cosmetics never change stats")
	ok(Game.cos_try({"haircolor": "hc_void"})["look"]["hair_color"] == Color("0b0a0e") and not c["cos"]["worn"].has("haircolor"), "try-on does not equip")
	var n := 0; var seen := {}
	while n < 200:
		var id: String = Game.fountain_draw()
		if id == "": break
		ok(not seen.has(id), "fountain gives " + id) if seen.has(id) else null
		seen[id] = true; n += 1
	var left := 0
	for r in Game.fountain_pool().values(): left += r.size()
	ok(left == 0, "fountain empties without duplicates (%d draws)" % n)
	var sum := 0.0
	for b in Game.bounties(): sum += 1
	ok(sum == 3.0, "three bounties")
	Game.accept_bounty("b0")
	var snap := JSON.stringify([c["classes"], c["cos"], c["stardust"], c["unlocked"], c["bounties"]])
	Game.save_game(); Game.char = {}
	ok(Game.load_game(), "loads")
	c = Game.char
	ok(JSON.stringify([c["classes"], c["cos"], c["stardust"], c["unlocked"], c["bounties"]]) == snap, "save round trip is exact")
	# a save from the first version
	var old := {"name": "Old", "race": "fennari", "cls": "samurai", "build": 0.4, "height": 1.0, "hair": 2, "skin": "e0b088", "hair_color": "3a2a20", "eye_color": "5a8f6a", "accent": "b8893c", "level": 10, "xp": 0, "gold": 55,
		"equipment": {"weapon": 1}, "inventory": [{"uid": 1, "id": "katana_iron"}], "quests": {"mq1": {"step": 0, "count": [4], "done": true}}, "playtime": 9.0, "pos": [1, 30, 1], "stones": ["city"], "next_uid": 2}
	var f := FileAccess.open(P, FileAccess.WRITE); f.store_string(JSON.stringify(old)); f.close()
	ok(Game.load_game() and Game.class_unlocked("vagabond") and Game.char["level"] == 10, "old save loads and keeps its vagabond")
	ok(Game.switch_class("vagabond") and Game.char["equipment"].has("weapon"), "old save can switch class")
	# data integrity
	for cl in DB.CLASSES:
		for a in DB.CLASSES[cl]["hotbar"] + DB.CLASSES[cl]["hotbar2"]: if a != "" and not DB.ABILITIES.has(a): ok(false, "ability " + a)
		for s in DB.CLASSES[cl]["start_gear"].values(): if not DB.ITEMS.has(s): ok(false, "item " + s)
	for q in DB.QUESTS:
		var d: Dictionary = DB.QUESTS[q]
		for w in [d["giver"], d["turn_in"]]: if not DB.NPCS.has(w): ok(false, q + " npc " + w)
		if d["after"] != "" and not DB.QUESTS.has(d["after"]): ok(false, q + " after")
		for o in d["objectives"]:
			if o["type"] == "kill" and not DB.MONSTERS.has(o["target"]): ok(false, q + " monster")
			if o["type"] == "collect" and not DB.OBJECTS.has(o["target"]): ok(false, q + " object")
		for r in d["rewards"]:
			if String(r).begins_with("cos:"): ok(DB.COSMETICS.has(String(r).substr(4)), q + " " + r) if not DB.COSMETICS.has(String(r).substr(4)) else null
			elif r != "wings_token" and not DB.ITEMS.has(Game._reward(r, d["level"])): ok(false, q + " reward " + r)
		for pg in Game.parse_pages(d["giver"], d["intro"] + d["outro"]): if not (pg["who"] == "player" or DB.NPCS.has(pg["who"])): ok(false, q + " speaker " + pg["who"])
	for m in DB.MONSTERS: for dd in DB.MONSTERS[m]["drops"]: if not (DB.SETS.has(dd) or DB.ITEMS.has(dd)): ok(false, m + " drop " + dd)
	for a in DB.ABILITIES.values(): for k in ["self_status", "target_status"]: if a.has(k) and not DB.STATUSES.has(a[k][0]): ok(false, a["id"] + " status")
	print("RESULT ", "OK" if bad == 0 else "FAILED %d" % bad)
	get_tree().quit(bad)
