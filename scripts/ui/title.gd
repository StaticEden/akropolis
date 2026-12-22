extends Control
## Title screen with an opening: quick cuts of the heroes, then the line-up on the cliff and the logo slam.
## Any key or click skips the opening. Emits new_game (boot opens creation). Continue loads the save directly.

signal new_game

const HORIZON := 0.66
## race, class, hair, hair colour, eyes, skin index, accent, build, gear set, pose in the line-up, expression in the cut
const CAST := [
	["fennari", "dancer", 4, "ff86c0", "4fd6e8", 0, "ffd76a", 0.15, "hype", "dance_1", "happy"],
	["akropolitan", "wizard", 12, "e9e4ff", "a06bff", 3, "ffd76a", 0.3, "shadow", "cast_loop", "smug"],
	["akropolitan", "samurai", 3, "20222f", "ff5a4a", 0, "ffd76a", 0.35, "ronin", "combat_idle", "focused"],
	["marmoreal", "magical", 2, "ffb3d4", "4fc3f7", 0, "ffcf5a", 0.05, "intern", "idle", "happy"],
	["cindral", "grill", 9, "ff7a2c", "ffd24d", 1, "ff7a2c", 1.0, "grill", "combat_idle", "angry"],
	["fennari", "crackhead", 6, "9be15d", "e8ff6a", 2, "ffffff", 0.2, "tweaker", "twitch_idle", "surprised"]]
const CUT := 0.46
static var opened := false ## the opening plays once per launch

