class_name AchievementsWindow
extends GameWindow

var _list: VBoxContainer
var _bar: ThinBar


func _init() -> void:
	super("achievements", "Achievements", Vector2(560, 0), Vector2(0.5, 0.36))


func build() -> void:
	_bar = ThinBar.new(Ui.XP)
	body.add_child(_bar)
	_list = Ui.vbox(4)
	var s := Ui.scroll(_list)
	s.custom_minimum_size.y = 490
	body.add_child(s)


func refresh() -> void:
	if not Game.char.has("ach"):
		return
	Ui.clear(_list)
	var ids: Array = DB.ACHIEVEMENTS.keys()
	var frac := func(i: String) -> float: return clampf(float(Game.char.stats.get(DB.ACHIEVEMENTS[i].stat, 0)) / float(DB.ACHIEVEMENTS[i].need), 0.0, 1.0)
	var done := ids.filter(func(i: String) -> bool: return i in Game.char.ach)
	var left := ids.filter(func(i: String) -> bool: return not i in Game.char.ach)
	left.sort_custom(func(a: String, b: String) -> bool: return frac.call(a) > frac.call(b))
	_bar.put(float(done.size()) / ids.size(), "Completed", "%d / %d" % [done.size(), ids.size()])
	for i in left + done:
		_list.add_child(_row(i, i in done))


func _row(i: String, ok: bool) -> Control:
	var a: Dictionary = DB.ACHIEVEMENTS[i]
	var p := Ui.panel("row_sel" if ok else "row", 10, 6)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	p.mouse_filter = MOUSE_FILTER_PASS
	if ok:
		p.get_theme_stylebox("panel").tint = Color(1, 1, 1, 0.55)
	var h := Ui.hbox(12)
	p.add_child(h)
	var ic := UITip.Framed.new("achievement", 40)
	ic.modulate = Color.WHITE if ok else Color(0.5, 0.52, 0.56)
	h.add_child(ic)
	var v := Ui.vbox(-1)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(Ui.ellipsis(Ui.label(a.name, 17, Ui.GOLD if ok else Ui.IVORY, 500)))
	v.add_child(Ui.ellipsis(Ui.label(a.desc, Ui.S_SMALL, Ui.MUTED)))
	if not ok:
		var n := mini(int(Game.char.stats.get(a.stat, 0)), int(a.need))
		if n > 0:
			var g := ThinBar.new(Ui.SKY)
			g.put(float(n) / a.need)
			v.add_child(g)
	h.add_child(v)
	if not ok and int(a.need) > 1:
		h.add_child(Ui.label("%d / %d" % [mini(int(Game.char.stats.get(a.stat, 0)), int(a.need)), a.need], Ui.S_SMALL, Ui.MUTED))
	if a.has("title"):
		h.add_child(Ui.label("Title", Ui.S_SMALL, Ui.SKY))
	h.add_child(Ui.label(str(int(a.stardust)), 18, Ui.DUST, 400, true))
	h.add_child(Icons.rect("stardust", 20))
	return p
