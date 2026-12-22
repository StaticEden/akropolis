class_name ClassesWindow
extends GameWindow
## One person, many careers: roster on the left, the chosen class in its own gear, facts and the switch on the right.

const POSE := {"vagabond": "combat_idle", "samurai": "combat_idle", "crackhead": "idle", "dancer": "idle", "wizard": "cast_loop", "magical": "cast_loop", "grill": "combat_idle"}

var _list: VBoxContainer
var _view: ModelView
var _info: VBoxContainer
var _go: Button
var _why: Label
var _sel := ""
var _shown := ""


func _init() -> void:
	super("classes", "Classes", Vector2(1010, 0), Vector2(0.5, 0.36))


func build() -> void:
	var row := Ui.hbox(16)
	body.add_child(row)
	_list = Ui.vbox(4)
	_list.custom_minimum_size.x = 286
	row.add_child(_list)
	var p := Ui.panel("well", 2, 2)
	_view = ModelView.new(Vector2(300, 520))
	p.add_child(_view)
	row.add_child(p)
	var r := Ui.vbox(8)
	r.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(r)
	_info = Ui.vbox(7)
	_info.size_flags_vertical = SIZE_EXPAND_FILL
	r.add_child(_info)
	_why = Ui.wrap(Ui.label("", Ui.S_SMALL, Ui.MUTED), 320)
	r.add_child(_why)
	_go = Ui.button("Switch", _switch, 0, 40)
	r.add_child(_go)


func open() -> void:
	_sel = String(Game.char.get("cls", "vagabond"))
	_shown = ""
	super()


func _switch() -> void:
	if Game.switch_class(_sel):
		close()
	else:
		refresh()


func refresh() -> void:
	if Game.char.is_empty():
		return
	if _sel == "":
		_sel = Game.char.cls
	Ui.clear(_list)
	for c in DB.CLASSES:
		_list.add_child(_row(c))
	_show()


func _row(c: String) -> Control:
	var d: Dictionary = DB.CLASSES[c]
	var i: Dictionary = Game.class_info(c)
	var b := RowPick.new(c == _sel, func() -> void: _sel = c; refresh(), Vector2(9, 7), func() -> void: _sel = c; _switch())
	var t := PersonRow.ClassTile.new(c, 40)
	b.modulate = Color.WHITE if i.unlocked else Color(0.62, 0.63, 0.66)
	b.row.add_child(t)
	var v := Ui.vbox(0)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var h := Ui.hbox(6)
	h.add_child(Ui.ellipsis(Ui.label(String(d.get("short", d.name)), Ui.S_BODY, Ui.IVORY, 500)))
	h.add_child(Ui.label("Lv%d" % i.level if i.unlocked else "Locked", Ui.S_SMALL, Ui.GOLD if i.unlocked else Ui.FAINT, 500))
	v.add_child(h)
	if i.unlocked:
		var x := ThinBar.new(Ui.XP)
		x.put(1.0 if i.level >= i.cap else float(i.xp) / maxf(1.0, i.xp_needed))
		v.add_child(x)
	else:
		v.add_child(Ui.ellipsis(Ui.label(String(d.role).get_slice(" - ", 0), Ui.S_TINY, Ui.FAINT)))
	b.row.add_child(v)
	return b


## Equipment this class would step out with.
static func class_items(c: String) -> Dictionary:
	var out := {}
	var e: Dictionary = Game.char.get("classes", {}).get(c, {})
	var src: Dictionary = Game.char.equipment if c == Game.char.cls else e.get("equipment", {})
	for s in src:
		var it: Dictionary = Game.item(src[s])
		if not it.is_empty():
			out[s] = it
	if out.is_empty():
		for s in DB.CLASSES[c].start_gear:
			out[s] = DB.ITEMS.get(DB.CLASSES[c].start_gear[s], {})
	return out


func _show() -> void:
	var d: Dictionary = DB.CLASSES[_sel]
	var i: Dictionary = Game.class_info(_sel)
	var mine: bool = _sel == Game.char.cls
	var sig := _sel + str(Game.char.equipment if mine else 0)
	if _shown != sig:
		_shown = sig
		_view.pose = POSE.get(_sel, "idle")
		_view.show_character(Game.appearance().look, class_items(_sel), {})
	Ui.clear(_info)
	_info.add_child(Ui.wrap(Ui.label(String(d.get("short", d.name)), 28, Ui.GOLD, 400, true), 330))
	if d.has("short"):
		_info.add_child(Ui.wrap(Ui.label(d.name, Ui.S_SMALL, Ui.MUTED), 330))
	_info.add_child(Ui.label(d.role, Ui.S_SMALL, Ui.SKY))
	_info.add_child(Ui.wrap(Ui.label("“%s”" % d.blurb, Ui.S_BODY, Color("cfc4a4")), 330))
	_info.add_child(Ui.wrap(Ui.label(d.desc, Ui.S_BODY), 330))
	_info.add_child(Ui.section(d.resource))
	_info.add_child(Ui.wrap(Ui.label(d.resource_desc, Ui.S_SMALL, Ui.MUTED), 330))
	_info.add_child(Ui.section("Abilities"))
	var ab := HFlowContainer.new()
	ab.add_theme_constant_override("h_separation", 5)
	ab.add_theme_constant_override("v_separation", 5)
	for id in d.hotbar + d.get("hotbar2", []):
		if id != "" and id != "potion" and DB.ABILITIES.has(id):
			var a: Dictionary = DB.ABILITIES[id]
			var f := UITip.Framed.new(a.icon, 36)
			f.modulate = Color(0.42, 0.43, 0.47) if int(a.level) > int(i.level) else Color.WHITE
			f.mouse_filter = MOUSE_FILTER_PASS
			f.mouse_entered.connect(func() -> void: UITip.show_ability(f, a))
			f.mouse_exited.connect(func() -> void: UITip.hide_for(f))
			ab.add_child(f)
	_info.add_child(ab)
	var ls: Array = DB.LIMITS.get(_sel, [])
	if not ls.is_empty():
		var h := Ui.hbox(8)
		h.add_child(Ui.label("Limit Break", Ui.S_SMALL, Ui.MUTED))
		h.add_child(Ui.ellipsis(Ui.label(ls[0], Ui.S_BODY, Ui.HUNT, 500)))
		_info.add_child(h)
	_go.disabled = mine or not i.unlocked
	_go.text = "Current class" if mine else ("Change to this class" if i.unlocked else "Locked")
	var fight: bool = is_instance_valid(Game.player) and Game.player.in_combat()
	_why.text = String(i.hint) if not i.unlocked else ("Not during a fight." if fight and not mine else ("Level, gear and experience are kept for every class." if not mine else ""))
	_why.add_theme_color_override("font_color", Ui.BAD if fight or not i.unlocked else Ui.MUTED)
