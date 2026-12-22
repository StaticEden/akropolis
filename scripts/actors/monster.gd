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
var human: CharacterModel    # set for duels: a person instead of a creature
var guest := false           # spawned by an event: no respawn
var _meshes: Array = []
var _last_move := ""
var _repeat := 0
var hunt := false            # world boss: fights whoever shows up
var threat := {}             # unit -> number, tanks draw more

## who it is fighting right now
func foe():
	var best = null; var top := 0.0
	for u in threat.keys():
		if not is_instance_valid(u): threat.erase(u); continue
		if u.dead or u.global_position.distance_to(global_position) > 60.0: continue
		if threat[u] > top: top = threat[u]; best = u
	return best if best else Game.player

## everybody a blow or a zone can hit
func victims() -> Array:
	var v := [Game.player] if Game.player and not Game.player.dead else []
	for a in get_tree().get_nodes_in_group("adventurer"):
		if not a.dead and (hunt or a.in_party()) and a.state != "spot" and a.global_position.distance_to(global_position) < 45.0: v.append(a)
	return v

func setup(mid: String, lv: int, at: Vector3, r: float) -> void:
	id = mid; data = DB.MONSTERS[mid]
	display_name = data["name"]; level = lv; hostile = true
	is_boss = data.get("boss", false)
	radius = data["r"]; height = data["h"]
	max_hp = (110.0 + lv * 110.0) * (1.0 + maxf(0.0, lv - 10) * 0.075) * data["hp"]; hp = max_hp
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
	if data.has("npc"):
		var d: Dictionary = DB.NPCS[data["npc"]]
		human = CharacterModel.new(); model = human
		human.setup(d["look"])
		human.set_equipment(Npc.outfit(d)); human.drawn = true
	elif ResourceLoader.exists(path): model = (load(path) as PackedScene).instantiate()
	else:
		model = MeshInstance3D.new()
		var m := CapsuleMesh.new(); m.radius = radius; m.height = height
		model.mesh = m; model.position.y = height * 0.5
	if human == null: Mats.apply(model)
	add_child(model)
	_meshes = model.find_children("*", "MeshInstance3D", true, false)
	ap = CharacterModel.find_type(model, "AnimationPlayer") if human == null else null
	if ap:
		for n in ap.get_animation_list():
			_anims[String(n).get_file()] = n
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if String(n).get_file() in ["idle", "walk"] else Animation.LOOP_NONE
	_yaw = randf() * TAU
	_t = randf() * 5.0
	_goal = at
	_play("idle")

const HUMAN_ANIMS := {"idle": "combat_idle", "walk": "combat_run", "attack": "attack_1", "enrage": "victory", "special": "attack_3"}
func _play(a: String, sp := 1.0) -> float:
	if human:
		var n: String = HUMAN_ANIMS.get(a, a)
		if a == "attack": n = ["attack_1", "attack_2", "attack_3"].pick_random()
		return human.play(n, sp)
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
		visible = d < 170.0 or is_boss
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
			p = foe()
			if p.dead or _flat(global_position - home).length() > (60.0 if is_boss else roam + 34.0): _reset(); return
			_sp -= dt
			var to := _flat(p.global_position - global_position)
			var reach: float = data["reach"] + 0.4
			if not stunned and _lock <= 0.0:
				if to.length() > 0.01: _yaw = lerp_angle(_yaw, atan2(to.x, to.z), 1.0 - exp(-8.0 * dt))
				if _sp <= 0.0 and (to.length() < (data["special"].get("size", 0.0) * 0.9 + radius) or (is_boss and to.length() < 22.0)): _begin_special()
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
	if is_boss:
		if Game.player: Game.player.boss_hit = false
		Game.boss_engaged.emit(self); Sfx.music("finale" if id in ["mnemon", "aello"] else "boss")

func damage() -> float:
	return (8.0 + level * 6.0) * (1.0 + maxf(0.0, level - 10) * 0.05) * data["dmg"] * randf_range(0.92, 1.08) * mod("dmg")

func _swing() -> void:
	var p = foe()
	if dead or p == null or p.dead or state != "chase": return
	if _flat(p.global_position - global_position).length() <= data["reach"] + 1.6: p.take_damage(damage(), self, "hurt")

const KOLOSSUS_MOVES := [{"name": "Load-Bearing Slam", "shape": "circle", "size": 10.0, "cast": 3.0, "mult": 2.3, "cd": 9.0, "anim": "slam"}, {"name": "Architrave Sweep", "shape": "cone", "size": 14.0, "width": 120.0, "cast": 2.5, "mult": 2.2, "cd": 8.0, "anim": "sweep"}, {"name": "Falling Pediment", "shape": "rain", "size": 4.5, "count": 5, "cast": 2.6, "mult": 2.0, "cd": 8.0, "anim": "special", "phase": 1}]

func _pick_move() -> Dictionary:
	if not is_boss: return data["special"].duplicate()
	var ms: Array = data.get("moves", KOLOSSUS_MOVES).filter(func(m): return m.get("phase", 0) <= _phase and m["name"] != _last_move)
	var fresh := ms.filter(func(m): return m.get("phase", 0) == _phase)
	return ((fresh if _phase > 0 and not fresh.is_empty() and randf() < 0.55 else ms).pick_random() as Dictionary).duplicate()

