class_name Notices
extends Control
## Small lines that come and go: things you picked up (right), and refusals such as "Out of range" (centre).

var centered := false
var most := 5
var hold := 4.2
var _l: Array = []


func _init(mid := false) -> void:
	centered = mid
	most = 2 if mid else 6
	hold = 1.9 if mid else 4.2
	custom_minimum_size = Vector2(420, 150)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func add(icon: String, s: String, col: Color, sub := "") -> void:
	for e: Dictionary in _l:
		if centered and e.s == s:
			e.t = 0.15
			return
	if _l.size() >= most:
		_l.pop_front()
	_l.append({"i": icon, "s": s, "c": col, "sub": sub, "t": 0.0})


func clear() -> void:
	_l.clear()
	queue_redraw()


func _process(dt: float) -> void:
	if _l.is_empty():
		return
	for e: Dictionary in _l:
		e.t += dt
	_l = _l.filter(func(e: Dictionary) -> bool: return e.t < hold)
	queue_redraw()


func _draw() -> void:
	var y := size.y - 8.0
	for i in range(_l.size() - 1, -1, -1):
		var e: Dictionary = _l[i]
		var a := clampf(e.t / 0.18, 0.0, 1.0) * clampf((hold - e.t) / 0.6, 0.0, 1.0)
		if centered:
			Ui.text(self, Vector2(size.x * 0.5, y), e.s, 18, Color(e.c, a), 500, 0, false, 1.3)
			y -= 26
			continue
		var x := size.x
		var w := Ui.width(e.s, 16)
		draw_texture_rect_region(Ui.tex("fade"), Rect2(x - w - 100, y - 20, w + 100, 28), Rect2(256, 0, -256, 4), Color(Ui.INK, 0.55 * a))
		if e.i != "":
			Icons.draw(self, e.i, Rect2(x - 25, y - 18, 24, 24), Color(1, 1, 1, a))
			Ui.patch(self, "slot_over", Rect2(x - 26, y - 19, 26, 26), Color(1, 1, 1, a))
			x -= 33
		Ui.text(self, Vector2(x, y), e.s, 16, Color(e.c, a), 500, 1)
		y -= 31
