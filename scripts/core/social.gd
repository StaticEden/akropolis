extends Node
## The people around you. Today every one of them is simulated; the interface is written so a server can answer the same questions later.

signal chat_line(channel: String, who: String, text: String)
signal party_changed
signal guild_changed
signal hunt_changed(id: String)
signal players_changed

const D := preload("res://scripts/core/social_data.gd")
const ROSTER := 84
const LIVE := [12, 20, 30, 40]        # bodies in the world per quality step
var density := 1.0                    # tests turn the crowd down
var roster := []                      # everybody who exists
var live := {}                        # id -> Adventurer
var mates: Array[String] = []
var lines := {}
var hunt_beast: Monster = null
var hunt := {"id": "", "state": "waiting", "left": 260.0}
var _order := 0
var _spawn := 0.0
var _talk := {"say": 9.0, "guild": 24.0, "shout": 60.0, "party": 30.0}
var _spots: Array = []
var _rng := RandomNumberGenerator.new()
var _told := false
var _hit_hunt := 0.0

func _ready() -> void:
	_rng.seed = 20261222
	Game.map_changed.connect(_on_map)
	Game.title_requested.connect(func(): _clear())
	Game.level_up.connect(func(l): _later(1.4, func(): _line("guild", _pick_guildie(), ["grats {p}!!", "gz!", "level %d, look at you" % l].pick_random())))
	if OS.get_cmdline_user_args().has("--playtest") and not OS.get_cmdline_user_args().has("crowd"): density = 0.0
	for i in ROSTER: roster.append(_make(i))

func _make(i: int) -> Dictionary:
	var f := _rng.randf() < 0.5
	var nm: String = D.HANDLE[(i / 7) % D.HANDLE.size()] if i % 9 == 4 else "%s %s" % [(D.FIRST_F if f else D.FIRST_M)[_rng.randi() % 24], D.LAST[_rng.randi() % D.LAST.size()]]
	while roster.any(func(r): return r["name"] == nm): nm = "%s %s" % [(D.FIRST_F if f else D.FIRST_M)[_rng.randi() % 24], D.LAST[_rng.randi() % D.LAST.size()]]
	var cs := ["samurai", "wizard", "dancer", "grill", "crackhead", "magical", "vagabond", "samurai", "wizard"]
	var c: String = cs[_rng.randi() % cs.size()]
	var lv: int = _rng.randi_range(2, 9) if c == "vagabond" else [20, 20, 20, _rng.randi_range(10, 19), _rng.randi_range(10, 19), _rng.randi_range(3, 12)][_rng.randi() % 6]
	if c == "samurai": lv = maxi(lv, 10)
	var g: String = ["OWL", "OWL", "SALT", "BREAD", "NOON", "VEIL", "", ""][_rng.randi() % 8]
	var race: String = ["akropolitan", "akropolitan", "akropolitan", "fennari", "fennari", "fennari", "cindral", "marmoreal"][_rng.randi() % 8]
	var sk: Array = DB.RACES[race]["skin"]
	var look := {"race": race, "sex": "f" if f else "m", "face": _rng.randi_range(1, 6), "build": _rng.randf_range(0.0, 0.25) if _rng.randf() < 0.75 else _rng.randf_range(0.4, 1.0), "height": _rng.randf_range(0.95, 1.05), "hair": (D.HAIR_F if f else D.HAIR_M)[_rng.randi() % 12], "skin": sk[_rng.randi() % sk.size()],
		"hair_color": D.HAIR_COL[_rng.randi() % D.HAIR_COL.size()], "eye_color": D.EYES[_rng.randi() % D.EYES.size()], "accent": "ff7a2c" if race == "cindral" else "d9a640", "mark": _rng.randi_range(1, 8) if _rng.randf() < 0.3 else 0}
	var tip: String = D.TIPS[_rng.randi() % D.TIPS.size()]
	if tip != "": look["hair_tip"] = tip
	var st: String = D.GLAM[_rng.randi() % D.GLAM.size()] if lv > 8 and _rng.randf() < 0.45 else (D.CLASS_SET[c] as Array)[_rng.randi() % (D.CLASS_SET[c] as Array).size() if lv > 12 else 0]
	var dye: Array = D.DYES[_rng.randi() % D.DYES.size()] if _rng.randf() < 0.7 else []
	var eq := {}
	for s in ["head", "body", "hands", "legs", "feet"]:
		if s == "head" and (_rng.randf() < 0.55 or race == "fennari"): continue
		var m := "%s_%s" % [st, s]
		var it: Dictionary = (DB.ITEMS[m] as Dictionary).duplicate() if DB.ITEMS.has(m) else {"model": m, "name": st.capitalize(), "slot": s, "keep_hair": true, "ilvl": lv, "rarity": 2, "icon": m, "stats": {}, "desc": "", "id": m, "classes": [], "price": 0}
		it["dye"] = dye; it["ilvl"] = maxi(1, lv); it["rarity"] = clampi(lv / 6, 0, 3)
		eq[s] = it
	if _rng.randf() < 0.8: eq["weapon"] = DB.ITEMS[(DB.WEAPON_TIERS[c] as Array)[clampi(lv / 4, 0, 5)]]
	return {"id": "adv%02d" % i, "name": nm, "title": D.TITLES[_rng.randi() % D.TITLES.size()], "tag": g, "guild": (D.GUILDS[g] as Dictionary).get("name", ""), "cls": c, "level": lv, "race": race, "icon": D.ICONS[_rng.randi() % D.ICONS.size()], "look": look, "equipment": eq, "bio": D.BIO[_rng.randi() % D.BIO.size()], "online": _rng.randf() < 0.8, "cosmetics": {"head": ["glasses_round", "shades_star", "cat_ears", "flower_crown", "crown_tiny", "horns_neon", "halo_gold", "mask_fox", "headphones"][_rng.randi() % 9] if _rng.randf() < 0.22 and not eq.has("head") else "", "back": ["cape_star", "frog_pack", "wings_paper", "wings_neon", "wings_feather", "balloon_bunch"][_rng.randi() % 6] if _rng.randf() < 0.14 and lv > 8 else "", "aura": ["aura_embers", "aura_stars", "aura_shadow", "aura_notes"][_rng.randi() % 4] if _rng.randf() < 0.07 and lv >= 18 else ""},
		"mount": ["mount_nightwing", "mount_stag", "mount_swan", "mount_airship", "mount_cloud"][_rng.randi() % 5] if _rng.randf() < 0.16 else ""}

