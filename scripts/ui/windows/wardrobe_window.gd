class_name WardrobeWindow
extends GameWindow
## Wardrobe (O) and Madame Chroma's boutique in one: pick a rack, click a thing to try it on, wear or buy it.
## Try-ons stack up until they are cleared, so a whole look can be put together before paying for it.

const KINDS := [["outfit", "Outfits"], ["pieces", "Armour looks"], ["hair", "Hairstyles"], ["haircolor", "Hair colour"], ["eyes", "Eye colour"], ["head", "Headwear"], ["back", "Back"], ["aura", "Auras"], ["weapon", "Weapon looks"], ["dye", "Dyes"], ["pet", "Companions"], ["mount", "Mounts"], ["title", "Titles"]]
const FACE_KINDS := ["hair", "haircolor", "eyes", "head"]

var shop := false
var _kind := "outfit"
var _sel := ""
var _try := {} ## kind -> id
var _try_parts := {} ## slot -> model
var _racks: VBoxContainer
var _grid: GridContainer
var _scroll: ScrollContainer
var _doll: ModelView
var _purse: HBoxContainer
var _gold: Label
var _dust: Label
var _name: Label
var _desc: Label
var _act: Button
var _clear: Button
var _hide: Check
var _fountain: Button
var _count: Label
var _rack_head: Ui.Head
var _view_sig := ""
var _was_face := false


func _init() -> void:
	super("wardrobe", "Wardrobe", Vector2(1040, 0), Vector2(0.45, 0.34))


func build() -> void:
	_gold = Ui.label("0", 19, Ui.COIN, 400, true)
	_dust = Ui.label("0", 19, Ui.DUST, 400, true)
	for c: Control in [_dust, Icons.rect("stardust", 20), Ui.gap(4), _gold, Icons.rect("gold", 22), Ui.gap(4)]:
		head_right.add_child(c)
	var row := Ui.hbox(14)
	body.add_child(row)
	_racks = Ui.vbox(2)
	_racks.custom_minimum_size.x = 190
	row.add_child(_racks)
	var mid := Ui.vbox(8)
	mid.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(mid)
	_rack_head = Ui.section("Outfits")
	mid.add_child(_rack_head)
	_grid = GridContainer.new()
	_grid.columns = 6
	_grid.add_theme_constant_override("h_separation", 7)
	_grid.add_theme_constant_override("v_separation", 7)
	_scroll = Ui.scroll(_grid)
	_scroll.custom_minimum_size = Vector2(462, 452)
	mid.add_child(_scroll)
	var foot := Ui.hbox(10)
	mid.add_child(foot)
	_hide = Check.new("Hide headgear", func(on: bool) -> void: Game.cos_hide_head(on))
	foot.add_child(_hide)
	_fountain = Ui.button("Fortune Fountain", func() -> void: close(); Game.open_boutique.emit("fountain"))
	foot.add_child(_fountain)
	foot.add_child(Ui.spacer())
	_count = Ui.label("", Ui.S_SMALL, Ui.MUTED)
	foot.add_child(_count)
	var right := Ui.vbox(8)
	row.add_child(right)
	var well := Ui.panel("well", 2, 2)
	_doll = ModelView.new(Vector2(296, 400))
	well.add_child(_doll)
	right.add_child(well)
	_name = Ui.wrap(Ui.label("", 18, Ui.IVORY, 500), 290)
	right.add_child(_name)
	_desc = Ui.wrap(Ui.label("", Ui.S_SMALL, Ui.MUTED), 290)
	_desc.custom_minimum_size.y = 42
	right.add_child(_desc)
	var b := Ui.hbox(8)
	right.add_child(b)
	_act = Ui.button("Wear", _action, 0, 38)
	_act.size_flags_horizontal = SIZE_EXPAND_FILL
	b.add_child(_act)
	_clear = Ui.button("Reset", _reset_try, 78, 38)
	b.add_child(_clear)


