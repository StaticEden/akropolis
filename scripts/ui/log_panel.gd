class_name LogPanel
extends PanelContainer
## Combat and event log. Fades back when nothing happens; full contrast while the pointer is on it.

const COLORS := {"info": "c9bfae", "combat": "f0dcae", "hurt": "ff9a86", "loot": "9adf9f", "quest": "ffd166", "error": "ff7f6e"}
const MAX_LINES := 90

var _rt: RichTextLabel
var _idle := 0.0
var _hover := false
var _lines := 0


func _init() -> void:
	theme = UIStyle.theme()
	var b := UIStyle.box("hud")
	b.top = Color(UIStyle.LACQUER_HI, 0.5)
	b.bottom = Color(UIStyle.LACQUER, 0.62)
	b.line = Color(UIStyle.BRONZE, 0.45)
	b.set_margins(14, 8)
	add_theme_stylebox_override("panel", b)
	custom_minimum_size = Vector2(440, 190)
	mouse_filter = MOUSE_FILTER_IGNORE
	_rt = RichTextLabel.new()
	_rt.scroll_following = true
	_rt.bbcode_enabled = false
	_rt.mouse_filter = MOUSE_FILTER_PASS
	_rt.add_theme_font_size_override("normal_font_size", UIStyle.S_SMALL)
	_rt.add_theme_constant_override("outline_size", 5)
	_rt.add_theme_color_override("font_outline_color", Color(UIStyle.INK, 0.8))
	_rt.mouse_entered.connect(func() -> void: _hover = true)
	_rt.mouse_exited.connect(func() -> void: _hover = false)
	add_child(_rt)


func add(text: String, kind: String) -> void:
	_idle = 0.0
	if _lines >= MAX_LINES:
		_rt.remove_paragraph(0)
	else:
		_lines += 1
	_rt.push_color(Color(COLORS.get(kind, "f5ecd9")))
	_rt.add_text(text)
	_rt.pop()
	_rt.newline()


func _process(dt: float) -> void:
	_idle = 0.0 if _hover else _idle + dt
	modulate.a = move_toward(modulate.a, 1.0 if _idle < 9.0 else 0.45, dt * 2.5)
