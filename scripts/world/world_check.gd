extends SceneTree
## Headless check of a map: godot --headless --path . -s scripts/world/world_check.gd -- [map=world|skylands|eclipse_palace] [only=markers|walks|reach|areas|edges]
## Walks a real player capsule (same movement as player.gd) along every route, floods the walkable ground from the spawn, tests markers and borders.
const NEED := {
	"world": {"npc": ["captain_ione", "merchant_pallas", "old_kostas", "sage_theano", "guard_south", "guard_north", "dj_orpheus", "scout_lykos", "madame_chroma", "chef_thermos", "intern_mira", "bounty_board", "rival_kassandros"], "stone": ["city", "south", "north"], "mon": ["grove_boar", "amphora_crab", "bronze_cicada", "frost_ram", "snow_harpy", "marble_sentinel", "kolossus"], "obj": {"star_shard": 8, "wine_jar": 4, "lost_poster": 5}, "land": ["temple_top", "lighthouse", "ruin_arch", "sculptor_yard"], "chests": 10, "portals": ["skylands"], "entries": ["temple"]},
	"skylands": {"npc": ["elder_nimbus", "trader_zephyra", "bellringer_io", "rival_kassandros_sky", "lykos_sky"], "stone": ["nephele", "aello"], "mon": ["cloud_ray", "sakura_treant", "paper_wasp", "storm_fox", "aello"], "obj": {"wind_bell": 5, "star_shard": 6, "cherry_bento": 4}, "land": ["aello_stage"], "chests": 8, "portals": ["akropolis", "eclipse_palace"], "entries": ["arrival"]},
	"eclipse_palace": {"npc": ["rival_kassandros_end", "theano_end"], "stone": ["palace"], "mon": ["eclipse_knight", "clock_jester", "ink_wraith", "mnemon"], "obj": {"star_shard": 4, "ink_seal": 3}, "land": ["throne", "throne_door"], "chests": 6, "portals": ["skylands"], "entries": ["arrival"]}}
var fails := 0
var w: Node3D
var body: CharacterBody3D
var map := "world"
var only := ""
var reach := {}
const G := 1.5
func _init() -> void: call_deferred("_run")
func ok(c: bool, m: String) -> void:
	if not c: fails += 1
	print(("  ok   " if c else "  FAIL ") + m)
func _run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("map="): map = a.substr(4)
		if a.begins_with("only="): only = a.substr(5)
	var t0 := Time.get_ticks_msec()
	w = (load("res://scenes/world.tscn" if map == "world" else "res://scenes/maps/%s.tscn" % map) as PackedScene).instantiate(); root.add_child(w)
	print("%s built in %d ms, %d nodes" % [map, Time.get_ticks_msec() - t0, get_node_count()])
	body = CharacterBody3D.new(); body.collision_layer = 2; body.collision_mask = 1; body.floor_max_angle = deg_to_rad(50); body.floor_snap_length = 0.5
	var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.4; cap.height = 1.8; cs.shape = cap; cs.position.y = 0.9; body.add_child(cs); root.add_child(body)
	for i in 3: await physics_frame
	if only in ["", "markers"]: _markers()
	if only in ["", "walks"]: print("-- walks"); await _walks()
	if only in ["", "reach"]: print("-- reach"); await _reach()
	if only in ["", "areas"]: print("-- spawn areas"); await _areas()
	if only in ["", "edges"]: print("-- edges"); await _edges()
	print("RESULT %s: " % map, "PASS" if fails == 0 else "%d FAILED" % fails); quit(1 if fails else 0)
