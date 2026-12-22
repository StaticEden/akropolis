class_name DialogueBox
extends Control
## Visual-novel dialogue: living 3D portraits left (speaker) and right (hero), a slanted text plate, typewriter text and answer slabs.
## Pages are Strings or {who, text, face}. Click, F, E, Space or Enter advances; Tab skips to the end; 1-4 pick an answer.

const CPS := 62.0
const BOX_H := 226.0
const COLORS := {"player": Color("5cc4ff")}

var _box: PanelContainer
var _name: NamePlate
var _text: RichTextLabel
var _opts: VBoxContainer
var _more: Control
var _skip: Button
var _stage: Control
var _actors := {} ## who -> Actor
var _pages: Array = []
var _options: Array = []
var _npc := ""
var _page := 0
var _shown := 0.0
var _guard := 0.0
var _talk := false


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	theme = UIStyle.theme()
	visible = false


func _ready() -> void:
	var shade := Shade.new()
	add_child(shade)
	_stage = Control.new()
	_stage.set_anchors_preset(PRESET_FULL_RECT)
	_stage.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_stage)

	_box = PanelContainer.new()
	var bx := UIStyle.box("window")
	bx.cut = 44.0
	bx.set_margins(62, 40)
	bx.content_margin_bottom = 22
	bx.top.a = 0.95
	_box.add_theme_stylebox_override("panel", bx)
	_box.mouse_filter = MOUSE_FILTER_STOP
	_box.mouse_force_pass_scroll_events = false
	_box.gui_input.connect(_on_panel_input)
	_box.set_anchors_preset(PRESET_BOTTOM_WIDE)
	add_child(_box)
	_text = RichTextLabel.new()
	_text.scroll_active = false
	_text.mouse_filter = MOUSE_FILTER_IGNORE
	_text.size_flags_vertical = SIZE_EXPAND_FILL
	_text.add_theme_constant_override("line_separation", 5)
	_box.add_child(_text)
	_name = NamePlate.new()
	add_child(_name)
	_more = More.new()
	add_child(_more)
	_skip = UIStyle.button("Skip  [Tab]", skip)
	_skip.custom_minimum_size = Vector2(0, 36)
	_skip.add_theme_font_size_override("font_size", 16)
	add_child(_skip)
	_opts = UIStyle.vbox(10)
	add_child(_opts)
	resized.connect(_layout)
	_layout()


func _layout() -> void:
	if _box == null:
		return
	var w := size.x
	var h := size.y
	var bw := minf(1420.0, w - 80.0)
	_box.position = Vector2((w - bw) * 0.5, h - BOX_H - 34.0)
	_box.size = Vector2(bw, BOX_H)
	_name.position = _box.position + Vector2(38, -34)
	_more.position = _box.position + Vector2(bw - 92, BOX_H - 58)
	_skip.reset_size()
	_skip.position = _box.position + Vector2(bw - _skip.size.x - 56, -20)
	_place_options()
	for a in _actors.values():
		(a as Actor).layout(size, _box.position.y)


func _place_options() -> void:
	_opts.reset_size()
	var s := _opts.get_combined_minimum_size()
	_opts.size = s
	var x := _box.position.x + _box.size.x - s.x - 40
	if _actors.has("player"): # stand between the two portraits
		x = (size.x - s.x) * 0.5
	_opts.position = Vector2(x, _box.position.y - s.y - 46)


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
	for w in _actors.keys():
		if w != "player" and not _pages.any(func(p: Dictionary) -> bool: return p.who == w):
			(_actors[w] as Actor).queue_free()
			_actors.erase(w)
	if _actors.has("player"):
		(_actors.player as Actor).queue_free()
		_actors.erase("player")
	if not visible:
		visible = true
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.18)
	_layout()
	_show_page()


func hide_dialogue() -> void:
	visible = false
	for a in _actors.values():
		(a as Actor).queue_free()
	_actors.clear()


func _last() -> bool:
	return _page >= _pages.size() - 1


func _actor(who: String) -> Actor:
	if not _actors.has(who):
		var a := Actor.new(who, who == "player")
		_stage.add_child(a)
		a.layout(size, _box.position.y)
		_actors[who] = a
	return _actors[who]


