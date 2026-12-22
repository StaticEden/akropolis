class_name FittingWindow
extends GameWindow
## Fitting room: anything in the game on the live figure, free of charge. Left the figure, right the racks and the dye pots.

const RACK := {"back": "back", "face": "head"} ## doll slot -> cosmetic kind
const NAMES := {"weapon": "Weapons", "head": "Headgear", "body": "Body", "hands": "Hands", "legs": "Legs", "feet": "Feet", "back": "On the back", "face": "Face and hair wear", "outfit": "Whole outfits"}

var _doll: Doll
var _items := {} ## slot -> item dictionary worn for the try-on
var _over := {} ## cosmetic kind -> id
var _dye := {} ## slot -> Color
var _slot := "body"
var _base := {} ## a look to start from (inspect: "try on this look"), else your own
var _rack_head: Ui.Head
var _grid: GridContainer
var _pots: HFlowContainer
var _note: Label
var _keep: Button
var _all: Check


func _init() -> void:
	super("fitting", "Fitting Room", Vector2(690, 0), Vector2(0.3, 0.38))


func build() -> void:
	var row := Ui.hbox(18)
	body.add_child(row)
	var l := Ui.vbox(8)
	row.add_child(l)
	_doll = Doll.new(Vector2(250, 400), 46)
	_doll.slot_clicked.connect(func(s: String, _it: Dictionary) -> void: _slot = s; _rack())
	_doll.slot_used.connect(func(s: String, _it: Dictionary) -> void: _drop(s))
	l.add_child(_doll)
	_note = Ui.label("", Ui.S_SMALL, Ui.MUTED)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_child(_note)
	var r := Ui.vbox(8)
	r.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(r)
	_rack_head = Ui.section("Body")
	r.add_child(_rack_head)
	_grid = GridContainer.new()
	_grid.columns = 5
	_grid.add_theme_constant_override("h_separation", 5)
	_grid.add_theme_constant_override("v_separation", 5)
	var sc := Ui.scroll(_grid)
	sc.custom_minimum_size = Vector2(272, 250)
	r.add_child(sc)
	_all = Check.new("Show every quality", func(_v: bool) -> void: _rack())
	r.add_child(_all)
	r.add_child(Ui.section("Dye"))
	_pots = HFlowContainer.new()
	_pots.add_theme_constant_override("h_separation", 4)
	_pots.add_theme_constant_override("v_separation", 4)
	_pots.custom_minimum_size.x = 272
	r.add_child(_pots)
	var b := Ui.hbox(8)
	r.add_child(Ui.gap(2))
	r.add_child(b)
	b.add_child(Ui.button("Start over", clear, 118))
	_keep = Ui.button("Wear what I own", _wear, 146)
	b.add_child(_keep)
	for id in DB.COSMETICS:
		if DB.COSMETICS[id].kind == "dye":
			var p := Pot.new(Color(DB.COSMETICS[id].color), DB.COSMETICS[id].name, _pour)
			_pots.add_child(p)
	_pots.add_child(Pot.new(Color.TRANSPARENT, "No dye", _pour))


func clear() -> void:
	_items = {}
	_over = {}
	_dye = {}
	_base = {}
	refresh()


## From anywhere: an item, a cosmetic, or a list of items.
func try_on(d: Dictionary) -> void:
	if d.has("kind"):
		_over[d.kind] = d.id
		_slot = {"back": "back", "head": "face", "weapon": "weapon"}.get(d.kind, _slot)
		if d.kind == "outfit":
			for s in ["head", "body", "hands", "legs", "feet"]:
				_items.erase(s)
	elif String(d.get("slot", "")) in DB.SLOTS:
		_items[d.slot] = d
		_over.erase("outfit")
		_slot = d.slot
		Game.log_line.emit("You try on %s." % d.name, "info")
	if visible:
		refresh()
	open()


## A whole appearance, for example of somebody you inspected.
func try_look(a: Dictionary, whose: String) -> void:
	clear()
	for s in a.get("equipment", {}):
		_items[s] = a.equipment[s]
	_base = {"note": "Dressed like %s" % whose}
	if visible:
		refresh()
	open()


func _drop(s: String) -> void:
	_items.erase(s)
	_dye.erase(s)
	if RACK.has(s):
		_over.erase(RACK[s])
	refresh()


func _pour(c: Color) -> void:
	if not _slot in DB.SLOTS or _slot == "weapon":
		return
	if c.a == 0.0:
		_dye.erase(_slot)
	else:
		_dye[_slot] = c
	refresh()


func look() -> Dictionary:
	var a: Dictionary = Game.appearance(_over)
	if not _items.is_empty():
		var hd: Dictionary = _items.get("head", {})
		if not hd.is_empty():
			a.cosmetics.head = "" if not _over.has("head") else a.cosmetics.head
	for s in _items:
		a.equipment[s] = (_items[s] as Dictionary).duplicate()
	for s in _dye:
		if a.equipment.has(s):
			var d: Dictionary = a.equipment[s].duplicate()
			var old: Array = d.get("dye", [Color.WHITE, Color.WHITE])
			d.dye = [_dye[s], old[1] if old.size() > 1 else Color.WHITE]
			a.equipment[s] = d
	return a


