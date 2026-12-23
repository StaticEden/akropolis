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

signal class_switched(cls: String)
signal cosmetics_changed
signal stardust_changed
signal limit_cutin(cls: String, move_name: String, shout: String, color: Color)
signal combo_changed(n: int)
signal hit_stop(t: float)
signal map_changed(map_id: String)
signal travel_requested(map_id: String, entry_id: String)
signal chapter_card(title: String, subtitle: String)
signal achievement_unlocked(id: String)
signal bounties_changed
signal open_board
signal hud_visible(on: bool)
signal open_boutique(page: String)   # shop, fountain, classes

const MAX_LEVEL := 20
const BAG_SIZE := 48
const SAVE_PATH := "user://save.json"
const ZONE_NAMES := {"akropolis": "Akropolis", "southern_groves": "The Southern Groves", "northern_pass": "The Northern Pass", "kolossus_arena": "The Unfinished Yard", "nephele": "Nephele", "skylands": "The Hesperid Skylands", "aello_stage": "The Last Stage",
	"palace_gate": "The Eclipse Palace", "ink_garden": "The Ink Garden", "clock_hall": "The Hall of Deadlines", "throne": "The Clean Page"}
const MAPS := {"akropolis": "res://scenes/world.tscn", "skylands": "res://scenes/maps/skylands.tscn", "eclipse_palace": "res://scenes/maps/eclipse_palace.tscn"}
const STONES := {"city": ["akropolis", "Akropolis Plaza"], "south": ["akropolis", "Southern Groves"], "north": ["akropolis", "Northern Camp"], "nephele": ["skylands", "Nephele"], "aello": ["skylands", "Stage Road"], "palace": ["eclipse_palace", "Palace Gate"]}
const EMOTES := {"wave": "Wave", "bow": "Bow", "nod": "Nod", "clap": "Applaud", "laugh": "Laugh", "point": "Point", "think": "Think", "salute": "Salute", "cheer": "Cheer", "victory": "Victory Pose", "idle_2": "Cross Arms", "idle_3": "Hand on Hip", "lean": "Lean Back", "sit": "Sit on Bench", "sit_2": "Sit, Legs Crossed", "sit_ground": "Sit on the Ground", "dance_1": "Noodle Legs", "dance_2": "Elbow Storm", "dance_3": "Moon Shuffle", "dance_4": "Lobster Groove", "dance_5": "Victory Lap", "dance_6": "Encore"}
const CLASS_SET := {"vagabond": "ragged", "samurai": "ronin", "crackhead": "tweaker", "dancer": "hype", "wizard": "shadow", "magical": "intern", "grill": "grill"}

var char: Dictionary = {}
var player = null
var bot := false        # automated playtest: no slow motion
var world = null
var zone := ""
var map_id := "akropolis"
var stones: Array = ["city"]
var settings := {"mouse": 1.0, "outline": true, "shake": 1.0, "volume": 0.7, "music": 0.5, "quality": 2, "invert_y": false}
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
	_upgrade_char()
	map_id = "akropolis"
	save_game()
	world_requested.emit()

func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)

func save_game() -> void:
	_save_t = 0.0
	if char.is_empty(): return
	_sync_class()
	var d := char.duplicate(true)
	for k in ["skin", "hair_color", "eye_color", "accent"]: d[k] = (d[k] as Color).to_html(false)
	if player and is_instance_valid(player) and not player.dead:
		var p: Vector3 = player.global_position
		d["pos"] = [p.x, p.y, p.z]
	d["stones"] = stones
	d["map"] = map_id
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
	_upgrade_char()
	map_id = String(char.get("map", "akropolis"))
	if not ResourceLoader.exists(MAPS.get(map_id, "")): map_id = "akropolis"; char["pos"] = null
	world_requested.emit()
	return true

