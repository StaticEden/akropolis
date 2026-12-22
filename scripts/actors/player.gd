class_name Player
extends Unit
## Third-person controller, tab targeting and ability execution.

const RUN := 6.6
const JUMP := 6.2
const GRAV := 19.0
const SLOT_KEYS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0]

var gcd_left := 0.0
var gcd_total := 2.5
var cooldowns := {}
var resource := 0.0
var resource_name := ""
var hotbar: Array = []
var hotbar2: Array = []
var limit := 0.0
var limit_active := 0.0
var dodge_charges := 2
var dodge_max := 2
var dodge_t := 0.0
var combo_hits := 0
var combo_hits_left := 0.0
var boss_hit := false
var mounted := false
var gliding := false
var _jumps := 0
var _dodge_dir := Vector3.ZERO
var _dodge_time := 0.0
var _air_time := 0.0
var _mount_node: Node3D
var _slow_id := 0
var _cam_over := 0.0
var target = null
var combo := ""
var combo_left := 0.0
var steps: Array = []        # dancer steps
var stats := {}
var model: CharacterModel
var cam_pivot: Node3D
var arm: SpringArm3D
var cam: Camera3D
var cam_yaw := 0.0
var cam_pitch := -0.28
var cam_dist := 6.0
var autorun := false
var near_interact = null
var facing := PI
var bot_move := Vector2.ZERO  # used by the automated playtest
var _anim_lock := 0.0
var _combat_t := 0.0
var _queued := -1
var _queue_t := 0.0
var _shake := 0.0
var _regen_t := 0.0
var _press := {}
var _drag_total := 0.0
var _warp_guard := 0.0
var _safe := Vector3.ZERO
var _look_key := ""

func _ready() -> void:
	id = "player"
	add_to_group("player")
	collision_layer = 2; collision_mask = 1
	floor_max_angle = deg_to_rad(50); floor_snap_length = 0.5
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.4; cap.height = 1.8
	cs.shape = cap; cs.position.y = 0.9
	add_child(cs)
	model = CharacterModel.new()
	add_child(model)
	cam_pivot = Node3D.new(); cam_pivot.top_level = true
	add_child(cam_pivot)
	arm = SpringArm3D.new()
	arm.collision_mask = 1; arm.margin = 0.25
	var sh := SphereShape3D.new(); sh.radius = 0.22
	arm.shape = sh
	cam_pivot.add_child(arm)
	cam = Camera3D.new(); cam.fov = 62; cam.far = 1800; cam.near = 0.08
	arm.add_child(cam)
	cam.make_current()
	display_name = Game.char["name"]
	model.setup(Game.appearance()["look"])
	_look_key = str(Game.appearance()["look"])
	refresh_gear(true)
	refresh_stats(true)
	_safe = global_position

func refresh_stats(full := false) -> void:
	stats = Game.total_stats()
	level = Game.char["level"]
	var frac := hp / maxf(1.0, max_hp)
	max_hp = stats["max_hp"]; max_mp = stats["max_mp"]
	hp = max_hp if full else maxf(1.0, max_hp * frac)
	if full: mp = max_mp
	var c: Dictionary = DB.CLASSES[Game.char["cls"]]
	hotbar = c["hotbar"].duplicate()
	hotbar2 = c["hotbar2"].duplicate()
	resource_name = c["resource"]
	Game.stats_changed.emit()

func refresh_gear(initial := false) -> void:
	var ap := Game.appearance()
	var k := str(ap["look"])
	if k != _look_key:   # hair, eyes or colours changed: rebuild the body, keep the pose
		_look_key = k
		var anim := model.current
		model.setup(ap["look"])
		model.play(anim if anim in CharacterModel.LOOPS else "idle")
	model.set_equipment(ap["equipment"])
	if model.has_method("set_cosmetics"): model.set_cosmetics(ap["cosmetics"])
	_refresh_mount()
	get_tree().call_group("pet", "refresh")
	if not initial: refresh_stats()

func transform_job() -> void:
	refresh_gear(true)
	refresh_stats(true)
	resource = 50.0
	combo = ""; steps.clear(); cooldowns.clear()
	_anim_lock = model.play("transform")
	Fx.job_burst(self, DB.CLASSES[Game.char["cls"]]["color"])
	shake(0.5)

func on_class_switched() -> void:
	statuses.clear(); cooldowns.clear(); steps.clear(); combo = ""; resource = 0.0; gcd_left = 0.0
	refresh_gear(true)
	refresh_stats(true)
	_anim_lock = model.play("cheer")
	Fx.class_burst(self, DB.CLASSES[Game.char["cls"]]["color"])

func in_combat() -> bool: return _combat_t > 0.0
func shake(a: float) -> void: _shake = maxf(_shake, a)

