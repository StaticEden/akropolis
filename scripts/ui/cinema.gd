class_name Cinema
extends Control
## Full-screen anime moments on top of the game: limit break cut-in, chapter cards, boss title cards.
## One at a time, never takes input, never pauses.

signal finished

var _kind := ""
var _t := 0.0
var _len := 1.0
var _d := {}
var _q: Array = []
var _lines: ColorRect
var _mat: ShaderMaterial
var _face_clip: Control
var _face: ModelView
var _top: Control
var _boss: ModelView
var _boss_id := ""
var _face_sig := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)
	_lines = ColorRect.new()
	_lines.mouse_filter = MOUSE_FILTER_IGNORE
	_lines.set_anchors_preset(PRESET_FULL_RECT)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/ui_speedlines.gdshader")
	_lines.material = _mat
	_lines.visible = false
	_face_clip = Control.new()
	_face_clip.mouse_filter = MOUSE_FILTER_IGNORE
	_face_clip.set_anchors_preset(PRESET_FULL_RECT)
	_face_clip.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	_face_clip.draw.connect(_draw_mask)
	add_child(_face_clip)
	_face_clip.add_child(_lines)
	_top = Control.new()
	_top.mouse_filter = MOUSE_FILTER_IGNORE
	_top.set_anchors_preset(PRESET_FULL_RECT)
	_top.draw.connect(_draw_top)
	add_child(_top)
	visible = false


func busy() -> bool:
	return _kind != ""


## The face is built ahead of time, so the cut-in never hitches in the middle of a fight.
func prepare() -> void:
	if Game.char.is_empty():
		return
	var sig := str(Game.char.get("cls"), Game.char.get("equipment"), Game.char.get("cos", {}).get("worn"), Game.char.get("cos", {}).get("hide_head"), Game.char.get("hair_color"))
	if _face != null and sig == _face_sig:
		return
	_face_sig = sig
	if _face == null:
		_face = ModelView.new(Vector2(900, 420))
		_face.mouse_filter = MOUSE_FILTER_IGNORE
		_face_clip.add_child(_face)
	var a := ModelView.player_look()
	var eq: Dictionary = a.equipment.duplicate()
	eq.erase("weapon")
	_face.show_character(a.look, eq, a.cosmetics)
	_face.model.play("combat_idle")
	_face.bust(1.52, 1.45, 24.0, 0.30, 0.0)
	_face.face("angry")
	_face.visible = false


func cutin(move: String, shout: String, col: Color) -> void:
	prepare()
	_start("cutin", 1.35, {"title": move, "sub": shout, "col": col}, true)


func chapter(title: String, sub: String) -> void:
	_start("chapter", 4.0, {"title": sub if sub != "" else title, "sub": title if sub != "" else "", "col": UIStyle.CORAL})


func boss(id: String, title: String, sub: String, col := UIStyle.CORAL) -> void:
	_start("boss", 2.7, {"title": title, "sub": sub, "col": col, "id": id})


func _start(kind: String, secs: float, d: Dictionary, now := false) -> void:
	if _kind != "" and not now:
		_q.append([kind, secs, d])
		return
	_kind = kind
	_len = secs
	_d = d
	_t = 0.0
	visible = true
	_lines.visible = kind != "chapter"
	if _face:
		_face.visible = kind == "cutin"
	if _boss:
		_boss.visible = kind == "boss"
	var c: Color = d.col
	_mat.set_shader_parameter("mode", 0)
	_mat.set_shader_parameter("color_a", c.lightened(0.05))
	_mat.set_shader_parameter("color_b", Color.from_hsv(fposmod(c.h + 0.08, 1.0), minf(1.0, c.s * 1.1), c.v * 0.42))
	_mat.set_shader_parameter("line", Color(1, 1, 1, 0.9))
	_mat.set_shader_parameter("amount", 0.42)
	_mat.set_shader_parameter("aspect", size.x / maxf(size.y, 1.0))
	_mat.set_shader_parameter("speed", 2.6)
	if kind == "boss":
		_show_boss(d.id)
	_process(0.0)


