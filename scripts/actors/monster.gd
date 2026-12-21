class_name Monster
extends Unit
## Wander, chase, auto attack, telegraphed specials, leash, respawn. Boss phases included.

var data := {}
var home := Vector3.ZERO
var roam := 12.0
var state := "idle"     # idle, chase, cast, return, dead
var model: Node3D
var ap: AnimationPlayer
var _t := 0.0
var _atk := 1.5
var _sp := 5.0
var _goal := Vector3.ZERO
var _lock := 0.0
var _yaw := 0.0
var _phase := 0
var _aim := Vector3.ZERO
var _hover := 0.0
var _anims := {}

func setup(mid: String, lv: int, at: Vector3, r: float) -> void:
	id = mid; data = DB.MONSTERS[mid]
	display_name = data["name"]; level = lv; hostile = true
	is_boss = data.get("boss", false)
	radius = data["r"]; height = data["h"]
	max_hp = (110.0 + lv * 110.0) * data["hp"]; hp = max_hp
	home = at; roam = r
	add_to_group("monster")
	collision_layer = 4; collision_mask = 1
	floor_max_angle = deg_to_rad(55); floor_snap_length = 0.8
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = minf(radius, height * 0.49); cap.height = height
	cs.shape = cap; cs.position.y = height * 0.5
	add_child(cs)
	var path := "res://assets/models/monsters/%s.glb" % mid
	if ResourceLoader.exists(path): model = (load(path) as PackedScene).instantiate()
	else:
		model = MeshInstance3D.new()
		var m := CapsuleMesh.new(); m.radius = radius; m.height = height
		model.mesh = m; model.position.y = height * 0.5
	add_child(model)
	ap = CharacterModel.find_type(model, "AnimationPlayer")
	if ap:
		for n in ap.get_animation_list():
			_anims[String(n).get_file()] = n
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if String(n).get_file() in ["idle", "walk"] else Animation.LOOP_NONE
	_yaw = randf() * TAU
	_t = randf() * 5.0
	_goal = at
	_play("idle")

func _play(a: String, sp := 1.0) -> float:
	if ap == null or not _anims.has(a): return 0.6
	ap.speed_scale = sp
	if ap.current_animation != _anims[a] or not a in ["idle", "walk"]:
		if not a in ["idle", "walk"]: ap.stop(true)
		ap.play(_anims[a], 0.18)
	return ap.get_animation(_anims[a]).length / sp