## Fills in everything newer versions need, and turns JSON floats back into ints. Old saves keep working.
func _upgrade_char() -> void:
	var c := char
	var d := {"stardust": 0, "classes": {}, "unlocked": [], "stats": {}, "ach": [], "chests": [], "bounties": {}, "cos": {}, "map": "akropolis", "eye_style": 0, "unlock_all": false, "sex": "m", "face": 1, "mark": 0}
	for k in d: if not c.has(k): c[k] = d[k]
	for k in ["stardust", "eye_style", "face", "mark", "hair"]: c[k] = int(c.get(k, 1))
	if c["unlock_all"]: _unlock_starters()
	if not c["cls"] in c["unlocked"]: c["unlocked"].append(c["cls"])
	if c["cls"] == "samurai" and not "vagabond" in c["unlocked"]:
		c["unlocked"].append("vagabond")
		c["classes"]["vagabond"] = {"level": 10, "xp": 0, "equipment": {}}
	for k in c["classes"]:
		var e: Dictionary = c["classes"][k]
		e["level"] = int(e["level"]); e["xp"] = int(e["xp"])
		for sl in e["equipment"]: e["equipment"][sl] = int(e["equipment"][sl])
	for k in c["stats"]: c["stats"][k] = int(c["stats"][k])
	for k in c["bounties"]: for f in ["count", "have", "xp", "gold", "stardust", "level"]: c["bounties"][k][f] = int(c["bounties"][k][f])
	c["cos"].merge({"owned": [], "worn": {}, "hide_head": false, "outfit_parts": {}})
	for id in DB.COSMETICS: if DB.COSMETICS[id].get("free", false) and not id in c["cos"]["owned"]: c["cos"]["owned"].append(id)
	for q in c["quests"].keys(): if not DB.QUESTS.has(q): c["quests"].erase(q)
	for e in c["inventory"]: _learn_look(e["id"])
	_sync_class()

func return_to_title() -> void:
	save_game()
	_ui_open.clear()
	title_requested.emit()

func xp_needed(level: int) -> int:
	return roundi(100.0 * pow(level, 1.35))

func add_xp(n: int) -> void:
	var cap := level_cap()
	if char["level"] >= cap or n <= 0: return
	if char["level"] < best_level(): n = roundi(n * 1.6)   # alternate classes catch up faster
	n = mini(n, roundi(xp_needed(char["level"]) * 1.5))
	char["xp"] += n
	log_line.emit("You gain %d experience." % n, "info")
	while char["level"] < cap and char["xp"] >= xp_needed(char["level"]):
		char["xp"] -= xp_needed(char["level"])
		char["level"] += 1
		if player: player.refresh_stats(true)
		level_up.emit(char["level"])
		Sfx.play("level")
		for a in DB.ABILITIES.values():
			if a["cls"] == char["cls"] and a["level"] == char["level"]:
				toast.emit("New ability: " + a["name"], a["desc"])
	_sync_class()
	stat_max("best_level", best_level())
	for lv in [5, 10]:
		var cnt := 0
		for k in char["classes"]: if char["classes"][k]["level"] >= lv: cnt += 1
		stat_max("classes%d" % lv, cnt)
	if char["level"] >= cap:
		char["xp"] = 0
		if char["cls"] == "vagabond" and not "samurai" in char["unlocked"]: _become_samurai()
	stats_changed.emit()

func level_cap() -> int:
	return 10 if char.get("cls", "") == "vagabond" else MAX_LEVEL

func best_level() -> int:
	var b := int(char.get("level", 1))
	for k in char.get("classes", {}): b = maxi(b, int(char["classes"][k]["level"]))
	return b

func _become_samurai() -> void:
	_sync_class()
	char["unlocked"].append("samurai")
	var eq := {}
	var g: Dictionary = DB.CLASSES["samurai"]["start_gear"]
	for slot in g: eq[slot] = _grant(g[slot], true)
	char["classes"]["samurai"] = {"level": 10, "xp": 0, "equipment": eq}
	_activate("samurai")
	if player: player.transform_job()
	job_changed.emit("samurai")
	log_line.emit("The road ends here. You are now a Samurai. You can still switch back with L.", "quest")

# ---------- classes: one character, many classes ----------
func _sync_class() -> void:
	if char.is_empty(): return
	char["classes"][char["cls"]] = {"level": int(char["level"]), "xp": int(char["xp"]), "equipment": (char["equipment"] as Dictionary).duplicate()}