# ---------- input ----------
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: cam_dist = maxf(1.8, cam_dist * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: cam_dist = minf(16.0, cam_dist * 1.1)
		elif e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			if e.pressed:
				_press[e.button_index] = true; _drag_total = 0.0
			elif _press.erase(e.button_index) and _drag_total < 6.0:
				_click(e.position, e.button_index == MOUSE_BUTTON_RIGHT)
	elif e is InputEventMouseMotion and not _press.is_empty():
		_drag_total += e.relative.length()
		if _drag_total > 4.0:
			var s: float = 0.0045 * Game.settings["mouse"]
			cam_yaw -= e.relative.x * s
			cam_pitch = clampf(cam_pitch - e.relative.y * s * (-1.0 if Game.settings["invert_y"] else 1.0), -1.35, 0.6)
			if _press.has(MOUSE_BUTTON_RIGHT) and not dead: facing = cam_yaw + PI
	elif e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.physical_keycode
		var i := SLOT_KEYS.find(k)
		if i >= 0: use_slot(i + (10 if e.shift_pressed else 0))
		elif k == KEY_Q: dodge()
		elif k == KEY_V: use_limit()
		elif k == KEY_G: toggle_mount()
		elif k == KEY_P and not Game.any_ui_open() and not in_combat() and not dead: get_tree().root.add_child(PhotoMode.new())
		elif k == KEY_SPACE: _air_jump()
		elif k == KEY_TAB: cycle_target()
		elif k == KEY_F or k == KEY_E: interact()
		elif k == KEY_R: autorun = not autorun

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT: _press.clear()

func _click(p: Vector2, use: bool) -> void:
	var from := cam.project_ray_origin(p)
	var q := PhysicsRayQueryParameters3D.create(from, from + cam.project_ray_normal(p) * 90.0, 1 | 4 | 8)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty(): return
	var c = hit["collider"]
	if c is Monster and not c.dead: set_target(c)
	elif c is Npc:
		set_target(c)
		if use or c.global_position.distance_to(global_position) < 5.0: near_interact = c; interact()
	elif c is Adventurer:
		set_target(c)
		if use and c.global_position.distance_to(global_position) < 8.0: c.interact()
	elif not use and not in_combat(): set_target(null)

## the dialogue camera: frames whoever is speaking, over the shoulder
var _focus: Node3D = null
func focus_on(n) -> void: _focus = n if is_instance_valid(n) else null
func focus_off() -> void: _focus = null

func set_target(t) -> void:
	target = t
	Game.target_changed.emit(t)

func cycle_target() -> void:
	var ms := get_tree().get_nodes_in_group("monster").filter(func(m): return not m.dead and m.global_position.distance_to(global_position) < 45.0 and cam.is_position_in_frustum(m.center()))
	if ms.is_empty(): return
	ms.sort_custom(func(a, b): return a.global_position.distance_squared_to(global_position) < b.global_position.distance_squared_to(global_position))
	set_target(ms[(ms.find(target) + 1) % ms.size()])

func interact() -> void:
	if dead or Game.any_ui_open() or near_interact == null: return
	if near_interact is Npc:
		if near_interact.global_position.distance_to(global_position) < 6.0:
			set_target(near_interact)
			near_interact.interact()
	elif near_interact.has_method("interact"):
		near_interact.interact()
	elif near_interact is Node and near_interact.has_meta("stone_id"):
		Game.discover(near_interact.get_meta("stone_id"))

func interact_hint() -> String:
	if near_interact == null or not is_instance_valid(near_interact): return ""
	if near_interact is Npc: return ("Read the " if DB.NPCS[near_interact.id].get("object", false) else "Talk to ") + near_interact.display_name
	if near_interact.has_method("hint"): return near_interact.hint()
	if near_interact.get_meta("stone_id") in Game.stones: return "Attuned. Open the map (M) to travel"
	return "Attune to the Aetherstone"

# ---------- loop ----------
func _physics_process(dt: float) -> void:
	tick_statuses(dt)
	_tick_timers(dt)
	_move(dt)
	_tick_cast(dt)
	_find_interact()
	if Game.world:
		Game.set_zone(Game.world.zone_at(global_position))
		Game.world.update_player(global_position)
		var gy: float = Game.world.ground_height(global_position.x, global_position.z)
		if global_position.y < gy - 6.0 or global_position.y < -30.0:
			warp(_safe)
			Fx.poof(global_position + Vector3.UP, Color.WHITE)

func _tick_timers(dt: float) -> void:
	gcd_left = maxf(0.0, gcd_left - dt)
	for k in cooldowns.keys():
		cooldowns[k] -= dt
		if cooldowns[k] <= 0.0: cooldowns.erase(k)
	combo_left -= dt
	if combo_left <= 0.0: combo = ""
	_combat_t = maxf(0.0, _combat_t - dt)
	combo_hits_left -= dt
	if combo_hits > 0 and combo_hits_left <= 0.0: combo_hits = 0; Game.combo_changed.emit(0)
	if dodge_charges < dodge_max:
		dodge_t += dt
		if dodge_t >= 6.0: dodge_t = 0.0; dodge_charges += 1
	limit_active = maxf(0.0, limit_active - dt)
	_anim_lock = maxf(0.0, _anim_lock - dt)
	_queue_t -= dt
	if _queued >= 0 and _queue_t > 0.0 and gcd_left <= 0.0 and casting.is_empty():
		var q := _queued; _queued = -1
		use_slot(q)
	if dead: return
	mp = minf(max_mp, mp + dt * (180.0 if in_combat() else 1200.0))
	if not in_combat(): hp = minf(max_hp, hp + max_hp * 0.045 * dt)
	if Game.char["cls"] == "crackhead": resource = maxf(0.0, resource - dt * 2.6)
	elif not in_combat(): resource = maxf(0.0, resource - dt * 2.0)
	if target != null and (not is_instance_valid(target) or target.dead or target.global_position.distance_to(global_position) > 70.0): set_target(null)

func _move(dt: float) -> void:
	var inp := bot_move
	if not (get_viewport().gui_get_focus_owner() is LineEdit):
		inp.x += float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
		inp.y += float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S))
		if Input.is_physical_key_pressed(KEY_W) and Input.is_physical_key_pressed(KEY_S): autorun = false
	if inp.y != 0.0: autorun = false
	if autorun or (_press.has(MOUSE_BUTTON_LEFT) and _press.has(MOUSE_BUTTON_RIGHT)): inp.y = 1.0
	inp = inp.limit_length(1.0)
	if dead or flag("stun") or Game._ui_open.has("dialogue") or Game._ui_open.has("photo") or limit_active > 0.0: inp = Vector2.ZERO
	var dir := Basis(Vector3.UP, cam_yaw) * Vector3(inp.x, 0, -inp.y)
	var sp := RUN * mod("speed") * (0.6 if inp.y < -0.5 and _press.has(MOUSE_BUTTON_RIGHT) else 1.0)
	var hv := Vector3(velocity.x, 0, velocity.z).lerp(dir * sp, 1.0 - exp(-(14.0 if is_on_floor() else 3.0) * dt))
	velocity.x = hv.x; velocity.z = hv.z
	if _dodge_time > 0.0:
		_dodge_time -= dt
		velocity.x = _dodge_dir.x * 19.0; velocity.z = _dodge_dir.z * 19.0
	gliding = false
	if is_on_floor():
		_jumps = 0; _air_time = 0.0
		if Input.is_physical_key_pressed(KEY_SPACE) and not dead and not flag("stun") and not Game.any_ui_open() and not (get_viewport().gui_get_focus_owner() is LineEdit):
			velocity.y = JUMP
			_interrupt()
			model.play("jump")
	else:
		_air_time += dt
		velocity.y -= GRAV * dt * (0.0 if _dodge_time > 0.0 else 1.0)
		if velocity.y < -2.2 and _air_time > 0.35 and Input.is_physical_key_pressed(KEY_SPACE) and not dead and not flag("stun") and not Game.any_ui_open():
			velocity.y = lerpf(velocity.y, -2.2, 1.0 - exp(-8.0 * dt)); gliding = true
	move_and_slide()
	if is_on_floor() and Engine.get_physics_frames() % 60 == 0: _safe = global_position
	var moving := dir.length() > 0.1
	if moving:
		facing = atan2(dir.x, dir.z)
		_interrupt()
	elif not casting.is_empty() and target != null and is_instance_valid(target): _face(target)
	model.rotation.y = lerp_angle(model.rotation.y, facing, 1.0 - exp(-13.0 * dt))
	if dead: return
	var cls: String = Game.char["cls"]
	if _pose != "" and (moving or in_combat() or not is_on_floor()) and not Game._ui_open.has("photo"): _pose = ""
	if limit_active > 0.0 or _pose != "": pass
	elif mounted: model.play("ride", 1.0, 0.2)
	elif gliding: model.play("glide", 1.0, 0.2)
	elif _dodge_time > 0.0: model.play("dash", 1.0, 0.05)
	elif not is_on_floor() and _air_time > 0.3 and velocity.y < -3.0 and _anim_lock <= 0.0: model.play("fall", 1.0, 0.25)
	elif moving and (_anim_lock <= 0.12 or _anim_lock < 0.45):
		model.play("combat_run" if in_combat() else "run", hv.length() / RUN * 1.05)
	elif _anim_lock <= 0.0:
		if not casting.is_empty(): model.play("cast_loop")
		elif flag("stun"): model.play("twitch_idle", 1.6)
		elif in_combat(): model.play("combat_idle")
		else: model.play("idle", 1.0, 0.35)
	model.drawn = in_combat() or not casting.is_empty() or _anim_lock > 0.0

