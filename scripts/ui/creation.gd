extends Node3D
## Character creation: lineage and calling on the left, looks on the right, live model on a marble stage.
## Calls Game.start_new(dict) when finished; emits back to return to the title.

signal back

const HAIR := ["1c1822", "3a2a20", "6b4226", "a5622c", "d9a441", "f2dfae", "e9ecf7", "9aa0b4", "8c2f2a", "e2402f", "ff7a2c", "ffc93c", "7ed957", "2fa88f", "3fb6e8", "2f62d9", "7a4fe0", "c455d8", "ff8fc0", "ffc4d8"]
const EYES := ["6b4326", "b07a2c", "e0b030", "ff7a3c", "e8404a", "ff6fae", "b45ae8", "7a6bff", "3f8fe8", "4fd6e8", "3fbf8a", "8fd64a"]
const ACCENT := ["e0b040", "fff0dc", "d8323c", "ff7a2c", "3fb68c", "3f8fe8", "8a5ae0", "ff7fb8", "7ad0f0", "4a4458"]
const HAIR_NAMES := ["Short Notice", "Long Story", "High Ground", "Double Trouble", "Clean Cut", "Final Form", "Slow Braid", "Half Decided", "Cloud Puffs", "Left Unsaid", "Needlework", "Undertow"]
const FACES := [["neutral", "Calm"], ["happy", "Happy"], ["smug", "Smug"], ["angry", "Angry"], ["surprised", "Shocked"], ["sad", "Sad"]]
const NAMES := ["Lykaste", "Theon", "Pyrrhos", "Melitta", "Drakon", "Kallias", "Ianthe", "Phaidra", "Orestis", "Zosime", "Nikandros", "Xanthe", "Timaios", "Eudokia", "Gorgias", "Philomena"]

var look := {"name": "", "race": "akropolitan", "cls": "vagabond", "build": 0.3, "height": 1.0, "hair": 1, "eye_style": 0,
	"skin": Color("d9a176"), "hair_color": Color("3a2a20"), "eye_color": Color("5a8f6a"), "accent": Color("b8893c")}

var _ui: Control
var _stage: MarbleStage
var _race_btns := {}
var _cls_btns := {}
var _race_desc: Label
var _cls_desc: Label
var _cls_res: Label
var _cls_name: Label
var _hair_btns: Array[HairCell] = []
var _eye_btns: Array[Button] = []
var _face_btns := {}
var _face := "neutral"
var _again := 0.0
var _skin_row: SwatchRow
var _hair_lbl: Label
var _name: LineEdit
var _go: Button
var _warn: Label
var _outfit := 0 ## 0 starter gear, 1 what level 10 looks like, 2 plain
var _outfit_btns: Array[Button] = []
var _dirty := 0.0
var _yaw := 0.0
var _zoom := 0.0
var _zoom_to := 0.0
var _drag := false
var _build_s: HSlider
var _height_s: HSlider


func _ready() -> void:
	SettingsPanel.apply()
	_stage = MarbleStage.new()
	add_child(_stage)
	var layer := CanvasLayer.new()
	add_child(layer)
	_ui = Control.new()
	_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ui.theme = UIStyle.theme()
	_ui.mouse_filter = Control.MOUSE_FILTER_STOP
	_ui.gui_input.connect(_on_stage_input)
	layer.add_child(_ui)
	_build_left()
	_build_right()
	_build_bottom()
	layer.add_child(UITip.new())
	_pick_race(look.race)
	_pick_class(look.cls)
	_mark()
	_apply()
	_camera(1.0)


# ---------------------------------------------------------------- layout

func _side(preset: Control.LayoutPreset, w: float) -> VBoxContainer:
	var p := UIStyle.panel("window")
	var b := p.get_theme_stylebox("panel") as LacquerBox
	b.set_margins(24, 18)
	b.top.a = 0.93
	b.bottom.a = 0.93
	p.custom_minimum_size.x = w
	_ui.add_child(p)
	p.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, 20)
	p.grow_horizontal = Control.GROW_DIRECTION_END if preset == Control.PRESET_LEFT_WIDE else Control.GROW_DIRECTION_BEGIN
	var v := UIStyle.vbox(8)
	p.add_child(v)
	return v


