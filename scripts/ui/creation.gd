extends Node3D
## Character creation: the figure stands life-size in daylight, two narrow panels at the sides, name and outfit below.
## Calls Game.start_new(dict) when finished; emits back to return to the title.

signal back

const HAIR := ["14110f", "2a1d16", "4a2f1e", "6e4427", "94602f", "b98a4a", "d9c08a", "ece4d2", "b9bcc2", "7a7f88", "6a1f1c", "a03a24", "c4622e", "3a4a3a", "2f5a62", "2c3f6a", "4b3568", "7a4a62"]
const EYES := ["3b2a1c", "6b4a28", "9a7434", "c08f3a", "5a7a4a", "3f6a5a", "5f8fa8", "3a5f94", "7a86a0", "6a4f8a", "9a3a34", "c9ccd4"]
const NAMES := ["Lykaste", "Theon", "Pyrrhos", "Melitta", "Drakon", "Kallias", "Ianthe", "Phaidra", "Orestis", "Zosime", "Nikandros", "Xanthe", "Timaios", "Eudokia", "Gorgias", "Philomena"]
const ROMAN := ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
const POSES := [["idle", "Rest"], ["idle_2", "At ease"], ["idle_3", "Waiting"], ["combat_idle", "Ready"], ["wave", "Greeting"], ["sit", "Seated"], ["dance_1", "Dancing"]]
const PANEL := 322.0

var look := {"name": "", "race": "akropolitan", "sex": "m", "cls": "vagabond", "build": 0.4, "height": 1.0, "face": 1, "hair": 1, "eye_style": 0, "mark": 0,
	"skin": Color("d9a176"), "hair_color": Color("2a1d16"), "eye_color": Color("6b4a28"), "accent": Color("a5865a")}

var _ui: Control
var _model: CharacterModel
var _pivot: Node3D
var _cam: Camera3D
var _race_rows := {}
var _cls_cells := {}
var _race_desc: Label
var _cls_name: Label
var _cls_desc: Label
var _groups := {} ## key -> Array of Choice
var _pots := {} ## key -> Pots
var _build_s: HSlider
var _height_s: HSlider
var _name: LineEdit
var _go: Button
var _warn: Label
var _outfit := 0 ## 0 starter gear, 1 what later levels look like, 2 plain
var _pose := "idle"
var _tip_on := false
var _dirty := 0.0
var _yaw := 0.25
var _zoom := 0.0
var _zoom_to := 0.0
var _drag := false
var _lift := 0.0


func _ready() -> void:
	SettingsPanel.apply()
	_set_stage()
	var layer := CanvasLayer.new()
	add_child(layer)
	_ui = Control.new()
	_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ui.theme = Ui.theme()
	_ui.mouse_filter = Control.MOUSE_FILTER_STOP
	_ui.gui_input.connect(_on_stage_input)
	layer.add_child(_ui)
	_ui.add_child(Frame.new())
	_build_left()
	_build_right()
	_build_bottom()
	layer.add_child(UITip.new())
	_pick_race(look.race)
	_pick_class(look.cls)
	_mark_all()
	_apply()


# --- stage -----------------------------------------------------------------