func _process(dt: float) -> void:
	if _focus and is_instance_valid(_focus):
		var other: Node3D = near_interact if _focus == self and is_instance_valid(near_interact) and near_interact is Node3D else self
		var to := (other.global_position if other != _focus else global_position + Vector3(sin(facing), 0, cos(facing)) * 2.0) - _focus.global_position; to.y = 0.0
		if to.length() < 0.4: to = Vector3(sin(facing), 0, cos(facing))
		var yaw := atan2(to.x, to.z) + 0.42; var h: float = 1.60 * float(_focus.model.scale.y if _focus.get("model") else 1.0); var k := 1.0 - exp(-6.0 * dt)
		cam_pivot.global_position = cam_pivot.global_position.lerp(_focus.global_position + Vector3.UP * h, k)
		cam_pivot.rotation = Vector3(lerp_angle(cam_pivot.rotation.x, -0.03, k), lerp_angle(cam_pivot.rotation.y, yaw, k), 0); arm.spring_length = lerpf(arm.spring_length, 1.55, k); cam.fov = lerpf(cam.fov, 40.0, k); cam.h_offset = lerpf(cam.h_offset, 0.12, k); cam.v_offset = 0.0
		return
	cam_pivot.global_position = cam_pivot.global_position.lerp(global_position + Vector3.UP * 1.55 * model.scale.y, 1.0 - exp(-18.0 * dt))
	_cam_over = maxf(0.0, _cam_over - dt)
	if _cam_over > 0.0:   # limit break: swing round to the face
		var k := smoothstep(0.0, 0.25, _cam_over) * smoothstep(1.5, 1.2, _cam_over)
		cam_pivot.rotation = Vector3(lerpf(cam_pitch, 0.05, k), lerp_angle(cam_yaw, facing + 0.35, k), 0)
		arm.spring_length = lerpf(cam_dist, 2.6, k)
	else: cam_pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)
	if _cam_over <= 0.0: arm.spring_length = lerpf(arm.spring_length, cam_dist + (2.0 if mounted else 0.0), 1.0 - exp(-10.0 * dt))
	_shake = maxf(0.0, _shake - dt * 1.6)
	cam.h_offset = randf_range(-1, 1) * _shake * 0.12 * float(Game.settings.get("shake", 1.0))
	cam.v_offset = randf_range(-1, 1) * _shake * 0.12 * float(Game.settings.get("shake", 1.0))
	var high := has_status("god") or has_status("gravy") or has_status("zoom") or has_status("glimmer")
	var f := 62.0 + (sin(Time.get_ticks_msec() * 0.006) * 3.0 + 6.0 if high else 0.0)
	cam.fov = lerpf(cam.fov, f, 1.0 - exp(-4.0 * dt))

