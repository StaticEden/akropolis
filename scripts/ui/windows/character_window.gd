class_name CharacterWindow
extends GameWindow
## Who you are and what the numbers mean.

var _root: HBoxContainer


func _init() -> void:
	super("character", "Character", Vector2(1240, 640))


func build() -> void:
	_root = UIStyle.hbox(30)
	_root.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(_root)


func refresh() -> void:
	UIStyle.clear(_root)
	var c: Dictionary = Game.char
	if c.is_empty():
		return
	var cls: Dictionary = DB.CLASSES[c.cls]
	var race: Dictionary = DB.RACES[c.race]
	var t: Dictionary = Game.total_stats()

	var left := UIStyle.vbox(10)
	left.custom_minimum_size.x = 440
	_root.add_child(left)
	var h := UIStyle.hbox(16)
	var ic := Icons.rect(cls.icon, 92)
	h.add_child(ic)
	var nv := UIStyle.vbox(0)
	nv.size_flags_horizontal = SIZE_EXPAND_FILL
	var nl := UIStyle.label(c.name, 34, UIStyle.PAPER, 800, true)
	var nfs := 34
	while nfs > 18 and UIStyle.font(800, true).get_string_size(c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs).x > 320:
		nfs -= 1
	nl.add_theme_font_size_override("font_size", nfs)
	nv.add_child(nl)
	if Game.char.has("cos") and Game.title() != "":
		nv.add_child(UIStyle.label(Game.title(), UIStyle.S_SMALL, UIStyle.BRONZE_HI, 700))
	nv.add_child(UIStyle.wrap(UIStyle.label("Level %d %s" % [c.level, cls.name], UIStyle.S_BODY, cls.color.lightened(0.15), 700), 320))
	nv.add_child(UIStyle.label("%s, %s" % [race.name, race.bonus_text], UIStyle.S_SMALL, UIStyle.MUTED))
	h.add_child(nv)
	left.add_child(h)
	var xp := Gauge.new(24, UIStyle.XP)
	var need: int = Game.xp_needed(c.level)
	if int(c.level) >= Game.level_cap():
		xp.set_values(1, 1)
		xp.left_text = "Highest level reached"
	else:
		xp.set_values(c.xp, need)
		xp.left_text = "Experience"
		xp.right_text = "%s / %s" % [UIStyle.num(c.xp), UIStyle.num(need)]
	left.add_child(xp)
	left.add_child(UIStyle.wrap(UIStyle.label(cls.desc, UIStyle.S_BODY, UIStyle.IVORY), 440))
	var rp := UIStyle.panel("row")
	(rp.get_theme_stylebox("panel") as LacquerBox).accent = cls.color
	var rv := UIStyle.vbox(2)
	rv.add_child(UIStyle.label(cls.resource, UIStyle.S_BODY, cls.color.lightened(0.15), 700))
	rv.add_child(UIStyle.wrap(UIStyle.label(cls.resource_desc, UIStyle.S_SMALL, UIStyle.MUTED), 400))
	rp.add_child(rv)
	left.add_child(rp)
	left.add_child(UIStyle.spacer())
	var pt := int(c.get("playtime", 0.0))
	left.add_child(UIStyle.label("Time played: %d h %02d min" % [pt / 3600, pt / 60 % 60], UIStyle.S_SMALL, UIStyle.MUTED))

	var right := UIStyle.vbox(8)
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	_root.add_child(right)
	right.add_child(UIStyle.section("Attributes"))
	for a: Array in [
		["Max HP", t.max_hp, "How long an argument can last"],
		["Max MP", t.max_mp, "Fuel for spells, if your class has any"],
		["Power", t.power, "Raises all damage you deal"],
		["Vitality", t.vitality, "8 max HP per point"],
		["Critical", t.crit, "%.1f%% chance to hit for 55%% more" % (5.0 + float(t.crit) * 0.7)],
		["Haste", t.haste, "%.1f%% faster casts and recasts" % (float(t.haste) * 0.6)],
		["Item level", t.ilvl, "Average of your six equipped pieces"]]:
		var p := UIStyle.panel("row")
		(p.get_theme_stylebox("panel") as LacquerBox).set_margins(14, 5)
		var r := UIStyle.hbox(12)
		var n := UIStyle.label(a[0], UIStyle.S_BODY, UIStyle.IVORY, 700)
		n.custom_minimum_size.x = 104
		r.add_child(n)
		var v := UIStyle.label(UIStyle.num(a[1]), UIStyle.S_LEAD, UIStyle.BRONZE_HI, 700)
		v.custom_minimum_size.x = 86
		r.add_child(v)
		r.add_child(UIStyle.ellipsis(UIStyle.label(a[2], UIStyle.S_SMALL, UIStyle.MUTED)))
		p.add_child(r)
		right.add_child(p)
	right.add_child(UIStyle.section("Equipment"))
	var eqr := UIStyle.hbox(8)
	var eq := InventoryWindow.equipped()
	for s in DB.SLOTS:
		var sl := ItemSlot.new(66)
		sl.ghost = "slot_" + s
		sl.put(eq.get(s, {}))
		eqr.add_child(sl)
	right.add_child(eqr)
