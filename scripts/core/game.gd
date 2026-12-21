extends Node
## Runtime state, progression, inventory, quests, dialogue and saving. UI talks only to this, DB and the units.

signal char_changed
signal stats_changed
signal inventory_changed
signal equipment_changed
signal quests_changed
signal target_changed(target)
signal log_line(text: String, kind: String)      # kind: info, combat, hurt, loot, quest, error
signal toast(title: String, subtitle: String)
signal level_up(level: int)
signal job_changed(cls: String)
signal damage_number(world_pos: Vector3, amount: int, kind: String)   # hit, crit, hurt, heal, dot, miss
signal dialogue_opened(npc_id: String, pages: Array, options: Array)  # options: [{id, text}]
signal dialogue_closed
signal shop_opened(shop_id: String)
signal zone_changed(zone: String)
signal player_died
signal player_respawned
signal cast_started(who, cast_name: String, time: float)
signal cast_ended(who, ok: bool)
signal boss_engaged(boss)
signal boss_ended
signal ui_mode_changed(open: bool)
signal world_requested      # boot listens: character is ready, enter the world
signal title_requested      # boot listens: back to title

const MAX_LEVEL := 10
const BAG_SIZE := 48
const SAVE_PATH := "user://save.json"
const ZONE_NAMES := {"akropolis": "Akropolis", "southern_groves": "The Southern Groves", "northern_pass": "The Northern Pass", "kolossus_arena": "The Unfinished Yard"}

var char: Dictionary = {}
var player = null
var world = null
var zone := ""
var stones: Array = ["city"]
var settings := {"mouse": 1.0, "volume": 0.7, "music": 0.5, "quality": 2, "invert_y": false}
var _next_uid := 1
var _ui_open := {}
var _dlg_npc := ""
var _dlg_quest := ""
var _save_t := 0.0

func _ready() -> void:
	_load_settings()

func _process(dt: float) -> void:
	if player and not player.dead:
		char["playtime"] = float(char.get("playtime", 0.0)) + dt
		_save_t += dt
		if _save_t > 45.0:
			save_game()

# ---------- character ----------
func start_new(d: Dictionary) -> void:
	var cls: String = d.get("cls", "vagabond")
	char = {"name": "Nameless", "race": "akropolitan", "cls": cls, "build": 0.4, "height": 1.0, "hair": 1, "skin": Color("e0b088"), "hair_color": Color("3a2a20"), "eye_color": Color("5a8f6a"), "accent": Color("b8893c")}
	char.merge(d, true)
	char.merge({"level": 1, "xp": 0, "gold": 50, "equipment": {}, "inventory": [], "quests": {}, "playtime": 0.0, "pos": null}, true)
	_next_uid = 1
	stones = ["city"]
	for slot in DB.CLASSES[cls]["start_gear"]:
		var u := _grant(DB.CLASSES[cls]["start_gear"][slot])
		char["equipment"][slot] = u
	for i in 3: _grant("potion")
	save_game()
	world_requested.emit()

func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)

func save_game() -> void:
	_save_t = 0.0
	if char.is_empty(): return
	var d := char.duplicate(true)
	for k in ["skin", "hair_color", "eye_color", "accent"]: d[k] = (d[k] as Color).to_html(false)
	if player and is_instance_valid(player) and not player.dead:
		var p: Vector3 = player.global_position
		d["pos"] = [p.x, p.y, p.z]
	d["stones"] = stones
	d["next_uid"] = _next_uid
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(d))

func load_game() -> bool:
	if not has_save(): return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(d) != TYPE_DICTIONARY or not d.has("cls") or not DB.CLASSES.has(d["cls"]): return false
	for k in ["skin", "hair_color", "eye_color", "accent"]: d[k] = Color(String(d[k]))
	for k in ["level", "xp", "gold", "hair"]: d[k] = int(d[k])
	for it in d["inventory"]: it["uid"] = int(it["uid"])
	for s in d["equipment"]: d["equipment"][s] = int(d["equipment"][s])
	for q in d["quests"].values():
		q["done"] = bool(q["done"])
		q["count"] = q["count"].map(func(x): return int(x))
	stones = d.get("stones", ["city"])
	_next_uid = int(d.get("next_uid", 1000))
	char = d
	world_requested.emit()
	return true

