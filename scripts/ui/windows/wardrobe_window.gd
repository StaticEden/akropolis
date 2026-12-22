class_name WardrobeWindow
extends GameWindow
## Wardrobe (O) and Madame Chroma's boutique in one: pick a tab, click a card to try it on, wear or buy it.
## Try-ons stack up until they are cleared, so a whole look can be put together before paying for it.

const KINDS := [["outfit", "Outfits"], ["pieces", "Pieces"], ["hair", "Hair"], ["haircolor", "Hair colour"], ["eyes", "Eyes"], ["head", "Head"], ["back", "Back"], ["aura", "Aura"], ["weapon", "Weapon"], ["dye", "Dyes"], ["pet", "Pets"], ["mount", "Mounts"], ["title", "Titles"]]
const FACE_KINDS := ["hair", "haircolor", "eyes", "head"]

var shop := false
var _kind := "outfit"
var _sel := ""
var _try := {} ## kind -> id
var _try_parts := {} ## slot -> model
var _tabs: VBoxContainer
var _grid: HFlowContainer
var _scroll: ScrollContainer
var _plate: BurstPlate
var _tag: BurstPlate.Tag
var _gold: Label
var _dust: Label
var _name: Label
var _desc: Label
var _act: Button
var _clear: Button
var _hide: CheckSlab
var _fountain: Button
var _count: Label
var _view_sig := ""
var _was_face := false


func _init() -> void:
	super("wardrobe", "Wardrobe", Vector2(1500, 820))


func build() -> void:
	var p := UIStyle.hbox(8)
	p.add_child(Icons.rect("gold", 28))
	_gold = UIStyle.label("0", UIStyle.S_LEAD, UIStyle.GOLD, 800)
	p.add_child(_gold)
	var gap := Control.new()
	gap.custom_minimum_size.x = 10
	p.add_child(gap)
	p.add_child(Icons.rect("stardust", 28))
	_dust = UIStyle.label("0", UIStyle.S_LEAD, UIStyle.STARDUST, 800)
	p.add_child(_dust)
	head_right.add_child(p)
	var row := UIStyle.hbox(18)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	_tabs = UIStyle.vbox(5)
	_tabs.custom_minimum_size.x = 204
	row.add_child(_tabs)
	var mid := UIStyle.vbox(10)
	mid.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(mid)
	var well := UIStyle.panel("well")
	well.size_flags_vertical = SIZE_EXPAND_FILL
	mid.add_child(well)
	_grid = HFlowContainer.new()
	_grid.add_theme_constant_override("h_separation", 9)
	_grid.add_theme_constant_override("v_separation", 9)
	_scroll = UIStyle.scroll(_grid)
	_scroll.custom_minimum_size = Vector2(752, 540)
	well.add_child(_scroll)
	var foot := UIStyle.hbox(12)
	mid.add_child(foot)
	_hide = CheckSlab.new("Hide headgear", func(on: bool) -> void: Game.cos_hide_head(on))
	foot.add_child(_hide)
	_fountain = UIStyle.button("Fortune Fountain", func() -> void: close(); Game.open_boutique.emit("fountain"))
	foot.add_child(_fountain)
	foot.add_child(UIStyle.spacer())
	_count = UIStyle.label("", UIStyle.S_BODY, UIStyle.MUTED, 700)
	foot.add_child(_count)
	var right := UIStyle.vbox(8)
	right.custom_minimum_size.x = 430
	row.add_child(right)
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(430, 510)
	holder.size_flags_vertical = SIZE_EXPAND_FILL
	holder.mouse_filter = MOUSE_FILTER_IGNORE
	right.add_child(holder)
	_plate = BurstPlate.new(Vector2(420, 500), 38)
	_plate.set_anchors_preset(PRESET_FULL_RECT)
	holder.add_child(_plate)
	_tag = BurstPlate.Tag.new()
	_tag.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	_tag.offset_top = -46
	holder.add_child(_tag)
	_name = UIStyle.ellipsis(UIStyle.label("", 28, UIStyle.PAPER, 800, true))
	right.add_child(_name)
	_desc = UIStyle.wrap(UIStyle.label("", UIStyle.S_SMALL, UIStyle.MUTED, 500), 420)
	_desc.custom_minimum_size.y = 50
	right.add_child(_desc)
	var b := UIStyle.hbox(8)
	right.add_child(b)
	_act = UIStyle.button("Wear", _action)
	_act.custom_minimum_size.y = 56
	_act.size_flags_horizontal = SIZE_EXPAND_FILL
	_act.add_theme_font_size_override("font_size", 21)
	b.add_child(_act)
	_clear = UIStyle.button("Reset", _reset_try)
	_clear.custom_minimum_size.y = 56
	b.add_child(_clear)