func _begin_special(again := {}) -> void:
	var s: Dictionary = again if not again.is_empty() else _pick_move()
	_last_move = s["name"]
	if again.is_empty(): _repeat = int(s.get("repeat", 1)) - 1
	state = "cast"
	velocity = Vector3.ZERO
	var p: Vector3 = foe().global_position
	var to := _flat(p - global_position)
	if to.length() > 0.3: _yaw = atan2(to.x, to.z)
	if human: model.rotation.y = _yaw
	_aim = Vector3(sin(_yaw), 0, cos(_yaw))
	var gp := global_position
	var zones := []
	var z := func(shape: String, at: Vector3, yaw: float): zones.append({"shape": shape, "at": at, "yaw": yaw, "size": s["size"], "width": s.get("width", 0.0), "inner": s.get("inner", 0.0), "cast": s["cast"]})
	match s["shape"]:
		"rain":
			z.call("circle", p, 0.0)
			for i in int(s.get("count", 5)):
				var a := randf() * TAU
				z.call("circle", home + Vector3(cos(a), 0, sin(a)) * randf_range(3.0, 23.0), 0.0)
		"scatter":
			z.call("circle", p, 0.0)
			for i in 3:
				var a := randf() * TAU
				z.call("circle", p + Vector3(cos(a), 0, sin(a)) * randf_range(4.0, 8.0), 0.0)
		"cross": for i in 4: z.call("line", gp, _yaw + PI * 0.5 * i + (PI * 0.25 if randf() < 0.0 else 0.0))
		"fan": for i in int(s["count"]): z.call("cone", gp, _yaw + TAU * i / s["count"])
		"circle": z.call("circle", p if s.get("leap", false) else gp, _yaw)
		_: z.call(s["shape"], gp, _yaw)
	casting = {"name": s["name"], "t": 0.0, "total": s["cast"], "spec": s, "zones": zones, "marks": []}
	for q in zones:
		var mk := Telegraph.spawn(get_parent(), q["at"], q["yaw"], q)
		mk.set_meta("owner_id", get_instance_id())
		casting["marks"].append(mk)
	var an: String = s.get("anim", "special")
	var ln := 1.2
	if human: ln = maxf(0.4, human.play(an))
	elif _anims.has(an): ln = ap.get_animation(_anims[an]).length
	_play(an, ln / (s["cast"] + 0.35))
	_lock = s["cast"] + 0.4
	Game.cast_started.emit(self, s["name"], s["cast"])

static func in_zone(q: Dictionary, p: Vector3, pad := 0.0) -> bool:
	var v := Vector3(p.x - q["at"].x, 0, p.z - q["at"].z)
	var l := v.length()
	match q["shape"]:
		"circle": return l <= q["size"] + pad
		"donut": return l >= q["inner"] - pad and l <= q["size"] + pad
		"cone":
			var a := absf(wrapf(atan2(v.x, v.z) - q["yaw"], -PI, PI))
			return l <= q["size"] + pad and (a <= deg_to_rad(q["width"] * 0.5) + pad / maxf(l, 0.5) or l < 0.6)
		"line":
			var f := Vector3(sin(q["yaw"]), 0, cos(q["yaw"]))
			var d := v.dot(f)
			return d > -0.5 - pad and d < q["size"] + pad and absf(v.dot(f.cross(Vector3.UP))) < q["width"] * 0.5 + pad
	return false

func danger_at(p: Vector3, pad := 0.8) -> bool:
	return casting.has("zones") and casting["zones"].any(func(q): return in_zone(q, p, pad))

func _finish_special() -> void:
	var c := casting
	casting = {}
	var s: Dictionary = c["spec"]
	state = "chase"; _sp = s["cd"] * ([1.0, 0.75, 0.6][mini(_phase, 2)] if is_boss else 1.0); _atk = 1.2
	Game.cast_ended.emit(self, true)
	var p = Game.player
	for m in c["marks"]: if is_instance_valid(m): m.finish()
	var big: bool = s["shape"] in ["circle", "rain", "scatter", "donut"]
	Sfx.play("slam" if big else "whoosh")
	var hit: bool = c["zones"].any(func(q): return in_zone(q, p.global_position))
	var col := Color("ffb36b") if not is_boss else Color("ff7a4a")
	for q in c["zones"]: Fx.zone_blast(q, col)
	if s.get("leap", false):
		global_position = c["zones"][0]["at"] + Vector3.UP * 0.4
		Fx.strike(global_position, Color("8fe8ff"))
	elif s["shape"] == "line" and (not is_boss or s.get("dash", false)):
		var mot: Vector3 = _aim * (s["size"] - 1.0)
		var kc := KinematicCollision3D.new()
		if test_move(global_transform.translated(Vector3.UP * 0.5), mot, kc): mot = kc.get_travel()
		create_tween().tween_property(self, "global_position", global_position + mot + Vector3.UP * 0.2, 0.2)
	if p.global_position.distance_to(global_position) < 30.0: p.shake(0.9 if is_boss else 0.3)
	for u in victims():
		if u.dead or not (hit if u == p else c["zones"].any(func(q): return in_zone(q, u.global_position))): continue
		u.take_damage(damage() * s["mult"], self, "hurt" if u == p else "ally_hurt")
		if s.has("status") and not u.dead: u.add_status(s["status"][0], s["status"][1])
	if _repeat > 0 and not p.dead and not dead:
		_repeat -= 1
		_begin_special(s)