var _menu: VBoxContainer
var _settings: PanelContainer
var _confirm: PanelContainer
var _bg: ColorRect
var _art: Skyline
var _error: Label
var _logo: Logo
var _heroes: HeroStage
var _left: MarginContainer
var _burst: ColorRect
var _over: Control
var _op := -1.0 ## opening clock, < 0 = over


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
	_burst = ColorRect.new()
	_burst.set_anchors_preset(PRESET_FULL_RECT)
	_burst.mouse_filter = MOUSE_FILTER_IGNORE
	var bm := ShaderMaterial.new()
	bm.shader = load("res://shaders/ui_speedlines.gdshader")
	bm.set_shader_parameter("amount", 0.42)
	bm.set_shader_parameter("speed", 2.4)
	_burst.material = bm
	_burst.visible = false
	add_child(_burst)
	_heroes = HeroStage.new()
	add_child(_heroes)
	add_child(Petals.new())
	resized.connect(_fit)
	_fit()

	_left = MarginContainer.new()
	_left.set_anchors_preset(PRESET_LEFT_WIDE)
	_left.add_theme_constant_override("margin_left", 96)
	_left.add_theme_constant_override("margin_top", 330)
	_left.add_theme_constant_override("margin_bottom", 40)
	_left.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_left)
	var v := UIStyle.vbox(0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	_left.add_child(v)
	_logo = Logo.new()
	add_child(_logo)
	_menu = UIStyle.vbox(12)
	_menu.size_flags_horizontal = SIZE_SHRINK_BEGIN
	v.add_child(_menu)
	var w := 380.0
	if Game.has_save():
		var c := UIStyle.button("Continue", _continue, w)
		c.custom_minimum_size.y = 72
		c.add_theme_font_size_override("font_size", 32)
		c.add_theme_stylebox_override("normal", UIStyle._btn(Color("ff6f68"), Color("ef4a5c"), UIStyle.PAPER, 3.0))
		_menu.add_child(c)
		var s := save_summary()
		if s != "":
			_menu.add_child(UIStyle.world_label(s, UIStyle.S_SMALL, Color("fff0d4"), 700))
	for b: Array in [["New game", _new], ["Settings", func() -> void: _settings.visible = true], ["Quit", func() -> void: get_tree().quit()]]:
		var bt := UIStyle.button(b[0], b[1], w)
		bt.custom_minimum_size.y = 56
		bt.add_theme_font_size_override("font_size", 25)
		_menu.add_child(bt)
	_error = UIStyle.world_label("", UIStyle.S_BODY, UIStyle.BAD)
	_menu.add_child(_error)
	_over = Control.new()
	_over.set_anchors_preset(PRESET_FULL_RECT)
	_over.mouse_filter = MOUSE_FILTER_IGNORE
	_over.draw.connect(_draw_over)
	add_child(_over)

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
	if opened:
		_finish_opening(false)
	else:
		opened = true
		_op = 0.0
		_left.visible = false
		_logo.visible = false
		_burst.visible = true


## Opening: one cut per hero, white flash, then the finished picture.
func _process(dt: float) -> void:
	if _op < 0.0:
		return
	_op += minf(dt, 0.05)
	var i := int(_op / CUT)
	if i >= CAST.size():
		_finish_opening(true)
		return
	var k := fmod(_op, CUT)
	var col: Color = DB.CLASSES[CAST[i][1]].color
	var m := _burst.material as ShaderMaterial
	m.set_shader_parameter("time", _op)
	m.set_shader_parameter("aspect", size.x / maxf(size.y, 1.0))
	m.set_shader_parameter("color_a", col.lightened(0.1))
	m.set_shader_parameter("color_b", Color.from_hsv(fposmod(col.h + 0.07, 1.0), minf(1.0, col.s + 0.1), col.v * 0.42))
	_heroes.close_up(i, k / CUT)
	_over.queue_redraw()


func _finish_opening(slam: bool) -> void:
	_op = -1.0
	_burst.visible = false
	_left.visible = true
	_logo.visible = true
	_heroes.line_up(slam)
	_over.queue_redraw()
	if not slam:
		_logo.k = 1.0
		return
	_logo.slam()
	_flash = 1.0
	create_tween().tween_method(func(x: float) -> void: _flash = x; _over.queue_redraw(), 1.0, 0.0, 0.5)
	_left.modulate.a = 0.0
	var t := create_tween()
	t.tween_interval(0.45)
	t.tween_property(_left, "modulate:a", 1.0, 0.25)
	UIStyle.sfx("ui_title")


var _flash := 0.0


func _draw_over() -> void:
	var w := size.x
	var h := size.y
	if _flash > 0.0:
		_over.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash))
	if _op < 0.0:
		return
	var i := int(_op / CUT)
	if i >= CAST.size():
		return
	var k := fmod(_op, CUT) / CUT
	var cls: Dictionary = DB.CLASSES[CAST[i][1]]
	var col: Color = cls.color
	var side := 1.0 if i % 2 == 0 else -1.0
	# letterbox wedges that tilt with every cut
	_over.draw_colored_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, h * (0.13 - 0.05 * side)), Vector2(0, h * (0.13 + 0.05 * side))]), UIStyle.INK)
	_over.draw_colored_polygon(PackedVector2Array([Vector2(0, h), Vector2(w, h), Vector2(w, h * (0.87 - 0.05 * side)), Vector2(0, h * (0.87 + 0.05 * side))]), UIStyle.INK)
	var f := UIStyle.font(800, true)
	var nm := String(cls.get("short", cls.name))
	var fs := 128
	while f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w * 0.52:
		fs -= 4
	var tw := f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var ein := Banner._out(k / 0.35)
	var x := (w * 0.94 - tw + (1.0 - ein) * 400.0 - k * 30.0) if side > 0 else (w * 0.06 - (1.0 - ein) * 400.0 + k * 30.0)
	_over.draw_set_transform(Vector2(x, h * 0.80), -0.055 * side)
	Cinema._big(_over, f, Vector2.ZERO, nm, fs, UIStyle.PAPER, col)
	_over.draw_set_transform(Vector2.ZERO)
	if k < 0.12:
		_over.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.8 * (1.0 - k / 0.12)))


func _input(e: InputEvent) -> void:
	if _op >= 0.0 and (e is InputEventKey or e is InputEventMouseButton) and e.is_pressed():
		_finish_opening(true)
		get_viewport().set_input_as_handled()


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
	if _heroes:
		_heroes.size = size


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


