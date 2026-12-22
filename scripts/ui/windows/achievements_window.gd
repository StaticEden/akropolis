class_name AchievementsWindow
extends GameWindow

var _grid: GridContainer
var _sum: Label
var _bar: Gauge


func _init() -> void:
	super("achievements", "Achievements", Vector2(1240, 760))


func build() -> void:
	var h := UIStyle.hbox(16)
	_sum = UIStyle.label("", UIStyle.S_LEAD, UIStyle.PAPER, 700, true)
	h.add_child(_sum)
	_bar = Gauge.new(24, UIStyle.GOLD)
	_bar.size_flags_horizontal = SIZE_EXPAND_FILL
	_bar.size_flags_vertical = SIZE_SHRINK_CENTER
	h.add_child(_bar)
	body.add_child(h)
	_grid = GridContainer.new()
	_grid.columns = 2
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 10)
	var s := UIStyle.scroll(_grid)
	s.custom_minimum_size.y = 580
	body.add_child(s)


func refresh() -> void:
	if not Game.char.has("ach"):
		return
	UIStyle.clear(_grid)
	var ids: Array = DB.ACHIEVEMENTS.keys()
	var frac := func(id: String) -> float: return clampf(float(Game.char.stats.get(DB.ACHIEVEMENTS[id].stat, 0)) / float(DB.ACHIEVEMENTS[id].need), 0.0, 1.0)
	var done := ids.filter(func(id: String) -> bool: return id in Game.char.ach)
	var open_l := ids.filter(func(id: String) -> bool: return not id in Game.char.ach)
	open_l.sort_custom(func(a: String, b: String) -> bool: return frac.call(a) > frac.call(b))
	_sum.text = "%d of %d" % [done.size(), ids.size()]
	_bar.set_values(done.size(), ids.size())
	for id in open_l + done:
		_grid.add_child(_row(id, id in done))


func _row(id: String, done: bool) -> Control:
	var a: Dictionary = DB.ACHIEVEMENTS[id]
	var p := UIStyle.panel("row")
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	p.custom_minimum_size.y = 92
	var b := p.get_theme_stylebox("panel") as LacquerBox
	if done:
		b.top = Color("6a4a1c", 0.75)
		b.bottom = Color("3f2a2c", 0.75)
		b.line = UIStyle.GOLD
	var h := UIStyle.hbox(14)
	p.add_child(h)
	var ic := Icons.rect("achievement", 58)
	if not done:
		ic.modulate = Color(0.5, 0.47, 0.68)
	h.add_child(ic)
	var v := UIStyle.vbox(1)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(UIStyle.ellipsis(UIStyle.label(a.name, UIStyle.S_LEAD - 2, UIStyle.GOLD if done else UIStyle.PAPER, 700, true)))
	v.add_child(UIStyle.ellipsis(UIStyle.label(a.desc, UIStyle.S_TINY + 1, UIStyle.MUTED)))
	if not done:
		var g := Gauge.new(16, UIStyle.TEAL)
		var n := mini(int(Game.char.stats.get(a.stat, 0)), int(a.need))
		g.font_size = 14
		g.set_values(n, a.need)
		g.right_text = "%d / %d" % [n, a.need]
		v.add_child(g)
	h.add_child(v)
	var r := UIStyle.vbox(0)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	var rh := UIStyle.hbox(5)
	rh.alignment = BoxContainer.ALIGNMENT_END
	rh.add_child(Icons.rect("stardust", 24))
	rh.add_child(UIStyle.label(str(int(a.stardust)), UIStyle.S_BODY, UIStyle.STARDUST, 800))
	r.add_child(rh)
	if a.has("title"):
		r.add_child(UIStyle.label("+ title", UIStyle.S_TINY, UIStyle.PINK, 700))
	h.add_child(r)
	return p
