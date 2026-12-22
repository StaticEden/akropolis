extends Node
## Bot that plays the whole main story with real abilities and quests.
## godot --headless --path . res://tests/playtest.tscn -- --playtest cls=wizard
var log_deaths := 0
var kills := {}
var ttk := {}
var fails: Array = []
var t0 := 0.0
var dodge_skill := 0.5
var errs: Array = []

func check(ok: bool, what: String) -> void:
	if not ok: fails.append(what); print("FAIL ", what)

func _ready() -> void:
	var cls := "vagabond"
	for a in OS.get_cmdline_user_args(): if a.begins_with("cls="): cls = a.trim_prefix("cls=")
	Game.bot = true
	Engine.time_scale = 5.0
	Engine.physics_ticks_per_second = 60 * 5
	Engine.max_physics_steps_per_frame = 40
	var boot := Node.new(); boot.set_script(load("res://scripts/core/boot.gd")); add_child(boot)
	Game.level_up.connect(func(l): print("  level ", l, " at ", snappedf(_time(), 1), "s"))
	Game.log_line.connect(func(t, k): if k == "error": errs.append(t))
	Game.player_died.connect(func(): log_deaths += 1)
	Game.dialogue_opened.connect(func(_n, pages, opts): check(not pages.is_empty() and not opts.is_empty(), "empty dialogue"))
	await get_tree().process_frame
	Game.start_new({"name": "Bot", "race": DB.RACES.keys()[randi() % 4], "cls": cls})
	while Game.player == null: await get_tree().process_frame
	await _wait(1.0)
	t0 = Time.get_ticks_msec()
	var route: Array = ["mq1", "cq1", "sq3", "mq2", "sq1", "mq3", "sq4", "mq4", "sq2", "sq5", "mq5", "sq6", "mq6", "mq7"]
	if ResourceLoader.exists(Game.MAPS["skylands"]): route += ["mq8", "mq9", "mq10", "mq11", "sq7", "mq12", "mq13", "mq14", "mq15", "mq16"]
	if ResourceLoader.exists(Game.MAPS["eclipse_palace"]): route += ["mq17", "mq18", "sq8", "mq19", "mq20", "mq21", "mq22"]
	for a in OS.get_cmdline_user_args(): if a.begins_with("until="): route = route.slice(0, route.find(a.trim_prefix("until=")) + 1)
	for a in OS.get_cmdline_user_args(): if a.begins_with("from="):   # skip ahead with fitting level and gear
		var f := a.trim_prefix("from=")
		for q in route.slice(0, route.find(f)):
			var c := []
			for o in DB.QUESTS[q]["objectives"]: c.append(o["count"])
			Game.char["quests"][q] = {"step": 0, "count": c, "done": true}
		route = route.slice(route.find(f))
		if cls == "vagabond": while Game.char["cls"] == "vagabond": Game.add_xp(300)
		Game.char["level"] = maxi(10, DB.QUESTS[f]["level"])
		for sl in ["head", "body", "hands", "legs", "feet"]: Game.give("skylander_%s_r" % sl)
		Game.give(DB.WEAPON_TIERS[Game.char["cls"]][3])
		_best_gear(); Game.player.refresh_stats(true)
	for q in route:
		if DB.NPCS.has(DB.QUESTS[q]["giver"]) and not _has_npc_anywhere(DB.QUESTS[q]["giver"]): print("SKIP ", q, " (giver not placed)"); continue
		await _quest(q)
		_best_gear()
	print("deaths=", log_deaths, " level=", Game.char["level"], " cls=", Game.char["cls"], " gold=", Game.char["gold"], " time=", snappedf(_time() / 60.0, 0.1), "min")
	for k in ttk: print("  ", k, " avg kill ", snappedf(ttk[k] / kills[k], 0.1), "s x", kills[k])
	Game.save_game()
	var snap: Dictionary = Game.char.duplicate(true)
	check(Game.load_game(), "load")
	check(Game.char["level"] == snap["level"] and Game.char["inventory"].size() == snap["inventory"].size(), "save roundtrip")
	check(Game.best_level() >= 10, "reached level 10")
	print("stardust=", Game.char["stardust"], " cosmetics=", Game.char["cos"]["owned"].size(), " stats=", Game.char["stats"])
	if cls == "vagabond": check(Game.char["cls"] == "samurai", "became samurai")
	print("RESULT ", "OK" if fails.is_empty() else "FAILED %s" % [fails])
	get_tree().quit(0 if fails.is_empty() else 1)

func _time() -> float: return (Time.get_ticks_msec() - t0) / 1000.0 * Engine.time_scale
func _wait(s: float) -> void: await get_tree().create_timer(s).timeout