func return_to_title() -> void:
	save_game()
	_ui_open.clear()
	title_requested.emit()

func xp_needed(level: int) -> int:
	return roundi(100.0 * pow(level, 1.35))

func add_xp(n: int) -> void:
	if char["level"] >= MAX_LEVEL or n <= 0: return
	char["xp"] += n
	log_line.emit("You gain %d experience." % n, "info")
	while char["level"] < MAX_LEVEL and char["xp"] >= xp_needed(char["level"]):
		char["xp"] -= xp_needed(char["level"])
		char["level"] += 1
		if player: player.refresh_stats(true)
		level_up.emit(char["level"])
		Sfx.play("level")
		for a in DB.ABILITIES.values():
			if a["cls"] == char["cls"] and a["level"] == char["level"]:
				toast.emit("New ability: " + a["name"], a["desc"])
	if char["level"] >= MAX_LEVEL:
		char["xp"] = 0
		if char["cls"] == "vagabond": _become_samurai()
	stats_changed.emit()

func _become_samurai() -> void:
	char["cls"] = "samurai"
	var g: Dictionary = DB.CLASSES["samurai"]["start_gear"]
	for slot in g:
		char["equipment"][slot] = _grant(g[slot], true)
	if player: player.transform_job()
	job_changed.emit("samurai")
	log_line.emit("The road ends here. You are now a Samurai.", "quest")
	inventory_changed.emit()
	equipment_changed.emit()
	char_changed.emit()

func total_stats() -> Dictionary:
	var s := {"power": 3 + int(char["level"]) * 2, "vitality": 4 + int(char["level"]) * 2, "crit": 5, "haste": 0, "ilvl": 0}
	for k in DB.RACES[char["race"]]["bonus"]: s[k] += DB.RACES[char["race"]]["bonus"][k]
	for slot in char["equipment"]:
		var it := item(char["equipment"][slot])
		if it.is_empty(): continue
		for k in it["stats"]: s[k] = s.get(k, 0) + it["stats"][k]
		s["ilvl"] += it["ilvl"]
	s["ilvl"] = roundi(s["ilvl"] / 6.0)
	s["max_hp"] = 200 + int(char["level"]) * 60 + s["vitality"] * 8
	s["max_mp"] = 10000
	return s

# ---------- items ----------
func item(uid) -> Dictionary:
	for e in char.get("inventory", []):
		if int(e["uid"]) == int(uid):
			var d: Dictionary = DB.ITEMS[e["id"]].duplicate()
			d["uid"] = int(uid)
			return d
	return {}

func is_equipped(uid) -> bool:
	return char["equipment"].values().has(int(uid))

func bag() -> Array:
	return char["inventory"].filter(func(e): return not is_equipped(e["uid"]))

func _grant(id: String, force := false) -> int:
	if not force and char["inventory"].size() - char["equipment"].size() >= BAG_SIZE:
		log_line.emit("Your bags are full. The %s is left behind." % DB.ITEMS[id]["name"], "error")
		return -1
	var u := _next_uid
	_next_uid += 1
	char["inventory"].append({"uid": u, "id": id})
	return u

func give(id: String) -> bool:
	var u := _grant(id)
	if u < 0: return false
	log_line.emit("You obtain %s." % DB.ITEMS[id]["name"], "loot")
	inventory_changed.emit()
	return true

func can_equip(it: Dictionary) -> bool:
	return not it.is_empty() and it["slot"] in DB.SLOTS and (it["classes"].is_empty() or char["cls"] in it["classes"])

