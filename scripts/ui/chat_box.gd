class_name ChatBox
extends Control
## Bottom left. Tabs General, Battle, Event; coloured channels; Enter writes, Tab changes channel.
## /say /party /guild /shout, and every emote as a command: /wave /dance /sit ...

const W := 420.0
const LINES_H := 172.0
const TABS := ["General", "Battle", "Event"]
const KEEP := 160
## log kind -> [tabs, colour]
const KINDS := {"info": [[0], "cfcabb"], "combat": [[1], "e3c9a0"], "hurt": [[1], "f0997f"], "loot": [[0, 2], "d9e2a2"], "quest": [[0, 2], "f0d98e"], "error": [[1], "e58f78"], "emote": [[0], "a9d6c8"], "hunt": [[0, 2], "f2b844"]}

static var inst: ChatBox

var channel := "say"
var _tab := 0
var _text: Array[RichTextLabel] = []
var _in: LineEdit
var _buttons: Array[TabPick] = []
var _bar: Control
var _last := ["", "", ""]
var _rep := [1, 1, 1]
var _new := [false, false, false]
var _glass: Panel


func _init() -> void:
	theme = Ui.theme()
	custom_minimum_size = Vector2(W, LINES_H + 66)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	_glass = Panel.new()
	_glass.add_theme_stylebox_override("panel", Ui.box("hud"))
	_glass.size = Vector2(W, LINES_H + 6)
	_glass.mouse_filter = MOUSE_FILTER_IGNORE
	_glass.modulate.a = 0.5
	add_child(_glass)
	for i in 3:
		var r := RichTextLabel.new()
		r.bbcode_enabled = false
		r.scroll_following = true
		r.position = Vector2(16, 4)
		r.size = Vector2(W - 24, LINES_H - 2)
		r.visible = i == 0
		r.mouse_filter = MOUSE_FILTER_PASS
		r.mouse_force_pass_scroll_events = false
		r.add_theme_font_override("normal_font", Ui.font(500))
		r.add_theme_font_size_override("normal_font_size", 15)
		r.add_theme_constant_override("outline_size", 4)
		r.add_theme_color_override("font_outline_color", Color(Ui.INK, 0.70))
		r.add_theme_constant_override("line_separation", 0)
		r.get_v_scroll_bar().modulate.a = 0.0
		r.get_v_scroll_bar().mouse_filter = MOUSE_FILTER_IGNORE
		_text.append(r)
		add_child(r)
	_bar = Control.new()
	_bar.mouse_filter = MOUSE_FILTER_IGNORE
	_bar.draw.connect(_draw_bar)
	add_child(_bar)
	_in = LineEdit.new()
	_in.position = Vector2(28, LINES_H + 12)
	_in.size = Vector2(W - 30, 26)
	_in.add_theme_stylebox_override("normal", Ui.box("well", 62, 2))
	_in.add_theme_stylebox_override("focus", Ui.box("well", 62, 2))
	_in.add_theme_font_size_override("font_size", 15)
	_in.max_length = 160
	_in.focus_mode = FOCUS_CLICK
	_in.context_menu_enabled = false
	_in.text_submitted.connect(_send)
	_in.gui_input.connect(_in_key)
	_in.focus_entered.connect(func() -> void: _bar.queue_redraw())
	_in.focus_exited.connect(func() -> void: _bar.queue_redraw())
	add_child(_in)
	move_child(_bar, -1)
	var x := 28.0
	for i in 3:
		var b := TabPick.new(TABS[i], func() -> void: pick(i))
		b.position = Vector2(x, LINES_H + 42)
		x += b.size.x + 2
		_buttons.append(b)
		add_child(b)
	_buttons[0].on = true
	var bub := RoundButton.new("glyph_chat", 21, "Change channel", "Tab", "Say, party, guild or shout.")
	bub.position = Vector2(2, LINES_H + 14)
	bub.pressed.connect(cycle)
	add_child(bub)


func _enter_tree() -> void:
	inst = self
	for ch: String in Soc.CHANNELS + ["system"]:
		for h in Soc.history(ch).slice(-12):
			if h is Dictionary:
				line(ch, String(h.get("who", "")), String(h.get("text", "")))
			elif h is Array and h.size() >= 2:
				line(ch, String(h[0]), String(h[1]))
	Soc.link("chat_line", line)


func _exit_tree() -> void:
	if inst == self:
		inst = null


## One line from a person or from the world.
func line(ch: String, who: String, s: String) -> void:
	var col: Color = Soc.COLORS.get(ch, Ui.IVORY)
	match ch:
		"system":
			_put([0], s, col)
		"combat":
			_put([1], s, col)
		_:
			var pre: String = {"party": "(%s) ", "guild": "[%s] ", "shout": "%s shouts: "}.get(ch, "%s: ") % who
			_put([0], pre + s, col)


## Game.log_line
func add(s: String, kind: String) -> void:
	var k: Array = KINDS.get(kind, KINDS.info)
	_put(k[0], s, Color(k[1]))


func _put(tabs: Array, s: String, col: Color) -> void:
	for t: int in tabs:
		var r := _text[t]
		if s == _last[t] and r.get_paragraph_count() > 0:
			_rep[t] += 1
			r.remove_paragraph(r.get_paragraph_count() - 1)
		else:
			_last[t] = s
			_rep[t] = 1
		r.push_paragraph(HORIZONTAL_ALIGNMENT_LEFT)
		r.push_color(col)
		r.add_text(s + ("  x%d" % _rep[t] if _rep[t] > 1 else ""))
		r.pop()
		r.pop()
		if r.get_paragraph_count() > KEEP:
			r.remove_paragraph(0)
		if t != _tab and not _new[t]:
			_new[t] = true
			_buttons[t].dot = true
	_bar.queue_redraw()


