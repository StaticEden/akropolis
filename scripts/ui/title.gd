extends Control
## Title screen. Emits new_game (boot opens creation). Continue loads the save directly.

signal new_game

const HORIZON := 0.66

var _menu: VBoxContainer
var _settings: PanelContainer
var _confirm: PanelContainer
var _bg: ColorRect
var _art: Skyline
var _error: Label


func _ready() -> void:
	SettingsPanel.apply()
	theme = UIStyle.theme()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_bg = ColorRect.new()
	_bg.set_anchors_preset(PRESET_FULL_RECT)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/ui_dusk.gdshader")
	m.set_shader_parameter("horizon", HORIZON)
	_bg.material = m
	add_child(_bg)
	_art = Skyline.new()
	add_child(_art)
	resized.connect(_fit)
	_fit()

	var left := MarginContainer.new()
	left.set_anchors_preset(PRESET_LEFT_WIDE)
	left.add_theme_constant_override("margin_left", 110)
	left.add_theme_constant_override("margin_top", 60)
	left.add_theme_constant_override("margin_bottom", 40)
	left.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(left)
	var v := UIStyle.vbox(0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	left.add_child(v)
	var t := UIStyle.label("Akropolis", 116, Color("fff1d6"), 700, true)
	t.add_theme_constant_override("shadow_offset_y", 5)
	t.add_theme_constant_override("shadow_outline_size", 14)
	t.add_theme_color_override("font_shadow_color", Color(0.05, 0.02, 0.09, 0.42))
	v.add_child(t)
	var me := MeanderRule.new()
	me.unit = 20
	me.color = Color("e8b878")
	me.fade = false
	me.custom_minimum_size = Vector2(560, 34)
	me.size_flags_horizontal = SIZE_FILL
	v.add_child(me)
	var tag := UIStyle.world_label("A thousand years of marble. One afternoon of you.", UIStyle.S_LEAD, Color("ffe6c4"), 500)
	var tg := MarginContainer.new()
	tg.add_theme_constant_override("margin_top", 10)
	tg.add_child(tag)
	v.add_child(tg)
	var gap := Control.new()
	gap.custom_minimum_size.y = 46
	v.add_child(gap)
	_menu = UIStyle.vbox(12)
	_menu.size_flags_horizontal = SIZE_SHRINK_BEGIN
	v.add_child(_menu)
	var w := 340.0
	if Game.has_save():
		var c := UIStyle.button("Continue", _continue, w)
		c.custom_minimum_size.y = 58
		c.add_theme_font_size_override("font_size", UIStyle.S_LEAD)
		_menu.add_child(c)
		var s := save_summary()
		if s != "":
			_menu.add_child(UIStyle.world_label(s, UIStyle.S_SMALL, Color("f0dcc0"), 700))
	_menu.add_child(UIStyle.button("New game", _new, w))
	_menu.add_child(UIStyle.button("Settings", func() -> void: _settings.visible = true, w))
	_menu.add_child(UIStyle.button("Quit", func() -> void: get_tree().quit(), w))
	_error = UIStyle.world_label("", UIStyle.S_BODY, UIStyle.BAD)
	_menu.add_child(_error)

	_settings = _dialog("Settings", 640)
	(_settings.get_child(0) as Control).add_child(SettingsPanel.new())
	(_settings.get_child(0) as Control).add_child(UIStyle.button("Back", func() -> void: _settings.visible = false))
	_confirm = _dialog("Start over?", 560)
	var cv := _confirm.get_child(0) as Control
	cv.add_child(UIStyle.wrap(UIStyle.label("You already have a hero. Beginning a new one replaces that save once the new hero enters the city."), 500))
	var h := UIStyle.hbox(12)
	h.alignment = BoxContainer.ALIGNMENT_END
	h.add_child(UIStyle.button("Keep my hero", func() -> void: _confirm.visible = false))
	h.add_child(UIStyle.button("New hero", func() -> void: new_game.emit()))
	cv.add_child(h)
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.24)


func _dialog(title: String, w: float) -> PanelContainer:
	var p := UIStyle.panel("window")
	p.custom_minimum_size.x = w
	var v := UIStyle.vbox(14)
	v.add_child(UIStyle.section(title))
	p.add_child(v)
	var c := CenterContainer.new()
	c.set_anchors_preset(PRESET_FULL_RECT)
	c.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(c)
	c.add_child(p)
	p.visible = false
	return p


