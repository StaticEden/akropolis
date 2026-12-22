class_name DutyList
extends Control
## Right edge: accepted quests and called hunts, right aligned, straight on the picture.

const W := 420.0
var _l: Array = []
var _sig := ""
var _flash := {}
var _t := 0.0
var _dist := {}


func _init() -> void:
	custom_minimum_size = Vector2(W, 300)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func refresh() -> void:
	if Game.char.is_empty():
		return
	var l: Array = Game.tracked_quests()
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return bool(a.main) and not bool(b.main))
	if not l.any(func(q: Dictionary) -> bool: return q.main):
		var c := QuestGuide.current()
		if c != "" and DB.QUESTS.has(c) and Game.quest_state(c) == "available":
			l.push_front({"id": c, "name": DB.QUESTS[c].name, "main": true, "ready": false, "lines": ["Speak with " + String(DB.NPCS[DB.QUESTS[c].giver].name)]})
	for h: Dictionary in Soc.hunts():
		if String(h.get("state", "")) in ["gathering", "active", "called"]:
			l.append({"id": "hunt:%s" % h.id, "name": "Hunt: %s" % h.name, "main": false, "hunt": true, "ready": false,
				"lines": ["%d gathered%s" % [int(h.get("gathered", 0)), ", starts in %s" % HuntTime.left(float(h.get("starts_in", 0.0))) if float(h.get("starts_in", 0.0)) > 0.0 else ", fight is on"]]})
	l = l.slice(0, 6)
	for q: Dictionary in l:
		var k := "|".join(PackedStringArray(q.lines))
		if _flash.has(q.id) and _flash[q.id][0] != k and not q.get("hunt", false):
			_flash[q.id] = [k, 1.0]
		elif not _flash.has(q.id) or _flash[q.id][0] != k:
			_flash[q.id] = [k, 0.0]
	_l = l
	_measure()
	queue_redraw()


func _measure() -> void:
	var pl: Node3D = Game.player
	var s := ""
	_dist = {}
	if is_instance_valid(pl):
		for q: Dictionary in _l:
			var g := QuestGuide.goal(q.id) if not q.get("hunt", false) else {}
			_dist[q.id] = "" if g.is_empty() else (String(g.note) if g.has("note") else "%d m" % int(pl.global_position.distance_to(g.pos)))
			s += _dist[q.id]
	if s != _sig:
		_sig = s
		queue_redraw()


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 1.0
		if _l.any(func(q: Dictionary) -> bool: return q.get("hunt", false)) or not Soc.hunts().is_empty():
			refresh()
		else:
			_measure()
	for k in _flash:
		if _flash[k][1] > 0.0:
			_flash[k][1] = maxf(0.0, _flash[k][1] - dt * 0.7)
			queue_redraw()


func _draw() -> void:
	var y := 16.0
	var x := size.x - 26.0
	for q: Dictionary in _l:
		var col := Ui.HUNT if q.get("hunt", false) else Ui.GOLD
		var fl: float = _flash[q.id][1] if _flash.has(q.id) else 0.0
		if fl > 0.0:
			draw_texture_rect_region(Ui.tex("fade"), Rect2(x - 330, y - 16, 350, 22), Rect2(256, 0, -256, 4), Color(Ui.GOLD, 0.35 * fl))
		Ui.text(self, Vector2(x, y), q.name, 16, col.lerp(Color.WHITE, fl), 500, 1)
		_mark(Vector2(x + 14, y - 6), q)
		y += 22
		for s: String in q.lines:
			var f := Ui.font(500)
			for part: String in _wrap(f, s + ("" if _dist.get(q.id, "") == "" else "   " + _dist[q.id]), 15, W - 60):
				Ui.text(self, Vector2(x, y), part, 15, Ui.GOOD if q.ready else Color("bfe0f2"), 500, 1)
				y += 18
			_tri(Vector2(x + 9, y - 23), Ui.GOOD if q.ready else Color("bfe0f2"))
			y += 3
		y += 11


func _tri(c: Vector2, col: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c + Vector2(-3, -6), c + Vector2(6, 0), c + Vector2(-3, 6), c + Vector2(-0.5, 0)]), Color(Ui.INK, 0.5))
	draw_colored_polygon(PackedVector2Array([c + Vector2(-2, -4.4), c + Vector2(4.4, 0), c + Vector2(-2, 4.4), c + Vector2(0, 0)]), col)


func _mark(c: Vector2, q: Dictionary) -> void:
	Plates.marker(self, c, "hunt" if q.get("hunt", false) else ("ready" if q.ready else "available"), 0.52, 1.0, bool(q.main))


static func _wrap(f: Font, s: String, fs: int, w: float) -> Array:
	var out := [""]
	for word in s.split(" ", true):
		var t: String = word if out[-1] == "" else out[-1] + " " + word
		if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w and out[-1] != "":
			out.append(word)
		else:
			out[-1] = t
	return out


class HuntTime:
	static func left(t: float) -> String:
		var s := int(maxf(0.0, t))
		return "%d:%02d" % [s / 60, s % 60]