func _build_left() -> void:
	var v := _side(Control.PRESET_LEFT_WIDE, 480)
	v.add_child(UIStyle.section("Lineage"))
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	for r in DB.RACES:
		var d: Dictionary = DB.RACES[r]
		var b := RowButton.new(false, _pick_race.bind(r), Vector2(14, 6))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var t := UIStyle.vbox(-1)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.add_child(UIStyle.ellipsis(UIStyle.label(d.name, UIStyle.S_LEAD - 1, UIStyle.IVORY, 700)))
		t.add_child(UIStyle.ellipsis(UIStyle.label(d.bonus_text, UIStyle.S_TINY, UIStyle.TEAL, 700)))
		b.row.add_child(t)
		_race_btns[r] = b
		g.add_child(b)
	_race_desc = UIStyle.wrap(UIStyle.label("", UIStyle.S_SMALL + 1, UIStyle.MUTED), 430)
	_race_desc.custom_minimum_size.y = 58
	v.add_child(_race_desc)
	v.add_child(UIStyle.section("Calling"))
	var cg := GridContainer.new()
	cg.columns = 2
	cg.add_theme_constant_override("h_separation", 4)
	cg.add_theme_constant_override("v_separation", 8)
	v.add_child(cg)
	for c in DB.CLASSES:
		if not DB.CLASSES[c].get("starter", false):
			continue
		var card := ClassCard.new(DB.CLASSES[c], _pick_class.bind(c))
		_cls_btns[c] = card
		cg.add_child(card)
	_cls_name = UIStyle.wrap(UIStyle.label("", 27, UIStyle.PAPER, 800, true), 450)
	v.add_child(_cls_name)
	_cls_res = UIStyle.wrap(UIStyle.label("", UIStyle.S_SMALL, UIStyle.TEAL, 700), 450)
	v.add_child(_cls_res)
	_cls_desc = UIStyle.wrap(UIStyle.label("", UIStyle.S_SMALL, UIStyle.IVORY), 450)
	_cls_desc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_cls_desc.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	v.add_child(_cls_desc)
	v.add_child(UIStyle.wrap(UIStyle.label("You can learn every other class later. Same hero, many careers.", UIStyle.S_TINY, UIStyle.MUTED, 700), 450))


func _build_right() -> void:
	var v := _side(Control.PRESET_RIGHT_WIDE, 410)
	v.add_theme_constant_override("separation", 7)
	v.add_child(UIStyle.section("Appearance"))
	_build_s = _slider(v, "Build", "Lean", "Broad", 0.0, 1.0, look.build, func(x: float) -> void: look.build = x; _touch())
	_height_s = _slider(v, "Height", "Short", "Tall", 0.92, 1.08, look.height, func(x: float) -> void: look.height = x; _touch())
	var h := UIStyle.hbox(8)
	h.add_child(UIStyle.label("Hair", UIStyle.S_BODY, UIStyle.IVORY, 700))
	h.add_child(UIStyle.spacer())
	_hair_lbl = UIStyle.label("", UIStyle.S_SMALL, UIStyle.BRONZE_HI, 700, true)
	h.add_child(_hair_lbl)
	v.add_child(h)
	var g := GridContainer.new()
	g.columns = 6
	g.add_theme_constant_override("h_separation", 6)
	g.add_theme_constant_override("v_separation", 6)
	v.add_child(g)
	for i in 12:
		var c := HairCell.new(i + 1, func() -> void: _set_hair(i + 1))
		_hair_btns.append(c)
		g.add_child(c)
	_swatches(v, "Hair colour", HAIR, "hair_color")
	_skin_row = _swatches(v, "Skin", [], "skin")
	var eh := UIStyle.hbox(4)
	eh.add_child(UIStyle.label("Eyes", UIStyle.S_BODY, UIStyle.IVORY, 700))
	eh.add_child(UIStyle.spacer())
	for i in 2:
		var b := _small(["Sharp", "Round"][i], func() -> void: _set_eye(i))
		_eye_btns.append(b)
		eh.add_child(b)
	v.add_child(eh)
	_swatches(v, "", EYES, "eye_color")
	_swatches(v, "Accent", ACCENT, "accent")
	v.add_child(UIStyle.label("Try an expression", UIStyle.S_BODY, UIStyle.IVORY, 700))
	var fg := GridContainer.new()
	fg.columns = 3
	fg.add_theme_constant_override("h_separation", 0)
	fg.add_theme_constant_override("v_separation", 6)
	for f: Array in FACES:
		var b := _small(f[1], func() -> void: _set_face(f[0], true))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_face_btns[f[0]] = b
		fg.add_child(b)
	v.add_child(fg)
	v.add_child(UIStyle.spacer())
	v.add_child(UIStyle.label("Preview outfit", UIStyle.S_BODY, UIStyle.IVORY, 700))
	var o := UIStyle.hbox(0)
	for i in 3:
		var b := _small(["Starter", "Later on", "Plain"][i], func() -> void: _set_outfit(i))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_outfit_btns.append(b)
		o.add_child(b)
	v.add_child(o)
	_outfit_btns[0].set_pressed_no_signal(true)
	v.add_child(UIStyle.button("Surprise me", _randomise))


