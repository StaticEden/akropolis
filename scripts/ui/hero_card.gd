class_name HeroCard
extends Control
## Top left: the hero as a living portrait that reacts to the fight, name, title, class, level and experience. Click opens the class window.

signal pressed

const PS := Vector2(134, 134)

var _mv: ModelView
var _back: Control
var _front: Control
var _sig := ""
var _hp := -1.0
var _frames := 0
var _mood := ""
var _mood_t := 0.0
var _hurt := 0.0
var _hover := false
var _f := 0.0
var _shown_f := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(430, 150)
	mouse_filter = MOUSE_FILTER_PASS
	theme = UIStyle.theme()
	_back = Control.new()
	_back.mouse_filter = MOUSE_FILTER_IGNORE
	_back.set_anchors_preset(PRESET_FULL_RECT)
	_back.draw.connect(_draw_back)
	add_child(_back)
	var clip := Slab.new()
	clip.position = Vector2(8, 6)
	clip.size = PS + Vector2(22, 0)
	add_child(clip)
	_mv = ModelView.new(PS + Vector2(22, 0))
	_mv.mouse_filter = MOUSE_FILTER_IGNORE
	_mv.fps = 12.0
	_mv.size = clip.size
	clip.add_child(_mv)
	_front = Control.new()
	_front.mouse_filter = MOUSE_FILTER_IGNORE
	_front.set_anchors_preset(PRESET_FULL_RECT)
	_front.draw.connect(_draw_front)
	add_child(_front)
	mouse_entered.connect(func() -> void: _hover = true; _front.queue_redraw(); UITip.show_text(self, "Classes  (L)", "One hero, many careers."))
	mouse_exited.connect(func() -> void: _hover = false; _front.queue_redraw(); UITip.hide_for(self))


func _has_point(p: Vector2) -> bool:
	return Rect2(8, 6, 150, 134).has_point(p)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if e.pressed:
			UIStyle.sfx("ui_click")
			pressed.emit()


func mood(f: String, t := 1.2) -> void:
	_mood = f
	_mood_t = t


func dirty() -> void:
	_sig = ""


func _process(dt: float) -> void:
	if Game.char.is_empty():
		return
	var c: Dictionary = Game.char
	var sig := str(c.cls, c.get("cos", {}).get("worn", {}), c.get("cos", {}).get("outfit_parts", {}), c.get("cos", {}).get("hide_head", false), c.equipment, c.name, c.get("hair_color"), c.get("eye_style", 0))
	_frames += 1
	# A model built in the very frame the world appears keeps its hair undrawn for good; a few frames later it is fine.
	if sig != _sig and _frames > 12:
		_sig = sig
		var a := ModelView.player_look()
		var eq: Dictionary = a.equipment.duplicate()
		eq.erase("weapon")
		_mv.show_character(a.look, eq, a.cosmetics)
		_mv.bust(1.53, 2.0, 18.5, 0.38, -0.02)
	var p: Object = Game.player
	if is_instance_valid(p):
		if _hp >= 0.0 and p.hp < _hp - p.max_hp * 0.03:
			_hurt = 0.35
			mood("hurt", 0.6)
		_hp = p.hp
		_mood_t -= dt
		var f := "neutral"
		if p.dead:
			f = "dead"
		elif _mood_t > 0.0:
			f = _mood
		elif p.hp < p.max_hp * 0.3:
			f = "hurt"
		elif not (p.casting as Dictionary).is_empty():
			f = "focused"
		elif p.has_method("in_combat") and p.in_combat():
			f = "angry"
		if f != _mv._face:
			_mv.face(f)
	_hurt = move_toward(_hurt, 0.0, dt)
	_f = 1.0 if int(c.level) >= _cap() else clampf(float(c.xp) / maxf(1.0, Game.xp_needed(c.level)), 0.0, 1.0)
	_shown_f = lerpf(_shown_f, _f, 1.0 - exp(-dt * 7.0))
	_mv.position = Vector2(randf_range(-5, 5), randf_range(-4, 4)) * (_hurt / 0.35) if _hurt > 0.0 else Vector2.ZERO
	_back.queue_redraw()
	_front.queue_redraw()


static func _cap() -> int:
	return Game.call("level_cap") if Game.has_method("level_cap") else Game.MAX_LEVEL


static func plate(grow := 0.0) -> PackedVector2Array:
	return LacquerBox.slab(Rect2(Vector2(8, 6), PS + Vector2(22, 0)).grow(grow), 22.0 + grow * 0.33)