func equip(uid) -> bool:
	var it := item(uid)
	if not can_equip(it):
		log_line.emit("Your class cannot wear that.", "error")
		return false
	char["equipment"][it["slot"]] = int(uid)
	_gear_changed()
	return true

func unequip(slot: String) -> void:
	if slot == "weapon" or not char["equipment"].has(slot): return
	char["equipment"].erase(slot)
	_gear_changed()

func _gear_changed() -> void:
	Sfx.play("equip")
	if player: player.refresh_gear()
	equipment_changed.emit()
	inventory_changed.emit()
	stats_changed.emit()

func use_item(uid) -> bool:
	var it := item(uid)
	if it.is_empty() or it["slot"] != "use" or player == null or player.dead: return false
	if it["id"] == "potion": return player.use_ability_id("potion")
	player.mp = minf(player.max_mp, player.mp + player.max_mp * 0.5)
	_remove(uid)
	Sfx.play("drink")
	return true

func count_item(id: String) -> int:
	return char["inventory"].filter(func(e): return e["id"] == id).size()

func consume_item(id: String) -> bool:
	for e in char["inventory"]:
		if e["id"] == id and not is_equipped(e["uid"]):
			_remove(e["uid"])
			return true
	return false

func _remove(uid) -> void:
	char["inventory"] = char["inventory"].filter(func(e): return int(e["uid"]) != int(uid))
	inventory_changed.emit()

func sell_price(it: Dictionary) -> int:
	return maxi(1, it["price"] / 2)

func sell(uid) -> bool:
	if is_equipped(uid): return false
	var it := item(uid)
	if it.is_empty(): return false
	char["gold"] += sell_price(it)
	_remove(uid)
	Sfx.play("coin")
	stats_changed.emit()
	return true

func buy(shop_id: String, item_id: String) -> bool:
	if not DB.SHOPS.has(shop_id) or not item_id in DB.SHOPS[shop_id]["items"]: return false
	var p: int = DB.ITEMS[item_id]["price"]
	if char["gold"] < p:
		log_line.emit("Not enough gold.", "error")
		return false
	if not give(item_id): return false
	char["gold"] -= p
	Sfx.play("coin")
	stats_changed.emit()
	return true

# ---------- kills and loot ----------
func on_monster_killed(m) -> void:
	var lv: int = m.level
	if not m.is_boss: add_xp(roundi((25 + lv * 14) * clampf(1.0 - (int(char["level"]) - lv - 2) * 0.2, 0.2, 1.0)))
	var g := randi_range(2, 5) + lv * 3 + (400 if m.is_boss else 0)
	char["gold"] += g
	log_line.emit("%s is defeated. %d gold." % [m.display_name, g], "loot")
	for d in m.data["drops"]:
		if DB.SETS.has(d):
			if m.is_boss:
				for i in 3: give("%s_%s%s" % [d, DB.SLOTS[1 + randi() % 5], ["_r", "_e"][randi() % 2]])
				give(DB.WEAPON_TIERS[char["cls"]][3])
			elif randf() < 0.32:
				var own := _class_set()
				var s: String = own if randf() < 0.4 else d
				give("%s_%s%s" % [s, DB.SLOTS[1 + randi() % 5], _roll_rarity(lv)])
			if not m.is_boss and randf() < 0.05: give(DB.WEAPON_TIERS[char["cls"]][clampi(lv / 4, 0, 2)])
		elif randf() < 0.45: give(d)
	if randf() < 0.18: give("potion")
	for q in char["quests"]:
		var st: Dictionary = char["quests"][q]
		if st["done"]: continue
		var obj: Array = DB.QUESTS[q]["objectives"]
		for i in obj.size():
			if obj[i]["type"] == "kill" and obj[i]["target"] == m.id and st["count"][i] < obj[i]["count"]:
				st["count"][i] += 1
				log_line.emit("%s (%d/%d)" % [obj[i]["text"], st["count"][i], obj[i]["count"]], "quest")
				if quest_ready(q):
					toast.emit(DB.QUESTS[q]["name"], "Return to " + DB.NPCS[DB.QUESTS[q]["turn_in"]]["name"])
					Sfx.play("quest")
	quests_changed.emit()
	stats_changed.emit()