func _small(t: String, cb: Callable) -> Button:
	var b := UIStyle.button(t, cb)
	b.toggle_mode = true
	b.custom_minimum_size = Vector2(0, 38)
	b.add_theme_font_size_override("font_size", 17)
	for k in ["normal", "hover", "pressed", "hover_pressed"]:
		var src := UIStyle.theme().get_stylebox(k, "Button") as LacquerBox
		var sb := UIStyle._btn(src.top, src.bottom, src.line, src.line_width)
		sb.skew = 9.0
		sb.set_margins(18, 4)
		b.add_theme_stylebox_override(k, sb)
	return b


func _build_bottom() -> void:
	var box := UIStyle.vbox(8)
	_ui.add_child(box)
	var row := UIStyle.panel("window")
	(row.get_theme_stylebox("panel") as LacquerBox).set_margins(20, 14)
	box.add_child(row)
	var h := UIStyle.hbox(10)
	row.add_child(h)
	h.add_child(UIStyle.button("Back", func() -> void: back.emit()))
	_name = LineEdit.new()
	_name.placeholder_text = "Name your hero"
	_name.max_length = 20
	_name.custom_minimum_size = Vector2(230, 46)
	_name.text_changed.connect(func(_t: String) -> void: _check())
	_name.text_submitted.connect(func(_t: String) -> void: _finish())
	h.add_child(_name)
	h.add_child(Dice.new(func() -> void: _name.text = NAMES.pick_random(); _check()))
	_go = UIStyle.button("Enter Akropolis", _finish, 200)
	h.add_child(_go)
	_warn = UIStyle.world_label("", UIStyle.S_SMALL, UIStyle.BAD)
	_warn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_warn)
	box.move_child(_warn, 0)
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 20)
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	box.position.x += 45 # the left panel is wider than the right one
	_check()


func _slider(v: Control, text: String, a: String, b: String, lo: float, hi: float, val: float, cb: Callable) -> HSlider:
	var r := UIStyle.hbox(8)
	var tl := UIStyle.label(text, UIStyle.S_BODY, UIStyle.IVORY, 700)
	tl.custom_minimum_size.x = 70
	r.add_child(tl)
	r.add_child(UIStyle.label(a, UIStyle.S_TINY, UIStyle.MUTED))
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = 0.005
	s.value = val
	s.focus_mode = Control.FOCUS_NONE
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.custom_minimum_size.y = 26
	s.value_changed.connect(cb)
	r.add_child(s)
	r.add_child(UIStyle.label(b, UIStyle.S_TINY, UIStyle.MUTED))
	v.add_child(r)
	return s


func _swatches(v: Control, text: String, cols: Array, key: String) -> SwatchRow:
	if text != "":
		v.add_child(UIStyle.label(text, UIStyle.S_BODY, UIStyle.IVORY, 700))
	var s := SwatchRow.new(func(c: Color) -> void: look[key] = c; _touch())
	s.set_colors(cols, look[key])
	s.set_meta("key", key)
	v.add_child(s)
	return s


# ---------------------------------------------------------------- state

func _pick_race(r: String) -> void:
	look.race = r
	for k in _race_btns:
		(_race_btns[k] as RowButton).selected = k == r
	_race_desc.text = DB.RACES[r].desc
	var cols: Array = DB.RACES[r].skin
	look.skin = Color(String(cols[mini(1, cols.size() - 1)]))
	_skin_row.set_colors(cols, look.skin)
	_touch()


