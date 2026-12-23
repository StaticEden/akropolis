extends Control
## Title: slow drift over pictures taken in the real world, our own wordmark, a quiet menu.
## Pictures: assets/ui/title_*.jpg, taken with scenes/ui/ui_test.tscn -- grab

signal new_game

var _pics: Array[Texture2D] = []
var _i := 0
var _t := 0.0
var _all := 0.0
var _view: Drift
var _mark: Wordmark
var _menu: VBoxContainer
var _settings: PanelContainer
var _confirm: PanelContainer
var _error: Label


func _ready() -> void:
	SettingsPanel.apply()
	set_anchors_preset(PRESET_FULL_RECT)
	theme = Ui.theme()
	for n in ["title_1", "title_2", "title_3", "title_4"]:
		var p := "res://assets/ui/%s.jpg" % n
		if ResourceLoader.exists(p):
			_pics.append(load(p))
	if _pics.is_empty() and ResourceLoader.exists("res://assets/ui/stage.jpg"): # until pictures of the city are taken: a photographed temple terrace (CC0)
		var at := AtlasTexture.new()
		at.atlas = load("res://assets/ui/stage.jpg")
		at.region = Rect2(560, 420, 1660, 934)
		_pics.append(at)
	_view = Drift.new()
	_view.pics = _pics
	add_child(_view)
	_mark = Wordmark.new()
	add_child(_mark)
	_menu = Ui.vbox(4)
	add_child(_menu)
	var has := Game.has_save()
	if has:
		_menu.add_child(Entry.new("Continue", save_summary(), _continue))
	_menu.add_child(Entry.new("New Character", "", _new))
	_menu.add_child(Entry.new("Settings", "", func() -> void: _settings.visible = true))
	_menu.add_child(Entry.new("Quit", "", func() -> void: get_tree().quit()))
	_error = Ui.halo("", Ui.S_SMALL, Ui.BAD)
	_error.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_menu.add_child(_error)
	_settings = _dialog("Settings", 520)
	_settings.get_child(0).add_child(SettingsPanel.new())
	_settings.get_child(0).add_child(Ui.button("Close", func() -> void: _settings.visible = false, 0, 36))
	_confirm = _dialog("Start over?", 420)
	var v := _confirm.get_child(0)
	v.add_child(Ui.wrap(Ui.label("A new character replaces your saved one:\n%s" % save_summary()), 380))
	var h := Ui.hbox(8)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(Ui.button("Keep it", func() -> void: _confirm.visible = false, 130))
	h.add_child(Ui.button("Start over", func() -> void: new_game.emit(), 130))
	v.add_child(h)
	add_child(UITip.new())
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	_mark.size = Vector2(size.x, 260)
	_mark.position = Vector2(0, size.y * 0.24)
	_menu.reset_size()
	_menu.custom_minimum_size.x = 420
	_menu.position = Vector2((size.x - 420) * 0.5, size.y * 0.62).round()


func _process(dt: float) -> void:
	_all += dt
	_menu.modulate.a = clampf((_all - 1.6) / 0.9, 0.0, 1.0)


## Skips the slow fade (tests, impatient people).
func _finish_opening(_x := false) -> void:
	_all = 10.0
	_mark.t = 10.0
	_view.t = maxf(_view.t, 2.5)


func _input(e: InputEvent) -> void:
	if _all < 2.0 and (e is InputEventKey or e is InputEventMouseButton) and e.is_pressed():
		_finish_opening()


func _dialog(s: String, w: float) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Ui.box("window", 22, 18))
	p.custom_minimum_size.x = w
	var v := Ui.vbox(10)
	v.add_child(Ui.section(s))
	p.add_child(v)
	var c := CenterContainer.new()
	c.set_anchors_preset(PRESET_FULL_RECT)
	c.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(c)
	c.add_child(p)
	p.visible = false
	return p


static func save_summary() -> String:
	if not Game.has_save():
		return ""
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(Game.SAVE_PATH))
	if not (d is Dictionary) or not DB.CLASSES.has(d.get("cls", "")):
		return ""
	var c: Dictionary = DB.CLASSES[d.cls]
	return "%s, level %d %s" % [d.get("name", "?"), int(d.get("level", 1)), c.get("short", c.name)]


func _new() -> void:
	if Game.has_save():
		_confirm.visible = true
	else:
		new_game.emit()


func _continue() -> void:
	if not Game.load_game():
		_error.text = "That save could not be read. Start a new character."


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		_settings.visible = false
		_confirm.visible = false


