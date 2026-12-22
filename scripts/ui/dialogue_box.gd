class_name DialogueBox
extends Control
## Conversation in the world: the camera frames the speaker, a wide dark glass at the bottom carries the words.
## Pages are Strings or {who, text, face}. Click, F, E, Space or Enter advances; Tab skips to the end; 1-9 pick an answer.

const CPS := 58.0
const BOX_H := 164.0
const FS := 21

var _box: Panel
var _text: RichTextLabel
var _name := ""
var _sub := ""
var _me := false
var _tab: Control
var _arrow: Control
var _opts: PanelContainer
var _rows: VBoxContainer
var _pages: Array = []
var _options: Array = []
var _npc := ""
var _page := 0
var _shown := 0.0
var _guard := 0.0
var _talk := false
var _speaker: Object
var _settle := 0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	theme = Ui.theme()
	visible = false


func _ready() -> void:
	add_child(Shade.new())
	_box = Panel.new()
	_box.add_theme_stylebox_override("panel", Ui.box("window"))
	_box.self_modulate = Color(1, 1, 1, 0.90)
	_box.mouse_filter = MOUSE_FILTER_STOP
	_box.mouse_force_pass_scroll_events = false
	_box.gui_input.connect(_on_panel_input)
	add_child(_box)
	_text = RichTextLabel.new()
	_text.scroll_active = false
	_text.mouse_filter = MOUSE_FILTER_IGNORE
	_text.add_theme_constant_override("line_separation", 4)
	_box.add_child(_text)
	_tab = Control.new()
	_tab.mouse_filter = MOUSE_FILTER_IGNORE
	_tab.draw.connect(_draw_tab)
	add_child(_tab)
	_arrow = Control.new()
	_arrow.mouse_filter = MOUSE_FILTER_IGNORE
	_arrow.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_arrow.draw.connect(func() -> void:
		_arrow.draw_texture_rect(Ui.tex("arrow"), Rect2(0, 0, 24, 24), false))
	_box.add_child(_arrow)
	_opts = PanelContainer.new()
	_opts.add_theme_stylebox_override("panel", Ui.box("window", 20, 18))
	_rows = Ui.vbox(5)
	_opts.add_child(_rows)
	add_child(_opts)
	resized.connect(_layout)
	_layout()


func _layout() -> void:
	if _box == null:
		return
	var bw := minf(1060.0, size.x - 80.0)
	_box.size = Vector2(bw, BOX_H)
	_box.position = Vector2((size.x - bw) * 0.5, size.y - BOX_H - 42.0).round()
	_text.position = Vector2(46, 40)
	_text.size = Vector2(bw - 110, BOX_H - 58)
	_tab.position = _box.position + Vector2(34, -4)
	_arrow.position = Vector2(bw - 50, BOX_H - 44)
	_place_options()


func _place_options() -> void:
	_opts.reset_size()
	_opts.position = Vector2(_box.position.x + _box.size.x - _opts.size.x - 6, _box.position.y - _opts.size.y - 14).round()


func show_dialogue(npc_id: String, pages: Array, options: Array) -> void:
	_npc = npc_id
	_pages = pages.map(func(p: Variant) -> Dictionary:
		if p is Dictionary:
			return {"who": String(p.get("who", npc_id)), "text": String(p.get("text", "")), "face": String(p.get("face", "neutral"))}
		return {"who": npc_id, "text": String(p), "face": "neutral"})
	if _pages.is_empty():
		_pages = [{"who": npc_id, "text": "...", "face": "neutral"}]
	_options = options
	_page = 0
	_guard = 0.15
	if not visible:
		visible = true
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.2)
	_layout()
	_show_page()


func hide_dialogue() -> void:
	visible = false
	_set_face("neutral")
	_speaker = null
	var p: Object = Game.player
	if is_instance_valid(p) and p.has_method("focus_off"):
		p.call("focus_off")


func _last() -> bool:
	return _page >= _pages.size() - 1


func _node(who: String) -> Object:
	if who == "player":
		return Game.player
	for n in get_tree().get_nodes_in_group("npc"):
		if n.get("id") == who:
			return n
	return null


func _set_face(f: String) -> void:
	if is_instance_valid(_speaker) and _speaker.get("model") is Object and is_instance_valid(_speaker.model) and _speaker.model.has_method("set_face"):
		_speaker.model.set_face(f)


func _show_page() -> void:
	var p: Dictionary = _pages[_page]
	var who: String = p.who
	var n: Dictionary = DB.NPCS.get(who, {})
	_me = who == "player"
	_name = String(Game.char.get("name", "You")) if _me else String(n.get("name", who.capitalize()))
	_sub = Game.title() if _me else String(n.get("title", ""))
	_tab.queue_redraw()
	var node := _node(who)
	if node != _speaker:
		_set_face("neutral")
		_speaker = node
		var pl: Object = Game.player
		if node and is_instance_valid(pl) and pl.has_method("focus_on"):
			pl.call("focus_on", node)
	_set_face(p.face)
	# shrink long pages until they fit the glass
	var fs := FS
	while fs > 15 and Ui.font(400).get_multiline_string_size(p.text, HORIZONTAL_ALIGNMENT_LEFT, _text.size.x, fs).y + 16.0 > _text.size.y:
		fs -= 1
	_text.add_theme_font_size_override("normal_font_size", fs)
	_text.text = p.text
	_text.visible_characters = 0
	_shown = 0.0
	_talk = true
	_opts.visible = false
	_arrow.visible = false