func entry(pid) -> Dictionary:
	for r in roster: if r["id"] == str(pid): return r
	return {}

## ---- what the interface asks
func players() -> Array[Dictionary]:
	var o: Array[Dictionary] = []
	for pid in live:
		var a = live[pid]
		if not is_instance_valid(a): continue
		var r: Dictionary = entry(pid); o.append({"id": pid, "name": r["name"], "title": r["title"], "guild": r["guild"], "tag": r["tag"], "cls": r["cls"], "level": r["level"], "race": r["race"], "node": a, "online": true, "activity": {"spot": "Relaxing", "walk": "Out for a walk", "follow": "In your party", "fight": "Fighting", "down": "On the floor", "leave": "Leaving"}.get(a.state, "")})
	return o

func party() -> Array[Dictionary]:
	var o: Array[Dictionary] = []
	if is_instance_valid(Game.player): o.append({"id": "you", "name": Game.char.get("name", ""), "cls": Game.char.get("cls", ""), "level": Game.char.get("level", 1), "node": Game.player})
	for m in mates: if live.has(m) and is_instance_valid(live[m]): var r := entry(m); o.append({"id": m, "name": r["name"], "cls": r["cls"], "level": live[m].level, "node": live[m]})
	return o

func in_party(pid) -> bool: return str(pid) in mates

func invite(pid) -> String:
	var k := str(pid)
	if k in mates: return "Already in your party."
	if mates.size() >= 7: return "The party is full."
	var r := entry(k)
	if r.is_empty() or not live.has(k): return "They are not here."
	if hunt["state"] == "active": return "Everyone is busy with the hunt."
	mates.append(k)
	var a: Adventurer = live[k]
	a.drop_mount(); a.spot = null; a.state = "follow"; a.hunt_goal = Vector3.INF
	# party members sync to your level, both ways
	a.level = clampi(a.level, maxi(1, int(Game.char["level"]) - 1), int(Game.char["level"]) + 1); a.max_hp = (240.0 + a.level * 95.0) * (1.6 if a.cls == "grill" else 1.0); a.hp = a.max_hp
	Game.log_line.emit("%s joins the party." % r["name"], "info"); party_changed.emit()
	_later(randf_range(0.8, 2.2), func(): _line("party", r["name"], D.PARTY_JOIN.pick_random()))
	return ""