func _class_set() -> String:
	return {"vagabond": "ragged", "samurai": "ronin", "crackhead": "tweaker", "dancer": "hype", "wizard": "shadow"}[char["cls"]]

func _roll_rarity(lv: int) -> String:
	var r := randf() + lv * 0.012
	return "_e" if r > 1.05 else ("_r" if r > 0.9 else ("_u" if r > 0.6 else ""))

# ---------- quests ----------
func quest_state(q: String) -> String:   # locked, available, active, ready, done
	if char["quests"].has(q):
		if char["quests"][q]["done"]: return "done"
		return "ready" if quest_ready(q) else "active"
	var d: Dictionary = DB.QUESTS[q]
	if char["level"] < d["level"] and not (d["main"] and d["id"] != "mq7"): return "locked"
	if d["after"] != "" and not (char["quests"].has(d["after"]) and char["quests"][d["after"]]["done"]): return "locked"
	return "available"

func quest_ready(q: String) -> bool:
	var obj: Array = DB.QUESTS[q]["objectives"]
	for i in obj.size():
		if char["quests"][q]["count"][i] < obj[i]["count"]: return false
	return true

func npc_marker(npc_id: String) -> String:   # "ready", "available", "active", ""
	var best := ""
	for q in DB.QUESTS:
		var s := quest_state(q)
		var d: Dictionary = DB.QUESTS[q]
		if d["turn_in"] == npc_id and (s == "ready" or (s == "active" and d["objectives"][0]["type"] == "talk")): return "ready"
		if s == "available" and d["giver"] == npc_id: best = "available"
		elif s == "active" and d["turn_in"] == npc_id and best == "": best = "active"
	return best

func talk(npc_id: String) -> void:
	_dlg_npc = npc_id
	_dlg_quest = ""
	var opts := []
	var pages: Array = DB.NPCS[npc_id]["lines"]
	for q in char["quests"]:
		var st: Dictionary = char["quests"][q]
		if not st["done"]:
			var obj: Array = DB.QUESTS[q]["objectives"]
			for i in obj.size():
				if obj[i]["type"] == "talk" and obj[i]["target"] == npc_id: st["count"][i] = obj[i]["count"]
	var found := ""
	for want in ["ready", "available", "active"]:
		for q in DB.QUESTS:
			var d: Dictionary = DB.QUESTS[q]
			if found == "" and quest_state(q) == want and d["giver" if want == "available" else "turn_in"] == npc_id:
				found = want
				_dlg_quest = q
	match found:
		"ready":
			pages = DB.QUESTS[_dlg_quest]["outro"]
			opts = [{"id": "complete", "text": "Complete quest"}]
		"available":
			pages = DB.QUESTS[_dlg_quest]["intro"]
			opts = [{"id": "accept", "text": "Accept quest"}, {"id": "bye", "text": "Not now"}]
		"active":
			pages = [DB.QUESTS[_dlg_quest]["active"]]
			opts = [{"id": "bye", "text": "On it"}]
		_:
			opts = [{"id": "bye", "text": "Farewell"}]
	if DB.NPCS[npc_id].has("shop"): opts.push_front({"id": "shop", "text": "Browse goods"})
	set_ui_open("dialogue", true)
	dialogue_opened.emit(npc_id, pages, opts)

