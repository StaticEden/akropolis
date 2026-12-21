class_name ShopWindow
extends GameWindow

var shop := ""
var _buy: VBoxContainer
var _sell: GridContainer
var _gold: Label
var _junk: Button
var _keep_scroll: ScrollContainer


func _init() -> void:
	super("shop", "Shop", Vector2(1120, 680))


func build() -> void:
	var row := UIStyle.hbox(26)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	var l := UIStyle.vbox(8)
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(l)
	l.add_child(UIStyle.section("For sale"))
	_buy = UIStyle.vbox(6)
	_keep_scroll = UIStyle.scroll(_buy)
	l.add_child(_keep_scroll)
	var r := UIStyle.vbox(8)
	row.add_child(r)
	r.add_child(UIStyle.section("Your bag"))
	var p := UIStyle.panel("well")
	r.add_child(p)
	_sell = GridContainer.new()
	_sell.columns = 6
	_sell.add_theme_constant_override("h_separation", 6)
	_sell.add_theme_constant_override("v_separation", 6)
	var s := UIStyle.scroll(_sell)
	s.custom_minimum_size = Vector2(446, 430)
	p.add_child(s)
	r.add_child(UIStyle.spacer())
	var f := UIStyle.hbox(10)
	_junk = UIStyle.button("Sell curiosities", _sell_junk)
	f.add_child(_junk)
	f.add_child(UIStyle.spacer())
	f.add_child(Icons.rect("gold", 28))
	_gold = UIStyle.label("0", UIStyle.S_HEAD, UIStyle.GOLD, 700)
	f.add_child(_gold)
	r.add_child(f)


func open_shop(id: String) -> void:
	shop = id
	_title.text = DB.SHOPS[id].name
	open()


func refresh() -> void:
	if shop == "":
		return
	UIStyle.clear(_buy)
	var gold := int(Game.char.gold)
	_gold.text = UIStyle.num(gold)
	for id in DB.SHOPS[shop].items:
		var it: Dictionary = DB.ITEMS[id]
		var gear: bool = it.slot in DB.SLOTS
		var ok: bool = not gear or Game.can_equip(it)
		if gear and not ok:
			continue # only stock this class can wear
		_buy.add_child(_offer(it, gold))
	UIStyle.clear(_sell)
	var junk := 0
	var st := InventoryWindow.stacks()
	for i in maxi(36, st.size()):
		var c := ItemSlot.new(66)
		if i < st.size():
			var it2: Dictionary = st[i].item
			c.hint = "Right-click to sell"
			c.dim = it2.slot in DB.SLOTS and not Game.can_equip(it2)
			c.better = InventoryWindow.is_upgrade(it2)
			c.activated.connect(func(x: Dictionary) -> void: Game.sell(x.uid))
			c.put(it2, st[i].n)
			if it2.slot == "junk":
				junk += Game.sell_price(it2) * int(st[i].n)
		_sell.add_child(c)
	_junk.disabled = junk == 0
	_junk.text = "Sell curiosities (%s)" % UIStyle.num(junk) if junk > 0 else "No curiosities to sell"


func _offer(it: Dictionary, gold: int) -> Control:
	var b := RowButton.new(false, Callable())
	b.row.add_child(Icons.rect(it.icon, 52))
	var v := UIStyle.vbox(-3)
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.add_child(UIStyle.ellipsis(UIStyle.label(it.name, UIStyle.S_BODY, UITip.item_color(it), 700)))
	var gear: bool = it.slot in DB.SLOTS
	var up := InventoryWindow.is_upgrade(it)
	var h := UIStyle.hbox(8)
	h.add_child(UIStyle.label("%s, item level %d" % [UITip.SLOT_NAMES[it.slot], it.ilvl] if gear else "You have %d" % Game.count_item(it.id), UIStyle.S_SMALL, UIStyle.MUTED))
	if up:
		h.add_child(UIStyle.label("Upgrade", UIStyle.S_SMALL, UIStyle.GOOD, 700))
	v.add_child(h)
	b.row.add_child(v)
	var can := gold >= int(it.price)
	b.row.add_child(Icons.rect("gold", 22))
	var pl := UIStyle.label(UIStyle.num(it.price), UIStyle.S_BODY, UIStyle.GOLD if can else UIStyle.BAD, 700)
	b.row.add_child(pl)
	var bt := UIStyle.button("Buy", func() -> void: Game.buy(shop, it.id), 84)
	bt.disabled = not can
	b.row.add_child(bt)
	b.mouse_entered.connect(func() -> void: UITip.show_item(b, it, "", true))
	b.mouse_exited.connect(func() -> void: UITip.hide_for(b))
	return b


func _sell_junk() -> void:
	for s in InventoryWindow.stacks("junk"):
		for e in Game.bag().filter(func(x: Dictionary) -> bool: return x.id == s.item.id):
			Game.sell(e.uid)