func set_shop(on: bool) -> void:
	shop = on
	_try.clear()
	_try_parts.clear()
	_sel = ""
	_view_sig = ""
	if shop and _kind in ["pieces", "weapon", "title"]:
		_kind = "outfit"
	if _title:
		_title.text = "Chroma's Boutique" if on else "Wardrobe"


func _reset_try() -> void:
	_try.clear()
	_try_parts.clear()
	_sel = ""
	refresh()


func _entries(kind: String) -> Array:
	var out := []
	if kind == "pieces":
		for id: String in Game.char.cos.owned:
			if id.begins_with("look_"):
				var m := id.trim_prefix("look_")
				if DB.ITEMS.has(m):
					out.append({"id": id, "name": DB.ITEMS[m].name, "icon": DB.ITEMS[m].icon, "rarity": 0, "kind": "pieces", "desc": "Change how one piece looks. Your stats stay as they are.", "slot": DB.ITEMS[m].slot, "model": m, "currency": "none"})
		out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return DB.SLOTS.find(a.slot) * 100 + hash(a.model) % 100 < DB.SLOTS.find(b.slot) * 100 + hash(b.model) % 100)
		return out
	for id in DB.COSMETICS:
		var c: Dictionary = DB.COSMETICS[id]
		if c.kind != kind or shop and c.currency == "none":
			continue
		if kind == "weapon" and not Game.char.cls in c.classes:
			continue
		out.append(c)
	var own := func(c: Dictionary) -> int: return 1 if Game.cos_owned(c.id) else 0
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var x: int = own.call(a)
		var y: int = own.call(b)
		if x != y:
			return x < y if shop else x > y
		return int(a.rarity) < int(b.rarity) if a.rarity != b.rarity else String(a.id) < String(b.id))
	return out


## False while the 3D model of an entry is not in the project: such things are shown, never sold or put on.
static func in_stock(e: Dictionary) -> bool:
	var m := String(e.get("model", ""))
	match String(e.get("kind", "")):
		"outfit", "pieces":
			var id := m if e.kind == "pieces" else m + "_body"
			return ResourceLoader.exists("res://assets/models/gear/%s.glb" % id)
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


func _entry(id: String) -> Dictionary:
	if id == "":
		return {}
	if DB.COSMETICS.has(id):
		return DB.COSMETICS[id]
	for e in _entries("pieces"):
		if e.id == id:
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
	_gold.text = UIStyle.num(Game.char.gold)
	_dust.text = UIStyle.num(Game.char.stardust)
	_hide.set_on(bool(Game.char.cos.hide_head))
	_hide.visible = not shop
	_fountain.visible = shop
	UIStyle.clear(_tabs)
	for k: Array in KINDS:
		if shop and k[0] in ["pieces", "weapon", "title"]:
			continue
		var es := _entries(k[0])
		var n := es.filter(func(e: Dictionary) -> bool: return Game.cos_owned(e.id)).size()
		_tabs.add_child(TabSlab.new("tab_" + String(k[0]), k[1], n, es.size(), k[0] == _kind, _set_kind.bind(k[0])))
	var keep := _scroll.scroll_vertical
	UIStyle.clear(_grid)
	var list := _entries(_kind)
	for e: Dictionary in list:
		_grid.add_child(CosCard.new(e.id, e, Game.cos_owned(e.id), _worn(e), e.id == _sel, _select, _double))
	if list.is_empty():
		_grid.add_child(UIStyle.wrap(UIStyle.label("Every armour piece you find teaches you its look. None yet." if _kind == "pieces" else "Nothing here for this class.", UIStyle.S_BODY, UIStyle.MUTED), 640))
	_scroll.set_deferred("scroll_vertical", keep)
	var total := 0
	for id in DB.COSMETICS:
		if Game.cos_owned(id):
			total += 1
	_count.text = "Collection  %d / %d" % [total, DB.COSMETICS.size()]
	_detail()
	_preview()


