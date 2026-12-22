class_name UnitFrame
extends PanelContainer
## Target frame, or the wide boss bar when `boss` is set.

var unit: Node = null
var boss := false
var _name: Label
var _lv: Label
var _hp: Gauge
var _cast: CastBar
var _status: StatusRow
var _dist: Label
var _v: VBoxContainer
var _cast_seen := 0.0


func _init(is_boss := false) -> void:
	boss = is_boss
	theme = UIStyle.theme()
	mouse_filter = MOUSE_FILTER_IGNORE
	var w := 820.0 if boss else 460.0
	if boss:
		add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	else:
		var b := UIStyle.box("hud")
		b.set_margins(20, 8)
		add_theme_stylebox_override("panel", b)
	_v = UIStyle.vbox(5)
	_v.custom_minimum_size.x = w
	add_child(_v)
	var h := UIStyle.hbox(10)
	_v.add_child(h)
	_lv = UIStyle.world_label("", UIStyle.S_BODY, UIStyle.BRONZE_HI, 800, true)
	h.add_child(_lv)
	_name = UIStyle.world_label("", 34 if boss else UIStyle.S_LEAD, UIStyle.IVORY, 800 if boss else 700, true)
	h.add_child(UIStyle.ellipsis(_name))
	_dist = UIStyle.world_label("", UIStyle.S_SMALL, UIStyle.MUTED, 700)
	h.add_child(_dist)
	_hp = Gauge.new(32.0 if boss else 26.0, UIStyle.FOE)
	_hp.segments = 10 if boss else 0
	_hp.font_size = 20 if boss else 17
	_v.add_child(_hp)
	_status = StatusRow.new(32)
	_status.custom_minimum_size.x = w
	_v.add_child(_status)
	_cast = CastBar.new(w, 40)
	_v.add_child(_cast)
	visible = false


func set_unit(u: Node) -> void:
	unit = u
	_cast.unit = u
	_cast.reset()
	_status.unit = u
	if u == null:
		visible = false
		return
	var foe := bool(u.get("hostile"))
	var has_hp: bool = u.get("max_hp") != null and foe
	_hp.visible = has_hp
	_status.visible = has_hp
	_cast.visible = has_hp
	_name.text = String(u.get("display_name"))
	_lv.visible = has_hp
	_name.add_theme_color_override("font_color", Color("ffc9b8") if foe else Color("d9fff2"))
	_update()
	_hp.snap()
	visible = true
	reset_size()


func finish_cast(ok: bool) -> void:
	_cast.finish(ok)


func _update() -> void:
	if _hp.visible:
		_hp.set_values(unit.hp, unit.max_hp)
		_hp.left_text = "%d%%" % ceili(100.0 * unit.hp / maxf(unit.max_hp, 1.0))
		_hp.right_text = "%s / %s" % [UIStyle.num(ceilf(unit.hp)), UIStyle.num(unit.max_hp)]
		_lv.text = "Lv %d" % unit.level
	else:
		_dist.text = String(unit.get("title")) if unit.get("title") != null else ""
		return
	var p: Node3D = Game.player
	if is_instance_valid(p) and unit is Node3D:
		_dist.text = "%d m" % int(maxf(0.0, p.global_position.distance_to(unit.global_position) - float(unit.radius)))


func _process(_dt: float) -> void:
	if not visible:
		return
	if not is_instance_valid(unit):
		set_unit(null)
		return
	_update()
	if _hp.visible and not boss:   # only as tall as what there is to show
		if not (unit.casting as Dictionary).is_empty(): _cast_seen = 0.7
		_cast_seen -= _dt
		var st: bool = unit.statuses.any(func(x): return not DB.STATUSES[x["id"]].get("hidden", false))
		if _status.visible != st or _cast.visible != (_cast_seen > 0.0):
			_status.visible = st
			_cast.visible = _cast_seen > 0.0
			reset_size.call_deferred()
