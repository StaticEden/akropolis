class_name Adventurer
extends Unit
## A simulated player: stands, sits, leans, travels, joins parties, fights, gets out of the fire (mostly), and leaves by teleport like everyone else.
## Fed by Social. The fields are what a networked player would send, so a real one can drive the same body later.

const POSES := {"bench": ["sit", "sit", "sit_2"], "lean": ["lean"], "stand": ["idle", "idle_2", "idle_3", "think"], "circle": ["idle", "idle_2", "idle_3", "talk", "idle"], "dance": ["dance_1", "dance_2", "dance_4", "dance_5"], "pier": ["sit_2", "idle_3"], "campfire": ["sit_ground", "sit_ground", "idle_2"]}
const RANGED := ["wizard", "crackhead", "magical", "dancer"]
const FX_COLOR := {"vagabond": Color("d8c8a8"), "samurai": Color("ff5a4a"), "crackhead": Color("5fd8ff"), "dancer": Color("ff7ac0"), "wizard": Color("8a5cff"), "magical": Color("ffd98a"), "grill": Color("ff8a3c")}
var title := ""
var tag := ""
var cls := "vagabond"
var status_icon := ""
var target = null
var model: CharacterModel
var data := {}               # the roster entry
var spot: Node3D             # where it hangs out
var state := "spot"          # spot, walk, follow, fight, down, leave
var hunt_goal := Vector3.INF
var mounted := false
var _goal := Vector3.ZERO
var _t := 0.0
var _hit := 0.0
var _yaw := 0.0
var _stuck := 0.0
var _side := 0.0
var _react := 0.0
var _far := false
var _mount: Node3D
var _pet: Node3D
var _fighting := 0.0

func setup(d: Dictionary) -> void:
	data = d; id = str(d["id"])
	display_name = d["name"]; title = d["title"]; tag = d["tag"]; cls = d["cls"]; level = d["level"]; status_icon = d.get("icon", "")
	max_hp = (240.0 + level * 95.0) * (1.6 if cls == "grill" else 1.0); hp = max_hp; max_mp = 10000.0; mp = max_mp
	add_to_group("adventurer")
	collision_layer = 8; collision_mask = 1; floor_snap_length = 0.6; floor_max_angle = deg_to_rad(50)
	var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.32; cap.height = 1.7; cs.shape = cap; cs.position.y = 0.87; add_child(cs)
	model = CharacterModel.new(); model.simple = true; add_child(model)
	model.setup(d["look"]); model.set_equipment(d["equipment"])
	if d.get("cosmetics", {}).values().any(func(x): return x != ""): model.set_cosmetics(d["cosmetics"])
	height = 1.85 * model.scale.y
	_yaw = rotation.y; rotation = Vector3.ZERO
	_side = randf() * TAU; _t = randf_range(4.0, 40.0)

func place(at: Vector3, yaw: float) -> void:
	global_position = at; _yaw = yaw; model.rotation.y = yaw

func settle() -> void:
	state = "spot"; velocity = Vector3.ZERO
	var k: String = spot.get_meta("kind", "stand") if spot else "stand"
	if spot: _yaw = spot.global_rotation.y
	if mounted: return
	var ps: Array = POSES.get(k, POSES["stand"])
	model.play(ps[absi(hash(id + k)) % ps.size()] if k != "circle" else ps.pick_random(), randf_range(0.92, 1.06), 0.35)
	if model.player_anim and model.player_anim.current_animation_length > 0: model.player_anim.seek(randf() * model.player_anim.current_animation_length)

func show_mount(mid: String) -> void:
	var path := "res://assets/models/mounts/%s.glb" % mid
	if _mount or not ResourceLoader.exists(path): return
	_mount = (load(path) as PackedScene).instantiate(); Mats.apply(_mount); model.add_sibling(_mount); mounted = true
	var seat := _mount.find_child("Seat", true, false) as Node3D
	model.position.y = (seat.position.y if seat else 0.9) - 0.47 * model.scale.y
	var ap: AnimationPlayer = CharacterModel.find_type(_mount, "AnimationPlayer")
	if ap:
		for n in ap.get_animation_list():
			if String(n).get_file() == "idle": ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR; ap.play(n)
	model.play("ride", 0.25)

func drop_mount() -> void:
	if _mount: _mount.queue_free(); _mount = null
	mounted = false; model.position.y = 0.0

func in_party() -> bool: return Social.in_party(id)

