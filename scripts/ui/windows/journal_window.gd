class_name JournalWindow
extends GameWindow

var _list: VBoxContainer
var _detail: VBoxContainer
var _sel := ""


func _init() -> void:
	super("journal", "Quest Journal", Vector2(1180, 700))


func build() -> void:
	var row := UIStyle.hbox(24)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	_list = UIStyle.vbox(6)
	var s := UIStyle.scroll(_list)
	s.size_flags_horizontal = SIZE_FILL
	s.custom_minimum_size.x = 420
	row.add_child(s)
	var p := UIStyle.panel("well")
	(p.get_theme_stylebox("panel") as LacquerBox).set_margins(24, 20)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(p)
	_detail = UIStyle.vbox(12)
	p.add_child(UIStyle.scroll(_detail))


func refresh() -> void:
	UIStyle.clear(_list)
	var groups := {"ready": [], "active": [], "available": [], "done": []}
	for q in DB.QUESTS:
		var st: String = Game.quest_state(q)
		if groups.has(st):
			groups[st].append(q)
	var order: Array = groups.ready + groups.active + groups.available + groups.done
	if not _sel in order or (Game.quest_state(_sel) == "done" and not groups.active.is_empty() and _sel == ""):
		_sel = order[0] if not order.is_empty() else ""
	for g: Array in [["In progress", groups.ready + groups.active], ["Someone is waiting", groups.available], ["Finished", groups.done]]:
		if g[1].is_empty():
			continue
		_list.add_child(UIStyle.section(g[0]))
		for q in g[1]:
			_list.add_child(_row(q))
	_show_detail()


func _row(q: String) -> Control:
	var d: Dictionary = DB.QUESTS[q]
	var st: String = Game.quest_state(q)
	var b := RowButton.new(q == _sel, func() -> void: _sel = q; refresh())
	b.row.add_child(Icons.rect("quest_main" if d.main else "quest_side", 38))
	var v := UIStyle.vbox(-3)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(UIStyle.ellipsis(UIStyle.label(d.name, UIStyle.S_BODY, UIStyle.MUTED if st == "done" else UIStyle.IVORY, 700)))
	var sub: String = {"ready": "Ready to turn in", "active": "Level %d" % d.level, "available": "%s, level %d" % [DB.NPCS[d.giver].name, d.level], "done": "Finished"}[st]
	v.add_child(UIStyle.ellipsis(UIStyle.label(sub, UIStyle.S_SMALL, UIStyle.GOOD if st == "ready" else UIStyle.MUTED)))
	b.row.add_child(v)
	return b


func _show_detail() -> void:
	UIStyle.clear(_detail)
	if _sel == "":
		_detail.add_child(UIStyle.wrap(UIStyle.label("No quests yet. Captain Ione on the main plaza looks like someone with problems.", UIStyle.S_BODY, UIStyle.MUTED)))
		return
	var d: Dictionary = DB.QUESTS[_sel]
	var st: String = Game.quest_state(_sel)
	_detail.add_child(UIStyle.wrap(UIStyle.label(d.name, UIStyle.S_HEAD, UIStyle.BRONZE_HI, 700, true)))
	_detail.add_child(UIStyle.label("%s, level %d" % ["Main story" if d.main else "Side quest", d.level], UIStyle.S_SMALL, UIStyle.GOLD if d.main else UIStyle.TEAL, 700))
	if st == "available":
		_detail.add_child(UIStyle.wrap(UIStyle.label("%s would like a word." % DB.NPCS[d.giver].name)))
		return
	for pg in d.intro:
		_detail.add_child(UIStyle.wrap(UIStyle.label(pg, UIStyle.S_BODY, UIStyle.IVORY)))
	_detail.add_child(UIStyle.section("Objectives"))
	var ch: Dictionary = Game.char.quests.get(_sel, {})
	for i in d.objectives.size():
		var o: Dictionary = d.objectives[i]
		var n := int(ch.get("count", [])[i]) if ch.has("count") else 0
		_detail.add_child(objective_line(o.text, n, int(o.count)))
	if st != "done":
		_detail.add_child(objective_line("Return to %s" % DB.NPCS[d.turn_in].name, 0, 1))
		_detail.add_child(UIStyle.wrap(UIStyle.label(d.active, UIStyle.S_BODY, UIStyle.MUTED)))
	else:
		for pg in d.outro:
			_detail.add_child(UIStyle.wrap(UIStyle.label(pg, UIStyle.S_BODY, UIStyle.MUTED)))
	_detail.add_child(UIStyle.section("Rewards"))
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 22)
	if d.gold > 0:
		r.add_child(_reward("gold", UIStyle.num(d.gold)))
	if d.xp > 0:
		r.add_child(_reward("xp", UIStyle.num(d.xp)))
	var seen := {}
	for rw in d.rewards:
		seen[rw] = int(seen.get(rw, 0)) + 1
	for rw in seen:
		var it: Dictionary = DB.ITEMS.get(Game._reward(rw, d.level), {})
		if not it.is_empty():
			var b := _reward(it.icon, it.name + (" x%d" % seen[rw] if seen[rw] > 1 else ""), UITip.item_color(it))
			b.mouse_filter = MOUSE_FILTER_STOP
			b.mouse_entered.connect(func() -> void: UITip.show_item(b, it))
			b.mouse_exited.connect(func() -> void: UITip.hide_for(b))
			r.add_child(b)
	_detail.add_child(r)


func _reward(icon: String, text: String, col := UIStyle.IVORY) -> Control:
	var h := UIStyle.hbox(8)
	h.add_child(Icons.rect(icon, 40))
	h.add_child(UIStyle.label(text, UIStyle.S_BODY, col, 700))
	return h


static func objective_line(text: String, n: int, total: int) -> Control:
	var h := UIStyle.hbox(10)
	var done := n >= total
	h.add_child(Tick.new(done))
	var l := UIStyle.wrap(UIStyle.label(text, UIStyle.S_BODY, UIStyle.MUTED if done else UIStyle.IVORY))
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	if total > 1:
		h.add_child(UIStyle.label("%d / %d" % [n, total], UIStyle.S_BODY, UIStyle.GOOD if done else UIStyle.BRONZE_HI, 700))
	return h


class Tick extends Control:
	var on := false

	func _init(v: bool, px := 20.0) -> void:
		on = v
		custom_minimum_size = Vector2(px, px)
		size_flags_vertical = SIZE_SHRINK_BEGIN
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5 + Vector2(0, 3)
		var s := size.x * 0.42
		var pts := PackedVector2Array([c + Vector2(0, -s), c + Vector2(s, 0), c + Vector2(0, s), c + Vector2(-s, 0)])
		if on:
			draw_colored_polygon(pts, UIStyle.GOOD)
		pts.append(pts[0])
		draw_polyline(pts, UIStyle.GOOD if on else UIStyle.BRONZE_HI, 2.0, true)
