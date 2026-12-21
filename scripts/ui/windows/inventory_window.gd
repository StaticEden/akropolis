class_name InventoryWindow
extends GameWindow
## Paperdoll with rotating model on the left, bag grid on the right. Right click equips, uses or (shop open) sells.

const COLS := 8
var shop_open := false

var _doll: ModelView
var _slots := {}
var _grid: GridContainer
var _cells: Array[ItemSlot] = []
var _filter := "all"
var _tabs := {}
var _count: Label
var _gold: Label
var _stats: GridContainer
var _hint: Label
var _doll_sig := ""


func _init() -> void:
	super("inventory", "Inventory", Vector2(1130, 700))


func build() -> void:
	var row := UIStyle.hbox(26)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)

	var left := UIStyle.vbox(10)
	row.add_child(left)
	var doll := UIStyle.hbox(8)
	left.add_child(doll)
	var a := UIStyle.vbox(10)
	var b := UIStyle.vbox(10)
	a.alignment = BoxContainer.ALIGNMENT_CENTER
	b.alignment = BoxContainer.ALIGNMENT_CENTER
	doll.add_child(a)
	var well := UIStyle.panel("well")
	(well.get_theme_stylebox("panel") as LacquerBox).set_margins(3, 3)
	_doll = ModelView.new(Vector2(270, 440))
	well.add_child(_doll)
	doll.add_child(well)
	doll.add_child(b)
	for s in ["weapon", "head", "body", "hands", "legs", "feet"]:
		var c := ItemSlot.new(68)
		c.ghost = "slot_" + s
		c.hint = "" if s == "weapon" else "Right-click to take off"
		c.activated.connect(func(it: Dictionary) -> void: Game.unequip(String(it.slot)))
		_slots[s] = c
		(a if s in ["weapon", "head", "body"] else b).add_child(c)
	_stats = GridContainer.new()
	_stats.columns = 4
	_stats.add_theme_constant_override("h_separation", 14)
	_stats.add_theme_constant_override("v_separation", 2)
	left.add_child(_stats)

	var right := UIStyle.vbox(12)
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(right)
	var tabs := UIStyle.hbox(6)
	right.add_child(tabs)
	for t: Array in [["all", "All"], ["gear", "Gear"], ["use", "Supplies"], ["junk", "Curiosities"]]:
		var bt := UIStyle.button(t[1], _set_filter.bind(t[0]))
		bt.toggle_mode = true
		_tabs[t[0]] = bt
		tabs.add_child(bt)
	tabs.add_child(UIStyle.spacer())
	_count = UIStyle.label("", UIStyle.S_BODY, UIStyle.MUTED, 700)
	tabs.add_child(_count)
	var pan := UIStyle.panel("well")
	pan.size_flags_vertical = SIZE_EXPAND_FILL
	right.add_child(pan)
	_grid = GridContainer.new()
	_grid.columns = COLS
	_grid.add_theme_constant_override("h_separation", 6)
	_grid.add_theme_constant_override("v_separation", 6)
	_grid.mouse_filter = MOUSE_FILTER_IGNORE
	pan.add_child(_grid)
	for i in Game.BAG_SIZE:
		var c2 := ItemSlot.new(68)
		c2.activated.connect(_use)
		_cells.append(c2)
		_grid.add_child(c2)
	var foot := UIStyle.hbox(8)
	right.add_child(foot)
	_hint = UIStyle.label("", UIStyle.S_SMALL, UIStyle.MUTED)
	foot.add_child(_hint)
	foot.add_child(UIStyle.spacer())
	foot.add_child(Icons.rect("gold", 26))
	_gold = UIStyle.label("0", UIStyle.S_LEAD, UIStyle.GOLD, 700)
	foot.add_child(_gold)
	_set_filter("all")


func _set_filter(f: String) -> void:
	_filter = f
	for k in _tabs:
		(_tabs[k] as Button).set_pressed_no_signal(k == f)
	if is_node_ready():
		refresh()


func _use(it: Dictionary) -> void:
	if shop_open:
		Game.sell(it.uid)
	elif it.slot == "use":
		Game.use_item(it.uid)
	elif it.slot in DB.SLOTS:
		Game.equip(it.uid)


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
	return 1000 + int(it.rarity) * 100 + int(it.ilvl) + (6 - DB.SLOTS.find(it.slot)) * 0


static func is_upgrade(it: Dictionary) -> bool:
	if not Game.can_equip(it):
		return false
	var cur: Dictionary = Game.item(Game.char.equipment.get(it.slot, -1))
	return cur.is_empty() or int(it.ilvl) > int(cur.ilvl)


static func equipped() -> Dictionary:
	var eq := {}
	for s in Game.char.get("equipment", {}):
		var it: Dictionary = Game.item(Game.char.equipment[s])
		if not it.is_empty():
			eq[s] = it
	return eq


func refresh() -> void:
	if Game.char.is_empty():
		return
	var eq := equipped()
	for s in _slots:
		(_slots[s] as ItemSlot).put(eq.get(s, {}))
	var st := stacks(_filter)
	for i in _cells.size():
		var c := _cells[i]
		if i < st.size():
			var it: Dictionary = st[i].item
			var gear: bool = it.slot in DB.SLOTS
			c.dim = gear and not Game.can_equip(it)
			c.better = is_upgrade(it)
			c.hint = "Right-click to sell" if shop_open else ("Right-click to use" if it.slot == "use" else ("Right-click to equip" if gear and not c.dim else ""))
			c.put(it, st[i].n)
		else:
			c.dim = false
			c.better = false
			c.put({})
	var n: int = Game.bag().size()
	_count.text = "%d / %d" % [n, Game.BAG_SIZE]
	_count.add_theme_color_override("font_color", UIStyle.BAD if n >= Game.BAG_SIZE else UIStyle.MUTED)
	_gold.text = UIStyle.num(Game.char.gold)
	_hint.text = "Right-click to sell" if shop_open else "Right-click to equip or use. Drag the figure to turn it."
	UIStyle.clear(_stats)
	var t: Dictionary = Game.total_stats()
	for k: Array in [["Item level", t.ilvl], ["Max HP", t.max_hp], ["Power", t.power], ["Critical", t.crit], ["Vitality", t.vitality], ["Haste", t.haste]]:
		var l := UIStyle.label(k[0], UIStyle.S_SMALL, UIStyle.MUTED)
		l.custom_minimum_size.x = 92
		_stats.add_child(l)
		var v := UIStyle.label(UIStyle.num(k[1]), UIStyle.S_SMALL, UIStyle.IVORY, 700)
		v.custom_minimum_size.x = 80
		_stats.add_child(v)
	var sig := "%s|%s" % [Game.char.cls, Game.char.equipment]
	if sig != _doll_sig:
		_doll_sig = sig
		if _doll.model == null:
			_doll.show_character(Game.char, eq)
		else:
			_doll.set_items(eq)