func _physics_process(dt: float) -> void:
	var p = Game.player
	if p == null: return
	var d := global_position.distance_to(p.global_position)
	if state == "idle" and d > 110.0:
		visible = d < 170.0
		if ap: ap.active = false
		return
	visible = true
	if ap: ap.active = true
	if dead: return
	tick_statuses(dt)
	if dead: return
	_t -= dt; _atk -= dt; _lock = maxf(0.0, _lock - dt)
	var want := Vector3.ZERO
	var stunned := flag("stun")
	match state:
		"idle":
			hp = minf(max_hp, hp + max_hp * 0.1 * dt)
			if _t <= 0.0:
				_t = randf_range(3.0, 8.0)
				var a := randf() * TAU
				_goal = home + Vector3(cos(a), 0, sin(a)) * randf() * roam
				if is_boss: _goal = home
			if _flat(_goal - global_position).length() > 0.8: want = _flat(_goal - global_position).normalized() * data["speed"] * 0.32
			if data["aggro"] > 0.0 and not p.dead and d < data["aggro"] and level >= p.level - 3: engage()
		"chase":
			if p.dead or _flat(global_position - home).length() > (60.0 if is_boss else roam + 34.0): _reset(); return
			_sp -= dt
			var to := _flat(p.global_position - global_position)
			var reach: float = data["reach"] + 0.4
			if not stunned and _lock <= 0.0:
				if to.length() > 0.01: _yaw = lerp_angle(_yaw, atan2(to.x, to.z), 1.0 - exp(-8.0 * dt))
				if _sp <= 0.0 and to.length() < data["special"]["size"] * 0.9 + radius: _begin_special()
				elif to.length() > reach: want = to.normalized() * data["speed"]
				elif _atk <= 0.0:
					_atk = 2.4 / (1.0 + add_mod("haste"))
					_lock = _play("attack") * 0.8
					get_tree().create_timer(0.35, false, true).timeout.connect(_swing)
		"cast":
			if stunned: _cancel()
			else:
				casting["t"] += dt
				if casting["t"] >= casting["total"]: _finish_special()
		"return":
			want = _flat(home - global_position).normalized() * data["speed"] * 1.8
			hp = minf(max_hp, hp + max_hp * 0.4 * dt)
			if _flat(home - global_position).length() < 2.0 or _t <= 0.0:
				if _t <= 0.0: global_position = home + Vector3.UP * 0.3
				state = "idle"; hp = max_hp
	if stunned: want = Vector3.ZERO
	want *= mod("speed")
	if state in ["idle", "return"] and want.length() > 0.1: _yaw = lerp_angle(_yaw, atan2(want.x, want.z), 1.0 - exp(-5.0 * dt))
	# gentle separation so packs do not stack
	if state == "chase" and Engine.get_physics_frames() % 2 == 0:
		for o in get_tree().get_nodes_in_group("monster"):
			if o != self and not o.dead:
				var v := _flat(global_position - o.global_position)
				if v.length() < radius + o.radius and v.length() > 0.01: want += v.normalized() * 2.0
	velocity.x = lerpf(velocity.x, want.x, 1.0 - exp(-9.0 * dt))
	velocity.z = lerpf(velocity.z, want.z, 1.0 - exp(-9.0 * dt))
	velocity.y = -1.0 if is_on_floor() else velocity.y - 20.0 * dt
	move_and_slide()
	if Game.world and global_position.y < Game.world.ground_height(global_position.x, global_position.z) - 4.0:
		global_position.y = Game.world.ground_height(global_position.x, global_position.z) + 0.5; velocity.y = 0
	model.rotation.y = _yaw
	if _lock <= 0.0 and state != "cast":
		var sp := Vector2(velocity.x, velocity.z).length()
		_play("walk" if sp > 0.4 else "idle", clampf(sp / (data["speed"] * 0.55), 0.7, 2.0) if sp > 0.4 else 1.0)

func _flat(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z)

func engage() -> void:
	if state in ["chase", "cast", "return"] or dead: return
	state = "chase"
	_sp = randf_range(3.0, 6.0); _atk = 0.8
	Sfx.play("aggro")
	if is_boss: Game.boss_engaged.emit(self); Sfx.music("boss")

func damage() -> float:
	return (8.0 + level * 6.0) * data["dmg"] * randf_range(0.92, 1.08) * mod("dmg")

func _swing() -> void:
	var p = Game.player
	if dead or p == null or p.dead or state != "chase": return
	if _flat(p.global_position - global_position).length() <= data["reach"] + 1.6: p.take_damage(damage(), self, "hurt")

func _begin_special() -> void:
	var s: Dictionary = data["special"].duplicate()
	if is_boss:
		var k := randi() % (3 if _phase > 0 else 2)
		if k == 1: s = {"name": "Architrave Sweep", "shape": "cone", "size": 14.0, "width": 120.0, "cast": 2.5, "mult": 2.2, "cd": 8.0, "anim": "sweep"}
		elif k == 2: s = {"name": "Falling Pediment", "shape": "rain", "size": 4.5, "cast": 2.6, "mult": 2.0, "cd": 8.0, "anim": "special"}
		else: s["anim"] = "slam"
	state = "cast"
	velocity = Vector3.ZERO
	_aim = Vector3(sin(_yaw), 0, cos(_yaw))
	var areas := []
	var gp := global_position
	if s["shape"] == "rain":
		areas.append(Game.player.global_position)
		for i in 5:
			var a := randf() * TAU
			areas.append(home + Vector3(cos(a), 0, sin(a)) * randf_range(4.0, 22.0))
	else: areas = [gp]
	casting = {"name": s["name"], "t": 0.0, "total": s["cast"], "spec": s, "areas": areas, "marks": []}
	for a in areas:
		var mk := Telegraph.spawn(get_parent(), a, _yaw, s)
		mk.set_meta("owner_id", get_instance_id())
		casting["marks"].append(mk)
	var an: String = s.get("anim", "special")
	var ln := 1.2
	if _anims.has(an): ln = ap.get_animation(_anims[an]).length
	_play(an, ln / (s["cast"] + 0.35))
	_lock = s["cast"] + 0.4
	Game.cast_started.emit(self, s["name"], s["cast"])