func choose_dialogue(option_id: String) -> void:
	var q := _dlg_quest
	var npc := _dlg_npc
	close_dialogue()
	match option_id:
		"accept":
			if quest_state(q) != "available": return
			var c := []
			for o in DB.QUESTS[q]["objectives"]: c.append(0)
			char["quests"][q] = {"step": 0, "count": c, "done": false}
			log_line.emit("Quest accepted: " + DB.QUESTS[q]["name"], "quest")
			toast.emit("Quest accepted", DB.QUESTS[q]["name"])
			Sfx.play("quest")
			quests_changed.emit()
			save_game()
		"complete":
			if quest_state(q) != "ready": return
			var d: Dictionary = DB.QUESTS[q]
			char["quests"][q]["done"] = true
			char["gold"] += d["gold"]
			log_line.emit("Quest complete: %s. %d gold." % [d["name"], d["gold"]], "quest")
			toast.emit("Quest complete", d["name"])
			Sfx.play("quest_done")
			add_xp(d["xp"])
			for r in d["rewards"]: give(_reward(r, d["level"]))
			quests_changed.emit()
			stats_changed.emit()
			save_game()
			for n in DB.QUESTS:   # chain straight into the next quest at the same npc
				if DB.QUESTS[n]["after"] == q and DB.QUESTS[n]["giver"] == npc and quest_state(n) == "available" and DB.QUESTS[n]["main"]:
					talk.call_deferred(npc)
					break
		"shop":
			set_ui_open("shop", true)
			shop_opened.emit(DB.NPCS[npc]["shop"])

func _reward(r: String, lv: int) -> String:
	if not r.begins_with("choice_"): return r
	var slot := r.trim_prefix("choice_")
	if slot == "weapon": return DB.WEAPON_TIERS[char["cls"]][1]
	return "%s_%s%s" % [_class_set(), slot, "_u" if lv < 5 else "_r"]

func close_dialogue() -> void:
	set_ui_open("dialogue", false)
	dialogue_closed.emit()

func tracked_quests() -> Array:   # [{id,name,main,ready,lines:[String]}]
	var out := []
	for q in char.get("quests", {}):
		var st: Dictionary = char["quests"][q]
		if st["done"]: continue
		var d: Dictionary = DB.QUESTS[q]
		var ls := []
		if quest_ready(q): ls.append("Return to " + DB.NPCS[d["turn_in"]]["name"])
		else:
			for i in d["objectives"].size():
				var o: Dictionary = d["objectives"][i]
				ls.append(o["text"] if o["type"] == "talk" else "%s  %d/%d" % [o["text"], st["count"][i], o["count"]])
		out.append({"id": q, "name": d["name"], "main": d["main"], "ready": quest_ready(q), "lines": ls})
	return out

# ---------- misc ----------
func set_target(t) -> void:
	if player: player.set_target(t)

func use_ability(slot: int) -> void:
	if player: player.use_slot(slot)

func set_zone(z: String) -> void:
	if z == zone: return
	zone = z
	zone_changed.emit(z)
	Sfx.music(z)

func discover(stone_id: String) -> void:
	if stone_id in stones: return
	stones.append(stone_id)
	toast.emit("Aetherstone attuned", "You can travel here from the map (M).")
	Sfx.play("quest")

func teleport(stone_id: String) -> bool:
	if player == null or player.dead or player.in_combat() or not stone_id in stones:
		log_line.emit("You cannot travel right now.", "error")
		return false
	for n in get_tree().get_nodes_in_group("aetherstone"):
		if n.get_meta("stone_id") == stone_id:
			player.warp(n.global_position + n.global_basis.z.normalized() * 3.5)
			Sfx.play("teleport")
			return true
	return false

func respawn() -> void:
	if player and player.dead: player.revive()

func set_ui_open(n: String, open: bool) -> void:
	var was := any_ui_open()
	if open: _ui_open[n] = true
	else: _ui_open.erase(n)
	if was != any_ui_open(): ui_mode_changed.emit(any_ui_open())

func any_ui_open() -> bool:
	return not _ui_open.is_empty()

func save_settings() -> void:
	var f := FileAccess.open("user://settings.json", FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(settings))
	Sfx.apply_settings()
	if world and world.has_method("set_quality"): world.set_quality(int(settings["quality"]))

func _load_settings() -> void:
	if FileAccess.file_exists("user://settings.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://settings.json"))
		if d is Dictionary: settings.merge(d, true)