## Two pictures at a time: one drifting, the next one rising through it.
class Drift extends Control:
	const HOLD := 15.0
	const FADE := 3.0
	const MOVES := [[Vector2(0.0, 0.35), Vector2(1.0, 0.55), 1.10, 1.16], [Vector2(0.8, 0.8), Vector2(0.4, 0.3), 1.20, 1.10], [Vector2(0.5, 1.0), Vector2(0.5, 0.0), 1.16, 1.12], [Vector2(1.0, 0.4), Vector2(0.2, 0.6), 1.08, 1.18]]
	var pics: Array[Texture2D] = []
	var t := 0.0

	func _init() -> void:
		set_anchors_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _pic(i: int, k: float, a: float) -> void:
		var x := pics[i % pics.size()]
		var m: Array = MOVES[i % MOVES.size()]
		var z := lerpf(m[2], m[3], k)
		var s := Vector2(x.get_size())
		var f := maxf(size.x / s.x, size.y / s.y) * z
		var room := s * f - size
		var at := (m[0] as Vector2).lerp(m[1], k) * room
		draw_texture_rect(x, Rect2(-at, s * f), false, Color(1, 1, 1, a))

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("0a0c10"))
		if not pics.is_empty():
			var i := int(t / HOLD)
			var k := fmod(t, HOLD) / HOLD
			var span := HOLD + FADE
			if i > 0 and k * HOLD < FADE:
				_pic(i - 1, (HOLD + k * HOLD) / span, 1.0)
			_pic(i, k * HOLD / span, clampf(k * HOLD / FADE, 0.0, 1.0) if pics.size() > 1 or i == 0 else 1.0)
		var w := size.x
		var h := size.y
		var d := Color(0.015, 0.02, 0.028, 0.80)
		var o := Color(d, 0.0)
		draw_polygon(PackedVector2Array([Vector2(0, h), Vector2(w, h), Vector2(w, h * 0.45), Vector2(0, h * 0.45)]), PackedColorArray([d, d, o, o]))
		draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, h * 0.3), Vector2(0, h * 0.3)]), PackedColorArray([Color(d, 0.5), Color(d, 0.5), o, o]))
		draw_texture_rect(Ui.tex("soft"), Rect2(w * 0.5 - 760, h * 0.33 - 250, 1520, 500), false, Color(0.01, 0.015, 0.02, 0.62))


## AKROPOLIS, cut like an inscription: wide-set capitals between two hairlines, a column for the first bar of light.
class Wordmark extends Control:
	const S := "AKROPOLIS"
	var t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _draw() -> void:
		var f := Ui.font(400, true)
		var fs := int(clampf(size.x * 0.066, 84.0, 128.0))
		var tr := fs * 0.17
		var w := -tr
		for c in S:
			w += f.get_string_size(c, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + tr
		var x := (size.x - w) * 0.5
		var y := 130.0
		var sweep := fmod(maxf(0.0, t - 2.4), 9.0) / 1.6
		for i in S.length():
			var a := Herald._ease((t - 0.25 - i * 0.07) / 1.1)
			var cw := f.get_string_size(S[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			var p := Vector2(x, y)
			var u := (x + cw * 0.5 - (size.x - w) * 0.5) / w
			var lit := exp(-pow((u - sweep * 1.3 + 0.15) / 0.10, 2.0)) if sweep < 1.2 and t > 2.4 else 0.0
			draw_string_outline(f, p, S[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 26, Color(Ui.INK, 0.14 * a))
			draw_string_outline(f, p, S[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 10, Color(Ui.INK, 0.28 * a))
			draw_string(f, p + Vector2(0, 2.0), S[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.10, 0.07, 0.04, 0.85 * a))
			draw_string(f, p, S[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(Color("d9c79c").lerp(Color("fffaf0"), 0.35 + 0.65 * lit), a))
			x += cw + tr
		var k := Herald._ease((t - 0.9) / 1.4)
		var c := size.x * 0.5
		var half := w * 0.5 * k
		var col := Color(Ui.BRONZE_HI, 0.95 * k)
		Ui.ray(self, Vector2(c - 74, y + 36), Vector2(c - 74 - half, y + 36), col, 1.6)
		Ui.ray(self, Vector2(c + 74, y + 36), Vector2(c + 74 + half, y + 36), col, 1.6)
		draw_texture_rect(Ui.tex("rule"), Rect2(c - 75, y + 21, 150, 30), false, Color(1, 1, 1, k))
		Ui.rule(self, Vector2(c, y - fs * 0.98), half * 0.9, Color(col, 0.55 * k), 1.2)
		Ui.text(self, Vector2(c, y + 78), "The city on the cliff has room for one more", 19, Color(Ui.IVORY, clampf((t - 1.5) / 1.0, 0.0, 1.0) * 0.92), 400, 0, false, 1.4)


## Menu line: roman small caps, hairlines on hover.
class Entry extends Control:
	var _s := ""
	var _sub := ""
	var _k := 0.0
	var _h := false
	var _cb: Callable

	func _init(s: String, sub: String, cb: Callable) -> void:
		_s = s
		_sub = sub
		_cb = cb
		custom_minimum_size = Vector2(420, 62 if sub != "" else 42)
		mouse_entered.connect(func() -> void: _h = true; Ui.sfx("ui_hover"))
		mouse_exited.connect(func() -> void: _h = false)

	func _process(dt: float) -> void:
		var g := 1.0 if _h else 0.0
		if _k != g:
			_k = move_toward(_k, g, dt * 7.0)
			queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		var c := size.x * 0.5
		if _k > 0.0:
			draw_texture_rect(Ui.tex("soft"), Rect2(c - 230, -16, 460, 72), false, Color(Ui.BRONZE, 0.32 * _k))
			Ui.rule(self, Vector2(c, 38), 170.0 * _k, Color(Ui.BRONZE_HI, 0.9 * _k), 1.2)
		Ui.text(self, Vector2(c, 29), _s, 26, Ui.IVORY.lerp(Color("ffe9b8"), _k), 400, 0, true, 1.3)
		if _sub != "":
			Ui.text(self, Vector2(c, 55), _sub, 15, Ui.MUTED, 400, 0, false, 1.2)