func _select(id: String) -> void:
	var e := _entry(id)
	_sel = id
	if not in_stock(e):
		_try.erase(e.kind)
	elif e.kind == "pieces":
		_try_parts[e.slot] = e.model
		_try.outfit = "" # a whole outfit would cover the piece
	else:
		_try[e.kind] = id
		if e.kind == "outfit":
			_try_parts.clear()
	refresh()


func _double(id: String) -> void:
	_select(id)
	if Game.cos_owned(id):
		_action()


func _detail() -> void:
	var e := _entry(_sel)
	_clear.disabled = _try.is_empty() and _try_parts.is_empty()
	if e.is_empty():
		_name.text = "Pick something to try on"
		_name.add_theme_color_override("font_color", UIStyle.MUTED)
		_desc.text = "Trying on is free. Drag the figure to turn it, wheel to zoom."
		_act.text = "Buy" if shop else "Wear"
		_act.disabled = true
		return
	_name.text = e.name
	_name.add_theme_color_override("font_color", CosCard.rarity(int(e.rarity)).lightened(0.15))
	var own: bool = Game.cos_owned(e.id)
	var bits := []
	if e.kind != "pieces":
		bits.append(DB.RARITY_NAMES[int(e.rarity)])
	if not own and e.currency == "none":
		bits.append(String(e.source))
	_desc.text = String(e.desc) + ("\n" if String(e.desc) != "" and not bits.is_empty() else "") + ". ".join(PackedStringArray(bits))
	if not in_stock(e) and not _worn(e):
		_act.text = "Still being sewn" if e.kind in ["outfit", "pieces"] else "Not in stock yet"
		_act.disabled = true
	elif own:
		_act.text = "Take off" if _worn(e) else "Wear"
		_act.disabled = false
	elif e.currency == "none":
		_act.text = "Not found yet"
		_act.disabled = true
	else:
		var can: bool = int(Game.char[e.currency]) >= int(e.price)
		_act.text = "Buy for %s %s" % [UIStyle.num(e.price), "gold" if e.currency == "gold" else "Stardust"]
		_act.disabled = not can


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
			_plate.view.face("happy")
			_plate.color = CosCard.rarity(int(e.rarity))
	elif Game.cos_buy(e.id):
		Game.cos_wear(e.id)
		_plate.view.face("happy")
		_plate.color = CosCard.rarity(int(e.rarity))
	refresh()


func _preview() -> void:
	var over := _try.duplicate()
	var a: Dictionary = Game.cos_try(over)
	if _kind in ["hair", "haircolor", "eyes"]: # nothing may cover what is being chosen
		var hd: Dictionary = a.equipment.get("head", {})
		if not bool(hd.get("keep_hair", true)) or _kind == "eyes":
			a.equipment.erase("head")
	for s in _try_parts:
		a.equipment[s] = DB.ITEMS[_try_parts[s]].duplicate()
	var sig := str(a.look, a.equipment.keys(), a.equipment.values().map(func(i: Dictionary) -> String: return str(i.get("model", ""), i.get("dye", ""))), a.cosmetics, _kind, _try.get("pet", ""), _try.get("mount", ""), Game.char.cos.worn.get("pet", ""), Game.char.cos.worn.get("mount", ""))
	if sig == _view_sig:
		return
	_view_sig = sig
	var v := _plate.view
	v.clear_prop()
	var had := v.model != null
	v.show_look(a)
	_plate.color = _color(_entry(_sel))
	if not had:
		v.set_yaw(0.3, true)
	var ti: String = _try.get("title", Game.char.cos.worn.get("title", ""))
	_tag.put(String(DB.COSMETICS.get(ti, {}).get("name", "")) if _kind == "title" else "", UIStyle.CORAL)
	if _kind in ["pet", "mount"]:
		var id: String = _try.get(_kind, Game.char.cos.worn.get(_kind, ""))
		if id != "":
			var m: String = DB.COSMETICS[id].model
			v.show_prop("res://assets/models/%ss/%s.glb" % [_kind, m])
	_plate.pose("cast_loop" if _kind == "weapon" else "idle")
	if _kind in FACE_KINDS:
		v.set_zoom(2.35)
	elif _was_face:
		v.set_zoom(1.0)
	_was_face = _kind in FACE_KINDS
	if _kind == "back":
		v.set_yaw(PI + 0.5)
	elif absf(wrapf(v._yaw, -PI, PI)) > 2.0:
		v.set_yaw(0.3)