func set_shop(on: bool) -> void:
	shop = on
	_try.clear()
	_try_parts.clear()
	_sel = ""
	_view_sig = ""
	if shop and _kind in ["pieces", "weapon", "title"]:
		_kind = "outfit"
	title = "Chroma's Boutique" if on else "Wardrobe"


func _reset_try() -> void:
	_try.clear()
	_try_parts.clear()
	_sel = ""
	refresh()


func _entries(kind: String) -> Array:
	var out := []
	if kind == "pieces":
		for i: String in Game.char.cos.owned:
			if i.begins_with("look_"):
				var m := i.trim_prefix("look_")
				if DB.ITEMS.has(m):
					out.append({"id": i, "name": DB.ITEMS[m].name, "icon": DB.ITEMS[m].icon, "rarity": 0, "kind": "pieces", "desc": "Change how one piece looks. Your stats stay as they are.", "slot": DB.ITEMS[m].slot, "model": m, "currency": "none"})
		out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return DB.SLOTS.find(a.slot) * 100 + hash(a.model) % 100 < DB.SLOTS.find(b.slot) * 100 + hash(b.model) % 100)
		return out
	for i in DB.COSMETICS:
		var c: Dictionary = DB.COSMETICS[i]
		if c.kind != kind or shop and c.currency == "none" or kind == "weapon" and not Game.char.cls in c.classes:
			continue
		out.append(c)
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var x: bool = Game.cos_owned(a.id)
		var y: bool = Game.cos_owned(b.id)
		if x != y:
			return y if shop else x
		return int(a.rarity) < int(b.rarity) if a.rarity != b.rarity else String(a.id) < String(b.id))
	return out


## False while the 3D model of an entry is not in the project: such things are shown, never sold or put on.
static func in_stock(e: Dictionary) -> bool:
	var m := String(e.get("model", ""))
	match String(e.get("kind", "")):
		"outfit", "pieces":
			return ResourceLoader.exists("res://assets/models/gear/%s_m.glb" % (m if e.kind == "pieces" else m + "_body"))
		"head", "back":
			return m == "" or ResourceLoader.exists("res://assets/models/cosmetics/%s.glb" % m)
		"weapon":
			return ResourceLoader.exists("res://assets/models/weapons/%s.glb" % m)
		"pet", "mount":
			return ResourceLoader.exists("res://assets/models/%ss/%s.glb" % [e.kind, m])
	return true


func _worn(e: Dictionary) -> bool:
	if e.kind == "pieces":
		return Game.char.cos.outfit_parts.get(e.slot, "") == e.model
	return Game.char.cos.worn.get(e.kind, "") == e.id


func _entry(i: String) -> Dictionary:
	if i == "":
		return {}
	if DB.COSMETICS.has(i):
		return DB.COSMETICS[i]
	for e in _entries("pieces"):
		if e.id == i:
			return e
	return {}


func _set_kind(k: String) -> void:
	_kind = k
	_sel = ""
	_scroll.scroll_vertical = 0
	refresh()


