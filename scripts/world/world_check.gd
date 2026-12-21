extends SceneTree
## Headless check of the map: godot --headless --path . -s scripts/world/world_check.gd
## Walks a real player capsule along the main routes, tests slopes, markers and collision.
var fails := 0
var w: Node3D
var body: CharacterBody3D
var step := 0
func _init() -> void: call_deferred("_run")
func ok(c: bool, m: String) -> void:
	if not c: fails += 1
	print(("  ok   " if c else "  FAIL ") + m)
func _run() -> void:
	var t0 := Time.get_ticks_msec()
	w = (load("res://scenes/world.tscn") as PackedScene).instantiate(); root.add_child(w)
	print("world built in %d ms, %d nodes" % [Time.get_ticks_msec() - t0, get_node_count()])
	body = CharacterBody3D.new(); body.collision_layer = 2; body.collision_mask = 1; body.floor_max_angle = deg_to_rad(45); body.floor_snap_length = 0.5
	var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.4; cap.height = 1.8; cs.shape = cap; cs.position.y = 0.9; body.add_child(cs); root.add_child(body)
	for i in 3: await physics_frame
	_markers()
	var data: Dictionary = (load("res://assets/models/world/layout.json") as JSON).data
	var r: Dictionary = data["roads"]; var P := {}
	for k in r: P[k] = r[k].map(func(a): return Vector2(a[0], a[1]))
	var sp := _pos("player_spawn")
	var npc := {}
	for n in get_nodes_in_group("npc_spawn"): npc[n.get_meta("npc_id")] = Vector2(n.position.x, n.position.z)
	print("-- walks")
	var L := Vector2(-9, 14); var Rr := Vector2(9, 12)
	await walk("spawn -> captain", [sp, npc["captain_ione"]], 2.0)
	await walk("spawn -> pallas", [sp, npc["merchant_pallas"]], 2.0)
	await walk("spawn -> kostas", [sp, L, npc["old_kostas"]], 2.0)
	await walk("spawn -> theano", [sp, L, Vector2(-7, 0), npc["sage_theano"]], 2.0)
	await walk("spawn -> dj (on stage)", [sp, Rr] + _stage(data), 2.0)
	await walk("spawn -> guard south", [sp] + P["avenue"] + [npc["guard_south"]], 2.0)
	await walk("spawn -> temple inside", [sp, L, Vector2(-7, -4), Vector2(-3, -7), Vector2(-3, -26), Vector2(0, -30), Vector2(0, -50)], 1.5)
	await walk("spawn -> north gate (east road)", [sp, Rr, Vector2(18, -8)] + P["ne"] + [npc["guard_north"]], 2.0)
	await walk("spawn -> north gate (west lane)", [sp, L, Vector2(-21.5, 4), Vector2(-21.5, -5)] + P["nw"], 2.0)
	var sr: Array = P["south"]; var nr: Array = P["north"]
	await walk("south road, gate to ruins", sr, 1.5)
	await walk("ruins back to south gate", _rev(sr), 1.5)
	await walk("south camp", sr.slice(0, 32) + [Vector2(10, 212), Vector2(20, 208)], 1.5)
	await walk("west loop", P["westpath"], 1.5); await walk("east loop", P["eastpath"], 1.5)
	await walk("north road, gate to arena", nr + [Vector2(0, -400)], 1.5)
	await walk("arena back to north gate", [Vector2(0, -400)] + _rev(nr), 1.5)
	await walk("scout and north camp", nr.slice(0, 16) + [npc["scout_lykos"]], 2.0)
	for k in ["east", "prom", "west", "sw", "se", "wn", "pe", "avenue"]: await walk("street " + k, P[k], 1.5)
	print("-- slopes on routes")
	for k in P:
		var mx := 0.0; var pts: Array = P[k]
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]
			for q in 4: var u := a.lerp(b, q / 4.0); var v := a.lerp(b, (q + 1) / 4.0); mx = maxf(mx, rad_to_deg(atan(absf(w.ground_height(u.x, u.y) - w.ground_height(v.x, v.y)) / u.distance_to(v))))
		ok(mx < 40.0, "%s steepest %.1f deg" % [k, mx])
	print("-- spawn areas"); await _areas()
	print("-- edges"); await _edges()
	print("RESULT: ", "PASS" if fails == 0 else "%d FAILED" % fails); quit(1 if fails else 0)
func _rev(a: Array) -> Array: var b := a.duplicate(); b.reverse(); return b
func _pos(g: String) -> Vector2: var n: Node3D = get_first_node_in_group(g); return Vector2(n.position.x, n.position.z)
func _stage(d: Dictionary) -> Array:
	var e: Array = d["kits"]["stage"][0]; var out := []
	for l in [Vector2(9.5, 4.0), Vector2(7.2, -1.0), Vector2(4.0, -1.0), Vector2(1.0, -1.0), Vector2(0, -0.6)]: out.append(Vector2(e[0] + l.x * cos(e[3]) + l.y * sin(e[3]), e[2] - l.x * sin(e[3]) + l.y * cos(e[3])))
	return out