func _rev(a: Array) -> Array: var b := a.duplicate(); b.reverse(); return b
func _v2(n: Node3D) -> Vector2: return Vector2(n.position.x, n.position.z)
func _walks() -> void:
	var r: Dictionary = w.data["roads"]; var P := {}
	for k in r: P[k] = r[k].map(func(a): return Vector2(a[0], a[1]))
	var sp := _v2(get_first_node_in_group("player_spawn")); var npc := {}
	for n in get_nodes_in_group("npc_spawn"): npc[n.get_meta("npc_id")] = _v2(n)
	if map == "world":
		var L := Vector2(-9, 14); var Rr := Vector2(9, 12)
		for t in [["captain", [sp, npc["captain_ione"]]], ["pallas", [sp, npc["merchant_pallas"]]], ["kostas", [sp, L, npc["old_kostas"]]], ["theano", [sp, L, Vector2(-7, 0), npc["sage_theano"]]], ["kassandros", [sp, Rr, Vector2(8, 0), npc["rival_kassandros"]]], ["chroma", [sp, Vector2(-4, 15), Vector2(-9.6, 4.0), Vector2(-14, 3.0), Vector2(-20.5, 0.5), Vector2(-22.5, -2.2), npc["madame_chroma"]]], ["chef", [sp, Vector2(-4, 15), Vector2(-12.5, 14.2), Vector2(-18, 20), npc["chef_thermos"]]], ["mira", [sp, npc["intern_mira"]]], ["board", [sp, npc["bounty_board"]]],
			["dj (on stage)", [sp, Vector2(5.5, 24.8)] + _stage(w.data)], ["guard south", [sp] + P["avenue"] + [npc["guard_south"]]], ["temple inside", [sp, L, Vector2(-7, -4), Vector2(-3, -7), Vector2(-3, -26), Vector2(0, -30), Vector2(0, -50)]], ["north gate (east road)", [sp, Rr, Vector2(18, -8)] + P["ne"] + [npc["guard_north"]]], ["north gate (west lane)", [sp, Vector2(-4, 15), Vector2(-9.6, 4.0), Vector2(-14, 3.0), Vector2(-21.5, 1.5), Vector2(-21.5, -5)] + P["nw"]], ["cove and pier", P["eastpath"].slice(0, 16) + P["covepath"] + [Vector2(145, 340), Vector2(148, 346), Vector2(180, 346)]], ["lighthouse", [sp, Rr] + P["east"] + [Vector2(88, 6), Vector2(108, 6), Vector2(112, 6)]]]: await walk("spawn -> " + t[0], t[1], 2.0)
		await walk("arena", P["north"] + [Vector2(0, -400)], 1.5); await walk("scout and north camp", P["north"].slice(0, 16) + [npc["scout_lykos"]], 2.0); await walk("south camp", P["south"].slice(0, 32) + [Vector2(10, 212), Vector2(20, 208)], 1.5)
	for k in P: await walk("route " + k, P[k], 1.5); await walk("route " + k + " back", _rev(P[k]), 1.5)
	for k in P:
		var mx := 0.0; var pts: Array = P[k]; var nar := 99.0
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]
			if a.distance_to(b) < 0.3: continue
			var s := (b - a).normalized().orthogonal()
			for q in 4: var u := a.lerp(b, q / 4.0); var v := a.lerp(b, (q + 1) / 4.0); mx = maxf(mx, rad_to_deg(atan(absf(w.ground_height(u.x, u.y) - w.ground_height(v.x, v.y)) / u.distance_to(v))))
			var c := a.lerp(b, 0.5); var y: float = w.ground_height(c.x, c.y); var wd := 0.0
			for sg in [-1.0, 1.0]:
				for q in range(1, 9):
					var e: Vector2 = c + s * sg * q * 0.5
					if _blocked(Vector3(e.x, w.ground_height(e.x, e.y), e.y)) or absf(w.ground_height(e.x, e.y) - y) > 0.8 + q * 0.4: break
					wd += 0.5
			nar = minf(nar, wd)
		ok(mx < 41.0, "%s steepest %.1f deg, narrowest %.1f m" % [k, mx, nar + 0.8])
func _stage(d: Dictionary) -> Array:
	var e: Array = d["kits"]["stage"][0]; var out := []
	for l in [Vector2(9.5, 4.0), Vector2(7.2, -1.0), Vector2(4.0, -1.0), Vector2(1.0, -1.0), Vector2(0, -0.6)]: out.append(Vector2(e[0] + l.x * cos(e[3]) + l.y * sin(e[3]), e[2] - l.x * sin(e[3]) + l.y * cos(e[3])))
	return out
