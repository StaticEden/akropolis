class_name AbilitiesWindow
extends GameWindow

var _tabs: HBoxContainer
var _grid: GridContainer
var _note: Label
var _cls := ""


func _init() -> void:
	super("abilities", "Abilities", Vector2(1240, 720))


func build() -> void:
	_tabs = UIStyle.hbox(8)
	body.add_child(_tabs)
	_note = UIStyle.wrap(UIStyle.label("", UIStyle.S_BODY, UIStyle.MUTED))
	body.add_child(_note)
	_grid = GridContainer.new()
	_grid.columns = 2
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 10)
	var s := UIStyle.scroll(_grid)
	s.custom_minimum_size.y = 500
	body.add_child(s)


func open() -> void:
	_cls = String(Game.char.get("cls", "vagabond"))
	super()


func refresh() -> void:
	if Game.char.is_empty():
		return
	var mine := String(Game.char.cls)
	if _cls == "" or (_cls == "vagabond" and mine == "samurai"):
		_cls = mine
	UIStyle.clear(_tabs)
	_tabs.visible = mine == "vagabond"
	if mine == "vagabond":
		for c in ["vagabond", "samurai"]:
			var b := UIStyle.button(DB.CLASSES[c].name + (" (level 10)" if c == "samurai" else ""), func() -> void: _cls = c; refresh())
			b.toggle_mode = true
			b.set_pressed_no_signal(c == _cls)
			_tabs.add_child(b)
	var cls: Dictionary = DB.CLASSES[_cls]
	_note.text = cls.resource + ": " + cls.resource_desc
	UIStyle.clear(_grid)
	var ids := []
	var bar: Array = cls.hotbar + cls.get("hotbar2", [])
	for id in bar:
		if id != "" and DB.ABILITIES.has(id):
			ids.append(id)
	ids.sort_custom(func(a: String, b: String) -> bool: return DB.ABILITIES[a].level < DB.ABILITIES[b].level if DB.ABILITIES[a].level != DB.ABILITIES[b].level else bar.find(a) < bar.find(b))
	for id in ids:
		_grid.add_child(_card(DB.ABILITIES[id], bar.find(id)))


func _card(a: Dictionary, slot: int) -> Control:
	var locked := int(a.level) > int(Game.char.level) or _cls != String(Game.char.cls)
	var p := UIStyle.panel("row")
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	var h := UIStyle.hbox(14)
	p.add_child(h)
	var ic := Icons.rect(a.icon, 72)
	ic.size_flags_vertical = SIZE_SHRINK_BEGIN
	if locked:
		ic.modulate = Color(0.45, 0.45, 0.5)
	h.add_child(ic)
	var v := UIStyle.vbox(1)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	var t := UIStyle.hbox(8)
	t.add_child(UIStyle.ellipsis(UIStyle.label(a.name, UIStyle.S_LEAD - 2, UIStyle.MUTED if locked else UIStyle.IVORY, 700, true)))
	t.add_child(UIStyle.label("Level %d" % a.level if locked else ("Key %d" if slot < 10 else "Shift + %d") % ((slot + 1) % 10), UIStyle.S_SMALL, UIStyle.BAD if locked else UIStyle.BRONZE_HI, 700))
	v.add_child(t)
	var de := UIStyle.wrap(UIStyle.label(a.desc, UIStyle.S_SMALL, UIStyle.MUTED if locked else UIStyle.IVORY), 440)
	v.add_child(de)
	var bits := []
	for f in UITip.ability_facts(a):
		if f[0] != "Range" and f[0] != "Radius":
			bits.append("%s %s" % [f[0], f[1]] if f[1] != "Instant" else "Instant")
	v.add_child(UIStyle.ellipsis(UIStyle.label("   ".join(bits), UIStyle.S_TINY, UIStyle.MUTED)))
	h.add_child(v)
	return p
