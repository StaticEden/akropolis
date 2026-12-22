class_name PlayerFrame
extends HBoxContainer
## Castbar, statuses, HP / resource / MP and two slanted hotbar rows, with dodge pips and the limit shard beside them.
## Sits bottom centre: everything combat needs in one glance.

const STEP_ICONS := {"noodle": "noodle_legs", "elbow": "elbow_storm", "moon": "moon_shuffle", "lobster": "lobster_groove", "slide": "gravity_slide"}
const GAP := 6.0

var slots: Array[HotbarSlot] = []
var slots2: Array[HotbarSlot] = []
var limit: HudParts.LimitGauge
var dodge: HudParts.DodgePips
var _row2: HBoxContainer
var cast: CastBar
var _hp: Gauge
var _mp: Gauge
var _res: Gauge
var _status: StatusRow
var _steps: StepRow
var _stat_wrap: HBoxContainer


func _init() -> void:
	theme = UIStyle.theme()
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 10)
	var side := UIStyle.vbox(6)
	side.alignment = BoxContainer.ALIGNMENT_END
	side.custom_minimum_size.x = 122
	add_child(side)
	dodge = HudParts.DodgePips.new()
	dodge.size_flags_horizontal = SIZE_SHRINK_END
	side.add_child(dodge)
	var pad := Control.new()
	pad.custom_minimum_size.y = 8
	pad.mouse_filter = MOUSE_FILTER_IGNORE
	side.add_child(pad)
	var v := UIStyle.vbox(6)
	v.alignment = BoxContainer.ALIGNMENT_END
	add_child(v)
	var lean := HotbarSlot.PX * HotbarSlot.LEAN
	var w := HotbarSlot.PX * 10 + GAP * 9 + lean
	cast = CastBar.new(400, 46)
	cast.size_flags_horizontal = SIZE_SHRINK_CENTER
	v.add_child(cast)
	_steps = StepRow.new()
	_steps.size_flags_horizontal = SIZE_SHRINK_CENTER
	v.add_child(_steps)
	_stat_wrap = UIStyle.hbox(0)
	v.add_child(_stat_wrap)
	_status = StatusRow.new(36)
	_status.custom_minimum_size.x = w
	_status.align_center = true
	_stat_wrap.add_child(_status)
	var bars := UIStyle.hbox(3)
	v.add_child(bars)
	_hp = Gauge.new(30, UIStyle.HP)
	_hp.low_color = UIStyle.HP_LOW
	_hp.size_flags_horizontal = SIZE_EXPAND_FILL
	_hp.size_flags_stretch_ratio = 1.35
	bars.add_child(_hp)
	_res = Gauge.new(30, UIStyle.BRONZE_HI)
	_res.size_flags_horizontal = SIZE_EXPAND_FILL
	bars.add_child(_res)
	_mp = Gauge.new(30, UIStyle.MP)
	_mp.size_flags_horizontal = SIZE_EXPAND_FILL
	bars.add_child(_mp)
	_row2 = UIStyle.hbox(int(GAP - 48.0 * HotbarSlot.LEAN))
	_row2.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(_row2)
	for i in 10:
		var s2 := HotbarSlot.new(i, 48.0, true)
		s2.activated.connect(func(k: int) -> void: _use2(k))
		slots2.append(s2)
		_row2.add_child(s2)
	var hb := UIStyle.hbox(int(GAP - lean))
	v.add_child(hb)
	for i in 10:
		var s := HotbarSlot.new(i)
		s.activated.connect(func(k: int) -> void: Game.use_ability(k))
		slots.append(s)
		hb.add_child(s)
	limit = HudParts.LimitGauge.new()
	limit.size_flags_vertical = SIZE_SHRINK_END
	add_child(limit)


func _use2(k: int) -> void:
	if Game.has_method("use_ability2"):
		Game.call("use_ability2", k)
	elif is_instance_valid(Game.player) and k < slots2.size() and slots2[k].ability_id != "":
		Game.player.use_ability_id(slots2[k].ability_id)


func press(i: int, second := false) -> void:
	var l := slots2 if second else slots
	if i >= 0 and i < l.size():
		l[i].press()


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
	_fill(p, slots, p.hotbar)
	var hot2: Array = p.get("hotbar2") if p.get("hotbar2") is Array else []
	# the second row appears with its first ability in reach (one level ahead, as a promise)
	_row2.visible = hot2.any(func(id: String) -> bool: return id != "" and int(DB.ABILITIES.get(id, {}).get("level", 99)) <= int(Game.char.level) + 2)
	if _row2.visible:
		_fill(p, slots2, hot2)
	var has_limit: bool = p.get("limit") != null
	limit.visible = has_limit
	if has_limit:
		limit.value = float(p.limit)
		limit.color = cls.color
	var ch: Variant = p.get("dodge_charges")
	dodge.visible = ch != null
	if ch != null:
		var left := float(p.get("dodge_t")) if p.get("dodge_t") != null else 0.0
		dodge.update(int(ch), int(p.dodge_max), clampf(left / HUD.DODGE_REFILL, 0.0, 1.0) if int(ch) < int(p.dodge_max) else 0.0, HUD.DODGE_KEY)


func _fill(p: Object, row: Array[HotbarSlot], hot: Array) -> void:
	for i in row.size():
		var id: String = hot[i] if i < hot.size() else ""
		var d: Dictionary = DB.ABILITIES.get(id, {})
		row[i].set_ability(id, d)
		if not d.is_empty():
			row[i].update_state(p.ability_state(id), float(p.cooldowns.get(id, 0.0)), Game.count_item(d.item) if d.has("item") else -1)


## Three pips showing the dance chain; the frame lights up when Drop the Beat is ready.
class StepRow extends Control:
	var _s: Array = []

	func _init() -> void:
		custom_minimum_size = Vector2(160, 42)
		mouse_filter = MOUSE_FILTER_IGNORE

	func set_steps(s: Array) -> void:
		if s != _s:
			_s = s.duplicate()
			queue_redraw()

	func _draw() -> void:
		var full := _s.size() >= 3
		for i in 3:
			var c := Vector2(size.x * 0.5 + (i - 1) * 48, size.y * 0.5)
			var r := Rect2(c - Vector2(20, 18), Vector2(40, 36))
			var pl := LacquerBox.slab(r, 6)
			draw_polyline(LacquerBox.closed(pl), UIStyle.INK, 7.0, true)
			draw_colored_polygon(pl, Color("201848"))
			if i < _s.size():
				var t := Icons.tex(PlayerFrame.STEP_ICONS.get(_s[i], ""))
				if t:
					draw_colored_polygon(pl, Color.WHITE, PackedVector2Array([Vector2(0.15, 0.05), Vector2(1, 0.05), Vector2(0.85, 0.95), Vector2(0, 0.95)]), t)
			draw_polyline(LacquerBox.closed(pl), UIStyle.PINK if full else (UIStyle.PAPER if i < _s.size() else UIStyle.BRONZE_LO), 3.0 if full else 2.0, true)