# ---------- anime movement ----------
func _air_jump() -> void:
	if dead or mounted or is_on_floor() or _jumps >= 1 or _air_time < 0.12 or flag("stun") or Game.any_ui_open(): return
	_jumps += 1
	velocity.y = JUMP * 1.15
	_air_time = 0.0
	_anim_lock = model.play("air_spin", 1.0, 0.05) * 0.8
	Fx.ring(global_position + Vector3.UP * 0.1, Color.WHITE, 1.4, 0.35)
	Sfx.play("whoosh", -6.0)

func dodge() -> void:
	if dead or dodge_charges <= 0 or _dodge_time > 0.0 or flag("stun") or limit_active > 0.0 or Game.any_ui_open(): return
	if mounted: toggle_mount()
	dodge_charges -= 1
	_interrupt(true)
	var d := Vector3(velocity.x, 0, velocity.z)
	_dodge_dir = d.normalized() if d.length() > 1.0 else Vector3(sin(facing), 0, cos(facing))
	facing = atan2(_dodge_dir.x, _dodge_dir.z); model.rotation.y = facing
	_dodge_time = 0.26
	velocity.y = maxf(velocity.y, 0.0)
	add_status("dodge", 0.42)
	Sfx.play("whoosh")

func on_perfect_dodge() -> void:
	remove_status("dodge"); add_status("dodge", 0.35)
	limit = minf(100.0, limit + 10.0)
	dodge_charges = mini(dodge_max, dodge_charges + 1)
	Game.stat("perfect_dodges")
	Game.log_line.emit("Perfect dodge.", "combat")
	Game.damage_number.emit(center() + Vector3.UP, 0, "perfect")
	Fx.ring(global_position + Vector3.UP, Color("9fe8ff"), 3.0, 0.5)
	slowmo(0.35, 0.45)