func _set_stage() -> void:
	var env := Environment.new()
	var sky := Sky.new()
	if ResourceLoader.exists("res://assets/ui/stage.jpg"): # a photographed temple terrace (Poly Haven, CC0), far out of focus
		var pm := PanoramaSkyMaterial.new()
		pm.panorama = load("res://assets/ui/stage.jpg")
		sky.sky_material = pm
		env.sky_rotation = Vector3(0, deg_to_rad(122), 0)
	else:
		sky.sky_material = ProceduralSkyMaterial.new()
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.background_energy_multiplier = 0.85
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.08
	env.adjustment_saturation = 1.06
	env.ssao_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.25
	env.glow_hdr_threshold = 1.3
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	for l: Array in [[Vector3(-34, 36, 0), Color("ffedd2"), 1.15, true], [Vector3(-18, -148, 0), Color("b6d0f4"), 0.7, false]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		d.shadow_enabled = l[3]
		d.directional_shadow_max_distance = 14
		d.shadow_blur = 1.4
		add_child(d)
	var base := MeshInstance3D.new()
	var cy := CylinderMesh.new()
	cy.top_radius = 1.25
	cy.bottom_radius = 1.32
	cy.height = 0.16
	cy.radial_segments = 96
	base.mesh = cy
	base.position.y = -0.08
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("b9ad97")
	m.roughness = 0.78
	for n: String in ["world_marble", "world_stone", "world_paving", "world_plaster"]:
		if ResourceLoader.exists("res://assets/textures/pbr/%s_col.jpg" % n):
			m.albedo_texture = load("res://assets/textures/pbr/%s_col.jpg" % n)
			m.albedo_color = Color("e4dccb")
			if ResourceLoader.exists("res://assets/textures/pbr/%s_nrm.jpg" % n):
				m.normal_enabled = true
				m.normal_texture = load("res://assets/textures/pbr/%s_nrm.jpg" % n)
			m.uv1_triplanar = true
			m.uv1_scale = Vector3(0.6, 0.6, 0.6)
			break
	base.material_override = m
	add_child(base)
	_pivot = Node3D.new()
	add_child(_pivot)
	_model = CharacterModel.new()
	_pivot.add_child(_model)
	_cam = Camera3D.new()
	_cam.fov = 25
	var at := CameraAttributesPractical.new()
	at.dof_blur_far_enabled = true
	at.dof_blur_far_distance = 7.5
	at.dof_blur_far_transition = 3.0
	at.dof_blur_amount = 0.09
	_cam.attributes = at
	add_child(_cam)
	_cam.make_current()
	_camera()


func _camera() -> void:
	var h: float = look.height
	var y := lerpf(0.93, 1.60 * h, _zoom) + _lift * _zoom
	var d := lerpf(5.5, 1.35, _zoom)
	_cam.look_at_from_position(Vector3(0, y + lerpf(0.22, 0.03, _zoom), d), Vector3(0, y, 0))


func _process(dt: float) -> void:
	if _dirty > 0.0:
		_dirty -= dt
		if _dirty <= 0.0:
			_apply()
	if _model.player_anim and not _model.player_anim.is_playing():
		_model.play(_pose if _pose in CharacterModel.LOOPS else "idle", 1.0, 0.35)
	_zoom = lerpf(_zoom, _zoom_to, 1.0 - exp(-6.0 * dt))
	_pivot.rotation.y = lerp_angle(_pivot.rotation.y, _yaw, 1.0 - exp(-12.0 * dt))
	_camera()


func _on_stage_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_drag = e.pressed
			if e.pressed:
				_name.release_focus()
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_to = minf(1.0, _zoom_to + 0.14)
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_to = maxf(0.0, _zoom_to - 0.14)
	elif e is InputEventMouseMotion and _drag:
		_yaw += e.relative.x * 0.01
		_lift = clampf(_lift + e.relative.y * 0.0012, -0.5, 0.15)


# --- panels ----------------------------------------------------------------

func _side(right: bool) -> VBoxContainer:
	var p := PanelContainer.new()
	var b := Ui.box("window", 20, 16)
	b.tint = Color(1, 1, 1, 0.90)
	p.add_theme_stylebox_override("panel", b)
	_ui.add_child(p)
	p.anchor_top = 0.0
	p.anchor_bottom = 1.0
	p.anchor_left = 1.0 if right else 0.0
	p.anchor_right = p.anchor_left
	p.offset_left = -PANEL - 26.0 if right else 26.0
	p.offset_right = -26.0 if right else PANEL + 26.0
	p.offset_top = 26
	p.offset_bottom = -26
	var v := Ui.vbox(6)
	p.add_child(v)
	return v


func _build_left() -> void:
	var v := _side(false)
	v.add_child(Ui.section("Lineage"))
	for r in DB.RACES:
		var d: Dictionary = DB.RACES[r]
		var b := RowPick.new(false, _pick_race.bind(r), Vector2(12, 5))
		b.row.add_child(Ui.ellipsis(Ui.label(d.name, 17, Ui.IVORY, 500)))
		b.row.add_child(Ui.label(d.bonus_text, Ui.S_SMALL, Ui.MUTED))
		_race_rows[r] = b
		v.add_child(b)
	_race_desc = Ui.wrap(Ui.label("", Ui.S_SMALL, Color("cfc4a4")), PANEL - 44)
	_race_desc.custom_minimum_size.y = 60
	v.add_child(_race_desc)
	v.add_child(Ui.section("Body"))
	v.add_child(_choices("sex", [["m", "Masculine"], ["f", "Feminine"]], 136))
	_build_s = _slider(v, "Build", 0.0, 1.0, look.build, func(x: float) -> void: look.build = x; _touch())
	_height_s = _slider(v, "Height", 0.92, 1.08, look.height, func(x: float) -> void: look.height = x; _touch())
	v.add_child(Ui.section("Calling"))
	var g := Ui.hbox(5)
	v.add_child(g)
	for c in DB.CLASSES:
		if DB.CLASSES[c].get("starter", false):
			var cell := ItemCell.new(43)
			cell.item = {"icon": "class_" + c, "rarity": 0}
			cell.clicked.connect(func(_i: Dictionary) -> void: _pick_class(c))
			cell.activated.connect(func(_i: Dictionary) -> void: _pick_class(c))
			for s: StringName in [&"mouse_entered", &"mouse_exited"]: # plain icon cells: no item tooltip
				for k in cell.get_signal_connection_list(s):
					cell.disconnect(s, k.callable)
			cell.mouse_entered.connect(func() -> void: UITip.show_text(cell, DB.CLASSES[c].name, DB.CLASSES[c].role))
			cell.mouse_exited.connect(func() -> void: UITip.hide_for(cell))
			_cls_cells[c] = cell
			g.add_child(cell)
	_cls_name = Ui.wrap(Ui.label("", 19, Ui.GOLD, 400, true), PANEL - 44)
	v.add_child(_cls_name)
	_cls_desc = Ui.wrap(Ui.label("", Ui.S_SMALL, Ui.IVORY), PANEL - 44)
	_cls_desc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_cls_desc.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	v.add_child(_cls_desc)
	v.add_child(Ui.wrap(Ui.label("Every other class can be learned later, by the same person.", Ui.S_TINY, Ui.FAINT), PANEL - 44))


func _build_right() -> void:
	var v := _side(true)
	v.add_child(Ui.section("Face"))
	v.add_child(_choices("face", range(1, 7).map(func(i: int) -> Array: return [i, ROMAN[i - 1]]), 42, func() -> void: _zoom_to = 1.0))
	v.add_child(Ui.label("Marking", Ui.S_SMALL, Ui.MUTED))
	v.add_child(_choices("mark", [[0, "None"]] + range(1, 9).map(func(i: int) -> Array: return [i, str(i)]), 25, func() -> void: _zoom_to = 1.0))
	v.add_child(Ui.section("Hair"))
	var g := GridContainer.new()
	g.columns = 6
	g.add_theme_constant_override("h_separation", 4)
	g.add_theme_constant_override("v_separation", 4)
	v.add_child(g)
	_groups["hair"] = []
	for i in CharacterModel.HAIR_COUNT:
		var c := Choice.new(i + 1, str(i + 1), 43, func() -> void: _choose("hair", i + 1))
		c.icon = "cos_hair_%02d" % (i + 1)
		c.custom_minimum_size.y = 43
		_groups.hair.append(c)
		g.add_child(c)
	_colors(v, "Colour", HAIR, "hair_color")
	var h := Ui.hbox(8)
	h.add_child(Check.new("Highlights", func(on: bool) -> void:
		_tip_on = on
		_pots.hair_tip.visible = on
		if on:
			look.hair_tip = _pots.hair_tip.current()
		else:
			look.erase("hair_tip")
		_touch()))
	v.add_child(h)
	_colors(v, "", HAIR, "hair_tip")
	_pots.hair_tip.visible = false
	v.add_child(Ui.section("Eyes and skin"))
	_colors(v, "Eyes", EYES, "eye_color")
	_colors(v, "Skin", DB.RACES[look.race].skin, "skin")
	v.add_child(Ui.section("Preview"))
	var o := Ui.hbox(4)
	_groups["outfit"] = []
	for i in 3:
		var c := Choice.new(i, ["First day", "Later on", "Plain"][i], 90, _set_outfit.bind(i))
		_groups.outfit.append(c)
		o.add_child(c)
	v.add_child(o)
	var pf := HFlowContainer.new()
	pf.add_theme_constant_override("h_separation", 4)
	pf.add_theme_constant_override("v_separation", 4)
	_groups["pose"] = []
	for e: Array in POSES:
		var c := Choice.new(e[0], e[1], 66, func() -> void:
			_pose = e[0]
			_zoom_to = 0.0
			_mark_all()
			_model.play(_pose))
		_groups.pose.append(c)
		pf.add_child(c)
	v.add_child(pf)
	v.add_child(Ui.spacer())
	v.add_child(Ui.button("Surprise me", _randomise))


func _build_bottom() -> void:
	var p := PanelContainer.new()
	var b := Ui.box("window", 20, 14)
	b.tint = Color(1, 1, 1, 0.90)
	p.add_theme_stylebox_override("panel", b)
	_ui.add_child(p)
	var v := Ui.vbox(9)
	p.add_child(v)
	var h := Ui.hbox(8)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(h)
	h.add_child(Ui.button("Back", func() -> void: back.emit(), 84, 38))
	_name = LineEdit.new()
	_name.placeholder_text = "Your name"
	_name.max_length = 20
	_name.custom_minimum_size = Vector2(236, 38)
	_name.add_theme_font_size_override("font_size", 18)
	_name.text_changed.connect(func(_t: String) -> void: _check())
	_name.text_submitted.connect(func(_t: String) -> void: _finish())
	h.add_child(_name)
	var dice := RoundButton.new("glyph_reset", 30, "Suggest a name")
	dice.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	dice.pressed.connect(func() -> void: _name.text = NAMES.pick_random(); _check())
	h.add_child(dice)
	var z := RoundButton.new("glyph_eye", 30, "Look closer")
	z.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	z.pressed.connect(func() -> void: _zoom_to = 0.0 if _zoom_to > 0.5 else 1.0)
	h.add_child(z)
	_go = Ui.button("Enter Akropolis", _finish, 176, 38)
	h.add_child(_go)
	_warn = Ui.halo("", Ui.S_SMALL, Ui.BAD)
	_warn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ui.add_child(_warn)
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 26)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_warn.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 108)
	_warn.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_check()