func _metas(g: String, k: String) -> Array: return get_nodes_in_group(g).map(func(n): return n.get_meta(k))
func _markers() -> void:
	print("-- markers"); var N: Dictionary = NEED[map]
	ok(get_nodes_in_group("player_spawn").size() == 1, "one player_spawn")
	for d in [["npc_spawn", "npc_id", "npc"], ["aetherstone", "stone_id", "stone"], ["monster_spawn", "monster_id", "mon"], ["landmark", "landmark_id", "land"], ["portal", "to_map", "portals"], ["map_entry", "entry_id", "entries"]]:
		var have := _metas(d[0], d[1]); for i in N[d[2]]: ok(i in have, "%s %s" % [d[2], i])
	for n in get_nodes_in_group("monster_spawn"): ok(n.has_meta("count") and n.has_meta("radius") and n.has_meta("level"), n.name + " meta")
	for o in N["obj"]:
		var c := 0
		for n in get_nodes_in_group("object_spawn"): if n.get_meta("object_id") == o: c += int(n.get_meta("count"))
		ok(c >= N["obj"][o], "%d x %s" % [c, o])
	ok(get_nodes_in_group("chest_spawn").size() >= N["chests"], "%d chests" % get_nodes_in_group("chest_spawn").size())
	for g in ["player_spawn", "npc_spawn", "monster_spawn", "object_spawn", "chest_spawn", "map_entry", "portal"]:
		for n: Node3D in get_nodes_in_group(g):
			var p := n.global_position; ok(absf(p.y - w.ground_height(p.x, p.z)) < 0.15, "%s on ground (%.2f)" % [n.name, p.y - w.ground_height(p.x, p.z)]); ok(not _blocked(p), "%s free of collision" % n.name)
	var by := {}
	for n: Node3D in get_nodes_in_group("social_spot"):
		var k: String = n.get_meta("kind"); by[k] = by.get(k, 0) + 1; ok(k in ["bench", "lean", "stand", "circle", "dance", "pier", "campfire"], n.name + " kind"); ok(absf(n.global_position.y - w.ground_height(n.global_position.x, n.global_position.z)) < 0.2, "%s stands on the ground" % n.name)
		if k in ["stand", "circle", "dance"]: ok(not _blocked(n.global_position), "%s free of collision" % n.name)
	print("  social spots ", by)
	for n: Node3D in get_nodes_in_group("hunt_spot"):
		var c := n.global_position; var lo := 1e9; var hi := -1e9; var hits := 0
		for i in 60: var a := i * 2.4; var r := 24.0 * sqrt(i / 60.0); var y: float = w.ground_height(c.x + cos(a) * r, c.z + sin(a) * r); lo = minf(lo, y); hi = maxf(hi, y); if _blocked(Vector3(c.x + cos(a) * r, y, c.z + sin(a) * r)): hits += 1
		ok(hits == 0 and hi - lo < 3.2, "%s open and flat (%.1f m, %d blocked)" % [n.get_meta("hunt_id"), hi - lo, hits])
	for n: Node3D in get_nodes_in_group("aetherstone"):
		var p := n.global_position + n.global_basis.z.normalized() * 3.5; p.y = w.ground_height(p.x, p.z); ok(not _blocked(p), "%s arrival spot free" % n.name)
func _blocked(p: Vector3, up := 1.25) -> bool:
	var q := PhysicsShapeQueryParameters3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.38; c.height = 1.5; q.shape = c; q.collision_mask = 1; q.transform = Transform3D(Basis(), p + Vector3(0, up, 0))
	return not w.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()
func _step(dir: Vector2, jump := false) -> void:   # one physics tick of player.gd
	var hv := Vector2(body.velocity.x, body.velocity.z).lerp(dir * 6.6, 1.0 - exp(-(14.0 if body.is_on_floor() else 3.0) / 60.0)); body.velocity.x = hv.x; body.velocity.z = hv.y
	if body.is_on_floor():
		if jump: body.velocity.y = 6.2
	else: body.velocity.y -= 19.0 / 60.0
	body.move_and_slide()
func _put(a: Vector2) -> void: body.global_position = Vector3(a.x, w.ground_height(a.x, a.y) + 0.2, a.y); body.velocity = Vector3.ZERO
func walk(name: String, pts: Array, tol: float, quiet := false) -> bool:
	_put(pts[0]); var n := 0; var bad := ""
	for i in range(1, pts.size()):
		var t: Vector2 = pts[i]; var best := 1e9; var stall := 0; var last := i == pts.size() - 1
		while true:
			var p := Vector2(body.global_position.x, body.global_position.z); var d := p.distance_to(t)
			if d < (tol if last else 1.2): break
			if d < best - 0.05: best = d; stall = 0
			else: stall += 1
			if stall > 90: bad = "stuck at (%.1f, %.1f, %.1f) heading to (%.1f, %.1f)" % [p.x, body.global_position.y, p.y, t.x, t.y]; break
			_step((t - p).normalized()); n += 1
			if n % 400 == 0: await physics_frame
			if body.global_position.y < w.terrain_height(p.x, p.y) - 1.5 or body.global_position.y < w.void_y: bad = "fell at (%.1f, %.1f)" % [p.x, p.y]; break
		if bad != "": break
	if not quiet: ok(bad == "", "%s (%d steps) %s" % [name, n, bad])
	return bad == ""
