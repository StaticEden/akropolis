class_name LogPanel
extends VBoxContainer
## Combat and event log. No box: every line is its own ink strip that arrives, stays a while and leaves.
## Rest the pointer on the corner to bring the last lines back. Never takes the mouse from the camera.

const COLORS := {"info": "d9d0ee", "combat": "ffe7ae", "hurt": "ff9d8c", "loot": "8ff0ab", "quest": "ffd24d", "error": "ff8a7a"}
const SHOWN := 7
const HOLD := 8.0
const W := 500.0

var _hist: Array[Dictionary] = []
var _rows: Array[Control] = []
var _hover := 0.0


func _init() -> void:
	theme = UIStyle.theme()
	alignment = ALIGNMENT_END
	custom_minimum_size = Vector2(W, 214)
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 3)


func add(text: String, kind: String) -> void:
	# the same message twice in a row becomes "x2"
	if not _hist.is_empty() and _hist.back().text == text and _hist.back().age < HOLD:
		var h: Dictionary = _hist.back()
		h.n += 1
		h.age = 0.0
		(h.label as Label).text = "%s  x%d" % [text, h.n]
		return
	var p := PanelContainer.new()
	var b := UIStyle.box("strip")
	b.set_margins(16, 2)
	b.content_margin_right = 60
	b.accent = Color(COLORS.get(kind, "fff8ea"))
	b.accent_w = 5.0
	b.top.a = 0.80
	b.bottom.a = 0.80
	b.fade = 0.22
	p.add_theme_stylebox_override("panel", b)
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = SIZE_SHRINK_BEGIN
	var l := UIStyle.label(text, UIStyle.S_TINY + 1, Color(COLORS.get(kind, "fff8ea")), 700)
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_color_override("font_outline_color", Color(UIStyle.INK, 0.9))
	if l.get_combined_minimum_size().x > W - 80:
		UIStyle.wrap(l, W - 80)
	p.add_child(l)
	add_child(p)
	_hist.append({"text": text, "n": 1, "age": 0.0, "label": l, "row": p})
	if _hist.size() > SHOWN:
		var old: Dictionary = _hist.pop_front()
		(old.row as Control).queue_free()


func _process(dt: float) -> void:
	var over := get_global_rect().has_point(get_global_mouse_position()) and Input.get_mouse_button_mask() == 0
	_hover = move_toward(_hover, 1.0 if over else 0.0, dt * 4.0)
	for h in _hist:
		h.age += dt
		var a := clampf(h.age / 0.12, 0.0, 1.0) * maxf(clampf((HOLD - h.age) / 1.2, 0.0, 1.0), _hover)
		(h.row as Control).modulate.a = a