func kick(pid) -> void:
	var k := str(pid)
	if not k in mates: return
	mates.erase(k); Game.log_line.emit("%s leaves the party." % entry(k).get("name", ""), "info"); party_changed.emit()
	if live.has(k) and is_instance_valid(live[k]):
		var a: Adventurer = live[k]; var s := free_spot(a.global_position, 40.0, a)
		if s: a.go(s.global_position); a.spot = s
		else: a.leave()

func leave_party() -> void: for m in mates.duplicate(): kick(m)

func inspect(pid) -> Dictionary: return entry(pid).duplicate(true)

func guild() -> Dictionary:
	var ms := roster.filter(func(r): return r["tag"] == "OWL").map(func(r): return {"id": r["id"], "name": r["name"], "cls": r["cls"], "level": r["level"], "online": r["online"] or live.has(r["id"])})
	return {"name": D.GUILDS["OWL"]["name"], "tag": "OWL", "motto": D.GUILDS["OWL"]["motto"], "rank": ["Fledgling", "Night Owl", "Elder Owl"][clampi(int(Game.char.get("level", 1)) / 9, 0, 2)], "members": ms}

func hunts() -> Array:
	var o := []
	for i in D.HUNTS.size():
		var h: Dictionary = D.HUNTS[i]; var on: bool = hunt["id"] == h["id"]
		var name_: String = DB.MONSTERS[h["beast"]]["name"] if DB.MONSTERS.has(h["beast"]) else h["beast"]
		var k: int = (i - _order % D.HUNTS.size() + D.HUNTS.size()) % D.HUNTS.size()
		o.append({"id": h["id"], "name": name_, "rank": h["rank"], "zone": h["zone"], "map": h["map"], "state": hunt["state"] if on else "waiting", "starts_in": maxf(0.0, hunt["left"]) + (0.0 if on or hunt["id"] == "" and k == 0 else 780.0 * maxi(1, k)), "gathered": live.values().filter(func(a): return is_instance_valid(a) and a.hunt_goal != Vector3.INF).size() if on else 0})
	return o

func history(ch: String) -> Array: return lines.get(ch, [])

func _line(ch: String, who: String, text: String) -> void:
	text = text.format({"p": String(Game.char.get("name", "")).get_slice(" ", 0), "n": (roster.pick_random()["name"] as String).get_slice(" ", 0)})
	if not lines.has(ch): lines[ch] = []
	lines[ch].append({"who": who, "text": text}); if lines[ch].size() > 80: lines[ch].pop_front()
	chat_line.emit(ch, who, text)

func say(ch: String, text: String) -> void:
	_line(ch, Game.char.get("name", "You"), text)
	var low := " " + text.to_lower() + " "; var kind := "other"
	for k in D.KEYS: if D.KEYS[k].any(func(w): return low.contains(" %s " % w) or (w.length() > 3 and low.contains(w))): kind = k; break
	if kind == "other" and randf() < 0.45: return
	var who = null
	match ch:
		"party": if not mates.is_empty(): who = entry(mates.pick_random())["name"]
		"guild": who = _pick_guildie()
		_: 
			var near := live.values().filter(func(a): return is_instance_valid(a) and Game.player and a.global_position.distance_to(Game.player.global_position) < (18.0 if ch == "say" else 200.0) and a.state == "spot")
			if not near.is_empty(): var a: Adventurer = near.pick_random(); who = a.display_name; a.emote("wave" if kind in ["hello", "bye"] else "nod")
	if who != null: _later(randf_range(1.2, 3.6), func(): _line(ch, who, D.REPLY[kind].pick_random()))

## clicked on somebody in the world
func greet(a: Adventurer) -> void:
	a.emote(["wave", "nod", "bow"].pick_random())
	if randf() < 0.6: _later(0.7, func(): _line("say", a.display_name, D.REPLY["hello"].pick_random()))