func _activate(cls: String) -> void:
	var e: Dictionary = char["classes"][cls]
	char["cls"] = cls
	char["level"] = int(e["level"]); char["xp"] = int(e["xp"])
	char["equipment"] = (e["equipment"] as Dictionary).duplicate()
	for sl in char["equipment"].keys(): if item(char["equipment"][sl]).is_empty(): char["equipment"].erase(sl)
	if not char["equipment"].has("weapon"): char["equipment"]["weapon"] = _grant(DB.CLASSES[cls]["start_gear"]["weapon"], true)
	for sig in [inventory_changed, equipment_changed, char_changed, stats_changed]: sig.emit()

func class_unlocked(cls: String) -> bool:
	return cls in char.get("unlocked", [])

func class_info(cls: String) -> Dictionary:
	var u := class_unlocked(cls)
	var e: Dictionary = char.get("classes", {}).get(cls, {"level": 10 if cls == "samurai" else 1, "xp": 0})
	if cls == char.get("cls", ""): e = {"level": char["level"], "xp": char["xp"]}
	var hint := ""
	if not u: hint = "Reach level 10 as a Vagabond." if cls == "samurai" else "Finish 'Second Opinions' for Sage Theano at the temple."
	return {"level": int(e["level"]), "xp": int(e["xp"]), "xp_needed": xp_needed(int(e["level"])), "unlocked": u, "hint": hint, "cap": 10 if cls == "vagabond" else MAX_LEVEL}

func switch_class(cls: String) -> bool:
	if cls == char["cls"] or not class_unlocked(cls): return false
	if player and (player.in_combat() or player.dead or not player.casting.is_empty()):
		log_line.emit("Finish your fight before changing career.", "error")
		return false
	_sync_class()
	if not char["classes"].has(cls):
		var eq := {}
		var g: Dictionary = DB.CLASSES[cls]["start_gear"]
		for slot in g: eq[slot] = _grant(g[slot], true)
		char["classes"][cls] = {"level": 1, "xp": 0, "equipment": eq}
	_activate(cls)
	if player: player.on_class_switched()
	class_switched.emit(cls)
	Sfx.play("quest")
	log_line.emit("You are now a %s, level %d." % [DB.CLASSES[cls].get("short", DB.CLASSES[cls]["name"]), char["level"]], "quest")
	save_game()
	return true

func _unlock_starters() -> void:
	for k in DB.CLASSES: if DB.CLASSES[k]["starter"] and not k in char["unlocked"]: char["unlocked"].append(k)

# ---------- cosmetics ----------
func cos_owned(id: String) -> bool:
	return id in char["cos"]["owned"]

func cos_give(id: String, quiet := false) -> bool:
	if cos_owned(id) or not (DB.COSMETICS.has(id) or id.begins_with("look_")): return false
	char["cos"]["owned"].append(id)
	stat_max("cosmetics", char["cos"]["owned"].size())
	if not quiet:
		toast.emit("New look unlocked", DB.COSMETICS[id]["name"] if DB.COSMETICS.has(id) else "")
		Sfx.play("quest")
	cosmetics_changed.emit()
	return true

func add_stardust(n: int) -> void:
	if n == 0: return
	char["stardust"] = maxi(0, char["stardust"] + n)
	if n > 0: log_line.emit("You receive %d Stardust." % n, "loot")
	stardust_changed.emit()

func cos_buy(id: String) -> bool:
	var c: Dictionary = DB.COSMETICS.get(id, {})
	if c.is_empty() or cos_owned(id) or c["currency"] == "none" or not cos_ready(c): return false
	var purse: String = c["currency"]
	if int(char[purse]) < c["price"]:
		log_line.emit("Not enough %s." % ("gold" if purse == "gold" else "Stardust"), "error")
		return false
	if purse == "gold": char["gold"] -= c["price"]
	else: add_stardust(-c["price"])
	Sfx.play("coin")
	stats_changed.emit()
	cos_give(id)
	save_game()
	return true