func _pick_class(c: String) -> void:
	look.cls = c
	for k in _cls_btns:
		(_cls_btns[k] as ClassCard).select(k == c)
	var d: Dictionary = DB.CLASSES[c]
	_cls_name.text = d.name
	_cls_name.add_theme_font_size_override("font_size", 27 if String(d.name).length() < 24 else 22)
	_cls_name.add_theme_color_override("font_color", (d.color as Color).lightened(0.3))
	_stage.burst(d.color)
	_set_face(ClassesWindow.FACE.get(c, "neutral"), false)
	_again = 0.0
	_cls_desc.text = d.desc
	_cls_res.text = d.role
	_cls_res.add_theme_color_override("font_color", (d.color as Color).lightened(0.2))
	_touch()


func _set_outfit(i: int) -> void:
	_outfit = i
	for j in _outfit_btns.size():
		_outfit_btns[j].set_pressed_no_signal(j == i)
	_touch()


func _set_hair(n: int) -> void:
	look.hair = n
	_mark()
	if _outfit == 0 and look.cls == "wizard":
		_set_outfit(2) # the hat would hide the choice
	_touch()


func _set_eye(i: int) -> void:
	look.eye_style = i
	_mark()
	_zoom_to = maxf(_zoom_to, 0.9)
	_touch()


func _set_face(f: String, zoom: bool) -> void:
	_face = f
	for k in _face_btns:
		(_face_btns[k] as Button).set_pressed_no_signal(k == f)
	if zoom:
		_zoom_to = 1.0
	if _stage.model and _stage.model.has_method("set_face"):
		_stage.model.call("set_face", f)


func _mark() -> void:
	_hair_lbl.text = HAIR_NAMES[int(look.hair) - 1]
	for c in _hair_btns:
		c.on = c.n == int(look.hair)
		c.queue_redraw()
	for i in _eye_btns.size():
		_eye_btns[i].set_pressed_no_signal(i == int(look.eye_style))


func _randomise() -> void:
	_pick_race(DB.RACES.keys().pick_random())
	look.build = randf()
	look.height = randf_range(0.92, 1.08)
	_build_s.set_value_no_signal(look.build)
	_height_s.set_value_no_signal(look.height)
	look.hair = randi_range(1, 12)
	look.eye_style = randi() % 2
	_mark()
	for s in _ui.find_children("*", "", true, false):
		if s is SwatchRow:
			var key: String = s.get_meta("key")
			look[key] = s.colors.pick_random()
			s.select(look[key])
	_set_face((FACES.pick_random() as Array)[0], false)
	_touch()


func _touch() -> void:
	_dirty = maxf(_dirty, 0.07) if _dirty > 0.0 else 0.07


## Gear shown on the stage: DB items merged by slot.
func outfit_items() -> Dictionary:
	var out := {}
	if _outfit == 2:
		return out
	var cls: String = look.cls
	if _outfit == 1:
		if cls == "vagabond":
			cls = "samurai"
		else:
			var sets: Dictionary = Game.CLASS_SET
			for s in ["head", "body", "hands", "legs", "feet"]:
				var it: Dictionary = DB.ITEMS.get("%s_%s_e" % [sets.get(cls, ""), s], {})
				if not it.is_empty():
					out[s] = it
			out["weapon"] = DB.ITEMS.get(DB.WEAPON_TIERS[cls][3], {})
			return out
	var gear: Dictionary = DB.CLASSES[cls].start_gear
	for s in gear:
		out[s] = DB.ITEMS.get(gear[s], {})
	return out


func _apply() -> void:
	_dirty = 0.0
	_stage.model.setup(look)
	_stage.model.set_equipment(outfit_items())
	_stage.model.play(ClassesWindow.best_pose(_stage.model, look.cls))
	_set_face(_face, false)


func _valid(n: String) -> String:
	n = n.strip_edges()
	if n.length() < 2:
		return "Heroes need a name of at least two letters."
	var re := RegEx.create_from_string("^[\\p{L}][\\p{L} '\\-]*$")
	return "" if re.search(n) else "Letters, spaces, hyphens and apostrophes only."


func _check() -> void:
	var t := _name.text.strip_edges()
	var why := _valid(t)
	_go.disabled = why != ""
	_warn.text = why if t.length() >= 2 else ""