const WHERE := {"elder_nimbus": "skylands", "bellringer_io": "skylands", "trader_zephyra": "skylands", "rival_kassandros_sky": "skylands", "lykos_sky": "skylands", "theano_end": "eclipse_palace", "rival_kassandros_end": "eclipse_palace",
	"cloud_ray": "skylands", "paper_wasp": "skylands", "sakura_treant": "skylands", "storm_fox": "skylands", "aello": "skylands", "kassandros": "skylands", "wind_bell": "skylands", "cherry_bento": "skylands", "aello_stage": "skylands",
	"eclipse_knight": "eclipse_palace", "clock_jester": "eclipse_palace", "ink_wraith": "eclipse_palace", "mnemon": "eclipse_palace", "ink_seal": "eclipse_palace", "throne_door": "eclipse_palace"}
func _goto(what: String) -> void:
	var m: String = WHERE.get(what, "akropolis")
	if Game.map_id == m: return
	Game.player._combat_t = 0.0
	Game.travel(m, "")
	await _wait(0.5)
	while Game.player == null or not Game.player.is_inside_tree() or Game.world == null: await get_tree().process_frame
	await _wait(1.5)

func _has_npc_anywhere(id: String) -> bool:
	return WHERE.has(id) or get_tree().get_nodes_in_group("npc").any(func(n): return n.id == id) or Game.map_id != "akropolis"

func _collect(id: String) -> void:
	for n in get_tree().get_nodes_in_group("pickup"):
		if n.kind == "object" and n.id == id and n._gone <= 0.0:
			Game.player.warp(n.global_position + Vector3(0.8, 0, 0)); await _wait(0.6)
			if n.is_visible_in_tree(): Game.player.near_interact = n; Game.player.interact()
			await _wait(0.3); return
	await _wait(8.0)

func _reach(id: String) -> void:
	for n in get_tree().get_nodes_in_group("landmark"):
		if n.get_meta("landmark_id") == id: Game.player.warp(n.global_position); await _wait(1.2); return
	check(false, "landmark " + id); await _wait(5.0)

func _npc(id: String) -> Node:
	for n in get_tree().get_nodes_in_group("npc"): if n.id == id: return n
	return null

func _talk(id: String, opt: String) -> void:
	await _goto(id)
	var n := _npc(id)
	check(n != null, "npc " + id)
	if n == null: return
	Game.player.warp(n.global_position + n.global_basis.z * 2.0)
	await _wait(0.5)
	Game.player.near_interact = n
	Game.player.interact()
	await _wait(0.2)
	Game.choose_dialogue(opt)
	await _wait(0.2)
	if Game._ui_open.has("dialogue"): Game.close_dialogue()

func _quest(q: String) -> void:
	var d: Dictionary = DB.QUESTS[q]
	while Game.char["level"] < d["level"] and Game.quest_state(q) == "locked":
		await _kill("eclipse_knight" if d["level"] > 16 else "storm_fox" if d["level"] > 12 else "marble_sentinel" if d["level"] > 8 else "frost_ram" if d["level"] > 4 else "grove_boar", 1)
	for i in 3: if Game.quest_state(q) == "available": await _talk(d["giver"], "accept")   # somebody may offer another quest first
	check(Game.quest_state(q) in ["active", "ready"], q + " accepted, is " + Game.quest_state(q))
	if not Game.char["quests"].has(q): return
	for i in d["objectives"].size():
		var o: Dictionary = d["objectives"][i]
		var guard := 0
		await _goto(o["target"])
		while o["type"] in ["collect", "reach"] and Game.char["quests"][q]["count"][i] < o["count"] and guard < 30:
			guard += 1
			if o["type"] == "collect": await _collect(o["target"])
			else: await _reach(o["target"])
		while o["type"] == "kill" and Game.char["quests"][q]["count"][i] < o["count"] and guard < 30:
			guard += 1
			await _kill(o["target"], 1)
	await _talk(d["turn_in"], "complete")
	check(Game.quest_state(q) == "done", q + " done, is " + Game.quest_state(q))

func _best_gear() -> void:
	for e in Game.bag():
		var it := Game.item(e["uid"])
		if Game.can_equip(it):
			var cur := Game.item(Game.char["equipment"].get(it["slot"], -1))
			if cur.is_empty() or it["ilvl"] > cur["ilvl"]: Game.equip(e["uid"])
	while Game.count_item("potion") < 5 and Game.char["gold"] > 30: if not Game.buy("pallas", "potion"): break