func _choices(key: String, l: Array, w: float, then := Callable()) -> Control:
	var h := HFlowContainer.new()
	h.add_theme_constant_override("h_separation", 4)
	h.add_theme_constant_override("v_separation", 4)
	_groups[key] = []
	for e: Array in l:
		var c := Choice.new(e[0], e[1], w if String(e[1]) != "None" else 48.0, func() -> void:
			_choose(key, e[0])
			if then.is_valid():
				then.call())
		_groups[key].append(c)
		h.add_child(c)
	return h


func _choose(key: String, v: Variant) -> void:
	look[key] = v
	if key == "hair":
		_zoom_to = maxf(_zoom_to, 0.75)
		if _outfit != 2 and outfit_items().has("head"):
			_outfit = 2 # a hat would hide the choice
	_mark_all()
	_touch()


func _slider(v: Control, s: String, lo: float, hi: float, val: float, cb: Callable) -> HSlider:
	var r := Ui.hbox(8)
	var l := Ui.label(s, Ui.S_BODY, Ui.MUTED)
	l.custom_minimum_size.x = 58
	r.add_child(l)
	var h := HSlider.new()
	h.min_value = lo
	h.max_value = hi
	h.step = 0.005
	h.value = val
	h.focus_mode = Control.FOCUS_NONE
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.custom_minimum_size.y = 22
	h.value_changed.connect(cb)
	r.add_child(h)
	v.add_child(r)
	return h


