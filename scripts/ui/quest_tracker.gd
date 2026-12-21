class_name QuestTracker
extends VBoxContainer
## Accepted quests with objectives and distance, main story first.

var _dist := {}
var _t := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 14)
	custom_minimum_size.x = 330
	theme = UIStyle.theme()


func refresh() -> void:
	UIStyle.clear(self)
	_dist.clear()
	if Game.char.is_empty():
		return
	var l: Array = Game.tracked_quests()
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return bool(a.main) and not bool(b.main))
	if l.is_empty():
		var c := QuestGuide.current()
		if c != "":
			l = [{"id": c, "name": DB.QUESTS[c].name, "main": true, "ready": false, "lines": ["Speak with " + DB.NPCS[DB.QUESTS[c].giver].name]}]
	for q in l.slice(0, 4):
		var v := UIStyle.vbox(0)
		var h := UIStyle.hbox(9)
		var dia := JournalWindow.Tick.new(false, 18)
		dia.modulate = Color("ffcf56") if q.main else UIStyle.TEAL
		h.add_child(dia)
		h.add_child(UIStyle.wrap(_shade(UIStyle.ellipsis(UIStyle.label(q.name, UIStyle.S_BODY, Color("ffdf94") if q.main else Color("a5ece4"), 800)))))
		var d := _shade(UIStyle.label("", UIStyle.S_SMALL, UIStyle.MUTED, 700))
		h.add_child(d)
		_dist[q.id] = d
		v.add_child(h)
		for s in q.lines:
			var m := MarginContainer.new()
			m.add_theme_constant_override("margin_left", 27)
			m.mouse_filter = MOUSE_FILTER_IGNORE
			m.add_child(_shade(UIStyle.wrap(UIStyle.label(s, UIStyle.S_SMALL, UIStyle.GOOD if q.ready else UIStyle.IVORY))))
			v.add_child(m)
		add_child(v)
	_t = 0.0


func _shade(l: Label) -> Label:
	l.add_theme_constant_override("outline_size", 7)
	l.add_theme_color_override("font_outline_color", Color(UIStyle.INK, 0.85))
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
		(_dist[q] as Label).text = "" if g.is_empty() else "%d m" % int(pl.global_position.distance_to(g.pos))