func _cancel() -> void:
	if casting.is_empty(): return
	for m in casting["marks"]: if is_instance_valid(m): m.queue_free()
	casting = {}
	state = "chase"; _sp = 5.0; _lock = 0.0
	Game.cast_ended.emit(self, false)

func _reset() -> void:
	_cancel()
	state = "return"; _t = 12.0; statuses.clear(); threat.clear(); _phase = 0; _repeat = 0
	if is_boss: Game.boss_ended.emit(); Sfx.music(Game.zone)

const PHASE_LINES := {"kolossus": [["Kolossus loses its temper", "The ceiling is now part of the fight."]], "aello": [["The crowd goes wild", "There is no crowd. That is the worst part."]],
	"mnemon": [["Mnemon turns to a new page", "All six hands are working now."], ["Mnemon starts over", "'No. No. Again. From the beginning.'"]], "kassandros": [["Kassandros stops posing", "This is his serious face. It is very similar."]]}

func on_hurt(n: float, from) -> void:
	if from:
		if state == "idle" or state == "return": threat.clear()
		threat[from] = float(threat.get(from, 0.0)) + n * (6.0 if from is Adventurer and from.cls == "grill" else (0.5 if from is Adventurer else (3.0 if Game.char["cls"] == "grill" else 1.0)))
		engage()
	if not (from is Adventurer): flash()
	if not is_boss and state == "chase" and _lock <= 0.0 and n > max_hp * 0.06 and hp > 0.0:
		_lock = minf(0.3, _play("hit", 1.4))
		if from is Player:   # a little knock-back, never into walls
			var k := _flat(global_position - from.global_position).normalized() * 0.45
			if not test_move(global_transform.translated(Vector3.UP * 0.4), k): create_tween().tween_property(self, "global_position", global_position + k, 0.08)
	if is_boss and hp > 0:
		var marks := [0.66, 0.33] if id == "mnemon" else [0.5]
		if _phase < marks.size() and hp < max_hp * marks[_phase]:
			_phase += 1
			add_status("enraged", 999.0)
			if casting.is_empty(): _lock = _play("enrage")
			var l: Array = PHASE_LINES.get(id, [["", ""]])
			Game.toast.emit(l[mini(_phase - 1, l.size() - 1)][0], l[mini(_phase - 1, l.size() - 1)][1])
			Fx.ring(global_position + Vector3.UP * 0.3, Color("ffcf6b"), 12.0, 0.8)
			Sfx.play("roar")
			if Game.player: Game.player.shake(1.0)

func flash() -> void:
	for m in _meshes: if is_instance_valid(m): m.set_instance_shader_parameter("flash", 0.75)
	get_tree().create_timer(0.07, false, true).timeout.connect(func(): for m in _meshes: if is_instance_valid(m): m.set_instance_shader_parameter("flash", 0.0))

func _dissolve(v: float) -> void:
	for m in _meshes: if is_instance_valid(m): m.set_instance_shader_parameter("dissolve", v)

func on_death(_from) -> void:
	for m in get_tree().get_nodes_in_group("telegraph"): if m.get_meta("owner_id", 0) == get_instance_id(): m.queue_free()
	_play("die")
	state = "dead"
	collision_layer = 0
	Sfx.play("kill")
	if is_boss: Game.boss_ended.emit(); Sfx.music(Game.zone)
	if hunt: Social.hunt_done(self)
	else: Game.on_monster_killed(self)
	if is_boss and Game.player: Game.player.slowmo(0.25, 1.4); Fx.boss_death(self)
	await get_tree().create_timer(1.6 if not is_boss else 3.0, false).timeout
	if guest: create_tween().tween_method(_dissolve, 0.0, 1.0, 0.8); await get_tree().create_timer(0.9, false).timeout; queue_free(); return
	if data.get("duel", false):
		Fx.poof(global_position + Vector3.UP, Color("dfe4f2")); queue_free(); return
	create_tween().tween_method(_dissolve, 0.0, 1.0, 1.1)
	Fx.particles(center(), Color("ffe9b0"), 40, 3.0, 0.16, 1.4, 2.5, Vector3.UP, 60, null, radius)
	await get_tree().create_timer(1.2, false).timeout
	visible = false
	set_physics_process(false)
	await get_tree().create_timer(120.0 if is_boss else 22.0, false).timeout
	global_position = home + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * roam * 0.6
	if Game.world: global_position.y = Game.world.ground_height(global_position.x, global_position.z) + 0.4
	_dissolve(0.0)
	hp = max_hp; dead = false; state = "idle"; _phase = 0; collision_layer = 4; visible = true
	set_physics_process(true)
	_play("idle")