static func save_summary() -> String:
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
		_error.text = "That save could not be read. Start a new game."


func _fit() -> void:
	(_bg.material as ShaderMaterial).set_shader_parameter("aspect", size.x / maxf(size.y, 1.0))
	_art.position = Vector2.ZERO
	_art.size = size
	_art.queue_redraw()


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		_settings.visible = false
		_confirm.visible = false


## The city on its cliff, cut out against the sun. Three depth layers, lit windows, gulls.
class Skyline extends Control:
	var _rng := RandomNumberGenerator.new()
	var _lights: Array[Vector2] = []
	var _live: Control

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		_live = Live.new()
		add_child(_live)

	func _draw() -> void:
		_rng.seed = 11
		_lights.clear()
		var w := size.x
		var h := size.y
		var hz := h * HORIZON
		var k := h / 1080.0
		# distant headland
		_ridge(PackedVector2Array([Vector2(w * 0.30, hz), Vector2(w * 0.38, hz - 26 * k), Vector2(w * 0.45, hz - 44 * k), Vector2(w * 0.52, hz - 30 * k), Vector2(w * 0.60, hz - 12 * k), Vector2(w * 0.64, hz)]), Color("a5576a", 0.75), hz)
		# cliff
		var x0 := w * 0.60
		var cl := PackedVector2Array([Vector2(x0 - 10 * k, hz + 34 * k), Vector2(x0 + 22 * k, hz - 40 * k), Vector2(x0 + 40 * k, hz - 118 * k), Vector2(x0 + 84 * k, hz - 150 * k), Vector2(x0 + 100 * k, hz - 214 * k),
			Vector2(x0 + 190 * k, hz - 232 * k), Vector2(x0 + 214 * k, hz - 300 * k), Vector2(x0 + 560 * k, hz - 306 * k), Vector2(x0 + 584 * k, hz - 236 * k), Vector2(x0 + 700 * k, hz - 214 * k), Vector2(w + 20, hz - 190 * k), Vector2(w + 20, hz + 74 * k),
			Vector2(x0 + 560 * k, hz + 66 * k), Vector2(x0 + 420 * k, hz + 74 * k), Vector2(x0 + 250 * k, hz + 56 * k), Vector2(x0 + 120 * k, hz + 52 * k)])
		_grad(cl, Color("4a2445"), Color("170f26"), hz - 306 * k, hz + 76 * k)
		# rock faces: every buttress has a side that catches the sun
		var fx := x0 + 30 * k
		while fx < w:
			var bw2 := _rng.randf_range(38, 92) * k
			var ty := hz - (100.0 if fx < x0 + 90 * k else 196.0) * k + _rng.randf_range(0, 46) * k
			var by := hz + _rng.randf_range(38, 58) * k
			var mid := fx + bw2 * _rng.randf_range(0.28, 0.5)
			draw_polygon(PackedVector2Array([Vector2(mid, ty), Vector2(mid + 8 * k, by), Vector2(fx - 6 * k, by)]), PackedColorArray([Color("93485a", 0.42), Color("5a2c4e", 0.25), Color("5a2c4e", 0.10)]))
			draw_polygon(PackedVector2Array([Vector2(mid, ty), Vector2(fx + bw2 + 10 * k, by), Vector2(mid + 8 * k, by)]), PackedColorArray([Color("120a20", 0.38), Color("120a20", 0.5), Color("120a20", 0.5)]))
			fx += bw2 * 0.82
		# strata
		for i in 26:
			var y := hz - 190 * k + i * 11 * k
			var x := x0 + 60 * k + _rng.randf() * (w - x0 - 60 * k)
			draw_line(Vector2(x, y), Vector2(x + _rng.randf_range(30, 130) * k, y + _rng.randf_range(-3, 3) * k), Color("7a3a55", 0.30), 2.0 * k)
		# lower town in two tiers
		_houses(x0 + 108 * k, w + 10, hz - 214 * k, 24, k, Color("33203f"), 34.0)
		_houses(x0 + 596 * k, w + 10, hz - 214 * k, 14, k, Color("2b1a38"), 62.0)
		_houses(x0 + 220 * k, x0 + 556 * k, hz - 296 * k, 12, k, Color("3a2446"), 30.0)
		_temple(Vector2(x0 + 392 * k, hz - 304 * k), 270 * k, 128 * k)
		_tower(x0 + 72 * k, hz - 148 * k, 34 * k, 96 * k)
		_tower(x0 + 640 * k, hz - 222 * k, 38 * k, 128 * k)
		# rim light along the cliff edge that faces the sun
		draw_polyline(cl.slice(0, 7), Color("ffb072", 0.75), 2.5 * k, true)
		# shoreline
		draw_line(Vector2(x0 - 14 * k, hz + 36 * k), Vector2(x0 + 120 * k, hz + 54 * k), Color("ffcf9a", 0.55), 2.5 * k, true)
		draw_line(Vector2(x0 + 120 * k, hz + 54 * k), Vector2(x0 + 420 * k, hz + 76 * k), Color("ffcf9a", 0.22), 2.0 * k, true)
		_live.size = size
		(_live as Live).lights = _lights
		(_live as Live).k = k

	func _grad(p: PackedVector2Array, a: Color, b: Color, y0: float, y1: float) -> void:
		var c := PackedColorArray()
		for q in p:
			c.append(a.lerp(b, clampf((q.y - y0) / (y1 - y0), 0, 1)))
		draw_polygon(p, c)

	func _ridge(p: PackedVector2Array, c: Color, _y: float) -> void:
		draw_colored_polygon(p, c)

	func _houses(x: float, x1: float, y: float, n: int, k: float, c: Color, hmax: float) -> void:
		var step := (x1 - x) / n
		for i in n:
			var bw := step * _rng.randf_range(0.85, 1.25)
			var bh := _rng.randf_range(hmax * 0.55, hmax * 1.35) * k
			var bx := x + i * step
			var r := Rect2(bx, y - bh, bw, bh + 14 * k)
			var col := c.lightened(_rng.randf() * 0.07)
			draw_rect(r, col)
			if _rng.randf() < 0.6:
				draw_colored_polygon(PackedVector2Array([Vector2(bx - 3 * k, y - bh), Vector2(bx + bw * 0.5, y - bh - 13 * k), Vector2(bx + bw + 3 * k, y - bh)]), col.lerp(Color("8a3d44"), 0.45))
			draw_line(r.position, r.position + Vector2(0, r.size.y), Color("ffab75", 0.45), 1.5 * k)
			for j in _rng.randi_range(0, 2):
				var p := Vector2(bx + bw * _rng.randf_range(0.25, 0.75), y - bh * _rng.randf_range(0.2, 0.75))
				_lights.append(p)
				draw_rect(Rect2(p, Vector2(3.5, 5.5) * k), Color("ffcf7d"))

	func _tower(x: float, y: float, w: float, h: float) -> void:
		var c := Color("2a1836")
		draw_colored_polygon(PackedVector2Array([Vector2(x - w * 0.56, y + 20), Vector2(x - w * 0.44, y - h), Vector2(x + w * 0.44, y - h), Vector2(x + w * 0.56, y + 20)]), c)
		draw_rect(Rect2(x - w * 0.6, y - h - w * 0.2, w * 1.2, w * 0.22), c.lightened(0.06))
		for i in 4:
			draw_rect(Rect2(x - w * 0.6 + i * w * 0.32, y - h - w * 0.42, w * 0.2, w * 0.24), c.lightened(0.06))
		draw_line(Vector2(x - w * 0.55, y), Vector2(x - w * 0.44, y - h), Color("ffb072", 0.8), 2.0, true)

	func _temple(b: Vector2, w: float, h: float) -> void:
		var c := Color("35203f")
		var rim := Color("ffc48c")
		var step := h * 0.055
		for i in 3:
			var ww := w * (1.12 - i * 0.04)
			draw_rect(Rect2(b.x - ww * 0.5, b.y - step * (i + 1), ww, step + 1), c.lightened(0.02 * i))
		var y0 := b.y - step * 3
		var ch := h * 0.52
		# glow of the inner fire between the columns
		draw_polygon(PackedVector2Array([Vector2(b.x - w * 0.42, y0 - ch), Vector2(b.x + w * 0.42, y0 - ch), Vector2(b.x + w * 0.42, y0), Vector2(b.x - w * 0.42, y0)]),
			PackedColorArray([Color("a8503f"), Color("a8503f"), Color("ffb765"), Color("ffb765")]))
		var n := 8
		for i in n:
			var x := b.x - w * 0.46 + w * 0.92 * i / (n - 1)
			var r := w * 0.026
			draw_colored_polygon(PackedVector2Array([Vector2(x - r * 1.05, y0), Vector2(x - r * 0.85, y0 - ch), Vector2(x + r * 0.85, y0 - ch), Vector2(x + r * 1.05, y0)]), c)
			draw_rect(Rect2(x - r * 1.5, y0 - ch, r * 3, h * 0.03), c)
			draw_line(Vector2(x - r * 0.95, y0), Vector2(x - r * 0.75, y0 - ch), Color(rim, 0.85), 1.6, true)
		var y1 := y0 - ch
		draw_rect(Rect2(b.x - w * 0.52, y1 - h * 0.13, w * 1.04, h * 0.135), c.lightened(0.04))
		for i in 17:
			draw_rect(Rect2(b.x - w * 0.5 + w * i / 17.0 + 2, y1 - h * 0.10, w * 0.022, h * 0.06), Color("1d1229"))
		var y2 := y1 - h * 0.13
		draw_colored_polygon(PackedVector2Array([Vector2(b.x - w * 0.55, y2), Vector2(b.x, y2 - h * 0.27), Vector2(b.x + w * 0.55, y2)]), c.lightened(0.05))
		draw_colored_polygon(PackedVector2Array([Vector2(b.x - w * 0.42, y2 - h * 0.025), Vector2(b.x, y2 - h * 0.215), Vector2(b.x + w * 0.42, y2 - h * 0.025)]), Color("241531"))
		draw_polyline(PackedVector2Array([Vector2(b.x - w * 0.55, y2), Vector2(b.x, y2 - h * 0.27)]), rim, 2.4, true)
		draw_line(Vector2(b.x, y2 - h * 0.27), Vector2(b.x + w * 0.55, y2), Color(rim, 0.3), 1.5, true)
		draw_circle(Vector2(b.x, y2 - h * 0.11), h * 0.045, Color("e0a05c"), true, -1.0, true)


	class Live extends Control:
		var lights: Array[Vector2] = []
		var k := 1.0
		var _t := 0.0

		func _init() -> void:
			mouse_filter = MOUSE_FILTER_IGNORE

		func _process(dt: float) -> void:
			_t += dt
			queue_redraw()

		func _draw() -> void:
			for i in lights.size():
				var a := 0.12 + 0.10 * sin(_t * (1.3 + (i % 5) * 0.4) + i * 2.1)
				for r: float in [11.0, 7.5, 4.5]:
					draw_circle(lights[i] + Vector2(1.7, 2.7) * k, r * k, Color(1, 0.72, 0.38, a * 0.45), true, -1.0, true)
			for i in 6: # gulls
				var sp := 13.0 + i * 3.0
				var x := fposmod(_t * sp + i * 311.0, size.x * 0.75) + size.x * 0.28
				var y := size.y * (0.20 + 0.035 * i) + sin(_t * 0.5 + i * 1.7) * 14 * k
				var f := sin(_t * (4.0 + i * 0.3) + i) * 5 * k
				var s := (9.0 + i % 3 * 3.0) * k
				draw_polyline(PackedVector2Array([Vector2(x - s, y - f), Vector2(x - s * 0.4, y - 3 * k), Vector2(x, y), Vector2(x + s * 0.4, y - 3 * k), Vector2(x + s, y - f)]), Color("2a1836", 0.85), 2.2 * k, true)
			for i in 26: # drifting embers
				var px := fposmod(i * 97.3 + _t * (6.0 + i % 4 * 3.0), size.x)
				var py := size.y - fposmod(i * 61.7 + _t * (9.0 + i % 5 * 4.0), size.y * 0.8)
				draw_circle(Vector2(px, py), (1.2 + i % 3 * 0.6) * k, Color(1, 0.8, 0.5, 0.35 + 0.25 * sin(_t * 2 + i)), true, -1.0, true)
