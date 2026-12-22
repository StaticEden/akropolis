class_name InspectWindow
extends GameWindow
## Another adventurer, politely examined: name, title, guild, class, what they wear and how good it is.

var _id: Variant = ""
var _d := {}
var _doll: Doll
var _title: Label
var _name: Label
var _guild: Label
var _cls: HBoxContainer
var _bio: Label
var _invite: Button
var _il: Label


func _init() -> void:
	super("inspect", "Inspect", Vector2(400, 0), Vector2(0.62, 0.36))


func build() -> void:
	var v := Ui.vbox(-1)
	body.add_child(v)
	_name = Ui.label("", 21, Ui.PLAYER_BLUE, 500)
	_title = Ui.label("", Ui.S_BODY, Ui.PLAYER_BLUE)
	_guild = Ui.label("", Ui.S_SMALL, Ui.MUTED)
	for l: Label in [_title, _name, _guild]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	_doll = Doll.new(Vector2(240, 350), 46)
	_doll.slot_clicked.connect(func(_s: String, it: Dictionary) -> void:
		if not it.is_empty():
			CtxMenu.inst.show_list(it.name, [["Try on", func() -> void: HUD.try_on(it)]]))
	_doll.slot_used.connect(func(_s: String, it: Dictionary) -> void:
		if not it.is_empty():
			HUD.try_on(it))
	body.add_child(_doll)
	_cls = Ui.hbox(8)
	body.add_child(_cls)
	_bio = Ui.wrap(Ui.label("", Ui.S_SMALL, Color("cfc4a4")), 350)
	_bio.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(_bio)
	var b := Ui.hbox(8)
	b.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_child(b)
	_invite = Ui.button("Invite to party", func() -> void:
		if Soc.in_party(_id):
			Soc.kick(_id)
		else:
			HUD.invite(_id)
		mark_dirty(), 170)
	b.add_child(_invite)
	b.add_child(Ui.button("Try on this look", func() -> void:
		if not _d.is_empty() and HUD.inst.windows.has("fitting"):
			HUD.inst.windows.fitting.try_look(_d, String(_d.get("name", ""))), 170))


func show_person(id: Variant) -> void:
	_id = id
	_d = Soc.inspect(id)
	if _d.is_empty():
		Game.log_line.emit("They have already moved on.", "error")
		return
	if visible:
		refresh()
	open()
	Game.log_line.emit("You examine %s." % _d.get("name", "somebody"), "info")


func refresh() -> void:
	if _d.is_empty():
		return
	_name.text = String(_d.get("name", "")) + (" «%s»" % _d.tag if String(_d.get("tag", "")) != "" else "")
	_title.text = "‹%s›" % _d.title if String(_d.get("title", "")) != "" else ""
	_title.visible = _title.text != ""
	_guild.text = String(_d.get("guild", ""))
	_guild.visible = _guild.text != ""
	_doll.put({"look": _d.get("look", {}), "equipment": _d.get("equipment", {}), "cosmetics": _d.get("cosmetics", {})})
	Ui.clear(_cls)
	_cls.alignment = BoxContainer.ALIGNMENT_CENTER
	var c := String(_d.get("cls", ""))
	_cls.add_child(PersonRow.ClassTile.new(c, 30))
	_cls.add_child(Ui.label(String(DB.CLASSES.get(c, {}).get("short", DB.CLASSES.get(c, {}).get("name", ""))), Ui.S_BODY, Ui.IVORY, 500))
	_cls.add_child(Ui.label("Level %d" % int(_d.get("level", 1)), Ui.S_BODY, Ui.GOLD, 500))
	_cls.add_child(Ui.gap(8))
	_cls.add_child(Ui.label("Item level", Ui.S_SMALL, Ui.MUTED))
	_cls.add_child(Ui.label(str(item_level(_d.get("equipment", {}))), 20, Ui.IVORY, 400, true))
	_bio.text = String(_d.get("bio", ""))
	_bio.visible = _bio.text != ""
	_invite.text = "Remove from party" if Soc.in_party(_id) else "Invite to party"


static func item_level(eq: Dictionary) -> int:
	var s := 0
	for k in eq:
		s += int(eq[k].get("ilvl", 0))
	return roundi(s / 6.0)