func _pick_guildie() -> String:
	var g := roster.filter(func(r): return r["tag"] == "OWL"); return g.pick_random()["name"]

func _later(t: float, f: Callable) -> void: get_tree().create_timer(t, false).timeout.connect(f)

## ---- the crowd
func _clear() -> void:
	live.clear(); mates.clear(); _spots.clear(); hunt_beast = null; hunt = {"id": "", "state": "waiting", "left": 260.0}; party_changed.emit()

func _on_map(_m: String) -> void:
	var keep := mates.duplicate(); live.clear(); mates.clear(); _spots = get_tree().get_nodes_in_group("social_spot"); hunt_beast = null; hunt["id"] = ""; hunt["state"] = "waiting"; hunt["left"] = maxf(120.0, float(hunt["left"]))
	if density <= 0.0: return
	for m in keep:       # the party travels with you
		_put(entry(m), Game.player.global_position + Vector3(randf_range(-2, 2), 0.2, randf_range(-2, 2)), 0.0, null); mates.append(m); live[m].state = "follow"
	party_changed.emit()
	var n := mini(_cap(), _spots.size())
	for i in n:
		var s := free_spot(Game.player.global_position, 1000.0 if i > n * 0.8 else 70.0)
		if s == null: break
		_arrive(s, true)
	if not _told: _told = true; _later(6.0, func(): Game.log_line.emit("The other adventurers here are simulated. They still have opinions. Press U to see who is around.", "info"))

func _cap() -> int: return int(LIVE[clampi(int(Game.settings.get("quality", 2)), 0, 3)] * density)

func free_spot(at: Vector3, r: float, ask: Adventurer = null) -> Node3D:
	var taken := {}
	for a in live.values(): if is_instance_valid(a) and a.spot: taken[a.spot] = true
	var ok := _spots.filter(func(s): return is_instance_valid(s) and not taken.has(s) and s.global_position.distance_to(at) < r)
	if ask:      # must be able to walk there
		var sp := get_viewport().world_3d.direct_space_state
		ok = ok.filter(func(s): return absf(s.global_position.y - ask.global_position.y) < 1.2 and sp.intersect_ray(PhysicsRayQueryParameters3D.create(ask.global_position + Vector3.UP * 0.9, s.global_position + Vector3.UP * 0.9, 1)).is_empty())
	return ok.pick_random() if not ok.is_empty() else null

func _put(r: Dictionary, at: Vector3, yaw: float, s: Node3D) -> Adventurer:
	var a := Adventurer.new(); Game.world.add_child(a); a.global_position = at; a.setup(r); a.place(at, yaw); a.spot = s; live[r["id"]] = a
	return a

func _arrive(s: Node3D, quiet := false) -> void:
	var free := roster.filter(func(r): return not live.has(r["id"]))
	if free.is_empty(): return
	var r: Dictionary = free.pick_random()
	if Game.world.has_method("area_at") and Game.world.area_at(s.global_position) == "Kallisto Cove": r = _beach(r)
	var a := _put(r, s.global_position, s.global_rotation.y, s)
	if r["mount"] != "" and s.get_meta("kind", "") == "stand": a.show_mount(r["mount"])
	a.settle()
	if not quiet and Game.player and a.global_position.distance_to(Game.player.global_position) < 60.0: Fx.ring(a.global_position + Vector3.UP * 0.2, Color("9fd8ff"), 1.6, 0.6)

## nobody wears plate to the beach
func _beach(r: Dictionary) -> Dictionary:
	var b := r.duplicate(true); b["equipment"] = {}; b["cosmetics"] = {}
	var dye: Array = [["2c4a54", "b8ac94"], ["5a1a1c", "c9c1b0"], ["1b1c22", "8a7a5e"], ["a08a4a", "2f3f4a"], ["d6d0c0", "4a3020"]][absi(hash(r["id"])) % 5]
	for sl in ["body", "legs", "feet"]: b["equipment"][sl] = {"model": "swim_" + sl, "name": "Kallisto Cove", "slot": sl, "keep_hair": true, "ilvl": 1, "rarity": 1, "icon": "swim_" + sl, "stats": {}, "desc": "", "id": "swim_" + sl, "classes": [], "price": 0, "dye": dye}
	return b