func cos_wear(id: String) -> void:
	if not cos_owned(id): return
	if id.begins_with("look_"):   # look_<set>_<slot>
		var m := id.trim_prefix("look_")
		char["cos"]["outfit_parts"][m.get_slice("_", m.get_slice_count("_") - 1)] = m
	else: char["cos"]["worn"][DB.COSMETICS[id]["kind"]] = id
	_cos_apply()

func cos_remove(kind: String) -> void:
	char["cos"]["worn"].erase(kind)
	char["cos"]["outfit_parts"].erase(kind)
	_cos_apply()

func cos_hide_head(on: bool) -> void:
	char["cos"]["hide_head"] = on
	_cos_apply()

func _cos_apply() -> void:
	Sfx.play("equip")
	if player: player.refresh_gear(true)
	cosmetics_changed.emit()
	char_changed.emit()

func _learn_look(id: String) -> void:
	var it: Dictionary = DB.ITEMS.get(id, {})
	if it.is_empty(): return
	var l := ""
	if it["slot"] == "weapon": l = "w_" + it["model"]
	elif it.has("set"): l = "look_" + it["model"]
	if l != "" and char.has("cos") and not l in char["cos"].get("owned", [l]): char["cos"]["owned"].append(l)

static func _piece(model: String, slot: String, dye: Array) -> Dictionary:
	return {"id": model, "name": "", "model": model, "slot": slot, "rarity": 0, "dye": dye, "keep_hair": true, "classes": [], "stats": {}, "ilvl": 0}

const COS_DYES := {"yukata": ["22303a", "8a2a24"], "techwear": ["17181b", "2a2c30"], "royal": ["1d2733", "c9b98a"], "cafe": ["2a2320", "d6cdbc"], "longcoat": ["4a1216", "17110f"], "blackguard": ["131316", "241b17"], "swim": ["2f4a52", "d9d0bc"]}

## What the character should look like right now. over = {kind: id} for try-on previews.
## Returns {look, equipment, cosmetics}: feed to CharacterModel.setup / set_equipment / set_cosmetics.
func appearance(over := {}) -> Dictionary:
	var worn: Dictionary = (char["cos"]["worn"] as Dictionary).duplicate()
	worn.merge(over, true)
	var c := func(kind: String) -> Dictionary: return DB.COSMETICS.get(worn.get(kind, ""), {})
	var look := {}
	for k in ["name", "race", "build", "height", "hair", "skin", "hair_color", "eye_color", "accent", "sex", "face", "mark", "hair_tip"]: if char.has(k) and char[k] != null: look[k] = char.get(k)
	if not c.call("hair").is_empty(): look["hair"] = c.call("hair")["value"]
	if not c.call("haircolor").is_empty(): look["hair_color"] = Color(c.call("haircolor")["color"])
	if not c.call("eyes").is_empty(): look["eye_color"] = Color(c.call("eyes")["color"])
	var eq := {}
	for s in char["equipment"]: eq[s] = item(char["equipment"][s])
	for s in char["cos"]["outfit_parts"]:
		var m: String = char["cos"]["outfit_parts"][s]
		if DB.ITEMS.has(m): eq[s] = DB.ITEMS[m].duplicate()
	var fit: Dictionary = c.call("outfit")
	if not fit.is_empty():
		var set_id: String = fit["model"]
		for s in ["head", "body", "hands", "legs", "feet"]:
			eq.erase(s)
			var m := "%s_%s" % [set_id, s]
			if DB.ITEMS.has(m): eq[s] = DB.ITEMS[m].duplicate()
			elif (ResourceLoader.exists("res://assets/models/gear/%s_m.glb" % m) or ResourceLoader.exists("res://assets/models/gear/%s_m.glb" % m)):
				eq[s] = _piece(m, s, COS_DYES.get(set_id, ["ffffff", "ffffff"]).map(func(x): return Color(x)))
	var h: Dictionary = c.call("head")
	if h.has("gear_head"): eq["head"] = DB.ITEMS[h["gear_head"]].duplicate()
	elif not h.is_empty() or char["cos"]["hide_head"]: eq.erase("head")
	var w: Dictionary = c.call("weapon")
	if not w.is_empty() and char["cls"] in w["classes"] and eq.has("weapon"):
		eq["weapon"] = eq["weapon"].duplicate(); eq["weapon"]["model"] = w["model"]
	var dy: Dictionary = c.call("dye")
	if not dy.is_empty():
		for s in eq: if s != "weapon" and not eq[s].is_empty(): eq[s] = eq[s].duplicate(); eq[s]["dye"] = [Color(dy["color"]), (eq[s]["dye"] as Array)[1] if (eq[s]["dye"] as Array).size() > 1 else Color.WHITE]
	return {"look": look, "equipment": eq, "cosmetics": {"head": h.get("model", ""), "back": c.call("back").get("model", ""), "aura": worn.get("aura", "")}}