func _show_page() -> void:
	var p: Dictionary = _pages[_page]
	var who: String = p.who
	var n: Dictionary = DB.NPCS.get(who, {})
	var col := UIStyle.BRONZE_HI
	if who == "player":
		_name.set_who(String(Game.char.get("name", "You")), _hero_title(), UIStyle.SKY)
		col = UIStyle.SKY
	else:
		_name.set_who(String(n.get("name", who.capitalize())), String(n.get("title", "")), UIStyle.BRONZE_HI)
	(_box.get_theme_stylebox("panel") as LacquerBox).line = col
	_box.queue_redraw()
	# shrink long pages until they fit the plate
	var fs := 27
	var f := UIStyle.font(500)
	var w := _box.size.x - 124.0
	while fs > 19 and f.get_multiline_string_size(p.text, HORIZONTAL_ALIGNMENT_LEFT, w, fs).y + 5.0 * 4 > BOX_H - 70.0:
		fs -= 1
	_text.add_theme_font_size_override("normal_font_size", fs)
	_text.add_theme_font_size_override("bold_font_size", fs)
	_text.text = p.text
	_text.visible_characters = 0
	_shown = 0.0
	_talk = true
	var me := _actor(who)
	for k in _actors:
		var a: Actor = _actors[k]
		a.gone = a != me and a.right == me.right
		a.active = a == me
	me.say(p.face)
	UIStyle.clear(_opts)
	_opts.visible = false
	_more.visible = false
	_skip.visible = _pages.size() > 1 and not _last()


func _hero_title() -> String:
	var t: String = Game.call("title") if Game.has_method("title") and Game.char.has("cos") else ""
	return t if t != "" else String(DB.CLASSES[Game.char.get("cls", "vagabond")].get("short", DB.CLASSES[Game.char.get("cls", "vagabond")].name))


func _process(dt: float) -> void:
	if not visible:
		return
	_guard -= dt
	var total := _text.get_total_character_count()
	if _text.visible_characters >= 0 and _text.visible_characters < total:
		var before := int(_shown)
		_shown += dt * CPS
		var i := int(_shown)
		var raw: String = _pages[_page].text
		if i > before and i < raw.length() and raw[mini(i, raw.length() - 1)] in [".", "!", "?"]:
			_shown -= dt * CPS * 0.85 # a breath at the end of a sentence
		if i / 3 != before / 3:
			UIStyle.sfx("ui_type")
		_text.visible_characters = mini(int(_shown), total)
	else:
		if _talk:
			_talk = false
			for a in _actors.values():
				(a as Actor).quiet()
		if not _last():
			_more.visible = true
		elif not _opts.visible:
			_show_options()


func _show_options() -> void:
	_text.visible_characters = -1
	_more.visible = false
	_skip.visible = false
	_opts.visible = true
	for i in _options.size():
		var o: Dictionary = _options[i]
		var b := Answer.new(i + 1, String(o.text), i == 0, _pick.bind(i))
		_opts.add_child(b)
		b.appear(i * 0.05)
	_place_options()


func _pick(i: int) -> void:
	if visible and _opts.visible and i < _options.size():
		UIStyle.sfx("ui_click")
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
		KEY_F, KEY_E, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			advance()
		KEY_TAB:
			skip()
		KEY_ESCAPE:
			Game.close_dialogue()
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0:
			_pick(k - KEY_1 if k != KEY_0 else 9)
		_:
			return false
	return true