func _reach() -> void:   # flood the walkable grid from the spawn, then every marker must be near a reached cell
	var s := _v2(get_first_node_in_group("player_spawn")); var st := Vector2i(roundi(s.x / G), roundi(s.y / G)); var open: Array[Vector2i] = [st]; reach = {st: w.ground_height(st.x * G, st.y * G)}; var n := 0
	while not open.is_empty():
		var c: Vector2i = open.pop_back(); var y: float = reach[c]
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var e: Vector2i = c + d
			if reach.has(e): continue
			var x := e.x * G; var z := e.y * G; var h: float = w.ground_height(x, z); var m: float = w.ground_height((x + c.x * G) * 0.5, (z + c.y * G) * 0.5)
			if h < w.void_y + 1.0 or absf(h - m) > G * 0.55 or absf(m - y) > G * 0.55 or _blocked(Vector3(x, h, z)) or _blocked(Vector3((x + c.x * G) * 0.5, m, (z + c.y * G) * 0.5)): continue
			reach[e] = h; open.append(e); n += 1
			if n % 4000 == 0: await physics_frame
	if OS.get_cmdline_user_args().has("ascii"):
		for j in range(int(-250 / G), int(250 / G), 2): print("".join(range(int(-170 / G), int(180 / G), 1).map(func(i): return "#" if reach.has(Vector2i(i, j)) else ("." if w.ground_height(i * G, j * G) > w.void_y + 1.0 else " "))))
	print("  reachable ground %.0f m2" % (reach.size() * G * G))
	for g in ["npc_spawn", "monster_spawn", "object_spawn", "chest_spawn", "map_entry", "portal", "landmark", "aetherstone"]:
		for k: Node3D in get_nodes_in_group(g):
			var p := k.global_position; var r := 2 if g != "aetherstone" else 3; var hit := false
			for i in range(-r, r + 1):
				for j in range(-r, r + 1):
					var e := Vector2i(roundi(p.x / G) + i, roundi(p.z / G) + j)
					if reach.has(e) and absf(reach[e] - p.y) < 2.0: hit = true
			if k.get_meta("jump", false): ok(_near_gap(k.global_position), "%s islet within a double jump" % k.name)
			else: ok(hit, "%s can be reached" % k.name)
func _near_gap(p: Vector3) -> bool:   # some reached cell less than 7 m from the islet's rim cells, less than 1.5 m apart in height
	for i in range(-14, 15):
		for j in range(-14, 15):
			var e := Vector2i(roundi(p.x / G) + i, roundi(p.z / G) + j)
			if not reach.has(e) or absf(reach[e] - p.y) > 1.6: continue
			for q in range(1, 40):
				var u := Vector2(p.x, p.z).move_toward(Vector2(e) * G, q * 0.5)
				if w.ground_height(u.x, u.y) < w.void_y:
					if u.distance_to(Vector2(e) * G) < 6.5: return true
					break
	return false
func _areas() -> void:
	for n: Node3D in get_nodes_in_group("monster_spawn"):
		var r: float = n.get_meta("radius"); var c := _v2(n); var good := 0
		if n.get_meta("monster_id") in ["kolossus", "aello", "mnemon"]: r = 25.0
		for i in 12:
			if await walk("", [c, c + Vector2.from_angle(TAU * i / 12.0) * r * 0.9], 1.2, true): good += 1
		ok(good >= 8, "%s open in %d/12 directions, r=%.0f" % [n.name, good, r])
func _edges() -> void:   # run and jump outwards from many places: nobody may leave a map that has solid ground, sky maps carry you back
	if w.void_y > -1e8: print("  (sky map: falling is handled by MapBase.update_player)"); return
	var out := 0; var tries := 0
	for c in [Vector2(80, 6), Vector2(-75, 2), Vector2(110, 160), Vector2(118, 276), Vector2(100, 392), Vector2(-120, 200), Vector2(-120, 296), Vector2(0, 410), Vector2(-46, 372), Vector2(0, -140), Vector2(30, -215), Vector2(-28, -296), Vector2(0, -336), Vector2(0, -400), Vector2(0, 108), Vector2(0, -100), Vector2(64, 232), Vector2(114, 4), Vector2(99, 6)]:
		for i in 16:
			tries += 1; var e: Vector2 = c + Vector2.from_angle(TAU * i / 16.0) * 150.0; _put(c); var lowy := 1e9; var air := 0
			for q in 1400:
				var p := Vector2(body.global_position.x, body.global_position.z); air = 0 if body.is_on_floor() else air + 1
				if air == 20: body.velocity.y = 7.1   # the double jump
				_step((e - p).normalized(), q % 45 == 0); lowy = minf(lowy, body.global_position.y)
				if body.global_position.y < -3.5: break
			var bp := body.global_position
			var cove := bp.x > 125.0 and absf(bp.z - 334.0) < 38.0 and bp.x < 187.0 and lowy > -3.2
			if (lowy < 3.0 and not cove) or absf(bp.x) > 205.0 or bp.z > 448.0 or bp.z < -445.0: out += 1; print("    escape from ", c, " dir ", i, " ended ", bp)
			if i % 4 == 3: await physics_frame
	ok(out == 0, "%d escapes in %d jumping runs at the borders" % [out, tries])
