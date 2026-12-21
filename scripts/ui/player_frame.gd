class_name PlayerFrame
extends VBoxContainer
## Castbar, statuses, HP / resource / MP and the hotbar with XP line. Sits bottom centre, everything combat needs in one glance.

const STEP_ICONS := {"noodle": "noodle_legs", "elbow": "elbow_storm", "moon": "moon_shuffle", "lobster": "lobster_groove"}

var slots: Array[HotbarSlot] = []
var cast: CastBar
var _hp: Gauge
var _mp: Gauge
var _res: Gauge
var _xp: XpLine
var _status: StatusRow
var _steps: StepRow
var _stat_wrap: HBoxContainer


func _init() -> void:
	theme = UIStyle.theme()
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 7)
	alignment = ALIGNMENT_END
	var w := HotbarSlot.PX * 10 + 6 * 9
	cast = CastBar.new(380, 40)
	cast.size_flags_horizontal = SIZE_SHRINK_CENTER
	add_child(cast)
	_steps = StepRow.new()
	_steps.size_flags_horizontal = SIZE_SHRINK_CENTER
	add_child(_steps)
	_stat_wrap = UIStyle.hbox(0)
	add_child(_stat_wrap)
	_status = StatusRow.new(36)
	_status.custom_minimum_size.x = w
	_status.align_center = true
	_stat_wrap.add_child(_status)
	var bars := UIStyle.hbox(8)
	add_child(bars)
	_hp = Gauge.new(28, UIStyle.HP)
	_hp.low_color = UIStyle.HP_LOW
	_hp.size_flags_horizontal = SIZE_EXPAND_FILL
	_hp.size_flags_stretch_ratio = 1.35
	bars.add_child(_hp)
	_res = Gauge.new(28, UIStyle.BRONZE_HI)
	_res.size_flags_horizontal = SIZE_EXPAND_FILL
	bars.add_child(_res)
	_mp = Gauge.new(28, UIStyle.MP)
	_mp.size_flags_horizontal = SIZE_EXPAND_FILL
	bars.add_child(_mp)
	var hb := UIStyle.hbox(6)
	add_child(hb)
	for i in 10:
		var s := HotbarSlot.new(i)
		s.activated.connect(func(k: int) -> void: Game.use_ability(k))
		slots.append(s)
		hb.add_child(s)
	_xp = XpLine.new()
	add_child(_xp)


func press(i: int) -> void:
	if i >= 0 and i < slots.size():
		slots[i].press()


func _process(_dt: float) -> void:
	var p: Object = Game.player
	if not is_instance_valid(p) or Game.char.is_empty():
		return
	var cls: Dictionary = DB.CLASSES[Game.char.cls]
	cast.unit = p
	cast.color = (cls.color as Color).lightened(0.1)
	_status.unit = p
	_hp.set_values(p.hp, p.max_hp)
	_hp.left_text = "HP"
	_hp.right_text = "%s / %s" % [UIStyle.num(ceilf(p.hp)), UIStyle.num(p.max_hp)]
	_mp.set_values(p.mp, p.max_mp)
	_mp.left_text = "MP"
	_mp.right_text = UIStyle.num(p.mp)
	_res.color = cls.color
	if Game.char.cls == "crackhead" and p.resource > 65.0:
		_res.color = (cls.color as Color).lerp(UIStyle.HP_LOW, clampf((p.resource - 65.0) / 25.0, 0.0, 1.0))
	_res.set_values(p.resource, 100.0)
	_res.left_text = p.resource_name
	_res.right_text = str(int(p.resource))
	_steps.visible = Game.char.cls == "dancer"
	if _steps.visible:
		_steps.set_steps(p.steps)
	var hot: Array = p.hotbar
	for i in slots.size():
		var id: String = hot[i] if i < hot.size() else ""
		var d: Dictionary = DB.ABILITIES.get(id, {})
		slots[i].set_ability(id, d)
		if not d.is_empty():
			slots[i].update_state(p.ability_state(id), float(p.cooldowns.get(id, 0.0)), Game.count_item(d.item) if d.has("item") else -1)
	_xp.update(int(Game.char.level), int(Game.char.xp), Game.xp_needed(Game.char.level), Game.MAX_LEVEL)


## Three pips showing the dance chain; the frame lights up when Drop the Beat is ready.
class StepRow extends Control:
	var _s: Array = []

	func _init() -> void:
		custom_minimum_size = Vector2(150, 38)
		mouse_filter = MOUSE_FILTER_IGNORE

	func set_steps(s: Array) -> void:
		if s != _s:
			_s = s.duplicate()
			queue_redraw()

	func _draw() -> void:
		var full := _s.size() >= 3
		for i in 3:
			var c := Vector2(size.x * 0.5 + (i - 1) * 46, size.y * 0.5)
			var r := Rect2(c - Vector2(17, 17), Vector2(34, 34))
			draw_rect(r.grow(2), Color(UIStyle.INK, 0.8))
			if i < _s.size():
				Icons.draw(self, PlayerFrame.STEP_ICONS.get(_s[i], ""), r)
			draw_rect(r.grow(1), Color("ff9ade") if full else (UIStyle.BRONZE_HI if i < _s.size() else UIStyle.BRONZE_LO), false, 2.5 if full else 1.5)


class XpLine extends Control:
	var _lv := 1
	var _f := 0.0
	var _txt := ""

	func _init() -> void:
		custom_minimum_size = Vector2(100, 24)
		mouse_filter = MOUSE_FILTER_IGNORE

	func update(lv: int, xp: int, need: int, cap: int) -> void:
		var f := 1.0 if lv >= cap else clampf(float(xp) / maxf(1.0, need), 0, 1)
		var t := "Max level" if lv >= cap else "%s / %s XP" % [UIStyle.num(xp), UIStyle.num(need)]
		if lv != _lv or t != _txt or not is_equal_approx(f, _f):
			_lv = lv
			_txt = t
			_f = f
			queue_redraw()

	func _draw() -> void:
		var f := UIStyle.font(800)
		var l := "Lv %d" % _lv
		draw_string_outline(f, Vector2(2, 18), l, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 7, Color(UIStyle.INK, 0.85))
		draw_string(f, Vector2(2, 18), l, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, UIStyle.BRONZE_HI)
		var g := UIStyle.font(700)
		var tw := g.get_string_size(_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		draw_string_outline(g, Vector2(size.x - tw - 2, 17), _txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 6, Color(UIStyle.INK, 0.85))
		draw_string(g, Vector2(size.x - tw - 2, 17), _txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UIStyle.MUTED)
		var r := Rect2(66, 7, size.x - tw - 82, 9)
		draw_rect(r, Color(UIStyle.INK, 0.88))
		draw_rect(Rect2(r.position + Vector2(2, 2), Vector2((r.size.x - 4) * _f, 5)), UIStyle.XP)
		for i in range(1, 10):
			var x := r.position.x + r.size.x * i / 10.0
			draw_line(Vector2(x, r.position.y + 1), Vector2(x, r.end.y - 1), Color(UIStyle.INK, 0.8), 1.5)
		draw_rect(r, UIStyle.BRONZE_LO, false, 1.0)
