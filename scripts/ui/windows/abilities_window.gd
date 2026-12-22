class_name AbilitiesWindow
extends GameWindow

var _tabs: Tabs
var _list: VBoxContainer
var _note: Label
var _cls := ""


func _init() -> void:
	super("abilities", "Abilities", Vector2(560, 0), Vector2(0.34, 0.36))


func build() -> void:
	_tabs = Tabs.new([["now", "Now"], ["next", "Next"]])
	_tabs.picked.connect(func(i: String) -> void: _cls = "samurai" if i == "next" else String(Game.char.cls); refresh())
	body.add_child(_tabs)
	_note = Ui.wrap(Ui.label("", Ui.S_SMALL, Ui.MUTED), 510)
	body.add_child(_note)
	_list = Ui.vbox(4)
	var s := Ui.scroll(_list)
	s.custom_minimum_size.y = 470
	body.add_child(s)


func open() -> void:
	_cls = String(Game.char.get("cls", "vagabond"))
	_tabs.pick("now", true)
	super()


func refresh() -> void:
	if Game.char.is_empty():
		return
	var mine := String(Game.char.cls)
	if _cls == "" or _cls != mine and mine != "vagabond":
		_cls = mine
	_tabs.visible = mine == "vagabond"
	_tabs.name_tab("now", "Vagabond")
	_tabs.name_tab("next", "Samurai, at level 10")
	var cls: Dictionary = DB.CLASSES[_cls]
	_note.text = "%s.  %s" % [cls.resource, cls.resource_desc]
	Ui.clear(_list)
	var bar: Array = cls.hotbar + cls.get("hotbar2", [])
	var ids := bar.filter(func(i: String) -> bool: return i != "" and DB.ABILITIES.has(i))
	ids.sort_custom(func(a: String, b: String) -> bool: return DB.ABILITIES[a].level < DB.ABILITIES[b].level if DB.ABILITIES[a].level != DB.ABILITIES[b].level else bar.find(a) < bar.find(b))
	var ls: Array = DB.LIMITS.get(_cls, [])
	if not ls.is_empty():
		_list.add_child(_row({"id": "limit", "icon": "limit", "name": ls[0], "desc": "Limit Break. Fills while you deal and take damage.", "level": 1, "gcd": false}, "V"))
	for id in ids:
		var i := bar.find(id)
		_list.add_child(_row(DB.ABILITIES[id], ("%d" if i < 10 else "Shift + %d") % ((i + 1) % 10)))


func _row(a: Dictionary, key: String) -> Control:
	var locked := int(a.level) > int(Game.char.level) or _cls != String(Game.char.cls)
	var p := Ui.panel("row", 10, 7)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	p.mouse_filter = MOUSE_FILTER_PASS
	var h := Ui.hbox(12)
	p.add_child(h)
	var ic := UITip.Framed.new(a.icon, 46)
	ic.modulate = Color(0.45, 0.46, 0.5) if locked else Color.WHITE
	h.add_child(ic)
	var v := Ui.vbox(-1)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	var t := Ui.hbox(8)
	t.add_child(Ui.ellipsis(Ui.label(a.name, 17, Ui.MUTED if locked else Ui.GOLD, 500)))
	t.add_child(Ui.label("Level %d" % a.level if locked else "[%s]" % key, Ui.S_SMALL, Ui.BAD if locked else Ui.BRONZE_HI, 500))
	v.add_child(t)
	v.add_child(Ui.wrap(Ui.label(a.desc, Ui.S_SMALL, Ui.FAINT if locked else Ui.IVORY), 410))
	var bits := []
	if a.has("potency"):
		for f in UITip.ability_facts(a):
			if not f[0] in ["Range", "Radius"]:
				bits.append("%s %s" % [f[0], f[1]] if f[1] != "Instant" else "Instant")
		v.add_child(Ui.label("    ".join(bits), Ui.S_TINY, Ui.MUTED))
	h.add_child(v)
	return p
