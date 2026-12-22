class_name Herald
extends Control
## Announcements as fine typography: letters that settle into place, two hairlines, one pass of light. Nothing bounces.
## kinds: zone, level, class, quest, duty, limit, chapter, boss, fail

const STYLE := {
	"zone": {"fs": 54, "y": 0.235, "hold": 3.2, "sub_first": false}, "level": {"fs": 46, "y": 0.235, "hold": 2.4}, "class": {"fs": 46, "y": 0.235, "hold": 2.6},
	"quest": {"fs": 32, "y": 0.20, "hold": 2.4}, "duty": {"fs": 58, "y": 0.27, "hold": 3.4}, "limit": {"fs": 50, "y": 0.30, "hold": 1.7}, "chapter": {"fs": 58, "y": 0.36, "hold": 3.6},
	"boss": {"fs": 58, "y": 0.27, "hold": 3.0}, "fail": {"fs": 58, "y": 0.36, "hold": 3.0}}

var _q: Array = []
var _cur := {}
var _t := 0.0
var _glyphs: Array = [] ## [char, x offset without tracking, advance]
var _w := 0.0
var _fs := 48


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func push(kind: String, title: String, sub: String, col := Ui.GOLD) -> void:
	var e := {"kind": kind, "title": title, "sub": sub, "col": col}
	if kind == "limit": # happens now, everything else can wait
		_q.push_front(e)
		_cur = {}
		return
	if kind == "zone":
		_q = _q.filter(func(x: Dictionary) -> bool: return x.kind != "zone")
	_q.append(e)
	while _q.size() > 5:
		_q.pop_front()


func clear() -> void:
	_q.clear()
	_cur = {}
	queue_redraw()


func busy() -> bool:
	return not _cur.is_empty() or not _q.is_empty()


func _process(dt: float) -> void:
	if _cur.is_empty():
		if _q.is_empty():
			return
		_cur = _q.pop_front()
		_t = 0.0
		_measure()
	else:
		_t += dt
		var st: Dictionary = STYLE[_cur.kind]
		if _t > float(st.hold) - (0.6 if not _q.is_empty() else 0.0) + 0.6:
			_cur = {}
	queue_redraw()


func _measure() -> void:
	var f := Ui.font(400, true)
	_fs = STYLE[_cur.kind].fs
	var s := String(_cur.title)
	while _fs > 24 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, _fs).x + s.length() * 6.0 > size.x * 0.72:
		_fs -= 2
	_glyphs = []
	_w = 0.0
	for c in s:
		var a := f.get_string_size(c, HORIZONTAL_ALIGNMENT_LEFT, -1, _fs).x
		_glyphs.append([c, _w, a])
		_w += a


static func _ease(x: float) -> float:
	return 1.0 - pow(1.0 - clampf(x, 0.0, 1.0), 3.0)


func _draw() -> void:
	if _cur.is_empty():
		return
	var st: Dictionary = STYLE[_cur.kind]
	var kind: String = _cur.kind
	var col: Color = _cur.col
	var hold: float = st.hold
	var out := clampf((hold + 0.6 - _t) / 0.6, 0.0, 1.0)
	var a := _ease(_t / 0.5) * out
	var c := Vector2(size.x * 0.5, size.y * float(st.y)).round()
	var big := _fs >= 40
	var track := (2.0 + _fs * 0.05) + (_fs * 0.22) * (1.0 - _ease(_t / 1.1))
	var w := _w + track * maxf(0.0, _glyphs.size() - 1)
	# the picture darkens softly behind the words
	var bw := maxf(w, 420.0) * 1.7
	var bh := _fs * (4.2 if big else 3.4)
	draw_texture_rect(Ui.tex("soft"), Rect2(c.x - bw * 0.5, c.y - bh * 0.52, bw, bh), false, Color(Ui.INK, 0.78 * a))
	if kind in ["limit", "boss", "duty"]:
		draw_texture_rect(Ui.tex("soft"), Rect2(c.x - bw * 0.36, c.y - bh * 0.36, bw * 0.72, bh * 0.66), false, Color(col, 0.22 * a))
	var f := Ui.font(400, true)
	var x0 := c.x - w * 0.5
	var sweep := (_t - 0.45) / 0.9
	for i in _glyphs.size():
		var g: Array = _glyphs[i]
		var k := _ease((_t - 0.018 * i) / 0.45) * out
		var p := Vector2(x0 + g[1] + track * i, c.y)
		var u := (p.x - x0) / maxf(w, 1.0)
		var lit := exp(-pow((u - sweep * 1.4 + 0.2) / 0.09, 2.0)) if sweep > 0.0 and sweep < 1.2 else 0.0
		var gc := col.lerp(Ui.IVORY, 0.45).lerp(Color.WHITE, lit)
		draw_string_outline(f, p, g[0], HORIZONTAL_ALIGNMENT_LEFT, -1, _fs, 12, Color(Ui.INK, 0.22 * k))
		draw_string_outline(f, p, g[0], HORIZONTAL_ALIGNMENT_LEFT, -1, _fs, 5, Color(Ui.INK, 0.55 * k))
		draw_string(f, p, g[0], HORIZONTAL_ALIGNMENT_LEFT, -1, _fs, Color(gc, k))
		if lit > 0.05:
			draw_string_outline(f, p, g[0], HORIZONTAL_ALIGNMENT_LEFT, -1, _fs, 6, Color(col.lightened(0.5), 0.35 * lit * k))
	# hairlines open from the middle
	var half := (maxf(w * 0.5, 170.0) + 60.0) * _ease((_t - 0.1) / 0.8)
	var y := c.y + (22.0 if big else 15.0)
	var hc := Color(col.lerp(Ui.BRONZE_HI, 0.5), 0.9 * a)
	if big:
		Ui.ray(self, Vector2(c.x - 62, y), Vector2(c.x - 62 - half, y), hc, 1.3)
		Ui.ray(self, Vector2(c.x + 62, y), Vector2(c.x + 62 + half, y), hc, 1.3)
		draw_texture_rect(Ui.tex("rule"), Rect2(c.x - 60, y - 12, 120, 24), false, Color(1, 1, 1, a))
		var top := c.y - _fs * 0.98
		Ui.rule(self, Vector2(c.x, top), half * 0.8, Color(hc, hc.a * 0.6))
	else:
		Ui.rule(self, Vector2(c.x, y), half, hc, 1.2)
		draw_texture_rect(Ui.tex("diamond"), Rect2(c.x - 6, y - 6, 12, 12), false, Color(1, 1, 1, a))
	if sweep > 0.0 and sweep < 1.0: # a glint runs along the line with the light
		draw_texture_rect(Ui.tex("soft"), Rect2(c.x - half - 60 + (half * 2 + 120) * sweep - 46, y - 5, 92, 10), false, Color(1, 0.96, 0.84, 0.8 * sin(sweep * PI) * out))
	var sub: String = _cur.sub
	if sub != "":
		Ui.text(self, Vector2(c.x, y + (34 if big else 25)), sub, 19 if big else 16, Color(Ui.IVORY, clampf((_t - 0.35) / 0.4, 0.0, 1.0) * out), 400, 0, false, 1.3, size.x * 0.7)
