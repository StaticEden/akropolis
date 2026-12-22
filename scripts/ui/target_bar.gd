class_name TargetBar
extends Control
## Top centre: level, name and one thin line of life; an arrow to whom the target is looking at; statuses; what it is casting.
## `boss` makes the wide variant with a percentage and phase studs.

var unit: Object
var boss := false
var status: StatusIcons
var cast: CastLine
var _w := 440.0
var _col := Ui.FOE
var _sig := ""
var _f := 1.0
var _ghost := 1.0
var _tot: Object
var _tick := 0.0
var _arrow := 0.0


func _init(is_boss := false) -> void:
	boss = is_boss
	_w = 720.0 if boss else 440.0
	custom_minimum_size = Vector2(_w if boss else _w + 190, 92)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	status = StatusIcons.new(28 if boss else 25, 12)
	status.position = Vector2(0, 36 if boss else 32)
	status.size = Vector2(_w * 0.55, 42)
	add_child(status)
	cast = CastLine.new(_w * 0.42)
	cast.position = Vector2(_w * 0.58, 32 if boss else 26)
	cast.size = Vector2(_w * 0.42, 34)
	add_child(cast)
	visible = false


func set_unit(u: Object) -> void:
	unit = u
	cast.unit = u
	cast.reset()
	status.unit = u
	visible = u != null
	_sig = ""
	_tot = null
	if u:
		_col = Soc.color("hunt" if boss else Soc.relation(u))
		_f = _frac()
		_ghost = _f
		queue_redraw()


func finish_cast(ok: bool) -> void:
	cast.finish(ok)


func _frac() -> float:
	return clampf(float(unit.hp) / maxf(float(unit.max_hp), 1.0), 0.0, 1.0) if unit.get("max_hp") != null else 1.0


func _process(dt: float) -> void:
	if not visible:
		return
	if not is_instance_valid(unit):
		set_unit(null)
		return
	var f := _frac()
	_f = f if absf(f - _f) < 0.001 else lerpf(_f, f, 1.0 - exp(-dt * 16.0))
	_ghost = maxf(_f, move_toward(_ghost, _f, dt * 0.25))
	_tick -= dt
	if _tick <= 0.0:
		_tick = 0.2
		var t: Variant = unit.get("target")
		if not is_instance_valid(t):
			t = Game.player if unit.get("hostile") == true and unit.get("state") in ["chase", "cast"] else null
		_tot = t if is_instance_valid(t) and t != unit else null
	var tf := clampf(float(_tot.hp) / maxf(float(_tot.max_hp), 1.0), 0.0, 1.0) if is_instance_valid(_tot) and _tot.get("max_hp") != null else 1.0
	var d := 0
	if is_instance_valid(Game.player) and unit is Node3D and unit != Game.player:
		d = int(maxf(0.0, Game.player.global_position.distance_to(unit.global_position) - (float(unit.radius) if unit.get("radius") != null else 0.4)))
	var s := "%.3f|%.3f|%d|%s|%.2f|%s" % [_f, _ghost, d, _tot, tf, unit.get("level")]
	if s != _sig:
		_sig = s
		queue_redraw()


func _draw() -> void:
	if not is_instance_valid(unit):
		return
	var y := 28.0 if boss else 22.0
	var fs := 21 if boss else 16
	var x := 2.0
	var hostile: bool = unit.get("hostile") == true
	if unit.get("level") != null:
		x += Ui.text(self, Vector2(2, y - 8), "Lv %d" % int(unit.level), 14, _col, 500) + 9
	var nm := String(unit.get("display_name"))
	Ui.text(self, Vector2(x, y - 8), nm, fs, _col, 500 if not boss else 400, -1, boss, 1.0, _w - x - 90)
	var r := Rect2(0, y, _w, 6 if boss else 5)
	draw_rect(Rect2(r.position - Vector2(3, 3), r.size + Vector2(6, 6)), Color(_col, 0.10))
	Ui.bar(self, r, _f, _col, _ghost)
	for i in range(1, 4 if boss else 0):
		draw_rect(Rect2(_w * i / 4.0, y - 1, 1, r.size.y + 2), Color(Ui.INK, 0.8))
	var info := ""
	var dist := int(maxf(0.0, Game.player.global_position.distance_to(unit.global_position) - 0.6)) if is_instance_valid(Game.player) and unit is Node3D and unit != Game.player else -1
	if hostile:
		info = "%d%%" % ceili(_f * 100.0) + ("    %d m" % dist if dist >= 0 else "")
	elif unit.get("title") != null and String(unit.title) != "":
		info = "‹%s›" % unit.title
	Ui.text(self, Vector2(_w, y - 8), info, 14 if not boss else 16, Color(_col.lightened(0.35)), 500, 1, false, 1.0, 180)
	if is_instance_valid(_tot) and not boss:
		var tc := Soc.color(Soc.relation(_tot))
		draw_texture_rect(Ui.tex("arrow"), Rect2(_w + 8, y - 8, 21, 21), false)
		var tr := Rect2(_w + 36, y, 150, 5)
		Ui.text(self, Vector2(_w + 38, y - 8), String(_tot.get("display_name")), 15, tc, 500, -1, false, 1.0, 150)
		Ui.bar(self, tr, clampf(float(_tot.hp) / maxf(float(_tot.max_hp), 1.0), 0, 1) if _tot.get("max_hp") != null else 1.0, tc)
