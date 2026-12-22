class_name BountyWindow
extends GameWindow
## The board: three notices with a study of the culprit, the terms and the pay.

var _row: HBoxContainer
var _sig := ""


func _init() -> void:
	super("bounties", "Bounty Board", Vector2(860, 0), Vector2(0.5, 0.36))


func build() -> void:
	body.add_child(Ui.wrap(Ui.label("Honest work for any class. Take one, finish it anywhere, and the pay finds you.", Ui.S_BODY, Ui.MUTED), 800))
	_row = Ui.hbox(12)
	body.add_child(_row)


func refresh() -> void:
	if not Game.char.has("bounties"):
		return
	var l: Array = Game.bounties()
	if str(l) == _sig:
		return
	_sig = str(l)
	Ui.clear(_row)
	for b: Dictionary in l:
		_row.add_child(_card(b))


func _card(b: Dictionary) -> Control:
	var act := bool(b.active)
	var p := Ui.panel("row_sel" if act else "row", 12, 12)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	var v := Ui.vbox(7)
	p.add_child(v)
	var w := Ui.panel("well", 2, 2)
	var mv := ModelView.new(Vector2(236, 200))
	mv.fps = 15.0
	w.add_child(mv)
	v.add_child(w)
	mv.ready.connect(func() -> void:
		mv.show_prop("res://assets/models/monsters/%s.glb" % b.target)
		mv.set_yaw(0.55, true)
		mv.set_zoom(1.12))
	var n := Ui.wrap(Ui.label(DB.MONSTERS[b.target].name, 20, Ui.GOLD, 400, true), 236)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	var t := Ui.wrap(Ui.label(b.text, Ui.S_SMALL, Color("cfc4a4")), 236)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var x := ThinBar.new(Ui.HUNT)
	x.put(float(b.have) / b.count if act else 0.0, "Level %d" % b.level, "%d / %d" % [b.have, b.count] if act else "Defeat %d" % b.count)
	v.add_child(x)
	v.add_child(UITip.Line.new())
	v.add_child(JournalWindow.rewards(b))
	v.add_child(Ui.gap(2))
	v.add_child(Ui.button("Give up" if act else "Accept", func() -> void:
		if act:
			Game.drop_bounty(b.id)
		else:
			Game.accept_bounty(b.id)))
	return p