## The cast in one transparent 3D picture over the painted backdrop.
class HeroStage extends SubViewportContainer:
	var _vp: SubViewport
	var _cam: Camera3D
	var _m: Array[CharacterModel] = []
	var _line := false
	var _rise := 1.0
	var _t := 0.0

	func _init() -> void:
		stretch = true
		mouse_filter = MOUSE_FILTER_IGNORE
		_vp = SubViewport.new()
		_vp.own_world_3d = true
		_vp.transparent_bg = true
		_vp.msaa_3d = Viewport.MSAA_4X
		_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(_vp)
		var env := Environment.new()
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color(0, 0, 0, 0)
		env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		var we := WorldEnvironment.new()
		we.environment = env
		_vp.add_child(we)
		# low sun from behind left, warm fill from the front
		for l: Array in [[Vector3(-22, 40, 0), Color("ffd9b0"), 1.25, true], [Vector3(-10, -140, 0), Color("ff8a5c"), 1.3, false]]:
			var d := DirectionalLight3D.new()
			d.rotation_degrees = l[0]
			d.light_color = l[1]
			d.light_energy = l[2]
			d.shadow_enabled = l[3]
			d.directional_shadow_max_distance = 14
			_vp.add_child(d)
		_cam = Camera3D.new()
		_vp.add_child(_cam)

	func _ready() -> void:
		for c: Array in CAST:
			var m := CharacterModel.new()
			_vp.add_child(m)
			_m.append(m)
			m.setup({"race": c[0], "hair": c[2], "hair_color": Color(c[3]), "eye_color": Color(c[4]), "skin": Color(String(DB.RACES[c[0]].skin[c[5]])), "accent": Color(c[6]), "build": c[7], "height": 1.0, "eye_style": 1 if c[1] in ["dancer", "magical"] else 0})
			var eq := {}
			for s in ["head", "body", "hands", "legs", "feet"]:
				if s == "head" and c[1] == "samurai": # the face is the point
					continue
				var it: Dictionary = DB.ITEMS.get("%s_%s" % [c[8], s], {})
				if not it.is_empty():
					eq[s] = it
			eq["weapon"] = DB.ITEMS.get(DB.WEAPON_TIERS[c[1]][2], {})
			m.set_equipment(eq)

	func close_up(i: int, k: float) -> void:
		var c: Array = CAST[i]
		for j in _m.size():
			_m[j].visible = j == i
		var m := _m[i]
		m.position = Vector3.ZERO
		var side := 1.0 if i % 2 == 0 else -1.0
		m.rotation.y = 0.30 * side
		if m.current != "combat_idle":
			m.play("combat_idle")
		if m.has_method("set_face"):
			m.call("set_face", c[10])
		_cam.fov = 26
		var y := 1.50 + 0.04 * k
		_cam.look_at_from_position(Vector3(0, y, 1.75 - 0.18 * k), Vector3(0, y, 0))
		_cam.h_offset = 0.24 * side + 0.05 * k * side

	func line_up(rise: bool) -> void:
		_line = true
		_rise = 0.0 if rise else 1.0
		const X := [-0.02, 0.36, 0.80, 1.22, 1.62, 1.98]
		const Z := [0.10, -0.42, 0.30, -0.30, 0.02, -0.55]
		for j in _m.size():
			var m := _m[j]
			m.visible = true
			m.position = Vector3(X[j], 0, Z[j])
			m.rotation.y = -0.16 - 0.05 * j
			m.play(CAST[j][9])
			if m.has_method("set_face"):
				m.call("set_face", CAST[j][10] if CAST[j][1] != "grill" else "smug")
		_cam.fov = 24
		_cam.h_offset = 0.0
		_process(0.0)

	func _process(dt: float) -> void:
		if not _line:
			return
		_t += dt
		_rise = minf(1.0, _rise + dt * 1.6)
		var e := 1.0 - pow(1.0 - _rise, 3.0)
		var y := 1.50 + (1.0 - e) * 1.0 + sin(_t * 0.5) * 0.012
		_cam.look_at_from_position(Vector3(0, y, 5.4), Vector3(0, y, 0))