func _colors(v: Control, s: String, cols: Array, key: String) -> void:
	if s != "":
		v.add_child(Ui.label(s, Ui.S_SMALL, Ui.MUTED))
	var p := Pots.new(func(c: Color) -> void:
		look[key] = c
		if key in ["eye_color", "skin"] and key == "eye_color":
			_zoom_to = 1.0
		_touch())
	p.put(cols, look.get(key, look.hair_color))
	_pots[key] = p
	v.add_child(p)


# --- state -----------------------------------------------------------------

func _pick_race(r: String) -> void:
	look.race = r
	for k in _race_rows:
		(_race_rows[k] as RowPick).selected = k == r
	_race_desc.text = DB.RACES[r].desc
	var cols: Array = DB.RACES[r].skin
	look.skin = Color(String(cols[mini(1, cols.size() - 1)]))
	_pots.skin.put(cols, look.skin)
	_touch()


func _pick_class(c: String) -> void:
	look.cls = c
	for k in _cls_cells:
		(_cls_cells[k] as ItemCell).on = k == c
	var d: Dictionary = DB.CLASSES[c]
	_cls_name.text = String(d.get("short", d.name))
	_cls_desc.text = d.desc
	_touch()


func _set_outfit(i: int) -> void:
	_outfit = i
	_mark_all()
	_touch()


func _mark_all() -> void:
	for k in _groups:
		for c: Choice in _groups[k]:
			c.on = c.value == ({"outfit": _outfit, "pose": _pose}[k] if k in ["outfit", "pose"] else look[k])


func _randomise() -> void:
	_pick_race(DB.RACES.keys().pick_random())
	look.sex = ["m", "f"].pick_random()
	look.face = randi_range(1, 6)
	look.mark = randi_range(1, 8) if randf() < 0.35 else 0
	look.build = randf()
	look.height = randf_range(0.92, 1.08)
	_build_s.set_value_no_signal(look.build)
	_height_s.set_value_no_signal(look.height)
	look.hair = randi_range(1, CharacterModel.HAIR_COUNT)
	for k in _pots:
		if k != "hair_tip" or _tip_on:
			look[k] = _pots[k].cols.pick_random()
			_pots[k].select(look[k])
	_mark_all()
	_touch()