func _finish_special() -> void:
	var c := casting
	casting = {}
	var s: Dictionary = c["spec"]
	state = "chase"; _sp = s["cd"] * (0.75 if _phase > 0 else 1.0); _atk = 1.2
	Game.cast_ended.emit(self, true)
	var p = Game.player
	for m in c["marks"]: if is_instance_valid(m): m.finish()
	Sfx.play("slam" if s["shape"] in ["circle", "rain"] else "whoosh")
	var hit := false
	for a in c["areas"]:
		var v := _flat(p.global_position - a)
		match s["shape"]:
			"circle", "rain": hit = hit or v.length() <= s["size"]
			"cone": hit = hit or (v.length() <= s["size"] and rad_to_deg(_aim.angle_to(v.normalized())) <= s["width"] * 0.5)
			"line":
				var f := v.dot(_aim)
				hit = hit or (f > -0.5 and f < s["size"] and absf(v.dot(_aim.cross(Vector3.UP))) < s["width"] * 0.5)
	if s["shape"] == "line":
		var goal: Vector3 = global_position + _aim * (s["size"] - 1.0)
		var col := KinematicCollision3D.new()
		var mot: Vector3 = goal - global_position
		if test_move(global_transform.translated(Vector3.UP * 0.5), mot, col): mot = col.get_travel()
		create_tween().tween_property(self, "global_position", global_position + mot + Vector3.UP * 0.2, 0.22)
	if p.global_position.distance_to(global_position) < 30.0: p.shake(0.9 if is_boss else 0.3)
	if hit and not p.dead: p.take_damage(damage() * s["mult"], self, "hurt")

func _cancel() -> void:
	if casting.is_empty(): return
	for m in casting["marks"]: if is_instance_valid(m): m.queue_free()
	casting = {}
	state = "chase"; _sp = 5.0; _lock = 0.0
	Game.cast_ended.emit(self, false)

func _reset() -> void:
	_cancel()
	state = "return"; _t = 12.0; statuses.clear(); _phase = 0
	if is_boss: Game.boss_ended.emit(); Sfx.music(Game.zone)

func on_hurt(_n: float, from) -> void:
	if from: engage()
	if is_boss and hp < max_hp * 0.5 and _phase == 0 and hp > 0:
		_phase = 1
		add_status("enraged", 999.0)
		if casting.is_empty(): _lock = _play("enrage")
		Game.toast.emit("Kolossus loses its temper", "The ceiling is now part of the fight.")
		Sfx.play("roar")

func on_death(_from) -> void:
	for m in get_tree().get_nodes_in_group("telegraph"): if m.get_meta("owner_id", 0) == get_instance_id(): m.queue_free()
	_play("die")
	state = "dead"
	collision_layer = 0
	Sfx.play("kill")
	if is_boss: Game.boss_ended.emit(); Sfx.music(Game.zone)
	Game.on_monster_killed(self)
	await get_tree().create_timer(4.0, false).timeout
	Fx.poof(global_position + Vector3.UP * 0.5, Color("d8c79a"))
	visible = false
	set_physics_process(false)
	await get_tree().create_timer(120.0 if is_boss else 22.0, false).timeout
	global_position = home + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * roam * 0.6
	if Game.world: global_position.y = Game.world.ground_height(global_position.x, global_position.z) + 0.4
	hp = max_hp; dead = false; state = "idle"; _phase = 0; collision_layer = 4; visible = true
	set_physics_process(true)
	_play("idle")