func gone(a: Adventurer) -> void:
	live.erase(a.id); if a.id in mates: mates.erase(a.id); party_changed.emit()
	a.queue_free(); players_changed.emit()

func _process(dt: float) -> void:
	if density <= 0.0 or Game.world == null or Game.player == null or not is_instance_valid(Game.player) or get_tree().paused: return
	_spawn -= dt
	if _spawn <= 0.0:
		_spawn = randf_range(1.5, 5.0)
		for k in live.keys(): if not is_instance_valid(live[k]): live.erase(k)
		var near := live.values().filter(func(a): return a.global_position.distance_to(Game.player.global_position) < 80.0).size()
		if live.size() < _cap():
			var s := free_spot(Game.player.global_position, 75.0)
			if s: _arrive(s); players_changed.emit()
		elif near < _cap() * 0.4 and hunt["state"] == "waiting":       # the player moved on: thin out the old crowd
			for a in live.values(): if not a.in_party() and a.global_position.distance_to(Game.player.global_position) > 110.0 and free_spot(Game.player.global_position, 75.0): gone(a); break
	for ch in _talk:
		_talk[ch] -= dt
		if _talk[ch] > 0.0: continue
		match ch:
			"say":
				_talk[ch] = randf_range(10.0, 32.0)
				var near := live.values().filter(func(a): return is_instance_valid(a) and not a.dead and a.global_position.distance_to(Game.player.global_position) < 22.0)
				if not near.is_empty(): var a: Adventurer = near.pick_random(); _line("say", a.display_name, D.SAY.pick_random()); if randf() < 0.4: a.emote(["laugh", "nod", "clap", "think"].pick_random())
			"guild": _talk[ch] = randf_range(28.0, 95.0); _line("guild", _pick_guildie(), D.GUILD.pick_random())
			"shout": _talk[ch] = randf_range(70.0, 200.0); _line("shout", roster.pick_random()["name"], D.SHOUT.pick_random())
			"party":
				_talk[ch] = randf_range(16.0, 50.0)
				if not mates.is_empty(): _line("party", entry(mates.pick_random())["name"], D.PARTY.pick_random())
	_hunt(dt)

## ---- hunts: a world boss everybody drops everything for
func _hunt(dt: float) -> void:
	hunt["left"] -= dt
	var h: Dictionary = {}
	for x in D.HUNTS: if x["id"] == hunt["id"]: h = x
	match hunt["state"]:
		"waiting":
			if hunt["left"] > 0.0: return
			for i in D.HUNTS.size():
				var c: Dictionary = D.HUNTS[(_order + i) % D.HUNTS.size()]
				if c["map"] == Game.map_id and _hunt_spot(c["id"]) and DB.MONSTERS.has(c["beast"]):
					_order += i; hunt = {"id": c["id"], "state": "gathering", "left": 150.0}
					_line("shout", roster.pick_random()["name"], "%s spotted, %s! pull in two and a half minutes" % [DB.MONSTERS[c["beast"]]["name"], c["zone"]])
					_later(5.0, func(): _line("guild", _pick_guildie(), "omw"))
					Game.toast.emit("Hunt: " + DB.MONSTERS[c["beast"]]["name"], "Adventurers are gathering in the %s." % c["zone"]); hunt_changed.emit(c["id"]); return
			hunt["left"] = 120.0
		"gathering":
			_hit_hunt -= dt
			if _hit_hunt <= 0.0: _hit_hunt = randf_range(1.5, 4.5); _send_one()
			if hunt["left"] <= 0.0: _start_hunt(h)
		"active":
			if not is_instance_valid(hunt_beast) or hunt_beast.dead: return
			hunt_beast.threat = hunt_beast.threat
			if hunt["left"] <= 0.0: _end_hunt("%s loses interest and leaves." % hunt_beast.display_name); hunt_beast.queue_free()

func _hunt_spot(hid: String) -> Node3D:
	for n in get_tree().get_nodes_in_group("hunt_spot"): if n.get_meta("hunt_id", "") == hid: return n
	return null

func _crowd() -> Array: return live.values().filter(func(a): return is_instance_valid(a) and a.hunt_goal != Vector3.INF)