func _touch() -> void:
	_dirty = 0.08


## Gear shown on the stage: DB items by slot.
func outfit_items() -> Dictionary:
	var out := {}
	if _outfit == 2:
		return out
	var cls: String = look.cls
	if _outfit == 1:
		if cls == "vagabond":
			cls = "samurai"
		else:
			for s in ["head", "body", "hands", "legs", "feet"]:
				var it: Dictionary = DB.ITEMS.get("%s_%s_e" % [Game.CLASS_SET.get(cls, ""), s], {})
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
	_model.setup(look)
	_model.set_equipment(outfit_items())
	_model.play(_pose)


func _valid(n: String) -> String:
	n = n.strip_edges()
	if n.length() < 2:
		return "A name needs at least two letters."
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


## Small labelled cell; one of a group is on.
class Choice extends Control:
	var value: Variant
	var icon := ""
	var on := false:
		set(v):
			on = v
			queue_redraw()
	var _s := ""
	var _h := false
	var _cb: Callable

	func _init(v: Variant, s: String, w: float, cb: Callable) -> void:
		value = v
		_s = s
		_cb = cb
		custom_minimum_size = Vector2(w, 28)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		if icon != "" and Icons.has(icon):
			Icons.draw(self, icon, r.grow(-1))
			Ui.patch(self, "slot_hover" if _h or on else "slot_over", r)
			if on:
				Ui.patch(self, "slot_rim", r, Ui.GOLD)
			return
		Ui.patch(self, "row_sel" if on else ("row_hover" if _h else "row"), r)
		Ui.text(self, Vector2(size.x * 0.5, size.y * 0.5 + 5), _s, 15, Ui.GOLD if on else Ui.IVORY, 500, 0, false, 0.4)


## Colour pots in rows.
class Pots extends Control:
	const PX := 25.0
	const PER := 10
	var cols: Array[Color] = []
	var _sel := 0
	var _hover := -1
	var _cb: Callable

	func _init(cb: Callable) -> void:
		_cb = cb
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_exited.connect(func() -> void: _hover = -1; queue_redraw())

	func put(l: Array, cur: Color) -> void:
		cols.clear()
		for x in l:
			cols.append(x if x is Color else Color(String(x)))
		custom_minimum_size = Vector2(PER * (PX + 3.0), ceilf(cols.size() / float(PER)) * (PX + 3.0))
		select(cur)

	func current() -> Color:
		return cols[maxi(_sel, 0)]

	func select(c: Color) -> void:
		_sel = -1
		for i in cols.size():
			if cols[i].is_equal_approx(c):
				_sel = i
		queue_redraw()

	func _i(p: Vector2) -> int:
		var x := int(p.x / (PX + 3.0))
		var i := x + int(p.y / (PX + 3.0)) * PER
		return i if x < PER and i >= 0 and i < cols.size() else -1

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			var h := _i(e.position)
			if h != _hover:
				_hover = h
				queue_redraw()
		elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			var i := _i(e.position)
			if i >= 0:
				_sel = i
				queue_redraw()
				Ui.sfx("ui_click")
				_cb.call(cols[i])

	func _draw() -> void:
		for i in cols.size():
			var r := Rect2(Vector2(i % PER, i / PER) * (PX + 3.0), Vector2(PX, PX))
			draw_rect(r.grow(-1), cols[i])
			draw_texture_rect(Ui.tex("fill"), r.grow(-1), false, Color(1, 1, 1, 0.12))
			Ui.patch(self, "slot_hover" if i == _hover else "slot_over", r)
			if i == _sel:
				Ui.patch(self, "slot_rim", r.grow(1.5), Ui.GOLD)


## The picture closes softly towards its edges.
class Frame extends Control:
	func _init() -> void:
		set_anchors_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var d := Color(0.02, 0.025, 0.03, 0.72)
		var o := Color(d, 0.0)
		var w := size.x
		var h := size.y
		draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w * 0.32, 0), Vector2(w * 0.32, h), Vector2(0, h)]), PackedColorArray([d, o, o, d]))
		draw_polygon(PackedVector2Array([Vector2(w, 0), Vector2(w * 0.68, 0), Vector2(w * 0.68, h), Vector2(w, h)]), PackedColorArray([d, o, o, d]))
		draw_polygon(PackedVector2Array([Vector2(0, h), Vector2(w, h), Vector2(w, h * 0.76), Vector2(0, h * 0.76)]), PackedColorArray([d, d, o, o]))
