class_name CharacterWindow
extends GameWindow
## Who you are: the live figure between its equipment, attributes, item level, class progress.

const ATTR := {"power": "Raises all damage you deal.", "vitality": "8 maximum HP per point.", "crit": "%.1f%% chance to hit for 55%% more.", "haste": "%.1f%% faster casts and recasts."}

var _doll: Doll
var _name: Label
var _title: Label
var _cls: Control
var _xp: ThinBar
var _attr: GridContainer
var _ilvl: Label


func _init() -> void:
	super("character", "Character", Vector2(430, 0), Vector2(0.24, 0.36))


func build() -> void:
	var top := Ui.vbox(0)
	body.add_child(top)
	_title = Ui.label("", Ui.S_SMALL, Ui.MUTED)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name = Ui.label("", 22, Ui.IVORY, 500)
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	top.add_child(_name)
	top.add_child(_title)
	_doll = Doll.new(Vector2(258, 356), 48)
	_doll.slot_used.connect(func(s: String, _it: Dictionary) -> void:
		if s in DB.SLOTS:
			Game.unequip(s))
	_doll.slot_clicked.connect(_menu)
	body.add_child(_doll)
	var fit := RoundButton.new("glyph_hanger", 27, "Fitting room", "", "Try anything on.")
	fit.pressed.connect(func() -> void: HUD.open("fitting"))
	_doll.tools.add_child(fit)
	_cls = Control.new()
	_cls.custom_minimum_size = Vector2(0, 34)
	_cls.mouse_filter = MOUSE_FILTER_IGNORE
	_cls.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_cls.draw.connect(_draw_cls)
	body.add_child(_cls)
	_xp = ThinBar.new(Ui.XP)
	body.add_child(_xp)
	body.add_child(Ui.section("Attributes"))
	_attr = GridContainer.new()
	_attr.columns = 4
	_attr.add_theme_constant_override("h_separation", 12)
	_attr.add_theme_constant_override("v_separation", 3)
	body.add_child(_attr)


func _menu(s: String, it: Dictionary) -> void:
	if it.is_empty() or not s in DB.SLOTS:
		return
	var l := [["Try on", func() -> void: HUD.try_on(it)]]
	if s != "weapon":
		l.append(["Take off", func() -> void: Game.unequip(s)])
	CtxMenu.inst.show_list(it.name, l)


func _draw_cls() -> void:
	var c: String = Game.char.get("cls", "")
	if c == "":
		return
	var d: Dictionary = DB.CLASSES[c]
	var r := Rect2(0, 0, 34, 34)
	_cls.draw_rect(r.grow(-1), Ui.ROLE.get(c, Ui.SLATE_HI))
	Icons.draw(_cls, "emblem_" + c, r.grow(-2))
	Ui.patch(_cls, "slot_over", r)
	Ui.text(_cls, Vector2(44, 15), String(d.get("short", d.name)), 17, Ui.IVORY, 500, -1, false, 0.4)
	Ui.text(_cls, Vector2(44, 31), "%s, %s" % [DB.RACES[Game.char.race].name, DB.RACES[Game.char.race].bonus_text], 14, Ui.MUTED, 400, -1, false, 0.0)
	var w := Ui.text(_cls, Vector2(_cls.size.x, 27), str(int(Game.char.level)), 30, Ui.GOLD, 400, 1, true, 0.5)
	Ui.text(_cls, Vector2(_cls.size.x - w - 5, 27), "Level", 14, Ui.MUTED, 400, 1, false, 0.0)


func refresh() -> void:
	var c: Dictionary = Game.char
	if c.is_empty():
		return
	_name.text = c.name
	_title.text = "‹%s›" % Game.title() if c.has("cos") and Game.title() != "" else String(Soc.guild().get("name", ""))
	_doll.put(Game.appearance(), equipped())
	var need: int = Game.xp_needed(c.level)
	if int(c.level) >= Game.level_cap():
		_xp.put(1.0, "Experience", "Highest level reached")
	else:
		_xp.put(float(c.xp) / need, "Experience", "%s / %s" % [Ui.num(c.xp), Ui.num(need)])
	_cls.queue_redraw()
	var t: Dictionary = Game.total_stats()
	Ui.clear(_attr)
	for a: Array in [["Item level", t.ilvl, "Average of your six equipped pieces."], ["Max HP", t.max_hp, "How long an argument can last."], ["Power", t.power, ATTR.power], ["Max MP", t.max_mp, "Fuel for spells, if your class has any."],
		["Vitality", t.vitality, ATTR.vitality], ["Critical", t.crit, ATTR.crit % (5.0 + float(t.crit) * 0.7)], ["Haste", t.haste, ATTR.haste % (float(t.haste) * 0.6)], ["Played", "%d h %02d m" % [int(c.playtime) / 3600, int(c.playtime) / 60 % 60], ""]]:
		var l := Ui.label(a[0], Ui.S_BODY, Ui.MUTED)
		l.custom_minimum_size.x = 82
		_attr.add_child(l)
		var v := Ui.label(a[1] if a[1] is String else Ui.num(a[1]), Ui.S_BODY, Ui.IVORY, 500)
		v.custom_minimum_size.x = 86
		v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_attr.add_child(v)
		for n: Control in [l, v]:
			n.mouse_filter = MOUSE_FILTER_PASS
			n.mouse_entered.connect(func() -> void:
				if a[2] != "":
					UITip.show_text(n, a[0], a[2]))
			n.mouse_exited.connect(func() -> void: UITip.hide_for(n))


static func equipped() -> Dictionary:
	var eq := {}
	for s in Game.char.get("equipment", {}):
		var it: Dictionary = Game.item(Game.char.equipment[s])
		if not it.is_empty():
			eq[s] = it
	return eq
