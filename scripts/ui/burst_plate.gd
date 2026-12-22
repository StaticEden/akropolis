class_name BurstPlate
extends Control
## Showcase for a hero: slanted plate, turning colour burst, halftone, and a live ModelView stepping out of the frame.

var view: ModelView
var color := UIStyle.CORAL:
	set(v):
		color = v
		if _bg:
			_kick = 1.0
var lean := 46.0
var _bg: Control
var _t := 0.0
var _kick := 0.0
var _pose := ""
var _pose_t := 0.0
var _tag := ""
var _aura: Node3D


func _init(px := Vector2(460, 600), l := 46.0) -> void:
	custom_minimum_size = px
	lean = l
	mouse_filter = MOUSE_FILTER_IGNORE
	_bg = Control.new()
	_bg.mouse_filter = MOUSE_FILTER_IGNORE
	_bg.set_anchors_preset(PRESET_FULL_RECT)
	_bg.draw.connect(_draw_bg)
	add_child(_bg)
	view = ModelView.new(Vector2.ZERO)
	view.set_anchors_preset(PRESET_FULL_RECT)
	add_child(view)


## Ribbon with text across the lower left corner ("" hides it).
func tag(t: String) -> void:
	_tag = t
	queue_redraw()


## Plays a pose; one-shot moves are struck again every few seconds.
func pose(anim: String) -> void:
	_pose = anim
	_pose_t = 0.0
	if view.model:
		view.model.play(anim, 1.0, 0.1)


func aura(id: String) -> void:
	if _aura:
		_aura.queue_free()
		_aura = null
	if id != "" and DB.COSMETICS.has(id):
		_aura = Fx.aura(id, Color(DB.COSMETICS[id].color))
		view._pivot.add_child(_aura)


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	_t += dt
	_kick = move_toward(_kick, 0.0, dt * 2.5)
	_bg.queue_redraw()
	if _pose != "" and view.model and not _pose in CharacterModel.LOOPS:
		var ap := view.model.player_anim
		if ap and not ap.is_playing() or view.model.current != _pose:
			if _pose_t == 0.0:
				view.model.play("combat_idle", 1.0, 0.35)
			_pose_t += dt
			if _pose_t > 2.6:
				pose(_pose)


func plate(g := 0.0) -> PackedVector2Array:
	return LacquerBox.slab(Rect2(Vector2.ZERO, size).grow(g), lean)


func _draw_bg() -> void:
	var p := plate()
	var dark := Color.from_hsv(fposmod(color.h + 0.05, 1.0), minf(1.0, color.s * 0.9 + 0.1), 0.42)
	var mid := Color.from_hsv(color.h, minf(1.0, color.s * 0.95), minf(1.0, color.v * 0.92))
	_bg.draw_polyline(LacquerBox.closed(p), UIStyle.INK, 14.0, true)
	_bg.draw_polygon(p, PackedColorArray([mid.lightened(0.12), mid.lightened(0.12), dark, dark]))
	var c := Vector2(size.x * 0.5, size.y * 0.40)
	var n := 14
	for i in n:
		var a := TAU * i / n + _t * 0.10
		var w := 0.11 + 0.10 * _kick
		var ray := PackedVector2Array([c, c + Vector2.from_angle(a - w) * 1100.0, c + Vector2.from_angle(a + w) * 1100.0])
		for q in Geometry2D.intersect_polygons(ray, p):
			if q.size() > 2:
				_bg.draw_colored_polygon(q, Color(1, 1, 1, 0.15 + 0.35 * _kick))
	var r := size.x * (0.30 + 0.05 * _kick)
	_bg.draw_circle(c, r, Color(1, 1, 1, 0.20), true, -1.0, true)
	_bg.draw_arc(c, r + 12, 0, TAU, 64, Color(1, 1, 1, 0.45), 3.0, true)
	# ground shadow and floor slash
	var g := PackedVector2Array()
	for i in 28:
		var a2 := TAU * i / 28.0
		g.append(Vector2(size.x * 0.5 + cos(a2) * size.x * 0.24, size.y * 0.925 + sin(a2) * size.y * 0.022))
	_bg.draw_colored_polygon(g, Color(UIStyle.INK, 0.35))
	for i in 6: # drifting sparkles
		var u := fmod(_t * 0.16 + i * 0.171, 1.0)
		var q2 := Vector2(size.x * (0.14 + 0.145 * i), size.y * (0.95 - u * 0.9))
		HudParts.star(_bg, q2, 11.0 * sin(u * PI), Color(1, 1, 0.92, 0.85), u * 1.5)
	_bg.draw_polyline(LacquerBox.closed(p), UIStyle.PAPER, 4.0, true)


func _draw() -> void:
	pass


## Text ribbon drawn over the model.
class Tag extends Control:
	var text := ""
	var col := UIStyle.CORAL

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func put(t: String, c: Color) -> void:
		text = t
		col = c
		queue_redraw()

	func _draw() -> void:
		if text == "":
			return
		var f := UIStyle.font(800, true)
		var fs := 30
		while fs > 17 and f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > size.x - 60:
			fs -= 1
		var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + 56
		var r := Rect2((size.x - w) * 0.5, 0, w, 46)
		draw_colored_polygon(LacquerBox.slab(Rect2(r.position + Vector2(7, 7), r.size), 14), col)
		draw_polyline(LacquerBox.closed(LacquerBox.slab(r, 14)), UIStyle.INK, 6.0, true)
		draw_colored_polygon(LacquerBox.slab(r, 14), UIStyle.PAPER)
		draw_string(f, Vector2(r.position.x + 28, 24 + fs * 0.35), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.INK)
