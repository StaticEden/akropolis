class_name SettingsPanel
extends VBoxContainer
## Rows bound to Game.settings. Own keys: ui_scale, nameplates, own_plate, damage_numbers, fullscreen, vsync, hud, win.

const DEFAULTS := {"ui_scale": 1.0, "nameplates": true, "own_plate": true, "damage_numbers": true, "fullscreen": false, "vsync": true}


func _init() -> void:
	add_theme_constant_override("separation", 2)
	theme = Ui.theme()
	var pct := func(v: float) -> String: return "%d%%" % roundi(v * 100)
	add_child(Ui.section("Picture"))
	_choice("Graphics", "quality", ["Low", "Medium", "High", "Ultra"])
	_check("Full screen", "fullscreen")
	_check("V-Sync", "vsync")
	_slider("Camera shake", "shake", 0.0, 1.0, 0.1, pct)
	add_child(Ui.section("Interface"))
	_slider("Interface size", "ui_scale", 0.8, 1.2, 0.05, pct)
	_check("Names over people", "nameplates")
	_check("Your own name", "own_plate")
	_check("Damage numbers", "damage_numbers")
	add_child(Ui.section("Sound"))
	_slider("Effects", "volume", 0.0, 1.0, 0.05, pct)
	_slider("Music", "music", 0.0, 1.0, 0.05, pct)
	add_child(Ui.section("Controls"))
	_slider("Camera speed", "mouse", 0.2, 3.0, 0.1, func(v: float) -> String: return "%.1f" % v)
	_check("Invert camera", "invert_y")


static func get_value(k: String) -> Variant:
	return Game.settings.get(k, DEFAULTS.get(k))


func _set_value(k: String, v: Variant) -> void:
	Game.settings[k] = v
	if k in ["ui_scale", "fullscreen", "vsync"]:
		apply()
	Game.save_settings()


## Window and interface scale. Small windows get a larger interface so text stays readable.
static func apply() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	var w := tree.root
	if DisplayServer.get_name() != "headless":
		var fs := bool(get_value("fullscreen"))
		var is_fs := w.mode == Window.MODE_FULLSCREEN or w.mode == Window.MODE_EXCLUSIVE_FULLSCREEN
		if fs != is_fs:
			w.mode = Window.MODE_FULLSCREEN if fs else Window.MODE_WINDOWED
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if bool(get_value("vsync")) else DisplayServer.VSYNC_DISABLED)
	rescale()
	if not w.size_changed.is_connected(SettingsPanel.rescale):
		w.size_changed.connect(SettingsPanel.rescale)


static func rescale() -> void:
	var w := (Engine.get_main_loop() as SceneTree).root
	var px := minf(w.size.y, w.size.x * 9.0 / 16.0)
	var small := clampf(remap(px, 720.0, 1000.0, 1.2, 1.0), 1.0, 1.2)
	# never let the design space shrink below 1600x900, the size every window is built to fit
	w.content_scale_factor = minf(float(get_value("ui_scale")) * small, 1.2)


func _row(s: String) -> HBoxContainer:
	var h := Ui.hbox(14)
	h.custom_minimum_size.y = 31
	var l := Ui.label(s)
	l.custom_minimum_size.x = 170
	h.add_child(l)
	add_child(h)
	return h


func _slider(s: String, k: String, lo: float, hi: float, step: float, fmt: Callable) -> void:
	var h := _row(s)
	var r := HSlider.new()
	r.min_value = lo
	r.max_value = hi
	r.step = step
	r.value = float(get_value(k))
	r.size_flags_horizontal = SIZE_EXPAND_FILL
	r.size_flags_vertical = SIZE_SHRINK_CENTER
	r.custom_minimum_size = Vector2(200, 22)
	r.focus_mode = FOCUS_NONE
	h.add_child(r)
	var v := Ui.label(fmt.call(r.value), Ui.S_BODY, Ui.GOLD, 500)
	v.custom_minimum_size.x = 52
	v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(v)
	r.value_changed.connect(func(x: float) -> void: v.text = fmt.call(x))
	if k == "ui_scale": # rescaling while dragging would move the slider under the pointer
		r.drag_ended.connect(func(_c: bool) -> void: _set_value(k, r.value))
	else:
		r.value_changed.connect(func(x: float) -> void: _set_value(k, x))


func _choice(s: String, k: String, names: Array) -> void:
	var h := _row(s)
	h.add_child(Ui.spacer())
	var bs: Array[Button] = []
	for i in names.size():
		var b := Ui.button(names[i], Callable(), 74, 29)
		b.toggle_mode = true
		b.set_pressed_no_signal(int(get_value(k)) == i)
		b.pressed.connect(func() -> void:
			for j in bs.size():
				bs[j].set_pressed_no_signal(j == i)
			_set_value(k, i))
		bs.append(b)
		h.add_child(b)


func _check(s: String, k: String) -> void:
	var c := Check.new(s, func(on: bool) -> void: _set_value(k, on), bool(get_value(k)))
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_top", 2)
	m.add_theme_constant_override("margin_bottom", 2)
	m.add_child(c)
	add_child(m)