func _draw_tab() -> void:
	var w := Ui.width(_name, 21, 400, true)
	var r := Rect2(0, -18, w + 44, 36)
	Ui.patch(_tab, "btn", r)
	Ui.text(_tab, Vector2(22, 7), _name, 21, Ui.PARTY_CYAN if _me else Ui.GOLD, 400, -1, true, 0.7)
	if _sub != "":
		Ui.text(_tab, Vector2(w + 58, 2), "‹%s›" % _sub, 15, Ui.MUTED, 500)


func _process(dt: float) -> void:
	if not visible:
		return
	_guard -= dt
	if _settle > 0:
		_settle -= 1
		_place_options()
	var total := _text.get_total_character_count()
	if _text.visible_characters >= 0 and _text.visible_characters < total:
		var before := int(_shown)
		_shown += dt * CPS
		var i := int(_shown)
		var raw: String = _pages[_page].text
		if i > before and i < raw.length() and raw[i] in [".", "!", "?"]:
			_shown -= dt * CPS * 0.85 # a breath at the end of a sentence
		if i / 3 != before / 3:
			Ui.sfx("ui_type")
		_text.visible_characters = mini(int(_shown), total)
	else:
		_talk = false
		if not _last():
			_arrow.visible = true
			_arrow.modulate.a = 0.65 + 0.35 * sin(Time.get_ticks_msec() * 0.004)
		elif not _opts.visible:
			_show_options()


func _show_options() -> void:
	_text.visible_characters = -1
	_arrow.visible = false
	_opts.visible = true
	Ui.clear(_rows)
	var q := String(Game._dlg_quest)
	if DB.QUESTS.has(q) and _options.any(func(o: Dictionary) -> bool: return o.id in ["accept", "complete"]):
		var d: Dictionary = DB.QUESTS[q]
		var h := Ui.hbox(10)
		h.add_child(Icons.rect("mark_main" if d.main else "mark_available", 34))
		var v := Ui.vbox(-3)
		v.add_child(Ui.label(d.name, 20, Ui.GOLD, 400, true))
		v.add_child(Ui.label("%s, level %d" % ["Main story" if d.main else "Side quest", d.level], Ui.S_SMALL, Ui.MUTED))
		h.add_child(v)
		_rows.add_child(h)
		for o: Dictionary in d.objectives:
			_rows.add_child(Ui.label("%s%s" % [o.text, "  x%d" % o.count if int(o.count) > 1 else ""], Ui.S_BODY, Color("bfe0f2")))
		_rows.add_child(JournalWindow.rewards(d))
		_rows.add_child(UITip.Line.new())
	for i in _options.size():
		var b := RowPick.new(false, _pick.bind(i), Vector2(12, 6))
		b.custom_minimum_size.x = 330
		b.row.add_child(Ui.label(str(i + 1), Ui.S_SMALL, Ui.BRONZE_HI, 600))
		b.row.add_child(Ui.label(String(_options[i].text), 17, Ui.IVORY, 500 if i == 0 else 400))
		_rows.add_child(b)
	_opts.modulate.a = 0.0
	create_tween().tween_property(_opts, "modulate:a", 1.0, 0.12)
	_settle = 3


func _pick(i: int) -> void:
	if visible and _opts.visible and i < _options.size():
		Ui.sfx("ui_click")
		Game.choose_dialogue(_options[i].id)


func skip() -> void:
	if _guard > 0.0 or _last():
		return
	_page = _pages.size() - 1
	_show_page()


func advance() -> void:
	if _guard > 0.0:
		return
	if _text.visible_characters >= 0 and _text.visible_characters < _text.get_total_character_count():
		_text.visible_characters = -1
		return
	if not _last():
		_page += 1
		Ui.sfx("ui_click")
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
		KEY_F, KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			advance()
		KEY_TAB:
			skip()
		KEY_ESCAPE:
			Game.close_dialogue()
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9:
			_pick(k - KEY_1)
		_:
			return false
	return true


## The lower part of the picture darkens so the words have a floor to stand on.
class Shade extends Control:
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _draw() -> void:
		var c := Color(0.01, 0.015, 0.02, 0.62)
		var o := Color(c, 0.0)
		draw_polygon(PackedVector2Array([Vector2(0, size.y * 0.62), Vector2(size.x, size.y * 0.62), size, Vector2(0, size.y)]), PackedColorArray([o, o, c, c]))