## One speaker, chest up, standing behind the text plate.
class Actor extends Control:
	var who := ""
	var right := false
	var active := false
	var gone := false
	var _mv: ModelView
	var _face := "neutral"
	var _x := 0.0
	var _hop := 0.0

	func _init(id: String, on_right: bool) -> void:
		who = id
		right = on_right
		mouse_filter = MOUSE_FILTER_IGNORE
		modulate = Color(1, 1, 1, 0)

	func _ready() -> void:
		_mv = ModelView.new(Vector2(640, 700))
		_mv.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(_mv)
		if who == "player":
			_mv.show_player()
		else:
			_mv.show_npc(who)
		_mv.bust(1.47, 2.75, 23.0, -0.42 if right else 0.42)
		_mv.model.play("idle")

	func layout(area: Vector2, box_y: float) -> void:
		var h := minf(area.y * 0.74, 860.0)
		size = Vector2(h * 0.95, h)
		position = Vector2(area.x - size.x - area.x * 0.03 if right else area.x * 0.03, box_y + 96.0 - h)
		if _mv:
			_mv.size = size

	func say(face: String) -> void:
		_face = face
		_hop = 1.0
		if _mv and _mv.model:
			_mv.face(face)
			_mv.model.play("talk")

	func quiet() -> void:
		if _mv and _mv.model and _mv.model.current == "talk":
			_mv.model.play("idle", 1.0, 0.3)
			_mv.face(_face)

	func _process(dt: float) -> void:
		var goal := Color(1, 1, 1, 0) if gone else (Color.WHITE if active else Color(0.55, 0.5, 0.72, 0.95))
		modulate = modulate.lerp(goal, 1.0 - exp(-dt * 12.0))
		visible = modulate.a > 0.02
		_x = lerpf(_x, 0.0 if active else (-46.0 if not right else 46.0), 1.0 - exp(-dt * 10.0))
		_hop = move_toward(_hop, 0.0, dt * 4.5)
		if _mv:
			_mv.position = Vector2(_x, -sin(_hop * PI) * 14.0)
			_mv.size = size


## Darkens the bottom of the picture and adds thin letterbox bars.
class Shade extends Control:
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var c := Color(0.07, 0.04, 0.18, 0.85)
		draw_polygon(PackedVector2Array([Vector2(0, h * 0.42), Vector2(w, h * 0.42), Vector2(w, h), Vector2(0, h)]), PackedColorArray([Color(c, 0), Color(c, 0), c, c]))
		draw_rect(Rect2(0, 0, w, 34), UIStyle.INK)
		draw_colored_polygon(PackedVector2Array([Vector2(0, 34), Vector2(w * 0.36, 34), Vector2(w * 0.34, 40), Vector2(0, 40)]), UIStyle.CORAL)


class NamePlate extends Control:
	var _n := ""
	var _s := ""
	var _c := UIStyle.BRONZE_HI

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func set_who(n: String, s: String, c: Color) -> void:
		_n = n
		_s = s
		_c = c
		queue_redraw()

	func _draw() -> void:
		var f := UIStyle.font(800, true)
		var g := UIStyle.font(700)
		var w := f.get_string_size(_n, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		var sw := g.get_string_size(_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x
		if _s != "":
			var r2 := Rect2(w + 50, 14, sw + 56, 34)
			draw_polyline(LacquerBox.closed(LacquerBox.slab(r2, 12)), UIStyle.INK, 6.0, true)
			draw_colored_polygon(LacquerBox.slab(r2, 12), UIStyle.CORAL)
			draw_string(g, Vector2(r2.position.x + 30, 38), _s, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, UIStyle.PAPER)
		var r := LacquerBox.slab(Rect2(0, 0, w + 66, 54), 20)
		draw_polyline(LacquerBox.closed(r), UIStyle.INK, 8.0, true)
		draw_colored_polygon(r, UIStyle.PAPER)
		draw_colored_polygon(LacquerBox.below(r, 46), _c)
		draw_string(f, Vector2(32, 39), _n, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, UIStyle.INK)


## Bouncing arrow with the key that continues.
class More extends Control:
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(dt: float) -> void:
		if is_visible_in_tree():
			_t += dt
			queue_redraw()

	func _draw() -> void:
		HudParts.keycap(self, Rect2(-10, 0, 32, 32), "F", 20)
		var y := 10.0 + absf(sin(_t * 5.0)) * 8.0
		draw_colored_polygon(PackedVector2Array([Vector2(32, y), Vector2(54, y), Vector2(43, y + 15)]), UIStyle.CORAL)


class Answer extends Button:
	func _init(n: int, t: String, first: bool, cb: Callable) -> void:
		text = "%d   %s" % [n, t]
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(420, 54)
		alignment = HORIZONTAL_ALIGNMENT_LEFT
		add_theme_font_size_override("font_size", 25)
		if first:
			add_theme_stylebox_override("normal", UIStyle._btn(Color("ff6f68"), Color("ef4a5c"), UIStyle.PAPER, 2.5))
		pressed.connect(cb)
		mouse_entered.connect(func() -> void: UIStyle.sfx("ui_hover"))

	func appear(delay: float) -> void:
		modulate.a = 0.0
		var t := create_tween()
		t.tween_interval(delay)
		t.tween_property(self, "modulate:a", 1.0, 0.12)