func _draw_back() -> void:
	if Game.char.is_empty():
		return
	var col: Color = DB.CLASSES[Game.char.cls].color
	var c := Vector2(8, 6)
	# name ribbon running out from behind the portrait
	for r: Array in [[22.0, 62.0, 330.0, 0.80], [62.0, 130.0, 300.0, 0.58]]:
		var k := Color(UIStyle.INK, r[3])
		_back.draw_colored_polygon(PackedVector2Array([c + Vector2(100, r[0]), c + Vector2(r[2], r[0]), c + Vector2(r[2], r[1]), c + Vector2(100, r[1])]), k)
		_back.draw_polygon(PackedVector2Array([c + Vector2(r[2], r[0]), c + Vector2(r[2] + 90, r[0]), c + Vector2(r[2] + 78, r[1]), c + Vector2(r[2], r[1])]), PackedColorArray([k, Color(k, 0), Color(k, 0), k]))
	_back.draw_polyline(LacquerBox.closed(plate(0)), UIStyle.INK, 13.0, true)
	_back.draw_colored_polygon(plate(0), col.lightened(0.12) if _hurt <= 0.0 else UIStyle.CORAL)
	# comic burst behind the head
	var m := c + Vector2(80, 66)
	var clip := plate(-1)
	for i in 12:
		var a := TAU * i / 12.0 + 0.2
		var ray := PackedVector2Array([m, m + Vector2.from_angle(a - 0.1) * 130, m + Vector2.from_angle(a + 0.1) * 130])
		for q in Geometry2D.intersect_polygons(ray, clip):
			if q.size() > 2:
				_back.draw_colored_polygon(q, col.lightened(0.42) if _hurt <= 0.0 else Color("ff9a7a"))


func _draw_front() -> void:
	if Game.char.is_empty():
		return
	var ch: Dictionary = Game.char
	var cls: Dictionary = DB.CLASSES[ch.cls]
	var col: Color = cls.color
	var ci := _front
	ci.draw_polyline(LacquerBox.closed(plate(1.5)), UIStyle.BRONZE_HI if _hover else UIStyle.PAPER, 4.0, true)
	var f := UIStyle.font(800, true)
	var g := UIStyle.font(700, true)
	var b := UIStyle.font(700)
	# name
	var nm := String(ch.name)
	var fs := 30
	while fs > 18 and f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > 262:
		fs -= 1
	ci.draw_string_outline(f, Vector2(172, 57), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, UIStyle.INK)
	ci.draw_string(f, Vector2(172, 57), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.PAPER)
	var ti: String = Game.call("title") if Game.has_method("title") and ch.has("cos") else ""
	if ti != "":
		ci.draw_string_outline(b, Vector2(176, 25), ti, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 7, UIStyle.INK)
		ci.draw_string(b, Vector2(176, 25), ti, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.BRONZE_HI)
	# class line
	var cl := String(cls.get("short", cls.name))
	ci.draw_string_outline(g, Vector2(166, 88), cl, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 8, UIStyle.INK)
	ci.draw_string(g, Vector2(166, 88), cl, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, col.lightened(0.3))
	# experience
	var bar := LacquerBox.slab(Rect2(160, 98, 200, 12), 5)
	ci.draw_polyline(LacquerBox.closed(bar), UIStyle.INK, 6.0, true)
	ci.draw_colored_polygon(bar, Color("201848"))
	if _shown_f > 0.01:
		ci.draw_colored_polygon(LacquerBox.slab(Rect2(161, 99.5, 6 + 192 * _shown_f, 9), 4), UIStyle.XP)
	ci.draw_polyline(LacquerBox.closed(bar), UIStyle.PAPER, 1.5, true)
	var cap := int(ch.level) >= _cap()
	var tx := "MAX" if cap else "%s / %s XP" % [UIStyle.num(ch.xp), UIStyle.num(Game.xp_needed(ch.level))]
	ci.draw_string_outline(b, Vector2(158, 129), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 7, UIStyle.INK)
	ci.draw_string(b, Vector2(158, 129), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, UIStyle.MUTED)
	# level badge over the portrait's lower left corner
	var lv := str(int(ch.level))
	var bd := LacquerBox.slab(Rect2(2, 108, 66, 36), 9)
	ci.draw_polyline(LacquerBox.closed(bd), UIStyle.INK, 7.0, true)
	ci.draw_colored_polygon(bd, UIStyle.BRONZE_HI)
	ci.draw_string(g, Vector2(11, 133), "Lv", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.INK)
	ci.draw_string(f, Vector2(31, 136), lv, HORIZONTAL_ALIGNMENT_LEFT, -1, 27, UIStyle.INK)
	Icons.draw(ci, String(cls.icon), Rect2(118, 106, 36, 36))
	ci.draw_rect(Rect2(118, 106, 36, 36), UIStyle.INK, false, 5.0)
	ci.draw_rect(Rect2(118, 106, 36, 36), UIStyle.PAPER, false, 2.0)


## Clips its children to the portrait plate.
class Slab extends Control:
	var lean := 22.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		clip_children = CanvasItem.CLIP_CHILDREN_ONLY

	func _draw() -> void:
		draw_colored_polygon(LacquerBox.slab(Rect2(Vector2.ZERO, size), lean), Color.WHITE)