func _show_boss(id: String) -> void:
	var path := "res://assets/models/monsters/%s.glb" % id
	if _boss == null:
		_boss = ModelView.new(Vector2(760, 460))
		_boss.mouse_filter = MOUSE_FILTER_IGNORE
		_boss.spin = false
		_face_clip.add_child(_boss)
	if id != _boss_id:
		_boss_id = id
		var npc: String = DB.MONSTERS.get(id, {}).get("npc", "")
		if npc != "":
			_boss.clear_prop()
			_boss.show_npc(npc)
			_boss.bust(1.45, 2.2, 22.0, 0.3)
			_boss.face("smug")
		elif _boss.show_prop(path):
			_boss.set_yaw(0.35, true)
			_boss.set_zoom(1.42)
	_boss.visible = _boss.prop != null or _boss.model != null and _boss.model.visible


func skip() -> void:
	if _kind != "":
		_t = maxf(_t, _len - 0.2)


func _process(dt: float) -> void:
	if _kind == "":
		return
	_t += dt
	if _t >= _len:
		_kind = ""
		visible = false
		if _face:
			_face.visible = false
		if _boss:
			_boss.visible = false
		finished.emit()
		if not _q.is_empty():
			var n: Array = _q.pop_front()
			_start(n[0], n[1], n[2])
		return
	_mat.set_shader_parameter("time", _t)
	if _kind == "cutin" and _face:
		var h := size.y * 0.40
		_face.size = Vector2(h * 2.3, h * 1.55)
		var k := Banner._out(_t / 0.22)
		_face.position = Vector2(size.x * 0.30 - _face.size.x * 0.5 - (1.0 - k) * size.x * 0.4 + _t * 26.0, size.y * 0.5 - _face.size.y * 0.40)
	elif _kind == "boss" and _boss:
		var h2 := size.y * 0.36
		_boss.size = Vector2(h2 * 1.6, h2 * 1.1)
		var k2 := Banner._out(_t / 0.3)
		_boss.position = Vector2(size.x * 0.76 - _boss.size.x * 0.5 + (1.0 - k2) * size.x * 0.4 - _t * 14.0, size.y * 0.305 - _boss.size.y * 0.5)
	_face_clip.queue_redraw()
	_top.queue_redraw()


## Openness of the slash: snaps open, holds, snaps shut.
func _open() -> float:
	return Banner._out(_t / 0.16) * (1.0 - pow(clampf((_t - _len + 0.2) / 0.2, 0.0, 1.0), 2.0))


func _band(cy: float, hh: float, tilt: float) -> PackedVector2Array:
	var w := size.x
	return PackedVector2Array([Vector2(-10, cy - hh + tilt), Vector2(w + 10, cy - hh - tilt), Vector2(w + 10, cy + hh - tilt), Vector2(-10, cy + hh + tilt)])


func _shape() -> PackedVector2Array:
	if _kind == "cutin":
		return _band(size.y * 0.5, size.y * 0.19 * _open(), size.y * 0.09)
	return _band(size.y * 0.27, size.y * 0.15 * _open(), size.y * 0.035)


func _draw_mask() -> void:
	if _kind in ["cutin", "boss"] and _open() > 0.01:
		_face_clip.draw_colored_polygon(_shape(), Color.WHITE)


func _fit(f: Font, s: String, fs: int, w: float) -> int:
	while fs > 22 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w:
		fs -= 2
	return fs


