class_name SocialWindow
extends GameWindow
## People around you, your party, your guild, and hunts that are being called.

var _tabs: Tabs
var _v: VBoxContainer
var _foot: HBoxContainer
var _sel: Variant = null
var _tick := 0.0
var _clocks := {}


func _init() -> void:
	super("social", "Social", Vector2(500, 0), Vector2(0.72, 0.36))


func build() -> void:
	_tabs = Tabs.new([["near", "Nearby"], ["party", "Party"], ["guild", "Guild"], ["hunts", "Hunts"]])
	_tabs.picked.connect(func(_i: String) -> void: refresh())
	body.add_child(_tabs)
	_v = Ui.vbox(4)
	var s := Ui.scroll(_v)
	s.custom_minimum_size = Vector2(460, 380)
	body.add_child(s)
	_foot = Ui.hbox(8)
	body.add_child(_foot)


func _process(dt: float) -> void:
	super(dt)
	if not visible:
		return
	_tick -= dt
	if _tick <= 0.0:
		_tick = 1.0
		if _tabs.current == "hunts":
			for h: Dictionary in Soc.hunts():
				if _clocks.has(h.id):
					_clocks[h.id].text = _when(h)
		elif _tabs.current == "near" and Engine.get_process_frames() % 4 == 0:
			refresh()


func _empty(s: String) -> void:
	_v.add_child(Ui.wrap(Ui.label(s, Ui.S_BODY, Ui.MUTED), 430))


func refresh() -> void:
	Ui.clear(_v)
	Ui.clear(_foot)
	_clocks.clear()
	match _tabs.current:
		"near": _near()
		"party": _party()
		"guild": _guild()
		"hunts": _hunts()


func _near() -> void:
	var l := Soc.players()
	var me: Node3D = Game.player
	var dist := func(p: Dictionary) -> float: return me.global_position.distance_to(p.node.global_position) if is_instance_valid(me) and is_instance_valid(p.get("node")) else 9999.0
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return dist.call(a) < dist.call(b))
	for p: Dictionary in l.slice(0, 60):
		var d: float = dist.call(p)
		_v.add_child(PersonRow.new(p, p.id == _sel, _pick.bind(p.id), "%d m" % int(d) if d < 999.0 else String(p.get("activity", ""))))
	if l.is_empty():
		_empty("Nobody else is about. The city must be holding its breath.")
	_foot.add_child(Ui.label("%d adventurers" % l.size(), Ui.S_SMALL, Ui.MUTED))
	_person_buttons()


func _pick(id: Variant) -> void:
	_sel = id
	for p in Soc.players():
		if p.id == id and is_instance_valid(p.get("node")):
			Game.set_target(p.node)
	refresh()


func _person_buttons() -> void:
	_foot.add_child(Ui.spacer())
	var known: bool = _sel != null and Soc.players().any(func(p: Dictionary) -> bool: return p.id == _sel)
	var a := Ui.button("Inspect", func() -> void: HUD.inspect(_sel), 100)
	var b := Ui.button("Invite", func() -> void: HUD.invite(_sel); refresh(), 100)
	a.disabled = not known
	b.disabled = not known or Soc.in_party(_sel)
	_foot.add_child(a)
	_foot.add_child(b)


func _party() -> void:
	var l := Soc.party()
	for i in l.size():
		var p: Dictionary = l[i]
		_v.add_child(PersonRow.new(p, p.get("id") == _sel, func() -> void: _sel = p.get("id"); refresh(), "You" if i == 0 else String(p.get("activity", ""))))
	if l.size() < 2:
		_empty("You travel alone. Right click anyone in the world, or invite someone from Nearby. A party holds eight.")
	_foot.add_child(Ui.label("%d of 8" % l.size(), Ui.S_SMALL, Ui.MUTED))
	_foot.add_child(Ui.spacer())
	var k := Ui.button("Remove", func() -> void: Soc.kick(_sel); refresh(), 100)
	k.disabled = l.is_empty() or _sel == null or _sel == l[0].get("id") or not Soc.in_party(_sel)
	_foot.add_child(k)
	var q := Ui.button("Leave party", func() -> void: Soc.leave(); refresh(), 120)
	q.disabled = l.size() < 2
	_foot.add_child(q)