func pick(i: int) -> void:
	_tab = i
	_new[i] = false
	for j in 3:
		_text[j].visible = j == i
		_buttons[j].on = j == i
		if j == i:
			_buttons[j].dot = false
	_bar.queue_redraw()


func cycle() -> void:
	channel = Soc.CHANNELS[(Soc.CHANNELS.find(channel) + 1) % Soc.CHANNELS.size()]
	_bar.queue_redraw()


func typing() -> bool:
	return _in.has_focus()


func focus(start := "") -> void:
	_in.grab_focus()
	_in.text = start
	_in.caret_column = start.length()
	_in.edit()


func leave() -> void:
	_in.text = ""
	_in.release_focus()


func _in_key(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed:
		if e.keycode == KEY_ESCAPE:
			leave()
			_in.accept_event()
		elif e.keycode == KEY_TAB:
			cycle()
			_in.accept_event()


func _send(s: String) -> void:
	s = s.strip_edges()
	leave()
	if s == "":
		return
	if s.begins_with("/"):
		var cmd := s.get_slice(" ", 0).substr(1).to_lower()
		var rest := s.substr(cmd.length() + 1).strip_edges()
		var ch: String = {"s": "say", "p": "party", "g": "guild", "sh": "shout", "y": "shout"}.get(cmd, cmd)
		if ch in Soc.CHANNELS:
			channel = ch
			_bar.queue_redraw()
			if rest != "":
				_speak(rest)
		elif not emote(cmd):
			_put([_tab], "/%s is not something you know how to do." % cmd, Color(KINDS.error[1]))
		return
	_speak(s)


func _speak(s: String) -> void:
	if not Soc.say(channel, s):
		line(channel, String(Game.char.get("name", "You")), s)
	else:
		# Social echoes lines through chat_line; if it does not, nothing is lost but the echo
		pass


## /wave, /dance, /dance_3 ... Returns false when there is no such emote.
static func emote(cmd: String) -> bool:
	var id := ""
	if Game.EMOTES.has(cmd):
		id = cmd
	else:
		var l := Game.EMOTES.keys().filter(func(k: String) -> bool: return k.begins_with(cmd + "_") or String(Game.EMOTES[k]).to_lower() == cmd)
		if not l.is_empty():
			id = l.pick_random()
	if id == "" or not is_instance_valid(Game.player):
		return id != ""
	Game.player.emote(id)
	if inst:
		var t: Variant = Game.player.target
		var at := " at %s" % t.display_name if is_instance_valid(t) and t != Game.player and not t.get("hostile") else ""
		var verb: String = {"wave": "You wave", "cheer": "You cheer", "victory": "You strike a pose", "sit": "You sit down", "talk": "You explain, at length", "ultimate": "You land heroically"}.get(id, "You dance")
		inst._put([0], "%s%s." % [verb, at if id != "sit" else ""], Color(KINDS.emote[1]))
	return true


func _draw_bar() -> void:
	# thin scroll line on the left, lit where you are
	var r := _text[_tab]
	var sb := r.get_v_scroll_bar()
	var top := 8.0
	var h := LINES_H - 14.0
	_bar.draw_rect(Rect2(6, top, 1.5, h), Color(Ui.BRONZE, 0.45))
	var f := clampf(sb.page / maxf(sb.max_value, 1.0), 0.08, 1.0)
	var at := clampf(sb.value / maxf(sb.max_value - sb.page, 1.0), 0.0, 1.0)
	_bar.draw_rect(Rect2(5, top + (h - h * f) * at, 3.5, h * f), Ui.BRONZE_HI)
	var col: Color = Soc.COLORS[channel]
	Ui.text(_bar, Vector2(36, LINES_H + 30), String(Soc.NAMES[channel]) + ":", 15, Color(col, 1.0 if _in.has_focus() else 0.75), 500)


func _process(_dt: float) -> void:
	if Engine.get_process_frames() % 6 == 0:
		var over := Rect2(global_position, Vector2(W, LINES_H)).has_point(get_global_mouse_position()) or _in.has_focus()
		_glass.modulate.a = move_toward(_glass.modulate.a, 1.0 if over else (0.5 if _text[_tab].get_paragraph_count() > 1 else 0.25), 0.12)
		if over:
			_bar.queue_redraw()


class TabPick extends Control:
	var on := false:
		set(v):
			on = v
			queue_redraw()
	var dot := false:
		set(v):
			dot = v
			queue_redraw()
	var _s := ""
	var _h := false
	var _cb: Callable

	func _init(s: String, cb: Callable) -> void:
		_s = s
		_cb = cb
		size = Vector2(Ui.width(s, 14) + 30, 22)
		custom_minimum_size = size
		mouse_filter = MOUSE_FILTER_PASS
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			_cb.call()

	func _draw() -> void:
		Ui.patch(self, "row_hover" if on or _h else "well", Rect2(Vector2.ZERO, size))
		if on:
			draw_rect(Rect2(4, size.y - 2, size.x - 8, 1.5), Ui.BRONZE_HI)
		if dot:
			draw_circle(Vector2(9, 7), 2.2, Ui.GOLD, true, -1, true)
		Ui.text(self, Vector2(size.x * 0.5, 16), _s, 14, Ui.IVORY if on else Ui.MUTED, 500, 0)