func _draw_top() -> void:
	if _kind == "chapter":
		_draw_chapter()
		return
	if _kind == "":
		return
	var ci := _top
	var o := _open()
	if o <= 0.01:
		return
	var p := _shape()
	var col: Color = _d.col
	if _kind == "cutin": # the world holds its breath outside the slash
		var dim := Color(0.05, 0.02, 0.16, 0.62 * o)
		ci.draw_colored_polygon(PackedVector2Array([Vector2(-10, -10), Vector2(size.x + 10, -10), p[1], p[0]]), dim)
		ci.draw_colored_polygon(PackedVector2Array([p[3], p[2], Vector2(size.x + 10, size.y + 10), Vector2(-10, size.y + 10)]), dim)
	if _t < 0.09: # impact frame
		ci.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.55 * (1.0 - _t / 0.09)))
	for e: Array in [[p[0], p[1], -1.0], [p[3], p[2], 1.0]]:
		var n := Vector2(0, e[2])
		ci.draw_line(e[0] + n * 9.0, e[1] + n * 9.0, UIStyle.INK, 18.0, true)
		ci.draw_line(e[0] + n * 2.0, e[1] + n * 2.0, UIStyle.PAPER, 6.0, true)
		ci.draw_line(e[0] + n * 22.0, e[1] + n * 22.0, col, 5.0, true)
	var f := UIStyle.font(800, true)
	var k := Banner._out((_t - 0.10) / 0.22)
	var title: String = _d.title
	var sub: String = _d.sub
	if _kind == "cutin":
		var fs := _fit(f, title, 92, size.x * 0.5)
		var tw := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var ang := -atan2(size.y * 0.18, size.x)
		ci.draw_set_transform(Vector2(size.x * 0.955 - tw + (1.0 - k) * 500.0 - _t * 20.0, size.y * 0.5 - size.y * 0.075 + tw * 0.03 + 60), ang)
		if k > 0.0:
			_big(ci, f, Vector2.ZERO, title, fs, UIStyle.PAPER, col)
			var g := UIStyle.font(700, true)
			var q := "\"%s\"" % sub
			var sw := g.get_string_size(q, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
			ci.draw_string_outline(g, Vector2(tw - sw, 50), q, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, 12, UIStyle.INK)
			ci.draw_string(g, Vector2(tw - sw, 50), q, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color("ffe9a8"))
		ci.draw_set_transform(Vector2.ZERO)
	else:
		var fs2 := _fit(f, title, 78, size.x * 0.5)
		var ang2 := -atan2(size.y * 0.07, size.x)
		ci.draw_set_transform(Vector2(size.x * 0.07 - (1.0 - k) * 500.0 + _t * 16.0, size.y * 0.30), ang2)
		if k > 0.0:
			_big(ci, f, Vector2.ZERO, title, fs2, UIStyle.PAPER, col)
			var g2 := UIStyle.font(700, true)
			ci.draw_string_outline(g2, Vector2(6, 48), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 12, UIStyle.INK)
			ci.draw_string(g2, Vector2(6, 48), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("ffe9a8"))
		ci.draw_set_transform(Vector2.ZERO)


static func _big(ci: CanvasItem, f: Font, p: Vector2, s: String, fs: int, col: Color, shade: Color) -> void:
	var ik := Color(UIStyle.INK, col.a)
	ci.draw_string_outline(f, p + Vector2(6, 7), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 22, ik)
	ci.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 22, ik)
	ci.draw_string(f, p + Vector2(4, 5), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, shade)
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