func cos_try(over: Dictionary) -> Dictionary:
	return appearance(over)

func title() -> String:
	return DB.COSMETICS.get(char["cos"]["worn"].get("title", ""), {}).get("name", "")

## Fortune Fountain: 10 Stardust, always something you do not own yet. Odds are shown to the player.
const FOUNTAIN_COST := 10

## False while the model of a cosmetic has not been made yet, so nobody can buy an empty box.
func cos_ready(c: Dictionary) -> bool:
	match c["kind"]:
		"outfit": return ResourceLoader.exists("res://assets/models/gear/%s_body.glb" % c["model"])
		"head", "back": return c["model"] == "" or ResourceLoader.exists("res://assets/models/cosmetics/%s.glb" % c["model"])
		"pet": return ResourceLoader.exists("res://assets/models/pets/%s.glb" % c["id"])
		"mount": return ResourceLoader.exists("res://assets/models/mounts/%s.glb" % c["id"])
	return true

func fountain_pool() -> Dictionary:
	var p := {0: [], 1: [], 2: [], 3: []}
	for id in DB.COSMETICS:
		var c: Dictionary = DB.COSMETICS[id]
		if c["currency"] != "none" and not cos_owned(id) and cos_ready(c): p[c["rarity"]].append(id)
	return p

func fountain_odds() -> Array:   # [{rarity, chance 0..1, left}]
	var p := fountain_pool()
	var w := {0: 40.0, 1: 36.0, 2: 18.0, 3: 6.0}
	var sum := 0.0
	for r in p: if not p[r].is_empty(): sum += w[r]
	var out := []
	for r in p: out.append({"rarity": r, "chance": w[r] / sum if sum > 0.0 and not p[r].is_empty() else 0.0, "left": p[r].size()})
	return out

func fountain_draw() -> String:
	var p := fountain_pool()
	if char["stardust"] < FOUNTAIN_COST:
		log_line.emit("The fountain wants %d Stardust." % FOUNTAIN_COST, "error"); return ""
	var x := randf()
	for o in fountain_odds():
		x -= o["chance"]
		if x <= 0.0 and o["left"] > 0:
			add_stardust(-FOUNTAIN_COST)
			var id: String = p[o["rarity"]].pick_random()
			cos_give(id)
			save_game()
			return id
	return ""

# ---------- counters and achievements ----------
func stat(n: String, add := 1) -> void:
	char["stats"][n] = int(char["stats"].get(n, 0)) + add
	_check_ach(n)

func stat_max(n: String, v: int) -> void:
	if v > int(char["stats"].get(n, 0)):
		char["stats"][n] = v
		_check_ach(n)

func _check_ach(n: String) -> void:
	for id in DB.ACHIEVEMENTS:
		var a: Dictionary = DB.ACHIEVEMENTS[id]
		if a["stat"] == n and not id in char["ach"] and int(char["stats"][n]) >= a["need"]:
			char["ach"].append(id)
			toast.emit("Achievement: " + a["name"], a["desc"])
			add_stardust(a["stardust"])
			if a.has("title"): cos_give(a["title"], true)
			achievement_unlocked.emit(id)

# ---------- bounties: repeatable work for every class ----------
func bounties() -> Array:
	var b: Dictionary = char["bounties"]
	for i in 3:
		var k := "b%d" % i
		if not b.has(k): b[k] = _new_bounty(i)
	return b.keys().map(func(k): var d: Dictionary = b[k].duplicate(); d["id"] = k; return d)

