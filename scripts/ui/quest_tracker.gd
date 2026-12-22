class_name QuestTracker
extends VBoxContainer
## Accepted quests with objectives and distance, main story first. Each quest sits on an ink ribbon so it reads over any landscape.

const W := 430.0

var _dist := {}
var _t := 0.0
var _state := {} ## quest id -> joined lines, to flash what changed


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 10)
	custom_minimum_size.x = W
	theme = UIStyle.theme()


func refresh() -> void:
	UIStyle.clear(self)
	_dist.clear()
	if Game.char.is_empty():
		return
	var l: Array = Game.tracked_quests()
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return bool(a.main) and not bool(b.main))
	if not l.any(func(q: Dictionary) -> bool: return q.main):
		var c := QuestGuide.current()
		if c != "" and DB.QUESTS.has(c) and Game.quest_state(c) == "available":
			l.push_front({"id": c, "name": DB.QUESTS[c].name, "main": true, "ready": false, "lines": ["Speak with " + String(DB.NPCS[DB.QUESTS[c].giver].name)]})
	for q in l.slice(0, 4):
		_add(q)
	_t = 0.0


func _add(q: Dictionary) -> void:
	var col := UIStyle.GOLD if q.main else (UIStyle.CORAL.lightened(0.25) if q.get("bounty", false) else UIStyle.TEAL)
	var p := Ribbon.new(col)
	p.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(p)
	var v := UIStyle.vbox(1)
	p.add_child(v)
	var h := UIStyle.hbox(8)
	h.add_child(_shade(UIStyle.ellipsis(UIStyle.label(q.name, 23, col.lightened(0.35), 700, true))))
	var d := _shade(UIStyle.label("", UIStyle.S_SMALL, UIStyle.PAPER, 800))
	h.add_child(d)
	_dist[q.id] = d
	v.add_child(h)
	for s in q.lines:
		var r := UIStyle.hbox(9)
		var tk := JournalWindow.Tick.new(q.ready, 18)
		tk.modulate = UIStyle.GOOD if q.ready else col
		r.add_child(tk)
		var lb := UIStyle.wrap(_shade(UIStyle.label(s, 20, UIStyle.GOOD if q.ready else UIStyle.IVORY, 700)), W - 74)
		r.add_child(lb)
		v.add_child(r)
	var key := "|".join(PackedStringArray(q.lines))
	if _state.has(q.id) and _state[q.id] != key:
		p.flash()
	_state[q.id] = key


func _shade(l: Label) -> Label:
	l.add_theme_constant_override("outline_size", 8)
	l.add_theme_color_override("font_outline_color", Color(UIStyle.INK, 0.95))
	return l


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.5
	var pl: Node3D = Game.player
	if not is_instance_valid(pl):
		return
	for q in _dist:
		var g := QuestGuide.goal(q)
		(_dist[q] as Label).text = "" if g.is_empty() else (String(g.note) if g.has("note") else "%d m" % int(pl.global_position.distance_to(g.pos)))


## Ink ribbon that is solid at the right edge of the screen and fades towards the picture.
class Ribbon extends MarginContainer:
	var _c := Color.WHITE
	var _f := 0.0

	func _init(c: Color) -> void:
		_c = c
		add_theme_constant_override("margin_left", 34)
		add_theme_constant_override("margin_right", 20)
		add_theme_constant_override("margin_top", 6)
		add_theme_constant_override("margin_bottom", 8)

	func flash() -> void:
		_f = 1.0

	func _process(dt: float) -> void:
		if _f > 0.0:
			_f = maxf(0.0, _f - dt * 1.4)
			queue_redraw()

	func _draw() -> void:
		var a := Color(UIStyle.INK, 0.62).lerp(Color(_c, 0.7), _f)
		var o := Color(a, 0.05)
		draw_polygon(PackedVector2Array([Vector2(26, 0), Vector2(size.x * 0.55, 0), Vector2(size.x * 0.52, size.y), Vector2(14, size.y)]), PackedColorArray([o, a, a, o]))
		draw_colored_polygon(PackedVector2Array([Vector2(size.x * 0.55, 0), Vector2(size.x, 0), Vector2(size.x, size.y), Vector2(size.x * 0.52, size.y)]), a)
		draw_colored_polygon(LacquerBox.slab(Rect2(size.x - 9, 0, 9, size.y), 3), _c)