func refresh() -> void:
	if Game.char.is_empty() or not Game.char.has("cos"):
		return
	_gold.text = Ui.num(Game.char.gold)
	_dust.text = Ui.num(Game.char.stardust)
	_hide.put(bool(Game.char.cos.hide_head))
	_hide.visible = not shop
	_fountain.visible = shop
	Ui.clear(_racks)
	for k: Array in KINDS:
		if shop and k[0] in ["pieces", "weapon", "title"]:
			continue
		var es := _entries(k[0])
		var r := RowPick.new(k[0] == _kind, _set_kind.bind(k[0]), Vector2(10, 4))
		r.row.add_child(Ui.ellipsis(Ui.label(k[1], Ui.S_BODY, Ui.GOLD if k[0] == _kind else Ui.IVORY, 500 if k[0] == _kind else 400)))
		r.row.add_child(Ui.label("%d/%d" % [es.filter(func(e: Dictionary) -> bool: return Game.cos_owned(e.id)).size(), es.size()], Ui.S_TINY, Ui.MUTED))
		_racks.add_child(r)
		if k[0] == _kind:
			_rack_head.put(k[1])
	var keep := _scroll.scroll_vertical
	Ui.clear(_grid)
	var list := _entries(_kind)
	for e: Dictionary in list:
		_grid.add_child(LookCard.new(e, Game.cos_owned(e.id), _worn(e), e.id == _sel, _select, _double))
	if list.is_empty():
		_grid.add_child(Ui.wrap(Ui.label("Every armour piece you find teaches you its look. None yet." if _kind == "pieces" else "Nothing here for this class.", Ui.S_BODY, Ui.MUTED), 420))
	_grid.columns = 6 if not list.is_empty() else 1
	_scroll.set_deferred("scroll_vertical", keep)
	var total := 0
	for i in DB.COSMETICS:
		if Game.cos_owned(i):
			total += 1
	_count.text = "Collection %d / %d" % [total, DB.COSMETICS.size()]
	_detail()
	_preview()


func _select(i: String) -> void:
	var e := _entry(i)
	_sel = i
	if not in_stock(e):
		_try.erase(e.kind)
	elif e.kind == "pieces":
		_try_parts[e.slot] = e.model
		_try.outfit = "" # a whole outfit would cover the piece
	else:
		_try[e.kind] = i
		if e.kind == "outfit":
			_try_parts.clear()
	refresh()


func _double(i: String) -> void:
	_select(i)
	if Game.cos_owned(i):
		_action()


func _detail() -> void:
	var e := _entry(_sel)
	_clear.disabled = _try.is_empty() and _try_parts.is_empty()
	if e.is_empty():
		_name.text = "Pick something to try on"
		_name.add_theme_color_override("font_color", Ui.MUTED)
		_desc.text = "Trying on is free."
		_act.text = "Buy" if shop else "Wear"
		_act.disabled = true
		return
	_name.text = e.name
	_name.add_theme_color_override("font_color", Ui.RARITY[clampi(int(e.rarity), 0, 3)])
	var own: bool = Game.cos_owned(e.id)
	_desc.text = String(e.desc) + (("\n" if String(e.desc) != "" else "") + String(e.source) if not own and e.currency == "none" else "")
	if not in_stock(e) and not _worn(e):
		_act.text = "Not in stock yet"
		_act.disabled = true
	elif own:
		_act.text = "Take off" if _worn(e) else "Wear"
		_act.disabled = false
	elif e.currency == "none":
		_act.text = "Not found yet"
		_act.disabled = true
	else:
		_act.text = "Buy for %s %s" % [Ui.num(e.price), "gold" if e.currency == "gold" else "Stardust"]
		_act.disabled = int(Game.char[e.currency]) < int(e.price)


func _action() -> void:
	var e := _entry(_sel)
	if e.is_empty() or not in_stock(e) and not _worn(e):
		return
	if Game.cos_owned(e.id):
		if _worn(e):
			Game.cos_remove(e.slot if e.kind == "pieces" else e.kind)
			_try.erase(e.kind)
		else:
			if e.kind == "pieces" and Game.char.cos.worn.has("outfit"):
				Game.cos_remove("outfit")
			Game.cos_wear(e.id)
	elif Game.cos_buy(e.id):
		Game.cos_wear(e.id)
	refresh()