func slowmo(scale_to: float, real_secs: float) -> void:
	if Game.bot: return
	_slow_id += 1
	var me := _slow_id
	Engine.time_scale = scale_to
	await get_tree().create_timer(real_secs, true, false, true).timeout
	if me == _slow_id: Engine.time_scale = 1.0

func _exit_tree() -> void:
	if not Game.bot: Engine.time_scale = 1.0

var _pose := ""
func photo_pose(anim: String) -> void:
	_pose = anim
	if anim != "": model.current = ""; model.play(anim)

func emote(id: String) -> void:
	if dead or in_combat() or mounted or not Game.EMOTES.has(id): return
	_pose = id
	model.current = ""
	model.play(id)

func toggle_mount() -> void:
	if dead or (not mounted and (in_combat() or not casting.is_empty() or not is_on_floor())): return
	if not mounted and not Game.char["cos"]["worn"].has("mount"):
		for id in Game.char["cos"]["owned"]: if String(id).begins_with("mount_"): Game.char["cos"]["worn"]["mount"] = id
		if not Game.char["cos"]["worn"].has("mount"): _err("You do not own a mount yet. Madame Chroma sells a stag."); return
	mounted = not mounted
	if mounted: add_status("mounted", 99999.0)
	else: remove_status("mounted")
	_refresh_mount()
	Fx.poof(global_position + Vector3.UP * 0.6, Color.WHITE)
	Sfx.play("equip")

func _refresh_mount() -> void:
	if _mount_node: _mount_node.queue_free(); _mount_node = null
	model.position.y = 0.0
	if not mounted: return
	var path := "res://assets/models/mounts/%s.glb" % Game.char["cos"]["worn"].get("mount", "")
	if not ResourceLoader.exists(path): return
	_mount_node = (load(path) as PackedScene).instantiate()
	Toon.toonify(_mount_node)
	model.add_sibling(_mount_node)
	var seat := _mount_node.find_child("Seat", true, false) as Node3D
	model.position.y = (seat.position.y if seat else 0.9) - 0.47 * model.scale.y

func use_limit() -> void:
	if dead or limit < 100.0 or limit_active > 0.0 or flag("stun") or Game.any_ui_open(): return
	if not (target is Monster) or target.dead: cycle_target()
	if not (target is Monster) or target.dead or _dist(target) > 28.0: _err("Your moment needs an audience. Pick a target."); return
	if mounted: toggle_mount()
	var l: Array = DB.LIMITS[Game.char["cls"]]
	var t = target
	var c := Color(l[4])
	limit = 0.0; limit_active = 2.1
	casting = {}
	_face(t)
	add_status("dodge", 0.01)
	statuses = statuses.filter(func(x): return x["id"] != "dodge")
	add_status("thermostat", 2.6)
	Game.stat("limits")
	Game.limit_cutin.emit(Game.char["cls"], l[0], l[1], c)
	Sfx.play("limit")
	model.play("ultimate", 1.0, 0.08)
	Fx.charge(self, c, 1.2)
	_cam_over = 1.5
	slowmo(0.45, 0.9)
	await get_tree().create_timer(1.25, false, true).timeout
	if dead: return
	if not is_instance_valid(t) or t.dead: t = null
	var at: Vector3 = t.global_position if t else global_position + Vector3(sin(facing), 0, cos(facing)) * 6.0
	Fx.limit(self, at, c, l[3], l[5])
	Sfx.play("drop"); Sfx.play("dawn")
	shake(1.4)
	var a := {"hits": 6, "color": c, "potency": l[2]}
	_combat_t = 8.0
	_land(a, l[2], _around(at, l[3]))

func warp(p: Vector3) -> void:
	_interrupt(true)
	velocity = Vector3.ZERO
	global_position = p + Vector3.UP * 0.3
	if Game.world: global_position.y = maxf(global_position.y, Game.world.ground_height(p.x, p.z) + 0.2)
	cam_pivot.global_position = global_position + Vector3.UP * 1.5
	_safe = global_position

func _find_interact() -> void:
	if Engine.get_physics_frames() % 8 != 0: return
	near_interact = null
	var best := 4.5
	for n in get_tree().get_nodes_in_group("npc") + get_tree().get_nodes_in_group("aetherstone") + get_tree().get_nodes_in_group("interact"):
		if not n.is_visible_in_tree(): continue
		var d: float = n.global_position.distance_to(global_position)
		if d < best: best = d; near_interact = n