## Two ink wedges close in from the corners, the chapter title stands between them.
func _draw_chapter() -> void:
	var ci := _top
	var w := size.x
	var h := size.y
	var k := Banner._out(_t / 0.45)
	var out := pow(clampf((_t - _len + 0.45) / 0.45, 0.0, 1.0), 2.0)
	k *= 1.0 - out
	var a := 1.0 - out
	ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.06, 0.03, 0.16, 0.62 * k))
	var d1 := h * 0.36 * k
	var d2 := h * 0.20 * k
	ci.draw_colored_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, d2 + 14), Vector2(0, d1 + 14)]), UIStyle.CORAL)
	ci.draw_colored_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, d2), Vector2(0, d1)]), UIStyle.LACQUER)
	ci.draw_colored_polygon(PackedVector2Array([Vector2(0, h), Vector2(w, h), Vector2(w, h - d1 - 14), Vector2(0, h - d2 - 14)]), UIStyle.BRONZE_HI)
	ci.draw_colored_polygon(PackedVector2Array([Vector2(0, h), Vector2(w, h), Vector2(w, h - d1), Vector2(0, h - d2)]), UIStyle.LACQUER)
	if k > 0.05:
		# halftone, a rising half sun and a giant chapter numeral printed into the wedges
		for q: Array in [[Vector2(w * 0.60, 0), Vector2(d1, d1) * 1.6, 1.0], [Vector2(0, h - d1 * 0.9), Vector2(d1, d1) * 1.2, -1.0]]:
			ci.draw_texture_rect(preload("res://assets/ui/dots.png"), Rect2(q[0], Vector2(w * 0.40, d2 * 0.94)) if q[2] > 0 else Rect2(0, h - d2 * 0.94, w * 0.36, d2 * 0.94), true, Color(0.55, 0.45, 1.0, 0.13 * k))
		var sun := Vector2(w * 0.17, d1 * 0.86)
		var wedge := PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, d2), Vector2(0, d1)])
		for i in 18:
			var an := TAU * i / 18.0 + _t * 0.12
			for q2 in Geometry2D.intersect_polygons(PackedVector2Array([sun, sun + Vector2.from_angle(an - 0.07) * w * 0.55, sun + Vector2.from_angle(an + 0.07) * w * 0.55]), wedge):
				if q2.size() > 2:
					ci.draw_colored_polygon(q2, Color(UIStyle.BRONZE_HI, 0.10))
		var disc := PackedVector2Array()
		for i in 40:
			disc.append(sun + Vector2.from_angle(TAU * i / 40.0) * h * 0.15)
		for q3 in Geometry2D.intersect_polygons(disc, wedge):
			ci.draw_colored_polygon(q3, UIStyle.CORAL)
		var num := String(_d.sub).get_slice(" ", 1)
		if num != "" and num != _d.sub:
			var nf := UIStyle.font(800, true)
			ci.draw_string(nf, Vector2(w * 0.80 + (1.0 - k) * 300.0, h - d1 * 0.10), num, HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.38), Color(0.42, 0.34, 0.85, 0.55 * a))
			ci.draw_string_outline(nf, Vector2(w * 0.80 + (1.0 - k) * 300.0 - 14, h - d1 * 0.10 - 10), num, HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.38), 3, Color(UIStyle.PAPER, 0.35 * a))
	var f := UIStyle.font(800, true)
	var title: String = _d.title
	var fs := _fit(f, title, 104, w * 0.8)
	var tw := f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var tk := Banner._out((_t - 0.3) / 0.35) * a
	if tk <= 0.0:
		return
	var c := Vector2(w * 0.5, h * 0.5)
	var x := c.x - tw * 0.5 + (1.0 - Banner._out((_t - 0.3) / 0.4)) * 160.0 - (_t - 1.0) * 6.0
	_big(ci, f, Vector2(x, c.y + 40), title, fs, Color(UIStyle.PAPER, tk), Color(UIStyle.CORAL, tk))
	if _d.sub != "":
		var g := UIStyle.font(700, true)
		var sw := g.get_string_size(_d.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		var r := Rect2(x + 6, c.y - fs * 0.5 - 50, sw + 56, 46)
		ci.draw_colored_polygon(LacquerBox.slab(r, 14), Color(UIStyle.BRONZE_HI, tk))
		ci.draw_string(g, r.position + Vector2(28, 35), _d.sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color(UIStyle.INK, tk))
	for i in 5:
		var u := clampf(fmod(_t * 0.6 + i * 0.37, 1.0), 0.05, 0.95)
		HudParts.star(ci, Vector2(w * (0.12 + 0.19 * i), h * (0.42 + 0.05 * sin(i * 9.0))) + Vector2(0, -u * 60), 14.0 * sin(u * PI), Color(1, 0.92, 0.7, tk), u)
