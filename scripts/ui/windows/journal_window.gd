class_name JournalWindow
extends GameWindow

var _list: VBoxContainer
var _detail: VBoxContainer
var _tabs: Tabs
var _sel := ""


func _init() -> void:
	super("journal", "Journal", Vector2(860, 0), Vector2(0.36, 0.40))


func build() -> void:
	_tabs = Tabs.new([["now", "In progress"], ["new", "Waiting"], ["done", "Finished"]])
	_tabs.picked.connect(func(_i: String) -> void: _sel = ""; refresh())
	body.add_child(_tabs)
	var row := Ui.hbox(16)
	body.add_child(row)
	_list = Ui.vbox(3)
	var s := Ui.scroll(_list)
	s.size_flags_horizontal = SIZE_FILL
	s.custom_minimum_size = Vector2(310, 480)
	row.add_child(s)
	var p := Ui.panel("well", 20, 16)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(p)
	_detail = Ui.vbox(8)
	p.add_child(Ui.scroll(_detail))


func refresh() -> void:
	Ui.clear(_list)
	var g := {"now": [], "new": [], "done": []}
	for q in DB.QUESTS:
		match String(Game.quest_state(q)):
			"ready": g.now.push_front(q)
			"active": g.now.append(q)
			"available": g.new.append(q)
			"done": g.done.push_front(q)
	_tabs.name_tab("now", "In progress  %d" % g.now.size())
	_tabs.name_tab("new", "Waiting  %d" % g.new.size())
	var l: Array = g[_tabs.current]
	l.sort_custom(func(a: String, b: String) -> bool: return bool(DB.QUESTS[a].main) and not bool(DB.QUESTS[b].main))
	if not _sel in l:
		_sel = l[0] if not l.is_empty() else ""
	for q in l:
		_list.add_child(_row(q))
	if l.is_empty():
		_list.add_child(Ui.wrap(Ui.label({"now": "Nothing accepted. Captain Ione on the plaza looks like someone with problems.", "new": "Nobody is waiting for you. Enjoy it.", "done": "Nothing finished yet."}[_tabs.current], Ui.S_BODY, Ui.MUTED), 280))
	_show_detail()


func _row(q: String) -> Control:
	var d: Dictionary = DB.QUESTS[q]
	var st: String = Game.quest_state(q)
	var b := RowPick.new(q == _sel, func() -> void: _sel = q; refresh(), Vector2(8, 5))
	b.row.add_child(Icons.rect("mark_ready" if st == "ready" else ("mark_main" if d.main else "mark_available"), 28))
	b.row.add_child(Ui.ellipsis(Ui.label(d.name, Ui.S_BODY, Ui.MUTED if st == "done" else (Ui.GOLD if d.main else Ui.IVORY), 500)))
	b.row.add_child(Ui.label("Lv%d" % d.level, Ui.S_SMALL, Ui.MUTED))
	return b


func _show_detail() -> void:
	Ui.clear(_detail)
	if _sel == "":
		return
	var d: Dictionary = DB.QUESTS[_sel]
	var st: String = Game.quest_state(_sel)
	_detail.add_child(Ui.wrap(Ui.label(d.name, Ui.S_HEAD, Ui.GOLD, 400, true)))
	_detail.add_child(Ui.label("%s, level %d.  %s" % ["Main story" if d.main else "Side quest", d.level, DB.NPCS[d.giver].name], Ui.S_SMALL, Ui.MUTED))
	if st == "available":
		_detail.add_child(Ui.wrap(Ui.label("%s would like a word." % DB.NPCS[d.giver].name)))
		return
	for pg: Dictionary in Game.parse_pages(d.giver, d.intro):
		_detail.add_child(Ui.wrap(Ui.label(pg.text, Ui.S_BODY, Ui.IVORY if pg.who != "player" else Ui.SKY)))
	_detail.add_child(Ui.section("Objectives"))
	var ch: Dictionary = Game.char.quests.get(_sel, {})
	for i in d.objectives.size():
		var o: Dictionary = d.objectives[i]
		_detail.add_child(objective_line(o.text, int(ch.get("count", [])[i]) if ch.has("count") else 0, int(o.count)))
	if st != "done":
		_detail.add_child(objective_line("Return to %s" % DB.NPCS[d.turn_in].name, 0, 1))
	else:
		for pg: Dictionary in Game.parse_pages(d.turn_in, d.outro):
			_detail.add_child(Ui.wrap(Ui.label(pg.text, Ui.S_BODY, Ui.MUTED)))
	_detail.add_child(Ui.section("Rewards"))
	_detail.add_child(rewards(d))


static func rewards(d: Dictionary) -> Control:
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 14)
	r.add_theme_constant_override("v_separation", 6)
	for w: Array in [["xp", d.get("xp", 0)], ["gold", d.get("gold", 0)], ["stardust", d.get("stardust", 0)]]:
		if int(w[1]) > 0:
			var h := Ui.hbox(6)
			h.add_child(Icons.rect(w[0], 28))
			h.add_child(Ui.label(Ui.num(w[1]), 18, Ui.IVORY, 400, true))
			r.add_child(h)
	var seen := {}
	for rw in d.get("rewards", []):
		seen[rw] = int(seen.get(rw, 0)) + 1
	for rw in seen:
		var it: Dictionary = DB.ITEMS.get(Game._reward(rw, d.level), {})
		if not it.is_empty():
			var c := ItemCell.new(40)
			c.put(it, seen[rw])
			r.add_child(c)
	return r


static func objective_line(s: String, n: int, total: int) -> Control:
	var h := Ui.hbox(9)
	var ok := n >= total
	h.add_child(Ui.pic("check_on" if ok else "check_off", Vector2(20, 20)))
	var l := Ui.wrap(Ui.label(s, Ui.S_BODY, Ui.MUTED if ok else Ui.IVORY))
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	if total > 1:
		h.add_child(Ui.label("%d / %d" % [n, total], Ui.S_BODY, Ui.GOOD if ok else Ui.GOLD, 500))
	return h