# ---------- abilities ----------
func use_slot(i: int) -> void:
	var id_: String = (hotbar + hotbar2)[i] if i >= 0 and i < 20 else ""
	if id_ == "": return
	var a: Dictionary = DB.ABILITIES[id_]
	if a["gcd"] and (gcd_left > 0.0 or not casting.is_empty()):
		if gcd_left < 0.7: _queued = i; _queue_t = 0.75
		return
	use_ability_id(id_)

func ability_state(aid: String) -> Dictionary:
	var a: Dictionary = DB.ABILITIES[aid]
	var locked: bool = a["level"] > level
	var cdl: float = cooldowns.get(aid, 0.0)
	var cdt: float = a["cd"]
	if a["gcd"]: cdl = maxf(cdl, gcd_left); cdt = gcd_total if gcd_left >= cooldowns.get(aid, 0.0) else cdt
	var ok: bool = not locked and not dead and mp >= a["mp"] and (a["res"] >= 0 or resource >= -a["res"]) and not flag("stun")
	if a.get("finisher", false): ok = ok and steps.size() >= 3
	if a.has("item"): ok = ok and Game.count_item(a["item"]) > 0
	var glow: bool = not locked and ((a["combo"] != "" and combo == a["combo"]) or (a.get("finisher", false) and steps.size() >= 3) or (a["res"] <= -50 and resource >= -a["res"]))
	return {"usable": ok, "cd_left": cdl, "cd_total": maxf(cdt, 0.01), "glow": glow, "locked": locked}

func _err(t: String) -> bool:
	Game.log_line.emit(t, "error")
	return false

func use_ability_id(aid: String) -> bool:
	var a: Dictionary = DB.ABILITIES[aid]
	if dead or flag("stun") or limit_active > 0.0: return false
	if mounted: toggle_mount()
	if a["level"] > level: return _err("%s unlocks at level %d." % [a["name"], a["level"]])
	if cooldowns.has(aid): return false
	if a["gcd"] and (gcd_left > 0.0 or not casting.is_empty()): return false
	if mp < a["mp"]: return _err("Not enough MP.")
	if a["res"] < 0 and resource < -a["res"]: return _err("Not enough %s." % resource_name)
	if a.get("finisher", false) and steps.size() < 3: return _err("Dance three steps first.")
	if a.has("item") and Game.count_item(a["item"]) == 0: return _err("You have no %s left." % DB.ITEMS[a["item"]]["name"])
	var t = null
	if a["shape"] in ["single", "target"] and a["potency"] > 0:
		if not (target is Monster) or target.dead: cycle_target()
		t = target
		if not (t is Monster) or t.dead: return _err("No target.")
		if _dist(t) > a["range"]: return _err("Out of range.")
		if not _sees(t): return _err("No line of sight.")
	if t: _face(t)
	elif a["shape"] == "cone" and target is Monster: _face(target)
	if a["gcd"]:
		gcd_total = a["gcd_len"] / (1.0 + add_mod("haste") + stats["haste"] * 0.006)
		gcd_left = gcd_total
	var ct: float = 0.0 if flag("instant") else a["cast"] / (1.0 + add_mod("haste") + stats["haste"] * 0.006)
	if ct > 0.0:
		casting = {"name": a["name"], "t": 0.0, "total": ct, "id": aid, "target": t}
		Fx.charge(self, a["color"], ct)
		Game.cast_started.emit(self, a["name"], ct)
		if a["anim"] == "iaijutsu": _anim_lock = model.play("iaijutsu", 1.0)
		return true
	_execute(a, t)
	return true

func _dist(t) -> float:
	return maxf(0.0, Vector2(t.global_position.x - global_position.x, t.global_position.z - global_position.z).length() - t.radius)

func _sees(t) -> bool:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.5, t.center(), 1)
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func _face(t) -> void:
	var v: Vector3 = t.global_position - global_position
	facing = atan2(v.x, v.z)

func _interrupt(force := false) -> void:
	if casting.is_empty(): return
	if not force and casting["t"] > casting["total"] - 0.35: return   # slidecast window
	casting = {}
	gcd_left = minf(gcd_left, 0.3)
	Game.cast_ended.emit(self, false)

func _tick_cast(dt: float) -> void:
	if casting.is_empty(): return
	casting["t"] += dt
	if casting["t"] < casting["total"]: return
	var c := casting
	casting = {}
	var a: Dictionary = DB.ABILITIES[c["id"]]
	var t = c["target"]
	if a["shape"] in ["single", "target"] and (t == null or not is_instance_valid(t) or t.dead):
		Game.cast_ended.emit(self, false); return
	Game.cast_ended.emit(self, true)
	_execute(a, t)