## The logo: brush slash, coral echo, ink outline, cream-to-gold letters and a glint that passes now and then.
class Logo extends Control:
	var k := 1.0:
		set(v):
			k = v
			queue_redraw()
	var _fill: Control
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		position = Vector2(70, 110)
		size = Vector2(980, 260)
		pivot_offset = Vector2(400, 130)
		rotation = -0.045
		_fill = Control.new()
		_fill.mouse_filter = MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/ui_bandfill.gdshader")
		m.set_shader_parameter("split", 118.0)
		_fill.material = m
		_fill.draw.connect(func() -> void: _fill.draw_string(UIStyle.font(800, true), Vector2(30, 152), "Akropolis", HORIZONTAL_ALIGNMENT_LEFT, -1, 168, Color.WHITE))
		add_child(_fill)

	func slam() -> void:
		k = 0.0
		scale = Vector2(2.2, 2.2)
		modulate.a = 0.0
		var t := create_tween().set_parallel()
		t.tween_property(self, "scale", Vector2.ONE, 0.30).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
		t.tween_property(self, "modulate:a", 1.0, 0.18)
		t.tween_property(self, "k", 1.0, 0.35).set_delay(0.28).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

	func _process(dt: float) -> void:
		_t += dt
		(_fill.material as ShaderMaterial).set_shader_parameter("shine", fmod(_t, 5.0) * 1100.0 - 300.0)

	func _draw() -> void:
		var f := UIStyle.font(800, true)
		draw_texture_rect(preload("res://assets/ui/brush.png"), Rect2(-60, 26, 1000 * k, 190), false, Color(UIStyle.CORAL, 0.92))
		draw_string_outline(f, Vector2(37, 162), "Akropolis", HORIZONTAL_ALIGNMENT_LEFT, -1, 168, 34, UIStyle.INK)
		draw_string_outline(f, Vector2(30, 152), "Akropolis", HORIZONTAL_ALIGNMENT_LEFT, -1, 168, 34, UIStyle.INK)
		draw_string(f, Vector2(37, 161), "Akropolis", HORIZONTAL_ALIGNMENT_LEFT, -1, 168, Color("c22c50"))
		# ribbon with the tag line
		var g := UIStyle.font(700, true)
		var tx := "A thousand years of marble. One afternoon of you."
		var w := g.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		var r := Rect2(92, 196, (w + 60) * k, 42)
		draw_polyline(LacquerBox.closed(LacquerBox.slab(r, 14)), UIStyle.INK, 6.0, true)
		draw_colored_polygon(LacquerBox.slab(r, 14), UIStyle.LACQUER)
		if k > 0.95:
			draw_string(g, Vector2(122, 225), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UIStyle.BRONZE_HI)


## Blossom petals crossing the picture.
class Petals extends Control:
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _process(dt: float) -> void:
		_t += dt
		queue_redraw()

	func _draw() -> void:
		for i in 34:
			var s := 0.6 + fmod(i * 0.377, 1.0)
			var u := fmod(_t * (0.035 + 0.03 * s) + i * 0.618, 1.0)
			var p := Vector2(size.x * (1.1 - u * 1.25), size.y * (fmod(i * 0.271, 1.0) * 0.9 + u * 0.35) + sin(_t * 1.3 + i) * 26.0)
			var a := _t * (0.8 + s) + i
			var l := 13.0 * s
			var w := 6.5 * s * (0.35 + 0.65 * absf(sin(a * 1.7)))
			draw_set_transform(p, a * 0.6)
			draw_colored_polygon(PackedVector2Array([Vector2(-l, 0), Vector2(-l * 0.4, -w), Vector2(l * 0.5, -w * 0.9), Vector2(l, -w * 0.25), Vector2(l * 0.72, 0), Vector2(l, w * 0.25), Vector2(l * 0.5, w * 0.9), Vector2(-l * 0.4, w)]), Color("ffc2d4") if i % 3 else Color("ff9dbb"))
		draw_set_transform(Vector2.ZERO)