func _finish() -> void:
	if _valid(_name.text) != "":
		_check()
		return
	look.name = _name.text.strip_edges()
	_go.disabled = true
	Game.start_new(look.duplicate())


# ---------------------------------------------------------------- stage

func _process(dt: float) -> void:
	if _dirty > 0.0:
		_dirty -= dt
		if _dirty <= 0.0:
			_apply()
	# one-shot signature moves are struck again after a pause
	var m := _stage.model
	if m and m.player_anim and not m.player_anim.is_playing():
		m.play("combat_idle", 1.0, 0.35)
	if m and m.current == "combat_idle" and ClassesWindow.best_pose(m, look.cls) != "combat_idle":
		_again += dt
		if _again > 2.6:
			_again = 0.0
			m.play(ClassesWindow.best_pose(m, look.cls))
	_zoom = lerpf(_zoom, _zoom_to, 1.0 - exp(-9.0 * dt))
	_stage.pivot.rotation.y = lerp_angle(_stage.pivot.rotation.y, _yaw, 1.0 - exp(-14.0 * dt))
	_camera(0.0)


func _camera(_snap: float) -> void:
	var h: float = look.height
	var y := lerpf(0.95, 1.58, _zoom) * lerpf(1.0, h, _zoom)
	var d := lerpf(5.6, 1.75, _zoom)
	_stage.camera.look_at_from_position(Vector3(0, y + lerpf(0.35, 0.05, _zoom), d), Vector3(0, y, 0))
	# keep the figure centred between the two panels, which differ in width
	_stage.camera.h_offset = -lerpf(0.09, 0.03, _zoom)


func _on_stage_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_drag = e.pressed
			if e.pressed:
				_name.release_focus()
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_to = minf(1.0, _zoom_to + 0.16)
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_to = maxf(0.0, _zoom_to - 0.16)
	elif e is InputEventMouseMotion and _drag:
		_yaw += e.relative.x * 0.01


class SwatchRow extends Control:
	const PER := 10
	var colors: Array[Color] = []
	var sel := 0
	var _cb: Callable
	var _hover := -1

	func _init(cb: Callable) -> void:
		_cb = cb
		custom_minimum_size = Vector2(340, 32)
		mouse_exited.connect(func() -> void: _hover = -1; queue_redraw())

	func set_colors(c: Array, cur: Color) -> void:
		colors.clear()
		for x in c:
			colors.append(x if x is Color else Color(String(x)))
		custom_minimum_size.y = 31.0 * ceilf(colors.size() / float(_per()))
		select(cur)

	func _per() -> int:
		return 12 if colors.size() == 12 else PER

	func select(c: Color) -> void:
		sel = -1
		for i in colors.size():
			if colors[i].is_equal_approx(c):
				sel = i
		queue_redraw()

	func _w() -> float:
		return minf(38.0, size.x / _per())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouse:
			var cx := int(e.position.x / _w())
			var i := cx + int(e.position.y / 31.0) * _per()
			i = i if cx < _per() and i >= 0 and i < colors.size() else -1
			if i != _hover:
				_hover = i
				queue_redraw()
			if i >= 0 and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				sel = i
				queue_redraw()
				UIStyle.sfx("ui_click")
				_cb.call(colors[i])

	func _draw() -> void:
		var w := _w()
		for i in colors.size():
			var r := Rect2(i % _per() * w + 2, i / _per() * 31 + 2, w - 4, 26)
			var pts := LacquerBox.slab(r, 6)
			draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 5.0, true)
			draw_colored_polygon(pts, colors[i])
			draw_colored_polygon(LacquerBox.below(pts, r.position.y + 17), colors[i].darkened(0.16))
			if i == sel or i == _hover:
				draw_polyline(LacquerBox.closed(pts), UIStyle.PAPER if i == sel else UIStyle.BRONZE_HI, 3.5 if i == sel else 2.0, true)