func _execute(a: Dictionary, t) -> void:
	mp = clampf(mp - a["mp"] + a.get("mp_gain", 0), 0.0, max_mp)
	if a["cd"] > 0.0: cooldowns[a["id"]] = a["cd"] / (1.0 + stats["haste"] * 0.004)
	if a.has("item"): Game.consume_item(a["item"])
	if a["anim"] != "" and a["anim"] != "iaijutsu":
		var ln := model.play(a["anim"], 1.0, 0.1)
		_anim_lock = minf(1.7, ln) if ln > 0.0 else 1.5
	var pot: float = a["potency"]
	if a["combo"] != "":
		if combo == a["combo"]: pot = a["combo_potency"]
		else: combo = ""
	if a["gcd"] and a["step"] == "" and a["shape"] in ["single"]: combo = a["id"]; combo_left = 12.0
	resource = clampf(resource + a["res"], 0.0, 100.0)
	if a["heal"] > 0.0: receive_heal(max_hp * a["heal"])
	if a.has("hp_cost"): hp = maxf(1.0, hp - max_hp * a["hp_cost"])
	if a.get("sober", false):
		for x in ["comedown", "big_comedown", "crashed"]: remove_status(x)
		resource = 0.0
	if a.get("all_highs", false):
		for x in [["glimmer", 15.0], ["zoom", 15.0], ["moonmilk", 15.0], ["rust", 15.0], ["gravy", 15.0]]: add_status(x[0], x[1])
	if a.get("sets_combo", "") != "": combo = a["sets_combo"]; combo_left = 12.0
	if a.get("through", false) and t: _dash(t, 2.4)
	if a.get("pull", false) and t:
		for m in _around(t.global_position, rad_of(a)):
			if m != t and not m.is_boss: m.create_tween().tween_property(m, "global_position", m.global_position.lerp(t.global_position, 0.75) + Vector3.UP * 0.1, 0.3)
	if a.has("self_status"): add_status(a["self_status"][0], a["self_status"][1])
	if a["fx"] == "drug":
		Fx.high(self, a["color"])
		if resource >= 100.0:
			add_status("crashed", 4.0)
			Game.log_line.emit("Too much. You meet the floor.", "hurt")
			resource = 40.0
			Game.stat("crashes")
	if a.has("blink"): _blink(a["blink"])
	if a.get("dash", false) and t: _dash(t)
	elif t and a["range"] > 0.0 and a["range"] < 8.0 and _dist(t) > 1.3: _lunge(t)
	var shape: String = a["shape"]
	var rad: float = a["radius"]
	if a["step"] != "":
		Game.stat("dances")
		steps.append(a["step"])
		if steps.size() > 3: steps.pop_front()
	if a.get("finisher", false):
		var u := {}
		for s in steps: u[s] = true
		steps.clear()
		if u.size() == 1: pot *= 1.9; Game.log_line.emit("Same move three times. Bold. Devastating.", "combat")
		elif u.size() == 3: shape = "target"; rad = 7.0; pot *= 1.1; receive_heal(max_hp * 0.12); Game.log_line.emit("Three different moves. The crowd is healed.", "combat")
	Sfx.play(a["fx"] if a["fx"] != "" else "slash")
	Fx.ability(self, t, a, rad)
	if pot <= 0.0: return
	_combat_t = 8.0
	var hits: Array = []
	match shape:
		"single": hits = [t]
		"target": hits = _around(t.global_position, rad)
		"self": hits = _around(global_position, rad)
		"cone":
			var f := Vector3(sin(facing), 0, cos(facing))
			hits = _around(global_position, rad).filter(func(m): return (m.global_position - global_position).normalized().dot(f) > 0.4)
	var delay := 0.28 if a["range"] < 8.0 else clampf(_dist(t) / 32.0, 0.12, 0.6) if t else 0.25
	get_tree().create_timer(delay, false, true).timeout.connect(_land.bind(a, pot, hits))

func _around(p: Vector3, r: float) -> Array:
	return get_tree().get_nodes_in_group("monster").filter(func(m): return not m.dead and Vector2(m.global_position.x - p.x, m.global_position.z - p.z).length() <= r + m.radius and absf(m.global_position.y - p.y) < 6.0)

func power_base() -> float:
	return 10.0 + level * 4.0 + stats["power"] * 1.2

func _land(a: Dictionary, pot: float, hits: Array) -> void:
	if dead: return
	for m in hits:
		if not is_instance_valid(m) or m.dead: continue
		for h in a["hits"]:
			var crit: bool = randf() < 0.05 + stats["crit"] * 0.007
			var d: float = pot / a["hits"] / 100.0 * power_base() * randf_range(0.94, 1.06) * mod("dmg") * (1.55 if crit else 1.0)
			if a.has("target_status"): m.add_status(a["target_status"][0], a["target_status"][1], a.get("dot", 0) / 100.0 * power_base())
			var dealt: float = m.take_damage(d, self, "crit" if crit else "hit")
			_on_hit(crit, pot)
			if crit: shake(0.35)
			var echo := add_mod("echo")
			if echo > 0.0 and not m.dead: m.take_damage(dealt * echo, self, "hit")
			if m.dead: break
		Fx.impact(m.center(), a["color"], pot > 380)
	if pot > 380 and not hits.is_empty(): shake(0.5)