const HUNTS := [["grove_boar", 1], ["amphora_crab", 2], ["bronze_cicada", 4], ["frost_ram", 6], ["snow_harpy", 8], ["marble_sentinel", 9], ["cloud_ray", 10], ["paper_wasp", 11], ["sakura_treant", 12], ["storm_fox", 14], ["eclipse_knight", 16], ["clock_jester", 17], ["ink_wraith", 18]]
const HUNT_TEXT := ["Reason: noise.", "Reason: teeth.", "Reason: it looked at my cousin.", "Reason: personal.", "Reason: see attached drawing.", "Reason: the usual.", "Paid in advance, spent already."]
func _new_bounty(i: int) -> Dictionary:
	var lv: int = char["level"]
	var ok := HUNTS.filter(func(h): return h[1] <= lv + 1 and h[1] >= lv - 6 and (h[1] < 10 or quest_done("mq10")) and (h[1] < 16 or quest_done("mq17")))
	if ok.is_empty(): ok = [HUNTS[5]]
	var h: Array = ok.pick_random()
	var n := 3 + i * 2
	return {"target": h[0], "name": "Wanted: " + DB.MONSTERS[h[0]]["name"], "text": HUNT_TEXT.pick_random(), "count": n, "have": 0, "active": false, "level": h[1],
		"xp": roundi(xp_needed(lv) * (0.22 + 0.13 * i)), "gold": 30 + lv * 12 * (i + 1), "stardust": 2 + i, "reward": ""}

func accept_bounty(id: String) -> void:
	bounties()
	char["bounties"][id]["active"] = true
	log_line.emit(char["bounties"][id]["name"], "quest")
	bounties_changed.emit(); quests_changed.emit()

func drop_bounty(id: String) -> void:
	char["bounties"].erase(id)
	bounties(); bounties_changed.emit(); quests_changed.emit()

func _bounty_kill(mid: String) -> void:
	for k in char["bounties"].keys():
		var b: Dictionary = char["bounties"][k]
		if not b["active"] or b["target"] != mid: continue
		b["have"] += 1
		log_line.emit("%s (%d/%d)" % [b["name"], b["have"], b["count"]], "quest")
		if b["have"] >= b["count"]:
			char["bounties"].erase(k)
			char["gold"] += b["gold"]
			toast.emit("Bounty complete", b["name"]); Sfx.play("quest_done")
			add_stardust(b["stardust"]); stat("bounties")
			add_xp(b["xp"])
		bounties_changed.emit()

# ---------- maps ----------
func travel(to: String, entry := "") -> bool:
	if not MAPS.has(to) or not ResourceLoader.exists(MAPS[to]):
		log_line.emit("The way is not finished yet.", "error"); return false
	if player and player.in_combat():
		log_line.emit("Not while something is chewing on you.", "error"); return false
	save_game()
	char["pos"] = null
	travel_requested.emit(to, entry)
	return true

func portal_open(to: String) -> bool:
	if to == "skylands": return quest_done("mq9")
	if to == "eclipse_palace": return char["quests"].has("mq17")
	return true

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
	if char["equipment"].values().has(int(uid)): return true
	for k in char.get("classes", {}): if k != char["cls"] and char["classes"][k]["equipment"].values().has(int(uid)): return true   # worn by another class
	return false

func bag() -> Array:
	return char["inventory"].filter(func(e): return not is_equipped(e["uid"]))

