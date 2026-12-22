class_name PhotoMode
extends CanvasLayer
## P: pause the moment, pose, frame, save. Pictures go to the Pictures/Akropolis folder.

const POSES := ["idle", "victory", "wave", "cheer", "sit", "ultimate", "combat_idle", "dance_1", "dance_4", "iaijutsu"]
const FACES := ["neutral", "happy", "smug", "angry", "surprised", "sad", "focused", "blink", "hurt"]
var cam: Camera3D
var yaw := 0.0
var pitch := -0.05
var dist := 3.2
var height := 1.35
var side := 0.0
var fov := 45.0
var roll := 0.0
var pose := 0
var face := 0
var hour := 15.0
var _drag := 0
var _hint: Label
var _bars: Array = []
var _frame := 0

func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	var p = Game.player
	yaw = p.facing
	cam = Camera3D.new(); cam.near = 0.05; cam.far = 1800; Game.world.add_child(cam); cam.make_current()
	if "time_of_day" in Game.world: hour = Game.world.time_of_day
	Game.set_ui_open("photo", true)
	Game.hud_visible.emit(false)
	for i in 2:
		var b := ColorRect.new(); b.color = Color("0d1018"); b.visible = false; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(b); _bars.append(b)
	_hint = Label.new(); add_child(_hint)
	_hint.position = Vector2(28, 24)
	_hint.add_theme_font_size_override("font_size", 20); _hint.add_theme_color_override("font_outline_color", Color("1a1424")); _hint.add_theme_constant_override("outline_size", 8)
	if ResourceLoader.exists("res://assets/fonts/AlegreyaSans-700.ttf"): _hint.add_theme_font_override("font", load("res://assets/fonts/AlegreyaSans-700.ttf"))
	_text()

func _text() -> void:
	_hint.text = "PHOTO MODE\nDrag: orbit   Right-drag: move   Wheel: distance   Shift+wheel: zoom\n1-0: pose (%s)   F: face (%s)   Q/E: tilt   T: time of day   B: film bars   H: hide text\nENTER: save picture   P or Esc: leave" % [POSES[pose], FACES[face]]

func _input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]: _drag = e.button_index if e.pressed else 0
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var s := -1.0 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0
			if e.shift_pressed: fov = clampf(fov + s * 3.0, 12.0, 100.0)
			else: dist = clampf(dist * (1.0 + s * 0.09), 0.6, 30.0)
		get_viewport().set_input_as_handled()
	elif e is InputEventMouseMotion:
		if _drag == MOUSE_BUTTON_LEFT: yaw -= e.relative.x * 0.006; pitch = clampf(pitch - e.relative.y * 0.005, -1.4, 1.2)
		elif _drag == MOUSE_BUTTON_RIGHT: side -= e.relative.x * 0.002 * dist; height = clampf(height + e.relative.y * 0.002 * dist, -0.5, 6.0)
		get_viewport().set_input_as_handled()
	elif e is InputEventKey and e.pressed:
		var k: int = e.physical_keycode
		get_viewport().set_input_as_handled()
		if k in [KEY_P, KEY_ESCAPE]: close()
		elif k >= KEY_0 and k <= KEY_9 and not e.echo:
			pose = (k - KEY_1) if k != KEY_0 else 9
			Game.player.photo_pose(POSES[pose]); _text()
		elif k == KEY_F and not e.echo:
			face = (face + 1) % FACES.size()
			if Game.player.model.has_method("set_face"): Game.player.model.set_face(FACES[face])
			_text()
		elif k == KEY_Q: roll += 0.03
		elif k == KEY_E: roll -= 0.03
		elif k == KEY_T and Game.world.has_method("set_time_of_day"): hour = fposmod(hour + 0.5, 24.0); Game.world.set_time_of_day(hour)
		elif k == KEY_B and not e.echo: for b in _bars: b.visible = not b.visible
		elif k == KEY_H and not e.echo: _hint.visible = not _hint.visible
		elif k in [KEY_ENTER, KEY_KP_ENTER] and not e.echo: _save()

func _process(_dt: float) -> void:
	var p = Game.player
	if p == null: queue_free(); return
	var b := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -pitch)
	var t: Vector3 = p.global_position + Vector3.UP * height + Basis(Vector3.UP, yaw) * Vector3(side, 0, 0)
	var at := t + b * Vector3(0, 0, dist)
	at.y = maxf(at.y, Game.world.ground_height(at.x, at.z) + 0.15)
	cam.look_at_from_position(at, t); cam.rotate_object_local(Vector3.BACK, roll)
	cam.fov = fov
	var vs := get_viewport().get_visible_rect().size
	var h := maxf(0.0, (vs.y - vs.x / 2.39) * 0.5)
	_bars[0].position = Vector2.ZERO; _bars[0].size = Vector2(vs.x, h); _bars[1].position = Vector2(0, vs.y - h); _bars[1].size = Vector2(vs.x, h)

func _save() -> void:
	var was := _hint.visible
	_hint.visible = false
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var dir := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join("Akropolis")
	if DirAccess.make_dir_recursive_absolute(dir) != OK: dir = OS.get_user_data_dir()
	var f := dir.path_join("akropolis_%s.png" % Time.get_datetime_string_from_system().replace(":", "-"))
	im.save_png(f)
	Sfx.play("click")
	_hint.visible = was
	_text(); _hint.text += "\nSaved: " + f

func close() -> void:
	Game.set_ui_open("photo", false)
	Game.hud_visible.emit(true)
	cam.queue_free()
	Game.player.cam.make_current()
	Game.player.photo_pose("")
	if Game.player.model.has_method("set_face"): Game.player.model.set_face("neutral")
	queue_free()