func _on_hit(crit: bool, pot: float) -> void:
	combo_hits += 1; combo_hits_left = 4.0
	Game.combo_changed.emit(combo_hits)
	Game.stat_max("best_combo", combo_hits)
	if limit_active <= 0.0: limit = minf(100.0, limit + (1.3 if crit else 0.9) * (1.0 + pot / 900.0))
	if (crit or pot > 500) and not Game.bot and _slow_t < Time.get_ticks_msec():
		_slow_t = Time.get_ticks_msec() + 260
		slowmo(0.08, 0.045)
var _slow_t := 0

func rad_of(a: Dictionary) -> float: return a["radius"]

## A quick step into melee range so blows connect on screen too.
func _lunge(t) -> void:
	var v: Vector3 = t.global_position - global_position; v.y = 0.0
	var mot := v.normalized() * minf(_dist(t) - 0.9, 2.4)
	if not test_move(global_transform.translated(Vector3.UP * 0.3), mot): create_tween().tween_property(self, "global_position", global_position + mot, 0.11)

func _blink(d: float) -> void:
	var f := Vector3(sin(facing), 0, cos(facing)) * signf(d)
	var from := global_position + Vector3.UP * 0.9
	Fx.poof(from, DB.CLASSES[Game.char["cls"]]["color"])
	var col := KinematicCollision3D.new()
	var mot: Vector3 = f * absf(d)
	global_position += Vector3.UP * 0.4
	if test_move(global_transform, mot, col): mot = col.get_travel()
	global_position += mot
	if Game.world: global_position.y = maxf(global_position.y, Game.world.ground_height(global_position.x, global_position.z) + 0.05)
	Fx.poof(global_position + Vector3.UP * 0.9, DB.CLASSES[Game.char["cls"]]["color"])

func _dash(t, beyond := 0.0) -> void:
	var v: Vector3 = t.global_position - global_position
	v.y = 0
	var l: float = maxf(0.0, v.length() - t.radius - 1.4) if beyond == 0.0 else v.length() + t.radius + beyond
	for i in 4: get_tree().create_timer(i * 0.035, false).timeout.connect(func(): Fx.ghost(model, DB.CLASSES[Game.char["cls"]]["color"]))
	var col := KinematicCollision3D.new()
	global_position += Vector3.UP * 0.4
	var mot: Vector3 = v.normalized() * l
	if test_move(global_transform, mot, col): mot = col.get_travel()
	Fx.poof(global_position + Vector3.UP * 0.6, Color.WHITE)
	var tw := create_tween()
	tw.tween_property(self, "global_position", global_position + mot, 0.14)

func on_hurt(n: float, from) -> void:
	_combat_t = 8.0
	if from is Monster:
		if from.is_boss: boss_hit = true
		if mounted: toggle_mount()
		limit = minf(100.0, limit + 2.5)
		if Game.char["cls"] == "grill": resource = minf(100.0, resource + 4.0)
		var th := add_mod("thorns")
		if th > 0.0 and not from.dead: from.take_damage(power_base() * th, null, "hit")
	if from != null:
		if target == null and from is Monster: set_target(from)
		Game.log_line.emit("%s hits you for %d." % [from.display_name, roundi(n)], "hurt")
		if n > max_hp * 0.12:
			shake(0.6)
			if _anim_lock <= 0.0 and casting.is_empty(): _anim_lock = model.play("hit") * 0.6
	Sfx.play("hurt")

func on_death(_from) -> void:
	_queued = -1
	if mounted: toggle_mount()
	limit_active = 0.0
	model.play("die")
	Sfx.play("die")
	Game.player_died.emit()

func revive() -> void:
	dead = false
	statuses.clear(); cooldowns.clear(); resource = 0.0; steps.clear(); gcd_left = 0.0; _combat_t = 0.0
	refresh_stats(true)
	model.play("idle")
	var best = null
	for n in get_tree().get_nodes_in_group("aetherstone"):
		if (n.get_meta("stone_id") in Game.stones or best == null) and (best == null or n.global_position.distance_to(global_position) < best.global_position.distance_to(global_position)): best = n
	if best: warp(best.global_position + best.global_basis.z.normalized() * 3.5)
	Game.player_respawned.emit()
