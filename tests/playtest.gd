extends Node
## Bot that plays the whole main story with real abilities and quests.
## godot --headless --path . res://tests/playtest.tscn -- --playtest cls=wizard
var log_deaths := 0
var kills := {}
var ttk := {}
var fails: Array = []
var t0 := 0.0

func check(ok: bool, what: String) -> void:
	if not ok: fails.append(what); print("FAIL ", what)

func _ready() -> void:
	var cls := "vagabond"
	for a in OS.get_cmdline_user_args(): if a.begins_with("cls="): cls = a.trim_prefix("cls=")
	Engine.time_scale = 5.0
	Engine.physics_ticks_per_second = 60 * 5
	Engine.max_physics_steps_per_frame = 40
	var boot := Node.new(); boot.set_script(load("res://scripts/core/boot.gd")); add_child(boot)
	Game.level_up.connect(func(l): print("  level ", l, " at ", snappedf(_time(), 1), "s"))
	Game.player_died.connect(func(): log_deaths += 1)
	Game.dialogue_opened.connect(func(_n, pages, opts): check(not pages.is_empty() and not opts.is_empty(), "empty dialogue"))
	await get_tree().process_frame
	Game.start_new({"name": "Bot", "race": DB.RACES.keys()[randi() % 4], "cls": cls})
	while Game.player == null: await get_tree().process_frame
	await _wait(1.0)
	t0 = Time.get_ticks_msec()
	for q in ["mq1", "mq2", "sq1", "mq3", "mq4", "sq2", "mq5", "mq6", "mq7"]:
		await _quest(q)
		_best_gear()
	print("deaths=", log_deaths, " level=", Game.char["level"], " cls=", Game.char["cls"], " gold=", Game.char["gold"], " time=", snappedf(_time() / 60.0, 0.1), "min")
	for k in ttk: print("  ", k, " avg kill ", snappedf(ttk[k] / kills[k], 0.1), "s x", kills[k])
	Game.save_game()
	var snap: Dictionary = Game.char.duplicate(true)
	check(Game.load_game(), "load")
	check(Game.char["level"] == snap["level"] and Game.char["inventory"].size() == snap["inventory"].size(), "save roundtrip")
	check(Game.char["level"] == 10, "reached level 10")
	if cls == "vagabond": check(Game.char["cls"] == "samurai", "became samurai")
	print("RESULT ", "OK" if fails.is_empty() else "FAILED %s" % [fails])
	get_tree().quit(0 if fails.is_empty() else 1)

func _time() -> float: return (Time.get_ticks_msec() - t0) / 1000.0 * Engine.time_scale
func _wait(s: float) -> void: await get_tree().create_timer(s).timeout

func _npc(id: String) -> Node:
	for n in get_tree().get_nodes_in_group("npc"): if n.id == id: return n
	return null

func _talk(id: String, opt: String) -> void:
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
		await _kill("marble_sentinel" if d["level"] > 8 else "frost_ram" if d["level"] > 4 else "grove_boar", 1)
	if Game.quest_state(q) == "available": await _talk(d["giver"], "accept")
	check(Game.quest_state(q) in ["active", "ready"], q + " accepted, is " + Game.quest_state(q))
	if Game.quest_state(q) == "locked": return
	for i in d["objectives"].size():
		var o: Dictionary = d["objectives"][i]
		var guard := 0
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
	var p = Game.player
	var ms := get_tree().get_nodes_in_group("monster").filter(func(m): return m.id == mid and not m.dead)
	if ms.is_empty(): await _wait(5.0); return
	ms.sort_custom(func(a, b): return a.global_position.distance_to(p.global_position) < b.global_position.distance_to(p.global_position))
	var m = ms[0]
	var melee: bool = Game.char["cls"] in ["vagabond", "samurai", "crackhead"]
	var off := Vector3(1, 0, 0.3).normalized() * (3.0 if melee else 11.0)
	p.warp(m.global_position + off)
	p.set_target(m)
	var start := _time()
	while is_instance_valid(m) and not m.dead and _time() - start < 400.0:
		if p.dead:
			await _wait(1.0); Game.respawn(); await _wait(6.0)
			p.warp(m.global_position + off)
		if p.target == null: p.set_target(m)
		var danger := false
		if not m.casting.is_empty() and m.casting["t"] > 0.5:
			for a in m.casting["areas"]: if p.global_position.distance_to(a) < m.casting["spec"]["size"] + 1.0: danger = true
		var v: Vector3 = p.global_position - m.global_position; v.y = 0
		p.cam_yaw = atan2(v.x, v.z)
		var want := Vector2.ZERO
		if danger: want = Vector2(0.9, -1)
		elif v.length() > m.radius + (2.4 if melee else 16.0): want.y = 1
		p.bot_move = want
		if want == Vector2.ZERO or melee:
			for id in _prio():
				var i: int = p.hotbar.find(id)
				if i >= 0 and p.ability_state(id)["usable"] and p.ability_state(id)["cd_left"] <= 0.0 and not (id == "potion" and p.hp > p.max_hp * 0.45) and not (DB.ABILITIES[id]["heal"] > 0 and p.hp > p.max_hp * 0.6):
					if id in ["stage_dive", "repo_step", "crane_step"]: continue
					p.use_slot(i)
					break
		await get_tree().physics_frame
		await get_tree().physics_frame
	p.bot_move = Vector2.ZERO
	check(m.dead, "killed " + mid)
	kills[mid] = kills.get(mid, 0) + 1
	ttk[mid] = ttk.get(mid, 0.0) + _time() - start
	await _wait(3.0)

func _prio() -> Array:
	var p = Game.player
	match Game.char["cls"]:
		"vagabond": return ["potion", "second_wind", "stubborn"] + (["skull_knock"] if p.combo == "low_sweep" else ["low_sweep"] if p.combo == "staff_crack" and p.level >= 2 else []) + ["staff_crack"]
		"samurai": return ["potion", "second_wind", "still_water", "dawn_draw"] + (["falling_petal"] if p.combo == "crosswind" else ["crosswind"] if p.combo == "first_cut" else []) + ["first_cut"]
		"crackhead": return ["potion"] + (["god_pebble"] if p.resource < 35 else []) + (["moonmilk", "rust_nectar", "zoomdust", "glimmer_rock"] if p.resource < 55 else []) + (["nail_encore"] if p.combo == "pipe_smack" else []) + ["pipe_smack"]
		"dancer": return ["potion", "victory_lap", "encore", "drop_the_beat"] + (["lobster_groove"] if p.level >= 6 else []) + ["noodle_legs"]
		_: return ["potion", "velvet_ward", "love_casting", "midnight_bankruptcy"] + ([] if p.target == null or p.target.has_status("hex") else ["overdraft_hex"]) + (["cold_cash"] if p.mp < 2500 else []) + ["dark_flame", "shadow_bolt"]