func _grant(id: String, force := false) -> int:
	if not force and bag().size() >= BAG_SIZE:
		log_line.emit("Your bags are full. The %s is left behind." % DB.ITEMS[id]["name"], "error")
		return -1
	var u := _next_uid
	_next_uid += 1
	char["inventory"].append({"uid": u, "id": id})
	_learn_look(id)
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
	stat("kills")
	if m.is_boss:
		stat("boss_" + m.id)
		add_stardust(0 if m.data.get("duel", false) else 10)
		if player and not player.boss_hit and not m.data.get("duel", false): stat("boss_nohit")
	_bounty_kill(m.id)
	char["gold"] += g
	log_line.emit("%s is defeated. %d gold." % [m.display_name, g], "loot")
	for d in m.data["drops"]:
		if DB.SETS.has(d):
			if m.data.get("duel", false): pass
			elif m.is_boss:
				if d == "kolossus": cos_give("kolossus_look"); cos_give("pet_kolossling", true)
				if m.id == "mnemon": cos_give("eclipse_look"); cos_give("aura_ink", true)
				for i in 3: give("%s_%s%s" % [d, DB.SLOTS[1 + randi() % 5], ["_r", "_e"][randi() % 2]])
				give(DB.WEAPON_TIERS[char["cls"]][3 if lv <= 10 else (4 if lv < 18 else 5)])
			elif randf() < 0.32:
				var own := _class_set()
				var s: String = own if randf() < 0.4 and lv <= 10 else d
				give("%s_%s%s" % [s, DB.SLOTS[1 + randi() % 5], _roll_rarity(lv)])
			if not m.is_boss and randf() < 0.05: give(DB.WEAPON_TIERS[char["cls"]][clampi(lv / 4, 0, 2) if lv < 10 else (3 if lv < 14 else 4)])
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
	return CLASS_SET[char["cls"]]

func _roll_rarity(lv: int) -> String:
	var r := randf() + lv * 0.012
	return "_e" if r > 1.05 else ("_r" if r > 0.9 else ("_u" if r > 0.6 else ""))

# ---------- quests ----------
func quest_state(q: String) -> String:   # locked, available, active, ready, done
	if char["quests"].has(q):
		if char["quests"][q]["done"]: return "done"
		return "ready" if quest_ready(q) else "active"
	var d: Dictionary = DB.QUESTS[q]
	var lv := best_level()
	if d["main"]:
		if (q == "mq7" and lv < 10) or lv < d["level"] - 3: return "locked"
	elif lv < d["level"]: return "locked"
	if d["after"] != "" and not (char["quests"].has(d["after"]) and char["quests"][d["after"]]["done"]): return "locked"
	return "available"

func quest_done(q: String) -> bool:
	return char["quests"].has(q) and char["quests"][q]["done"]

## Any active objective of this kind on this target that still needs progress.
func wants(type: String, target: String) -> bool:
	for q in char.get("quests", {}):
		var st: Dictionary = char["quests"][q]
		if st["done"]: continue
		var obj: Array = DB.QUESTS[q]["objectives"]
		for i in obj.size(): if obj[i]["type"] == type and obj[i]["target"] == target and st["count"][i] < obj[i]["count"]: return true
	return false

func progress(type: String, target: String) -> void:
	for q in char["quests"]:
		var st: Dictionary = char["quests"][q]
		if st["done"]: continue
		var obj: Array = DB.QUESTS[q]["objectives"]
		for i in obj.size():
			if obj[i]["type"] == type and obj[i]["target"] == target and st["count"][i] < obj[i]["count"]:
				st["count"][i] += 1
				log_line.emit("%s (%d/%d)" % [obj[i]["text"], st["count"][i], obj[i]["count"]], "quest")
				if quest_ready(q):
					toast.emit(DB.QUESTS[q]["name"], "Return to " + DB.NPCS[DB.QUESTS[q]["turn_in"]]["name"])
				Sfx.play("quest")
	quests_changed.emit()

func collect(object_id: String) -> void:
	var o: Dictionary = DB.OBJECTS[object_id]
	if o.has("gives"): add_stardust(o["gives"].get("stardust", 0))
	progress("collect", object_id)