func _send_one() -> void:
	var s := _hunt_spot(hunt["id"]); if s == null: return
	var n := _crowd().size(); if n >= maxi(6, int(_cap() * 0.7)): return
	var a := TAU * randf(); var q: Vector3 = s.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(13.0, 19.0); q.y = Game.world.ground_height(q.x, q.z)
	var idle := live.values().filter(func(x): return is_instance_valid(x) and x.state == "spot" and not x.in_party() and x.hunt_goal == Vector3.INF)
	var r: Dictionary
	if live.size() >= _cap() and not idle.is_empty():
		var w: Adventurer = idle.pick_random(); r = entry(w.id); w.leave(true)
		await get_tree().create_timer(2.0, false).timeout
		if live.has(r["id"]) or hunt["state"] == "waiting": return
	else:
		var free := roster.filter(func(x): return not live.has(x["id"]) and x["level"] >= 8); if free.is_empty(): return
		r = free.pick_random()
	if Game.world == null: return
	var b := _put(r, q + Vector3.UP * 0.1, atan2(s.global_position.x - q.x, s.global_position.z - q.z), null); b.hunt_goal = s.global_position; b.state = "fight"; b.model.play("idle"); Fx.ring(q + Vector3.UP * 0.2, Color("9fd8ff"), 1.6, 0.6); hunt_changed.emit(hunt["id"])

func _start_hunt(h: Dictionary) -> void:
	var s := _hunt_spot(h["id"]); if s == null: hunt["state"] = "waiting"; hunt["left"] = 300.0; return
	var m := Monster.new(); Game.world.add_child(m); m.hunt = true; m.guest = true; m.global_position = s.global_position + Vector3.UP * 0.4
	var lv := clampi(int(Game.char["level"]) + 1, 3, 20); m.setup(h["beast"], lv, s.global_position, 6.0); m.add_to_group("hunt")
	var c := _crowd()
	for a in c: a.level = lv; a.max_hp = (240.0 + lv * 95.0) * (1.6 if a.cls == "grill" else 1.0); a.hp = a.max_hp
	m.max_hp = (10.0 + lv * 7.0) * 0.38 * (c.size() + 2.6) * 80.0; m.hp = m.max_hp
	hunt_beast = m; hunt["state"] = "active"; hunt["left"] = 420.0; hunt_changed.emit(h["id"])
	_line("shout", c.pick_random().display_name if not c.is_empty() else "Somebody", "PULLING"); Sfx.play("roar")
	if not c.is_empty(): _later(1.2, func(): if is_instance_valid(m) and is_instance_valid(c[0]): m.on_hurt(1.0, c[0]))

func hunt_done(m: Monster) -> void:
	var p = Game.player
	var part: bool = m.threat.has(p) and float(m.threat[p]) > m.max_hp * 0.01
	if part:
		var lv: int = m.level; Game.add_xp(roundi(Game.xp_needed(int(Game.char["level"])) * 0.18)); Game.char["gold"] += 120 + lv * 30; Game.add_stardust(6); Game.stat("hunts")
		for i in 2: Game.give("%s_%s%s" % [Game.CLASS_SET[Game.char["cls"]], DB.SLOTS[1 + randi() % 5], ["_r", "_r", "_e"].pick_random()])
		Game.toast.emit("Hunt complete", "%s is down. %d adventurers cheer." % [m.display_name, _crowd().size()])
	_end_hunt("")
	for a in _crowd(): a.hunt_goal = Vector3.INF; a.state = "follow"; a.model.play(["cheer", "victory", "clap", "bow", "salute"].pick_random())
	_later(1.5, func(): _line("say", roster.pick_random()["name"], "gg"))
	_later(2.6, func(): _line("say", roster.pick_random()["name"], "ty for the hunt o/"))
	var c := live.values().filter(func(a): return is_instance_valid(a) and a.state == "follow" and not a.in_party())
	for a in c: a.set_physics_process(false); _later(randf_range(4.0, 14.0), func(): if is_instance_valid(a): a.set_physics_process(true); a.leave())

func _end_hunt(text: String) -> void:
	if text != "": Game.log_line.emit(text, "info"); for a in _crowd(): a.hunt_goal = Vector3.INF; a.leave()
	var hid: String = hunt["id"]; _order += 1; hunt = {"id": "", "state": "waiting", "left": randf_range(420.0, 600.0)}; hunt_changed.emit(hid)
