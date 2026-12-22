class_name ShopWindow
extends GameWindow

var shop := ""
var _buy: VBoxContainer
var _cells: Array[ItemCell] = []
var _gold: Label
var _junk: Button


func _init() -> void:
	super("shop", "Shop", Vector2(820, 0), Vector2(0.42, 0.38))


func build() -> void:
	var row := Ui.hbox(18)
	body.add_child(row)
	var l := Ui.vbox(6)
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(l)
	l.add_child(Ui.section("For sale"))
	_buy = Ui.vbox(3)
	var s := Ui.scroll(_buy)
	s.custom_minimum_size = Vector2(400, 470)
	l.add_child(s)
	var r := Ui.vbox(6)
	row.add_child(r)
	r.add_child(Ui.section("Your bag"))
	var g := GridContainer.new()
	g.columns = 7
	g.add_theme_constant_override("h_separation", 4)
	g.add_theme_constant_override("v_separation", 4)
	r.add_child(g)
	for i in 49:
		var c := ItemCell.new(46)
		c.activated.connect(func(it: Dictionary) -> void:
			if not it.is_empty():
				Game.sell(it.uid))
		c.clicked.connect(func(it: Dictionary) -> void:
			if not it.is_empty():
				CtxMenu.inst.show_list(it.name, [["Sell for %s" % Ui.num(Game.sell_price(it)), func() -> void: Game.sell(it.uid)], ["Try on", func() -> void: HUD.try_on(it)]]))
		_cells.append(c)
		g.add_child(c)
	r.add_child(Ui.spacer())
	var f := Ui.hbox(8)
	_junk = Ui.button("Sell curiosities", _sell_junk)
	f.add_child(_junk)
	f.add_child(Ui.spacer())
	_gold = Ui.label("0", 21, Ui.COIN, 400, true)
	f.add_child(_gold)
	f.add_child(Icons.rect("gold", 24))
	r.add_child(f)


func open_shop(i: String) -> void:
	shop = i
	title = DB.SHOPS[i].name
	open()


func refresh() -> void:
	if shop == "":
		return
	Ui.clear(_buy)
	var gold := int(Game.char.gold)
	_gold.text = Ui.num(gold)
	for i in DB.SHOPS[shop].items:
		var it: Dictionary = DB.ITEMS[i]
		if it.slot in DB.SLOTS and not Game.can_equip(it):
			continue # only stock this class can wear
		_buy.add_child(_offer(it, gold))
	var st := InventoryWindow.stacks()
	var junk := 0
	for i in _cells.size():
		InventoryWindow.fill(_cells[i], st[i] if i < st.size() else {}, true)
	for s in st:
		if s.item.slot == "junk":
			junk += Game.sell_price(s.item) * int(s.n)
	_junk.disabled = junk == 0
	_junk.text = "Sell curiosities for %s" % Ui.num(junk) if junk > 0 else "No curiosities to sell"


func _offer(it: Dictionary, gold: int) -> Control:
	var b := RowPick.new(false, Callable(), Vector2(8, 5), func() -> void: Game.buy(shop, it.id))
	b.row.add_child(UITip.Framed.new(it.icon, 38, UITip.item_color(it) if int(it.rarity) > 0 else Color.TRANSPARENT))
	var v := Ui.vbox(-3)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(Ui.ellipsis(Ui.label(it.name, Ui.S_BODY, UITip.item_color(it), 500)))
	var gear: bool = it.slot in DB.SLOTS
	var h := Ui.hbox(8)
	h.add_child(Ui.label("%s, item level %d" % [UITip.SLOT_NAMES[it.slot], it.ilvl] if gear else "You have %d" % Game.count_item(it.id), Ui.S_TINY, Ui.MUTED))
	if InventoryWindow.is_upgrade(it):
		h.add_child(Ui.label("Upgrade", Ui.S_TINY, Ui.GOOD, 500))
	v.add_child(h)
	b.row.add_child(v)
	var can := gold >= int(it.price)
	b.row.add_child(Ui.label(Ui.num(it.price), 17, Ui.COIN if can else Ui.BAD, 400, true))
	b.row.add_child(Icons.rect("gold", 18))
	if gear:
		var t := RoundButton.new("glyph_hanger", 25, "Try on")
		t.size_flags_vertical = SIZE_SHRINK_CENTER
		t.pressed.connect(func() -> void: HUD.try_on(it))
		b.row.add_child(t)
	var bt := Ui.button("Buy", func() -> void: Game.buy(shop, it.id), 62, 30)
	bt.disabled = not can
	b.row.add_child(bt)
	b.mouse_entered.connect(func() -> void: UITip.show_item(b, it, "", true))
	b.mouse_exited.connect(func() -> void: UITip.hide_for(b))
	return b


func _sell_junk() -> void:
	for s in InventoryWindow.stacks("junk"):
		for e in Game.bag().filter(func(x: Dictionary) -> bool: return x.id == s.item.id):
			Game.sell(e.uid)