class HairCell extends Control:
	var n := 1
	var on := false
	var _h := false
	var _cb: Callable

	func _init(i: int, cb: Callable) -> void:
		n = i
		_cb = cb
		custom_minimum_size = Vector2(54, 50)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; queue_redraw(); UITip.show_text(self, HAIR_NAMES[n - 1], ""))
		mouse_exited.connect(func() -> void: _h = false; queue_redraw(); UITip.hide_for(self))

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			UIStyle.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		var r := Rect2(2, 2, size.x - 4, size.y - 4)
		draw_rect(r, UIStyle.INK, false, 6.0)
		var t := Icons.tex("cos_hair_%02d" % n)
		if t:
			draw_texture_rect_region(t, r, Rect2(0, t.get_height() * 0.04, t.get_width(), t.get_height() * 0.92))
		draw_rect(r, UIStyle.PAPER if on else (UIStyle.BRONZE_HI if _h else Color("7f70c4")), false, 4.0 if on else 2.0)


## Class card: icon and short name on a slab in the class colour.
class ClassCard extends Control:
	var _d := {}
	var _on := false
	var _h := false
	var _cb: Callable

	func _init(d: Dictionary, cb: Callable) -> void:
		_d = d
		_cb = cb
		custom_minimum_size = Vector2(222, 78)
		size_flags_horizontal = SIZE_EXPAND_FILL
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; UIStyle.sfx("ui_hover"); queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func select(v: bool) -> void:
		_on = v
		queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			UIStyle.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		var col: Color = _d.color
		var r := Rect2(2, 3, size.x - 4, size.y - 6)
		var p := LacquerBox.slab(r, 18)
		draw_polyline(LacquerBox.closed(p), UIStyle.INK, 8.0, true)
		var dark := Color("241c50")
		draw_polygon(p, PackedColorArray([col, col.lerp(dark, 0.35 if _on else 0.75), dark if not _on else col.darkened(0.45), col.darkened(0.25)]))
		Icons.draw(self, _d.icon, Rect2(20, 13, 52, 52))
		draw_rect(Rect2(20, 13, 52, 52), UIStyle.INK, false, 5.0)
		draw_rect(Rect2(20, 13, 52, 52), UIStyle.PAPER, false, 2.0)
		var f := UIStyle.font(700, true)
		var ls := CosCard._wrap2(f, String(_d.get("short", _d.name)), 21, size.x - 104)
		for i in ls.size():
			var q := Vector2(82, (46 if ls.size() == 1 else 35) + i * 23)
			draw_string_outline(f, q, ls[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, 8, UIStyle.INK)
			draw_string(f, q, ls[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, UIStyle.PAPER)
		draw_polyline(LacquerBox.closed(p), UIStyle.PAPER if _on else (UIStyle.BRONZE_HI if _h else Color("8f80cc")), 4.0 if _on else 2.0, true)


class Arrow extends Control:
	var _d := 1
	var _cb: Callable
	var _h := false

	func _init(d: int, cb: Callable) -> void:
		_d = d
		_cb = cb
		custom_minimum_size = Vector2(36, 32)
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			UIStyle.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		var pts := LacquerBox.outline(Rect2(Vector2.ONE, size - Vector2(2, 2)), 6)
		draw_colored_polygon(pts, Color("5a4cb0") if _h else Color("352a76"))
		pts.append(pts[0])
		draw_polyline(pts, UIStyle.BRONZE_HI if _h else UIStyle.BRONZE, 1.5, true)
		var c := size * 0.5
		draw_colored_polygon(PackedVector2Array([c + Vector2(6 * _d, 0), c + Vector2(-5 * _d, -7), c + Vector2(-5 * _d, 7)]), UIStyle.IVORY)


## Random name button.
class Dice extends Arrow:
	func _init(cb: Callable) -> void:
		super(1, cb)
		custom_minimum_size = Vector2(46, 46)

	func _draw() -> void:
		var pts := LacquerBox.outline(Rect2(Vector2.ONE, size - Vector2(2, 2)), 7)
		draw_colored_polygon(pts, Color("5a4cb0") if _h else Color("352a76"))
		pts.append(pts[0])
		draw_polyline(pts, UIStyle.BRONZE_HI if _h else UIStyle.BRONZE, 1.5, true)
		draw_set_transform(size * 0.5, -0.2)
		var r := LacquerBox.outline(Rect2(-12, -12, 24, 24), 4)
		draw_colored_polygon(r, UIStyle.IVORY)
		for p: Vector2 in [Vector2(-6, -6), Vector2(6, 6), Vector2.ZERO, Vector2(6, -6), Vector2(-6, 6)]:
			draw_circle(p, 2.4, UIStyle.INK, true, -1.0, true)
		draw_set_transform(Vector2.ZERO)