func _color(e: Dictionary) -> Color:
	if e.is_empty():
		return DB.CLASSES[Game.char.cls].color
	if e.has("color") and e.kind != "eyes":
		var c := Color(String(e.color))
		return Color.from_hsv(c.h, clampf(c.s, 0.25, 0.8), clampf(c.v, 0.55, 0.95))
	return CosCard.rarity(int(e.rarity)).lerp(UIStyle.PINK, 0.35)


## Side tab with icon, name and owned count.
class TabSlab extends Control:
	var _i := ""
	var _t := ""
	var _n := 0
	var _m := 0
	var _on := false
	var _h := false
	var _cb: Callable

	func _init(icon: String, t: String, n: int, m: int, on: bool, cb: Callable) -> void:
		_i = icon
		_t = t
		_n = n
		_m = m
		_on = on
		_cb = cb
		custom_minimum_size = Vector2(204, 46)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; UIStyle.sfx("ui_hover"); queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			UIStyle.sfx("ui_click")
			_cb.call_deferred()

	func _draw() -> void:
		var o := 8.0 if _on else (4.0 if _h else 0.0)
		var p := LacquerBox.slab(Rect2(o, 2, size.x - 10, size.y - 4), 10)
		draw_polyline(LacquerBox.closed(p), UIStyle.INK, 6.0, true)
		draw_colored_polygon(p, Color("ffd666") if _on else (Color("4d40a0") if _h else Color("2b2260")))
		draw_colored_polygon(LacquerBox.below(p, size.y * 0.62), Color("ffbb42") if _on else (Color("3d3188") if _h else Color("221a50")))
		draw_polyline(LacquerBox.closed(p), UIStyle.PAPER if _on else Color("7f70c4"), 2.0, true)
		Icons.draw(self, _i, Rect2(o + 14, 7, 33, 33))
		var f := UIStyle.font(700, true)
		draw_string(f, Vector2(o + 55, 31), _t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, UIStyle.INK if _on else UIStyle.PAPER)
		var g := UIStyle.font(700)
		var s := "%d/%d" % [_n, _m]
		var w := g.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		draw_string(g, Vector2(size.x - 18 - w, 30), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(UIStyle.INK, 0.75) if _on else UIStyle.FAINT)


class CheckSlab extends Control:
	var _t := ""
	var _on := false
	var _h := false
	var _cb: Callable

	func _init(t: String, cb: Callable) -> void:
		_t = t
		_cb = cb
		custom_minimum_size = Vector2(UIStyle.font(700, true).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 64, 42)
		mouse_entered.connect(func() -> void: _h = true; queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func set_on(v: bool) -> void:
		_on = v
		queue_redraw()

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			UIStyle.sfx("ui_click")
			_on = not _on
			queue_redraw()
			_cb.call(_on)

	func _draw() -> void:
		var r := LacquerBox.slab(Rect2(2, 7, 36, 28), 8)
		draw_polyline(LacquerBox.closed(r), UIStyle.INK, 6.0, true)
		draw_colored_polygon(r, UIStyle.CORAL if _on else Color("201848"))
		draw_polyline(LacquerBox.closed(r), UIStyle.BRONZE_HI if _h else UIStyle.PAPER, 2.0, true)
		if _on:
			draw_polyline(PackedVector2Array([Vector2(12, 21), Vector2(18, 28), Vector2(30, 13)]), UIStyle.PAPER, 4.0, true)
		draw_string(UIStyle.font(700, true), Vector2(48, 28), _t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, UIStyle.PAPER)