func emote(a: String) -> void:
	if state == "spot" and not mounted and spot and spot.get_meta("kind", "") in ["stand", "circle", "dance"]:
		var l := model.play(a); _t = maxf(_t, l + 2.0)
		get_tree().create_timer(maxf(1.0, l), false).timeout.connect(func(): if is_instance_valid(self) and state == "spot": settle())

func go(p: Vector3) -> void:
	drop_mount(); _goal = p; state = "walk"; _stuck = 0.0; spot = null

func leave(fast := false) -> void:
	if state == "leave": return
	drop_mount(); state = "leave"; _t = 0.8 if fast else 3.2; velocity = Vector3.ZERO
	model.play("cast_loop"); Fx.charge(self, Color("9fd8ff"), _t)

func _face(p: Vector3) -> void: _yaw = atan2(p.x - global_position.x, p.z - global_position.z)

func _physics_process(dt: float) -> void:
	var p = Game.player
	if p == null or model == null: return
	var d: float = p.global_position.distance_to(global_position)
	visible = d < 105.0
	_far = d > 60.0
	if model.player_anim: model.player_anim.active = d < 70.0
	if statuses.size() > 0: tick_statuses(dt)
	if dead: _down(dt); return
	if hp < max_hp and _fighting <= 0.0: hp = minf(max_hp, hp + max_hp * 0.06 * dt)
	_fighting -= dt
	model.rotation.y = lerp_angle(model.rotation.y, _yaw, 1.0 - exp(-8.0 * dt))
	model.drawn = state == "fight" and target != null
	if _mount: _mount.rotation.y = model.rotation.y
	match state:
		"spot":
			_t -= dt
			if _t <= 0.0: _t = randf_range(14.0, 50.0); _bored()
		"leave":
			_t -= dt
			if _t <= 0.0: Fx.ring(global_position + Vector3.UP * 0.2, Color("9fd8ff"), 1.6, 0.5); Social.gone(self)
		"walk":
			if _run_to(_goal, 0.8, 5.6 if hunt_goal != Vector3.INF else 2.0, dt): settle() if hunt_goal == Vector3.INF else _ready_up()
			elif _stuck > 1.6: leave(true) if not in_party() and hunt_goal == Vector3.INF else _hop()
		"follow", "fight": _party(dt, p)

func _ready_up() -> void:
	state = "fight"; model.play("combat_idle")

func _hop() -> void:      # stuck on scenery while it matters: catch up where nobody looks closely
	_stuck = 0.0
	var g := _goal if state == "walk" else (Game.player.global_position as Vector3)
	var q := g + Vector3(cos(_side), 0, sin(_side)) * 2.5; q.y = Game.world.ground_height(q.x, q.z)
	if absf(q.y - g.y) > 2.0: q.y = g.y
	global_position = q + Vector3.UP * 0.1

func _bored() -> void:
	if mounted: return
	var k: String = spot.get_meta("kind", "stand") if spot else "stand"
	if k == "circle" and randf() < 0.7:
		emote(["nod", "laugh", "clap", "think", "talk", "point"].pick_random()); return
	if randf() < 0.28:
		var s := Social.free_spot(global_position, 26.0, self)
		if s: go(s.global_position); spot = s; return
	if randf() < 0.10: leave(); return
	settle()

## returns true when there
func _run_to(g: Vector3, stop: float, speed: float, dt: float) -> bool:
	var v := Vector3(g.x - global_position.x, 0, g.z - global_position.z)
	if v.length() < stop: velocity = Vector3(0, velocity.y, 0); return true
	var dir := v.normalized(); _yaw = atan2(dir.x, dir.z)
	velocity.x = dir.x * speed; velocity.z = dir.z * speed; velocity.y = -1.0 if is_on_floor() else velocity.y - 18.0 * dt
	model.play("run" if speed > 3.0 else "walk", speed / (5.4 if speed > 3.0 else 1.5))
	move_and_slide()
	if get_real_velocity().length() < speed * 0.35: _stuck += dt
	else: _stuck = maxf(0.0, _stuck - dt)
	var gy: float = Game.world.ground_height(global_position.x, global_position.z)
	if global_position.y < gy - 3.0: global_position.y = gy + 0.2
	return false