func _markers() -> void:
	print("-- markers")
	ok(get_nodes_in_group("player_spawn").size() == 1, "one player_spawn")
	var ids := get_nodes_in_group("npc_spawn").map(func(n): return n.get_meta("npc_id"))
	for i in ["captain_ione", "merchant_pallas", "old_kostas", "sage_theano", "guard_south", "guard_north", "dj_orpheus", "scout_lykos"]: ok(i in ids, "npc " + i)
	var st := get_nodes_in_group("aetherstone").map(func(n): return n.get_meta("stone_id")); for i in ["city", "south", "north"]: ok(i in st, "stone " + i)
	var mo := {}; for n in get_nodes_in_group("monster_spawn"): mo[n.get_meta("monster_id")] = true; ok(n.has_meta("count") and n.has_meta("radius") and n.has_meta("level"), n.name + " meta")
	for i in ["grove_boar", "amphora_crab", "bronze_cicada", "frost_ram", "snow_harpy", "marble_sentinel", "kolossus"]: ok(mo.has(i), "monster " + i)
	for g in ["player_spawn", "npc_spawn", "monster_spawn"]:
		for n: Node3D in get_nodes_in_group(g):
			var p := n.global_position; ok(absf(p.y - w.ground_height(p.x, p.z)) < 0.15, "%s on ground (%.2f)" % [n.name, p.y - w.ground_height(p.x, p.z)]); ok(not _blocked(p), "%s free of collision" % n.name)
	for n: Node3D in get_nodes_in_group("aetherstone"):
		var p := n.global_position + n.global_basis.z.normalized() * 3.5; p.y = w.ground_height(p.x, p.z); ok(not _blocked(p), "%s arrival spot free" % n.name)
func _blocked(p: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.38; c.height = 1.7; q.shape = c; q.collision_mask = 1; q.transform = Transform3D(Basis(), p + Vector3(0, 1.25, 0))
	return not w.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()
func walk(name: String, pts: Array, tol: float, quiet := false) -> bool:
	var a: Vector2 = pts[0]; body.global_position = Vector3(a.x, w.ground_height(a.x, a.y) + 0.3, a.y); body.velocity = Vector3.ZERO
	var n := 0; var bad := ""
	for i in range(1, pts.size()):
		var t: Vector2 = pts[i]; var best := 1e9; var stall := 0; var last := i == pts.size() - 1
		while true:
			var p := Vector2(body.global_position.x, body.global_position.z); var d := p.distance_to(t)
			if d < (tol if last else 1.2): break
			if d < best - 0.05: best = d; stall = 0
			else: stall += 1
			if stall > 90: bad = "stuck at (%.1f, %.1f, %.1f) heading to (%.1f, %.1f)" % [p.x, body.global_position.y, p.y, t.x, t.y]; break
			var v := (t - p).normalized() * 6.0; body.velocity = Vector3(v.x, (-1.0 if body.is_on_floor() else body.velocity.y - 0.4), v.y); body.move_and_slide(); n += 1
			if n % 400 == 0: await physics_frame
			if body.global_position.y < w.terrain_height(p.x, p.y) - 1.5: bad = "fell through at (%.1f, %.1f)" % [p.x, p.y]; break
		if bad != "": break
	if not quiet: ok(bad == "", "%s (%d steps) %s" % [name, n, bad])
	return bad == ""
func _areas() -> void:
	for n: Node3D in get_nodes_in_group("monster_spawn"):
		var r: float = n.get_meta("radius"); var c := Vector2(n.position.x, n.position.z); var good := 0
		if n.get_meta("monster_id") == "kolossus": r = 27.0
		for i in 12: 
			var e := c + Vector2.from_angle(TAU * i / 12.0) * r * 0.9
			if await walk("", [c, e], 1.2, true): good += 1
		ok(good >= 8, "%s open in %d/12 directions, r=%.0f" % [n.name, good, r])
func _edges() -> void:
	# run outwards from many places: nobody may reach the sea or fall below the map
	var out := 0; var tries := 0
	for c in [Vector2(80, 6), Vector2(-75, 2), Vector2(110, 160), Vector2(118, 276), Vector2(100, 392), Vector2(-120, 200), Vector2(-120, 296), Vector2(0, 410), Vector2(-46, 372), Vector2(0, -140), Vector2(30, -215), Vector2(-28, -296), Vector2(0, -336), Vector2(0, -400), Vector2(0, 108), Vector2(0, -100), Vector2(64, 232)]:
		for i in 16:
			tries += 1; var e: Vector2 = c + Vector2.from_angle(TAU * i / 16.0) * 150.0; body.global_position = Vector3(c.x, w.ground_height(c.x, c.y) + 0.3, c.y); body.velocity = Vector3.ZERO; var lowy := 1e9
			for q in 1400:
				var p := Vector2(body.global_position.x, body.global_position.z); var v := (e - p).normalized() * 6.0; var j := 6.5 if body.is_on_floor() and q % 45 == 0 else (-1.0 if body.is_on_floor() else body.velocity.y - 0.33)
				body.velocity = Vector3(v.x, j, v.y); body.move_and_slide(); lowy = minf(lowy, body.global_position.y)
				if body.global_position.y < 3.0: break
			var bp := body.global_position
			if lowy < 3.0 or absf(bp.x) > 205.0 or bp.z > 448.0 or bp.z < -445.0: out += 1; print("    escape from ", c, " dir ", i, " ended ", bp)
			if i % 4 == 3: await physics_frame
	ok(out == 0, "%d escapes in %d jumping runs at the borders" % [out, tries])