func refresh() -> void:
	if Game.char.is_empty():
		return
	var a := look()
	var shown: Dictionary = a.equipment.duplicate()
	for s in RACK:
		var id: String = _over.get(RACK[s], Game.char.cos.worn.get(RACK[s], ""))
		if DB.COSMETICS.has(id):
			shown[s] = _as_item(DB.COSMETICS[id])
	_doll.put(a, shown)
	_note.text = String(_base.get("note", "Nothing here is bought, sold or judged."))
	_keep.disabled = _owned().is_empty()
	_rack()


static func _as_item(c: Dictionary) -> Dictionary:
	return {"id": c.id, "name": c.name, "desc": c.desc, "icon": c.icon, "slot": "look", "rarity": c.rarity, "price": c.price, "stats": {}, "classes": [], "ilvl": 0, "model": c.model, "cosmetic": true}


func _rack() -> void:
	for s in _doll.cells:
		(_doll.cells[s] as ItemCell).on = s == _slot
	_rack_head.put(NAMES[_slot])
	Ui.clear(_grid)
	var l := []
	if RACK.has(_slot):
		for id in DB.COSMETICS:
			if DB.COSMETICS[id].kind == RACK[_slot] and Game.cos_ready(DB.COSMETICS[id]):
				l.append(DB.COSMETICS[id])
	else:
		for id in DB.ITEMS:
			var it: Dictionary = DB.ITEMS[id]
			if it.slot == _slot and (_all.on or it.rarity == 0 or it.slot == "weapon" and not String(id).ends_with("_e")):
				if _slot != "weapon" or Game.char.cls in it.classes or _all.on:
					l.append(it)
	for d: Dictionary in l:
		var c := ItemCell.new(48)
		c.put(_as_item(d) if d.has("kind") else d)
		c.on = _items.get(_slot, {}).get("id", "") == d.id or _over.get(RACK.get(_slot, "-"), "") == d.id
		c.clicked.connect(func(_i: Dictionary) -> void: _pick(d))
		c.activated.connect(func(_i: Dictionary) -> void: _pick(d))
		_grid.add_child(c)
	_all.visible = not RACK.has(_slot)
	for p in _pots.get_children():
		p.modulate.a = 1.0 if _slot in DB.SLOTS and _slot != "weapon" else 0.35
		p.on = _dye.has(_slot) and (p.col as Color).is_equal_approx(_dye.get(_slot, Color.BLACK))
		p.queue_redraw()


func _pick(d: Dictionary) -> void:
	if d.has("kind"):
		if _over.get(d.kind, "") == d.id:
			_over.erase(d.kind)
		else:
			_over[d.kind] = d.id
	elif _items.get(_slot, {}).get("id", "") == d.id:
		_items.erase(_slot)
	else:
		_items[_slot] = d
	refresh()


## Looks you already own among the things on the figure.
func _owned() -> Array:
	var out := []
	for s in _items:
		var k := "look_" + String(_items[s].get("model", ""))
		if Game.cos_owned(k):
			out.append(k)
	for k in _over:
		if Game.cos_owned(_over[k]):
			out.append(_over[k])
	return out


func _wear() -> void:
	var l := _owned()
	if l.any(func(k: String) -> bool: return k.begins_with("look_")) and Game.char.cos.worn.has("outfit"):
		Game.cos_remove("outfit")
	for k: String in l:
		Game.cos_wear(k)
	refresh()


class Pot extends Control:
	var col := Color.WHITE
	var on := false
	var _h := false
	var _cb: Callable

	func _init(c: Color, nm: String, cb: Callable) -> void:
		col = c
		_cb = cb
		custom_minimum_size = Vector2(28, 28)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; queue_redraw(); UITip.show_text(self, nm, ""))
		mouse_exited.connect(func() -> void: _h = false; queue_redraw(); UITip.hide_for(self))

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			_cb.call(col)

	func _draw() -> void:
		var r := Rect2(1, 1, 26, 26)
		draw_rect(r.grow(-1), Color(col, 1.0) if col.a > 0.0 else Color(0.06, 0.07, 0.08))
		if col.a > 0.0:
			draw_texture_rect(Ui.tex("fill"), r.grow(-1), false, Color(1, 1, 1, 0.16))
		else:
			draw_line(r.position + Vector2(5, 5), r.end - Vector2(5, 5), Ui.BAD, 1.5, true)
		Ui.patch(self, "slot_hover" if _h or on else "slot_over", r)
		if on:
			Ui.patch(self, "slot_rim", r.grow(1), Ui.GOLD)