func _preview() -> void:
	var a: Dictionary = Game.cos_try(_try.duplicate())
	if _kind in ["hair", "haircolor", "eyes"]: # nothing may cover what is being chosen
		a.equipment.erase("head")
	for s in _try_parts:
		a.equipment[s] = DB.ITEMS[_try_parts[s]].duplicate()
	var sig := str(a.look, a.equipment.values().map(func(i: Dictionary) -> String: return str(i.get("model", ""), i.get("dye", ""))), a.cosmetics, _kind, _try.get("pet", ""), _try.get("mount", ""), Game.char.cos.worn.get("pet", ""), Game.char.cos.worn.get("mount", ""))
	if sig == _view_sig:
		return
	_view_sig = sig
	_doll.show_look(a)
	if _kind in ["pet", "mount"]:
		var i: String = _try.get(_kind, Game.char.cos.worn.get(_kind, ""))
		if i != "":
			_doll.show_prop("res://assets/models/%ss/%s.glb" % [_kind, DB.COSMETICS[i].model])
	if _kind in FACE_KINDS:
		_doll.set_zoom(2.6)
	elif _was_face:
		_doll.set_zoom(1.0)
	_was_face = _kind in FACE_KINDS
	if _kind == "back":
		_doll.set_yaw(PI + 0.5)
	elif absf(wrapf(_doll.yaw(), -PI, PI)) > 2.0:
		_doll.set_yaw(0.32)


## One look: icon in its frame, name on hover, owned and price underneath.
class LookCard extends Control:
	var e := {}
	var _own := false
	var _worn := false
	var _sel := false
	var _h := false
	var _cb: Callable
	var _cb2: Callable

	func _init(d: Dictionary, own: bool, worn: bool, sel: bool, cb: Callable, cb2: Callable) -> void:
		e = d
		_own = own
		_worn = worn
		_sel = sel
		_cb = cb
		_cb2 = cb2
		custom_minimum_size = Vector2(68, 90)
		mouse_filter = MOUSE_FILTER_PASS
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void:
			_h = true
			queue_redraw()
			UITip.show_text(self, e.name, ("Worn" if _worn else ("Owned" if _own else ("" if String(e.get("currency", "none")) != "none" else String(e.get("source", "")))))))
		mouse_exited.connect(func() -> void: _h = false; queue_redraw(); UITip.hide_for(self))

	func _gui_input(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			Ui.sfx("ui_click")
			(_cb2 if ev.double_click else _cb).call_deferred(e.id)

	func _draw() -> void:
		var r := Rect2(1, 1, 66, 66)
		var col: Color = Ui.RARITY[clampi(int(e.get("rarity", 0)), 0, 3)]
		draw_rect(r.grow(-2), Color(0.04, 0.045, 0.05))
		if int(e.get("rarity", 0)) > 0:
			draw_texture_rect(Ui.tex("soft"), r.grow(8), false, Color(col, 0.5))
		Icons.draw(self, String(e.get("icon", "")), r.grow(-1.5), Color.WHITE if _own or String(e.get("currency", "none")) != "none" else Color(0.45, 0.46, 0.5))
		Ui.patch(self, "slot_hover" if _h else "slot_over", r)
		if int(e.get("rarity", 0)) > 0:
			Ui.patch(self, "slot_rim", r, Color(col, 0.85))
		if _sel:
			Ui.patch(self, "slot_rim", r.grow(2), Ui.GOLD)
		var c := Vector2(34, 84)
		if _worn:
			Ui.text(self, c, "Worn", 13, Ui.GOLD, 500, 0)
		elif not WardrobeWindow.in_stock(e):
			Ui.text(self, c, "Soon", 13, Ui.FAINT, 400, 0)
		elif _own:
			Ui.text(self, c, "Owned", 13, Ui.GOOD, 400, 0)
		elif String(e.get("currency", "none")) != "none":
			var s := Ui.num(e.price)
			var w := Ui.width(s, 15, 400, true)
			var can := int(Game.char.get(e.currency, 0)) >= int(e.price)
			Ui.text(self, c + Vector2(-9 - w * 0.5, 1), s, 15, (Ui.COIN if e.currency == "gold" else Ui.DUST) if can else Ui.BAD, 400, -1, true)
			Icons.draw(self, e.currency, Rect2(c.x - 6 + w * 0.5, 71, 15, 15))
		else:
			Icons.draw(self, "glyph_lock", Rect2(27, 71, 14, 14), Ui.FAINT)