func _guild() -> void:
	var g := Soc.guild()
	if g.is_empty() or String(g.get("name", "")) == "":
		_empty("You belong to no guild. It shows, a little.")
		return
	_v.add_child(Crest.new(g))
	var l: Array = g.get("members", [])
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.get("online", false)) * 1000 + int(a.level) > int(b.get("online", false)) * 1000 + int(b.level))
	for m: Dictionary in l:
		var p := {}
		for q in Soc.players():
			if q.name == m.name:
				p = q
		var d := m.duplicate()
		d.merge(p)
		_v.add_child(PersonRow.new(d, false, Callable(), "Online" if m.get("online", false) else "Away"))
	_foot.add_child(Ui.label("%d of %d online" % [l.filter(func(m: Dictionary) -> bool: return m.get("online", false)).size(), l.size()], Ui.S_SMALL, Ui.MUTED))
	_foot.add_child(Ui.spacer())
	_foot.add_child(Ui.button("Write to the guild", func() -> void:
		ChatBox.inst.channel = "guild"
		ChatBox.inst.focus(), 170))


static func _when(h: Dictionary) -> String:
	var t := float(h.get("starts_in", 0.0))
	return {"active": "Under way", "done": "Over"}.get(String(h.get("state", "")), "Starts in %s" % DutyList.HuntTime.left(t))


func _hunts() -> void:
	var l := Soc.hunts()
	for h: Dictionary in l:
		var r := RowPick.new(false, Callable(), Vector2(10, 8))
		r.row.add_child(Icons.rect("mark_hunt", 38))
		var v := Ui.vbox(-2)
		v.size_flags_horizontal = SIZE_EXPAND_FILL
		var t := Ui.hbox(8)
		t.add_child(Ui.label(String(h.get("name", "")), 18, Ui.HUNT, 500))
		t.add_child(Ui.label("Rank %s" % h.get("rank", "B"), Ui.S_SMALL, Ui.GOLD))
		v.add_child(t)
		v.add_child(Ui.label("%s.  %d gathered" % [Game.ZONE_NAMES.get(h.get("zone", ""), ""), int(h.get("gathered", 0))], Ui.S_SMALL, Ui.MUTED))
		r.row.add_child(v)
		var c := Ui.label(_when(h), Ui.S_BODY, Ui.IVORY, 500)
		_clocks[h.id] = c
		r.row.add_child(c)
		_v.add_child(r)
	if l.is_empty():
		_empty("No hunts have been called. Something large is resting.")
	_foot.add_child(Ui.label("Hunts are called in shout. Arrive early, bring friends.", Ui.S_SMALL, Ui.MUTED))


class Crest extends Control:
	var _g := {}

	func _init(g: Dictionary) -> void:
		_g = g
		custom_minimum_size = Vector2(430, 84)
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _draw() -> void:
		draw_texture_rect(Ui.tex("medal"), Rect2(4, 8, 64, 64), false)
		var w := Ui.text(self, Vector2(82, 28), String(_g.get("name", "")), 22, Ui.GOLD, 400, -1, true, 0.6)
		Ui.text(self, Vector2(90 + w, 27), "«%s»" % _g.get("tag", ""), 16, Ui.PLAYER_BLUE, 500, -1, false, 0.4)
		Ui.text(self, Vector2(82, 49), "“%s”" % _g.get("motto", ""), 16, Ui.IVORY, 400, -1, false, 0.2)
		Ui.text(self, Vector2(82, 69), "Your rank: %s" % _g.get("rank", ""), 14, Ui.MUTED, 400, -1, false, 0.0)
		Ui.rule(self, Vector2(size.x * 0.5, 81), size.x * 0.48, Color(Ui.BRONZE_HI, 0.7))