func _kill(mid: String, _n: int) -> void:
	await _goto(mid)
	var p = Game.player
	var ms := get_tree().get_nodes_in_group("monster").filter(func(m): return m.id == mid and not m.dead)
	if ms.is_empty(): await _wait(5.0); return
	ms.sort_custom(func(a, b): return a.global_position.distance_to(p.global_position) < b.global_position.distance_to(p.global_position))
	var m = ms[0]
	var melee: bool = Game.char["cls"] in ["vagabond", "samurai", "crackhead", "grill"]
	var off := Vector3(1, 0, 0.3).normalized() * (3.0 if melee else 11.0)
	p.warp(m.global_position + off)
	p.set_target(m)
	var start := _time()
	while is_instance_valid(m) and not m.dead and _time() - start < 420.0:
		if p.dead:
			await _wait(1.0); Game.respawn(); await _wait(6.0)
			p.warp(m.global_position + off)
		if p.target == null: p.set_target(m)
		var danger := false
		if not m.casting.is_empty() and m.casting["t"] > 0.4: danger = m.danger_at(p.global_position)
		if danger and m.casting["total"] - m.casting["t"] < 0.3 and dodge_skill > randf(): p.dodge()
		if p.limit >= 100.0 and not m.dead: p.use_limit()
		var v: Vector3 = p.global_position - m.global_position; v.y = 0
		p.cam_yaw = atan2(v.x, v.z)
		var want := Vector2.ZERO
		if danger: want = _safe_dir(m)
		elif v.length() > m.radius + (2.4 if melee else 16.0) or (not melee and _time() - start > 25.0 and v.length() > m.radius + 3.0): want.y = 1
		p.bot_move = want
		if want == Vector2.ZERO or melee:
			for id in _prio():
				var i: int = (p.hotbar + p.hotbar2).find(id)
				if i >= 0 and p.ability_state(id)["usable"] and p.ability_state(id)["cd_left"] <= 0.0 and not (id == "potion" and p.hp > p.max_hp * 0.45) and not (DB.ABILITIES[id]["heal"] > 0 and p.hp > p.max_hp * 0.6):
					if id in ["stage_dive", "repo_step", "crane_step", "emergency_cape", "swallow_return"]: continue
					p.use_slot(i)
					break
		await get_tree().physics_frame
		await get_tree().physics_frame
	p.bot_move = Vector2.ZERO
	if not m.dead: print("   stuck: ", mid, " at ", m.global_position.round(), " me ", p.global_position.round(), " state ", m.state, " hp ", snappedf(m.hp / m.max_hp, 0.01), " last errors ", errs.slice(-3), " res ", p.resource, " mp ", p.mp)
	check(m.dead, "killed " + mid)
	kills[mid] = kills.get(mid, 0) + 1
	ttk[mid] = ttk.get(mid, 0.0) + _time() - start
	await _wait(3.0)

## Screen-relative direction to the nearest safe spot.
func _safe_dir(m) -> Vector2:
	var p = Game.player
	for r in [2.0, 4.0, 7.0, 11.0]:
		for i in 12:
			var a: float = p.cam_yaw + TAU * i / 12.0
			var q: Vector3 = p.global_position + Vector3(sin(a), 0, cos(a)) * r
			if not m.danger_at(q, 0.3):
				var l: float = a - p.cam_yaw
				return Vector2(sin(l), -cos(l))
	return Vector2(0, -1)

func _prio() -> Array:
	var p = Game.player
	match Game.char["cls"]:
		"vagabond": return ["potion", "second_wind", "stubborn"] + (["skull_knock"] if p.combo == "low_sweep" else ["low_sweep"] if p.combo == "staff_crack" and p.level >= 2 else []) + ["staff_crack"]
		"samurai": return ["potion", "second_wind", "still_water", "perfect_stance", "thousand_cuts", "dawn_draw"] + (["falling_petal"] if p.combo == "crosswind" else ["crosswind"] if p.combo == "first_cut" else []) + ["first_cut"]
		"crackhead": return ["potion"] + (["god_pebble"] if p.resource < 35 else []) + (["moonmilk", "rust_nectar", "zoomdust", "glimmer_rock"] if p.resource < 55 else []) + (["nail_encore"] if p.combo == "pipe_smack" else []) + ["pipe_smack"]
		"dancer": return ["potion", "victory_lap", "autotune", "festival_season", "mosh_pit", "encore", "drop_the_beat"] + (["lobster_groove"] if p.level >= 6 else []) + ["noodle_legs"]
		"grill": return ["potion", "cold_one", "apron_authority", "thermostat", "summer_cookout", "propane"] + (["medium_rare"] if p.combo == "flip_it" else ["flip_it"] if p.combo == "spatula_slap" and p.level >= 2 else []) + ["spatula_slap"]
		"magical": return ["potion", "coffee_break", "unpaid_overtime", "motivational_poster", "transformation", "quarterly_miracle", "heart_laser"] + ([] if p.target == null or p.target.has_status("deadline") or p.level < 16 else ["deadline"]) + (["sparkle_invoice"] if p.combo == "star_memo" and p.level >= 2 else []) + ["star_memo"]
		_: return ["potion", "velvet_ward", "love_casting", "hostile_takeover", "umbral_audit", "midnight_bankruptcy"] + ([] if p.target == null or p.target.has_status("hex") else ["overdraft_hex"]) + (["cold_cash"] if p.mp < 2500 else []) + ["dark_flame", "shadow_bolt"]