func _party(dt: float, p) -> void:
	var foe = _pick(p)
	if foe == null:
		target = null
		if hunt_goal != Vector3.INF:
			if model.current != "combat_idle" and model.current != "idle_2": model.play("idle_2")
			return
		var g: Vector3 = p.global_position + Vector3(sin(p.facing + PI + sin(_side) * 1.1), 0, cos(p.facing + PI + sin(_side) * 1.1)) * (2.4 + 1.6 * absf(cos(_side)))
		var far: float = p.global_position.distance_to(global_position)
		if far > 38.0: _hop(); return
		if state == "fight": state = "follow"
		if far > 5.0 or (model.current == "run" and not _near(g, 0.9)):
			if not _run_to(g, 0.9, 6.6 if far > 7.0 else 5.6, dt) and _stuck > 2.0: _hop()
		elif model.current in ["run", "walk", "combat_idle"]: model.play("idle")
		return
	state = "fight"; target = foe; _fighting = 4.0
	# out of the fire, with human reaction times
	if foe.has_method("danger_at") and foe.danger_at(global_position):
		_react -= dt
		if _react <= 0.0:
			var c: Vector3 = foe.global_position
			for q in foe.casting.get("zones", []): if Monster.in_zone(q, global_position, 0.8) and q["shape"] == "circle": c = q["at"]
			var away := Vector3(global_position.x - c.x, 0, global_position.z - c.z)
			if away.length() < 0.3: away = Vector3(cos(_side), 0, sin(_side))
			_run_to(global_position + away.normalized() * 6.0, 0.1, 6.2, dt); return
	else: _react = randf_range(0.25, 1.5) if randf() > 0.12 else 9.0
	var reach: float = (13.0 if cls in RANGED else 1.7) + foe.radius
	var ring := Vector3(foe.global_position.x + cos(_side) * reach * 0.86, 0, foe.global_position.z + sin(_side) * reach * 0.86)
	var df := Vector2(foe.global_position.x - global_position.x, foe.global_position.z - global_position.z).length()
	if df > reach + 1.0:
		_run_to(ring, 0.7, 6.0, dt)
		if _stuck > 2.5: _stuck = 0.0; _side += 1.3
	else:
		_face(foe.global_position); _hit -= dt
		if model.current in ["run", "walk"]: model.play("combat_idle")
		if _hit <= 0.0: _attack(foe)

func _near(g: Vector3, r: float) -> bool: return Vector2(g.x - global_position.x, g.z - global_position.z).length() < r

func _pick(p):
	if hunt_goal != Vector3.INF: return Social.hunt_beast if is_instance_valid(Social.hunt_beast) and not Social.hunt_beast.dead else null
	if is_instance_valid(p.target) and p.target is Monster and not p.target.dead and (p.in_combat() or p.target.state == "chase"): return p.target
	for m in get_tree().get_nodes_in_group("monster"):
		if not m.dead and m.state in ["chase", "cast"] and m.global_position.distance_to(p.global_position) < 24.0: return m
	return null

func power() -> float: return (10.0 + level * 7.0) * (0.75 if cls == "grill" else 1.0)

func _attack(foe) -> void:
	_hit = randf_range(2.2, 2.8)
	var col: Color = FX_COLOR.get(cls, Color.WHITE)
	# support classes look after the party first
	if cls in ["dancer", "magical"]:
		for m in Social.party():
			var u = m["node"]
			if is_instance_valid(u) and not u.dead and u.hp < u.max_hp * 0.55 and u.global_position.distance_to(global_position) < 25.0:
				model.play("cast_release"); u.receive_heal(u.max_hp * 0.16); Fx.ring(u.global_position + Vector3.UP * 0.2, Color("9fe0a8"), 1.4, 0.6); return
	var ranged := cls in RANGED
	model.play(["attack_1", "attack_2", "attack_3"].pick_random() if not ranged else "cast_release", 1.0, 0.1)
	var show := not _far and (hunt_goal == Vector3.INF or randf() < 0.45)
	if show:
		if ranged: Fx.bolt(global_position + Vector3.UP * 1.3, foe, col, 0.35, 0.35)
		else: Fx.slash(self, _yaw, col, 1.8)
	get_tree().create_timer(0.35, false, true).timeout.connect(func():
		if is_instance_valid(foe) and not foe.dead and not dead: foe.take_damage(power() * randf_range(0.8, 1.2) * 0.95, self, "ally"))

func on_hurt(_n: float, _from) -> void: _fighting = 6.0

func on_death(_from) -> void:
	state = "down"; _t = randf_range(7.0, 13.0); model.play("die"); velocity = Vector3.ZERO

func _down(dt: float) -> void:
	_t -= dt
	if _t > 0.0: return
	dead = false; hp = max_hp * 0.5; statuses.clear()
	Fx.ring(global_position + Vector3.UP * 0.2, Color("ffe9b0"), 1.8, 0.8)
	state = "fight" if in_party() or hunt_goal != Vector3.INF else "spot"
	model.play("combat_idle"); if state == "spot": settle()

func interact() -> void: Social.greet(self)
