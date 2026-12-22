class_name SettingsPanel
extends VBoxContainer
## Rows bound to Game.settings. Own keys: ui_scale, nameplates, damage_numbers, fullscreen, vsync.

const DEFAULTS := {"ui_scale": 1.0, "nameplates": true, "damage_numbers": true, "fullscreen": false, "vsync": true}


func _init() -> void:
	add_theme_constant_override("separation", 4)
	theme = UIStyle.theme()
	_slider("Sound effects", "volume", 0.0, 1.0, 0.05, func(v: float) -> String: return "%d%%" % roundi(v * 100))
	_slider("Music", "music", 0.0, 1.0, 0.05, func(v: float) -> String: return "%d%%" % roundi(v * 100))
	_slider("Camera speed", "mouse", 0.2, 3.0, 0.1, func(v: float) -> String: return "%.1f" % v)
	_slider("Interface size", "ui_scale", 0.8, 1.2, 0.05, func(v: float) -> String: return "%d%%" % roundi(v * 100))
	_choice("Graphics", "quality", ["Low", "Medium", "High", "Ultra"])
	_check("Ink lines on the world", "outline")
	_slider("Screen shake", "shake", 0.0, 1.0, 0.1, func(v: float) -> String: return "%d%%" % roundi(v * 100))
	_check("Invert camera", "invert_y")
	_check("Show nameplates", "nameplates")
	_check("Show damage numbers", "damage_numbers")
	_check("Full screen", "fullscreen")
	_check("V-Sync", "vsync")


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
		w.msaa_2d = Viewport.MSAA_4X # everything in the interface is drawn as geometry
	rescale()
	if not w.size_changed.is_connected(SettingsPanel.rescale):
		w.size_changed.connect(SettingsPanel.rescale)


static func rescale() -> void:
	var w := (Engine.get_main_loop() as SceneTree).root
	var px := minf(w.size.y, w.size.x * 9.0 / 16.0)
	var small := clampf(remap(px, 720.0, 1000.0, 1.2, 1.0), 1.0, 1.2)
	var want := float(get_value("ui_scale")) * small
	# never let the design space shrink below 1600x900, the size every window is built to fit
	w.content_scale_factor = minf(want, 1.2)


func _row(text: String) -> HBoxContainer:
	var h := UIStyle.hbox(16)
	h.custom_minimum_size.y = 40
	var l := UIStyle.label(text, UIStyle.S_BODY, UIStyle.IVORY)
	l.custom_minimum_size.x = 230
	h.add_child(l)
	add_child(h)
	return h


func _slider(text: String, k: String, lo: float, hi: float, step: float, fmt: Callable) -> void:
	var h := _row(text)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.value = float(get_value(k))
	s.size_flags_horizontal = SIZE_EXPAND_FILL
	s.size_flags_vertical = SIZE_SHRINK_CENTER
	s.custom_minimum_size = Vector2(220, 28)
	s.focus_mode = FOCUS_NONE
	h.add_child(s)
	var v := UIStyle.label(fmt.call(s.value), UIStyle.S_BODY, UIStyle.BRONZE_HI, 700)
	v.custom_minimum_size.x = 64
	v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(v)
	s.value_changed.connect(func(x: float) -> void: v.text = fmt.call(x))
	if k == "ui_scale": # rescaling while dragging would move the slider under the pointer
		s.drag_ended.connect(func(_c: bool) -> void: _set_value(k, s.value))
	else:
		s.value_changed.connect(func(x: float) -> void: _set_value(k, x))


func _choice(text: String, k: String, names: Array) -> void:
	var h := _row(text)
	h.add_child(UIStyle.spacer())
	var bs: Array[Button] = []
	for i in names.size():
		var b := UIStyle.button(names[i], Callable(), 92)
		b.toggle_mode = true
		b.custom_minimum_size.y = 38
		b.set_pressed_no_signal(int(get_value(k)) == i)
		b.pressed.connect(func() -> void:
			for j in bs.size():
				bs[j].set_pressed_no_signal(j == i)
			_set_value(k, i))
		bs.append(b)
		h.add_child(b)


func _check(text: String, k: String) -> void:
	var h := _row(text)
	h.add_child(UIStyle.spacer())
	var b := UIStyle.button("On", Callable(), 92)
	b.toggle_mode = true
	b.custom_minimum_size.y = 38
	b.set_pressed_no_signal(bool(get_value(k)))
	b.text = "On" if b.button_pressed else "Off"
	b.toggled.connect(func(on: bool) -> void:
		b.text = "On" if on else "Off"
		_set_value(k, on))
	h.add_child(b)
