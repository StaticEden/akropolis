class_name InventoryWindow
extends GameWindow
## The bag. Right click equips, uses or (shop open) sells; left click opens a menu.

const COLS := 8
var shop_open := false
var _cells: Array[ItemCell] = []
var _tabs: Tabs
var _count: Label
var _gold: Label
var _dust: Label


func _init() -> void:
	super("inventory", "Inventory", Vector2(438, 0), Vector2(0.93, 0.62))


func build() -> void:
	_count = Ui.label("", Ui.S_SMALL, Ui.MUTED)
	head_right.add_child(_count)
	_tabs = Tabs.new([["all", "All"], ["gear", "Gear"], ["use", "Supplies"], ["junk", "Curiosities"]])
	_tabs.picked.connect(func(_i: String) -> void: refresh())
	body.add_child(_tabs)
	var g := GridContainer.new()
	g.columns = COLS
	g.add_theme_constant_override("h_separation", 5)
	g.add_theme_constant_override("v_separation", 5)
	g.mouse_filter = MOUSE_FILTER_IGNORE
	body.add_child(g)
	for i in Game.BAG_SIZE:
		var c := ItemCell.new(45)
		c.activated.connect(_use)
		c.clicked.connect(_menu)
		_cells.append(c)
		g.add_child(c)
	var f := Ui.hbox(7)
	body.add_child(f)
	f.add_child(Ui.label("Right click to use or wear", Ui.S_SMALL, Ui.FAINT))
	f.add_child(Ui.spacer())
	_dust = Ui.label("0", 19, Ui.DUST, 400, true)
	f.add_child(_dust)
	f.add_child(Icons.rect("stardust", 20))
	_gold = Ui.label("0", 19, Ui.COIN, 400, true)
	f.add_child(_gold)
	f.add_child(Icons.rect("gold", 22))


func _use(it: Dictionary) -> void:
	if it.is_empty():
		return
	if shop_open:
		Game.sell(it.uid)
	elif it.slot == "use":
		Game.use_item(it.uid)
	elif it.slot in DB.SLOTS:
		Game.equip(it.uid)


func _menu(it: Dictionary) -> void:
	if it.is_empty():
		return
	var l := []
	if it.slot == "use":
		l.append(["Use", func() -> void: Game.use_item(it.uid)])
	elif it.slot in DB.SLOTS:
		if Game.can_equip(it):
			l.append(["Equip", func() -> void: Game.equip(it.uid)])
		l.append(["Try on", func() -> void: HUD.try_on(it)])
	if shop_open:
		l.append(["Sell for %s" % Ui.num(Game.sell_price(it)), func() -> void: Game.sell(it.uid)])
	l.append(["Mention in chat", func() -> void: ChatBox.inst.focus("[%s] " % it.name)])
	CtxMenu.inst.show_list(it.name, l)


## Bag entries as [{item, n}], supplies and curiosities stacked, best gear first.
static func stacks(filter := "all") -> Array:
	var out: Array = []
	var by_id := {}
	for e in Game.bag():
		var it: Dictionary = Game.item(e.uid)
		if it.is_empty():
			continue
		var gear: bool = it.slot in DB.SLOTS
		if (filter == "gear" and not gear) or (filter in ["use", "junk"] and it.slot != filter):
			continue
		if not gear and by_id.has(it.id):
			by_id[it.id].n += 1
			continue
		var s := {"item": it, "n": 1}
		if not gear:
			by_id[it.id] = s
		out.append(s)
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool:
		var p := _rank(x.item)
		var q := _rank(y.item)
		return int(x.item.uid) < int(y.item.uid) if p == q else p > q)
	return out


static func _rank(it: Dictionary) -> int:
	if it.slot == "use":
		return 100000
	if it.slot == "junk":
		return int(it.price)
	return 1000 + int(it.rarity) * 100 + int(it.ilvl)


static func is_upgrade(it: Dictionary) -> bool:
	if not Game.can_equip(it):
		return false
	var cur: Dictionary = Game.item(Game.char.equipment.get(it.slot, -1))
	return cur.is_empty() or int(it.ilvl) > int(cur.ilvl)


static func equipped() -> Dictionary:
	return CharacterWindow.equipped()


static func fill(c: ItemCell, s: Dictionary, selling: bool) -> void:
	if s.is_empty():
		c.dim = false
		c.better = false
		c.put({})
		return
	var it: Dictionary = s.item
	var gear: bool = it.slot in DB.SLOTS
	c.dim = gear and not Game.can_equip(it)
	c.better = is_upgrade(it)
	c.hint = "Right click: sell" if selling else ("Right click: use" if it.slot == "use" else ("Right click: equip" if gear and not c.dim else ""))
	c.put(it, s.n)


func refresh() -> void:
	if Game.char.is_empty():
		return
	var st := stacks(_tabs.current)
	for i in _cells.size():
		fill(_cells[i], st[i] if i < st.size() else {}, shop_open)
	var n: int = Game.bag().size()
	_count.text = "%d / %d" % [n, Game.BAG_SIZE]
	_count.add_theme_color_override("font_color", Ui.BAD if n >= Game.BAG_SIZE else Ui.MUTED)
	_gold.text = Ui.num(Game.char.gold)
	_dust.text = Ui.num(Game.char.stardust)