func open_chest(chest_id: String, tier: int) -> void:
	if chest_id in char["chests"]: return
	char["chests"].append(chest_id)
	stat("chests")
	char["gold"] += 60 * (tier + 1) + int(char["level"]) * 8
	add_stardust(4 + tier * 4)
	var s := _class_set() if best_level() < 10 else ("skylander" if best_level() < 16 else "eclipse")
	give("%s_%s%s" % [s, DB.SLOTS[1 + randi() % 5], ["_u", "_r", "_e"][clampi(tier, 0, 2)]])
	give("potion")
	Sfx.play("quest_done")
	stats_changed.emit()
	save_game()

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
	if DB.NPCS[npc_id].get("board", false):
		open_board.emit(); return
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
	if npc_id == "dj_orpheus" and quest_done("mq7"): opts.push_front({"id": "party", "text": "Start the Afterparty (endless waves)"})
	if DB.NPCS[npc_id].has("shop"): opts.push_front({"id": "shop", "text": "Browse goods"})
	if DB.NPCS[npc_id].has("boutique"):
		opts.push_front({"id": "fountain", "text": "Try the Fortune Fountain"})
		opts.push_front({"id": "boutique", "text": "Browse the boutique"})
	if npc_id == "sage_theano" and char["unlocked"].size() > 1: opts.push_front({"id": "classes", "text": "Change class"})
	set_ui_open("dialogue", true)
	dialogue_opened.emit(npc_id, parse_pages(npc_id, pages), opts)

## "text", "face|text" or "who:face|text" -> {who, text, face}
func parse_pages(npc_id: String, pages: Array) -> Array:
	return pages.map(func(p):
		var t := String(p)
		var who := npc_id
		var face := "neutral"
		if "|" in t:
			var h := t.get_slice("|", 0)
			t = t.substr(h.length() + 1)
			if ":" in h: who = h.get_slice(":", 0); face = h.get_slice(":", 1)
			else: face = h
		return {"who": who, "text": t, "face": face})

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
			if DB.CHAPTERS.has(q): chapter_card.emit(DB.CHAPTERS[q][0], DB.CHAPTERS[q][1])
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
			for r in d["rewards"]:
				if r == "wings_token": cos_give("wings_feather"); cos_give("mount_cloud")
				elif String(r).begins_with("cos:"): cos_give(String(r).substr(4))
				else: give(_reward(r, d["level"]))
			if d.get("unlock_classes", false):
				char["unlock_all"] = true
				_unlock_starters()
				toast.emit("Classes unlocked", "Press L to change class. Everything you own stays yours.")
			if d.has("title"): cos_give(d["title"])
			add_stardust(d.get("stardust", 3))
			stat("quests")
			quests_changed.emit()
			stats_changed.emit()
			save_game()
			for n in DB.QUESTS:   # chain straight into the next quest at the same npc
				if DB.QUESTS[n]["after"] == q and DB.QUESTS[n]["giver"] == npc and quest_state(n) == "available" and DB.QUESTS[n]["main"]:
					talk.call_deferred(npc)
					break
		"party": Gauntlet.start()
		"boutique": open_boutique.emit("shop")
		"fountain": open_boutique.emit("fountain")
		"classes": open_boutique.emit("classes")
		"shop":
			set_ui_open("shop", true)
			shop_opened.emit(DB.NPCS[npc]["shop"])

func _reward(r: String, lv: int) -> String:
	if not r.begins_with("choice_"): return r
	var slot := r.trim_prefix("choice_")
	if slot == "weapon": return DB.WEAPON_TIERS[char["cls"]][1]
	if slot == "weapon3": return DB.WEAPON_TIERS[char["cls"]][4]
	if slot == "weapon3e": return DB.WEAPON_TIERS[char["cls"]][5]
	if lv >= 16: return "eclipse_%s_r" % slot.trim_suffix("3")
	if lv >= 10: return "skylander_%s_r" % slot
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
				ls.append(o["text"] if o["type"] in ["talk", "reach"] else "%s  %d/%d" % [o["text"], st["count"][i], o["count"]])
		out.append({"id": q, "name": d["name"], "main": d["main"], "ready": quest_ready(q), "lines": ls})
	for k in char.get("bounties", {}):
		var b: Dictionary = char["bounties"][k]
		if b["active"]: out.append({"id": k, "name": b["name"], "main": false, "bounty": true, "ready": false, "lines": ["Defeated  %d/%d" % [b["have"], b["count"]]]})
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
	if STONES.has(stone_id) and STONES[stone_id][0] != map_id:
		return travel(STONES[stone_id][0], "stone:" + stone_id)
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
