class_name DialogueBox
extends Control
## Typewriter dialogue with options on the last page. Click, F, E or Enter advances; 1-4 pick an option.

const CPS := 70.0

var _panel: PanelContainer
var _name: Label
var _sub: Label
var _text: RichTextLabel
var _opts: VBoxContainer
var _more: Label
var _icon: Portrait
var _pages: Array = []
var _options: Array = []
var _page := 0
var _shown := 0.0
var _guard := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	theme = UIStyle.theme()
	visible = false


func _ready() -> void:
	_panel = PanelContainer.new()
	var bx := UIStyle.box("window")
	bx.set_margins(34, 22)
	_panel.add_theme_stylebox_override("panel", bx)
	_panel.mouse_filter = MOUSE_FILTER_STOP
	_panel.mouse_force_pass_scroll_events = false
	_panel.gui_input.connect(_on_panel_input)
	_panel.custom_minimum_size = Vector2(1000, 230)
	_panel.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM, PRESET_MODE_MINSIZE, 40)
	_panel.grow_horizontal = GROW_DIRECTION_BOTH
	_panel.grow_vertical = GROW_DIRECTION_BEGIN
	add_child(_panel)
	var row := UIStyle.hbox(26)
	_panel.add_child(row)
	_icon = Portrait.new()
	row.add_child(_icon)
	var v := UIStyle.vbox(8)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(v)
	var h := UIStyle.hbox(14)
	v.add_child(h)
	_name = UIStyle.label("", UIStyle.S_HEAD, UIStyle.BRONZE_HI, 700, true)
	h.add_child(_name)
	_sub = UIStyle.label("", UIStyle.S_BODY, UIStyle.TEAL, 700)
	_sub.size_flags_vertical = SIZE_SHRINK_CENTER
	h.add_child(_sub)
	var m := MeanderRule.new()
	m.plain = true
	m.size_flags_horizontal = SIZE_EXPAND_FILL
	h.add_child(m)
	_text = RichTextLabel.new()
	_text.fit_content = true
	_text.scroll_active = false
	_text.mouse_filter = MOUSE_FILTER_IGNORE
	_text.custom_minimum_size = Vector2(740, 100)
	_text.add_theme_font_size_override("normal_font_size", UIStyle.S_LEAD)
	_text.add_theme_constant_override("line_separation", 4)
	v.add_child(_text)
	_opts = UIStyle.vbox(8)
	v.add_child(_opts)
	_more = UIStyle.label("Continue  [F]", UIStyle.S_SMALL, UIStyle.MUTED, 700)
	_more.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	v.add_child(_more)


func show_dialogue(npc_id: String, pages: Array, options: Array) -> void:
	var n: Dictionary = DB.NPCS.get(npc_id, {})
	_name.text = n.get("name", npc_id.capitalize())
	_sub.text = n.get("title", "")
	_icon.setup(n)
	_pages = pages
	_options = options
	_page = 0
	_guard = 0.15
	if not visible:
		visible = true
		_panel.modulate.a = 0.0
		create_tween().tween_property(_panel, "modulate:a", 1.0, 0.16)
	_show_page()


func hide_dialogue() -> void:
	visible = false


func _last() -> bool:
	return _page >= _pages.size() - 1


func _show_page() -> void:
	_text.text = String(_pages[_page]) if _page < _pages.size() else ""
	_text.visible_characters = 0
	_shown = 0.0
	UIStyle.clear(_opts)
	_opts.visible = false
	_more.visible = true
	_panel.reset_size()


func _process(dt: float) -> void:
	if not visible:
		return
	_guard -= dt
	var total := _text.get_total_character_count()
	if _text.visible_characters >= 0 and _text.visible_characters < total:
		_shown += dt * CPS
		_text.visible_characters = mini(int(_shown), total)
	elif _last() and not _opts.visible:
		_show_options()


func _show_options() -> void:
	_text.visible_characters = -1
	_more.visible = false
	_opts.visible = true
	for i in _options.size():
		var o: Dictionary = _options[i]
		var b := RowButton.new(i == 0, _pick.bind(i), Vector2(14, 8))
		b.row.add_child(UIStyle.label(str(i + 1), UIStyle.S_BODY, UIStyle.BRONZE_HI, 800))
		b.row.add_child(UIStyle.label(o.text, UIStyle.S_BODY, UIStyle.IVORY, 700))
		_opts.add_child(b)


func _pick(i: int) -> void:
	if visible and _opts.visible and i < _options.size():
		Game.choose_dialogue(_options[i].id)


func advance() -> void:
	if _guard > 0.0:
		return
	if _text.visible_characters >= 0 and _text.visible_characters < _text.get_total_character_count():
		_text.visible_characters = -1
		return
	if not _last():
		_page += 1
		UIStyle.sfx("ui_click")
		_show_page()
	elif _opts.visible:
		_pick(0)


func _on_panel_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and not _opts.visible:
		advance()


## Called by the HUD before anything else sees the key. Returns true when used.
func handle_key(k: int) -> bool:
	if not visible:
		return false
	match k:
		KEY_F, KEY_E, KEY_ENTER, KEY_KP_ENTER:
			advance()
		KEY_ESCAPE:
			Game.close_dialogue()
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0:
			_pick(k - KEY_1 if k != KEY_0 else 9)
		_:
			return false
	return true


## Head-and-shoulders render of the speaker.
class Portrait extends PanelContainer:
	var _mv: ModelView

	func _init() -> void:
		var b := UIStyle.box("well")
		b.set_margins(3, 3)
		b.line = UIStyle.BRONZE
		add_theme_stylebox_override("panel", b)
		custom_minimum_size = Vector2(170, 190)
		size_flags_vertical = SIZE_SHRINK_BEGIN
		mouse_filter = MOUSE_FILTER_IGNORE

	func setup(n: Dictionary) -> void:
		if n.is_empty():
			return
		if _mv == null:
			_mv = ModelView.new(Vector2(164, 184))
			_mv.spin = false
			_mv.mouse_filter = MOUSE_FILTER_IGNORE
			add_child(_mv)
		var eq := {}
		for s in ["head", "body"]:
			if s == "head" and n.get("no_head", false):
				continue
			var it: Dictionary = DB.ITEMS.get("%s_%s" % [n.get("gear", ""), s], {}).duplicate()
			if n.has("dye") and not it.is_empty():
				it.dye = n.dye
			if not it.is_empty():
				eq[s] = it
		_mv.show_character(n.look, eq)
		_mv.portrait()
		_mv.model.play("talk")
