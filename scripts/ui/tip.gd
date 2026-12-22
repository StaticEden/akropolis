class_name UITip
extends Control
## Rich tooltips (abilities, items with comparison, statuses). One instance per screen; static calls find it.

static var inst: UITip

var _owner: Control
var _row: HBoxContainer


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	z_index = 100
	set_anchors_preset(PRESET_FULL_RECT)
	theme = Ui.theme()


func _enter_tree() -> void:
	inst = self
	process_mode = PROCESS_MODE_ALWAYS


func _exit_tree() -> void:
	if inst == self:
		inst = null


static func hide_for(c: Control) -> void:
	if inst and inst._owner == c:
		inst._close()


func _close() -> void:
	_owner = null
	if _row:
		_row.queue_free()
		_row = null


func _process(_dt: float) -> void:
	if _row == null:
		return
	if not is_instance_valid(_owner) or not _owner.is_visible_in_tree():
		_close()
		return
	_place()


func _place() -> void:
	var o := _owner.get_global_rect()
	if o.size.x > 260.0: # wide owners (status rows, list rows): follow the pointer
		o = Rect2(get_global_mouse_position() - Vector2(12, 12), Vector2(24, 24))
	var s := _row.get_combined_minimum_size()
	_row.size = s
	var area := get_viewport_rect().size
	var p := Vector2(o.end.x + 10, o.position.y)
	if o.position.y > area.y * 0.7: # bottom HUD: open upwards
		p = Vector2(o.get_center().x - s.x * 0.5, o.position.y - s.y - 12)
	elif p.x + s.x > area.x - 8:
		p.x = o.position.x - s.x - 10
		if _row.get_child_count() > 1 and not _row.has_meta("turned"): # keep the thing itself next to the pointer, the comparison outside
			_row.set_meta("turned", true)
			_row.move_child(_row.get_child(0), -1)
	_row.position = p.clamp(Vector2(8, 8), (area - s - Vector2(8, 8)).max(Vector2(8, 8))).round()


static func _show(owner_c: Control, panels: Array) -> void:
	if inst == null:
		return
	inst._close()
	inst._owner = owner_c
	inst._row = Ui.hbox(6)
	for p in panels:
		(p as Control).size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		(p as Control).mouse_filter = MOUSE_FILTER_IGNORE
		inst._row.add_child(p)
	inst.add_child(inst._row)
	inst._row.modulate.a = 0.0
	inst.create_tween().tween_property(inst._row, "modulate:a", 1.0, 0.09)
	inst._place()


static func _shell(width := 300.0) -> Array:
	var p := Ui.panel("tip", 14, 11)
	var v := Ui.vbox(5)
	v.custom_minimum_size.x = width
	p.add_child(v)
	return [p, v]


static func _head(v: Control, icon_id: String, title: String, col: Color, sub: String, rim := Color.TRANSPARENT, w := 230.0) -> void:
	var h := Ui.hbox(11)
	h.add_child(Framed.new(icon_id, 46, rim))
	var t := Ui.vbox(0)
	t.size_flags_horizontal = SIZE_EXPAND_FILL
	t.alignment = BoxContainer.ALIGNMENT_CENTER
	t.add_child(Ui.wrap(Ui.label(title, 18, col, 500), w))
	if sub != "":
		t.add_child(Ui.label(sub, Ui.S_SMALL, Ui.MUTED))
	h.add_child(t)
	v.add_child(h)


static func _line(v: Control) -> void:
	v.add_child(Line.new())


static func _facts(v: Control, facts: Array) -> void:
	if facts.is_empty():
		return
	_line(v)
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 12)
	g.add_theme_constant_override("v_separation", 1)
	g.mouse_filter = MOUSE_FILTER_IGNORE
	for x in facts:
		g.add_child(Ui.label(x[0], Ui.S_SMALL, Ui.MUTED))
		var l := Ui.label(x[1], Ui.S_SMALL, Ui.IVORY, 500)
		l.custom_minimum_size.x = 64
		g.add_child(l)
	v.add_child(g)


static func show_text(c: Control, title: String, text: String, key := "") -> void:
	var s := _shell(0)
	var h := Ui.hbox(10)
	h.add_child(Ui.label(title, Ui.S_BODY, Ui.IVORY, 500))
	if key != "":
		h.add_child(Ui.label("[%s]" % key, Ui.S_SMALL, Ui.BRONZE_HI))
	s[1].add_child(h)
	if text != "":
		s[1].add_child(Ui.wrap(Ui.label(text, Ui.S_SMALL, Ui.MUTED), 260))
	(s[0] as PanelContainer).add_theme_stylebox_override("panel", Ui.box("tip", 12, 7))
	_show(c, [s[0]])


static func ability_facts(a: Dictionary) -> Array:
	var f := []
	var ct := float(a.get("cast", 0.0))
	f.append(["Cast", "%.1f s" % ct if ct > 0.0 else "Instant"])
	if float(a.get("cd", 0.0)) > 0.0:
		f.append(["Recast", "%d s" % int(a.cd)])
	elif bool(a.get("gcd", true)):
		f.append(["Recast", "%.1f s" % float(a.get("gcd_len", 2.5))])
	if float(a.get("range", 0.0)) > 0.0:
		f.append(["Range", "%d m" % int(ceilf(a.range))])
	if float(a.get("radius", 0.0)) > 0.0:
		f.append(["Radius", "%d m" % int(a.radius)])
	if int(a.get("mp", 0)) > 0:
		f.append(["MP", Ui.num(a.mp)])
	if int(a.get("combo_potency", 0)) > 0:
		f.append(["Potency", "%d (combo %d)" % [int(a.potency), int(a.combo_potency)]])
	elif int(a.get("potency", 0)) > 0:
		f.append(["Potency", str(int(a.potency))])
	return f


static func show_ability(c: Control, a: Dictionary) -> void:
	var s := _shell(320)
	var lv := int(a.get("level", 1))
	var sub := "Ability" if not bool(a.get("gcd", true)) else ("Spell" if float(a.get("cast", 0.0)) > 0.0 else "Weaponskill")
	_head(s[1], String(a.get("icon", a.get("id", ""))), String(a.get("name", "?")), Ui.IVORY, sub)
	s[1].add_child(Ui.wrap(Ui.label(String(a.get("desc", ""))), 320))
	_facts(s[1], ability_facts(a))
	if lv > int(Game.char.get("level", 1)):
		s[1].add_child(Ui.label("Unlocks at level %d" % lv, Ui.S_SMALL, Ui.BAD, 500))
	_show(c, [s[0]])


static func show_status(c: Control, st: Dictionary) -> void:
	var key := "%s" % st.get("id", "")
	if inst and inst._owner == c and inst._row and inst._row.get_meta("key", "") == key:
		return
	var s := _shell(260)
	var good := bool(st.get("good", true))
	_head(s[1], String(st.get("icon", "")), String(st.get("name", "?")), Ui.GOOD if good else Ui.BAD, "")
	var lines := status_lines(DB.STATUSES.get(String(st.get("id", "")), {}))
	if not lines.is_empty():
		s[1].add_child(Ui.wrap(Ui.label("\n".join(lines), Ui.S_SMALL), 260))
	_show(c, [s[0]])
	if inst and inst._row:
		inst._row.set_meta("key", key)


static func status_lines(d: Dictionary) -> Array:
	var out := []
	var pct := func(v: float) -> String: return "%+d%%" % roundi((v - 1.0) * 100.0)
	if d.has("dmg"): out.append("Damage dealt %s" % pct.call(d.dmg))
	if d.has("taken"): out.append("Damage taken %s" % pct.call(d.taken))
	if d.has("speed"): out.append("Movement speed %s" % pct.call(d.speed))
	if d.has("haste"): out.append("Attack speed +%d%%" % roundi(d.haste * 100.0))
	if d.has("hot"): out.append("Restores %s%% HP every second" % String.num(d.hot * 100.0, 1).trim_suffix(".0"))
	if d.has("dot"): out.append("Loses %s%% HP every second" % String.num(d.dot * 100.0, 1).trim_suffix(".0"))
	if d.get("dot_flat", false): out.append("Takes damage every second")
	if d.has("echo"): out.append("Hits echo for %d%%" % roundi(d.echo * 100.0))
	if d.get("invuln", false): out.append("Cannot be hurt")
	if d.get("instant", false): out.append("Spells are instant")
	if d.get("stun", false): out.append("Cannot act")
	if d.has("after"):
		var a: Dictionary = DB.STATUSES.get(d.after[0], {})
		out.append("Followed by: %s" % a.get("name", "?"))
	return out


const STAT_NAMES := {"power": "Power", "vitality": "Vitality", "crit": "Critical", "haste": "Haste"}
const SLOT_NAMES := {"weapon": "Weapon", "head": "Head", "body": "Body", "hands": "Hands", "legs": "Legs", "feet": "Feet", "use": "Consumable", "junk": "Curiosity"}


static func class_names(ids: Array) -> String:
	var n := []
	for c in ids:
		var d: Dictionary = DB.CLASSES.get(c, {})
		n.append(d.get("short", d.get("name", c)))
	return ", ".join(n)


static func item_color(it: Dictionary) -> Color:
	var r := int(it.get("rarity", 0))
	return DB.RARITY_COLORS[clampi(r, 0, DB.RARITY_COLORS.size() - 1)]


static func _item_panel(it: Dictionary, other: Dictionary, tag: String, hint: String, price_label: String, price: int) -> Control:
	var s := _shell(310)
	var v: Control = s[1]
	var slot := String(it.get("slot", ""))
	var gear := slot in DB.SLOTS
	if tag != "":
		v.add_child(Ui.label(tag, Ui.S_TINY, Ui.SKY, 500))
	var rare := int(it.get("rarity", 0))
	_head(v, String(it.get("icon", "")), String(it.get("name", "?")), item_color(it), String(SLOT_NAMES.get(slot, slot)), item_color(it) if rare > 0 else Color.TRANSPARENT)
	if gear:
		var d := int(it.get("ilvl", 0)) - int(other.get("ilvl", 0))
		var h := Ui.hbox(8)
		h.add_child(Ui.label("Item level", Ui.S_SMALL, Ui.MUTED))
		h.add_child(Ui.label(str(int(it.get("ilvl", 0))), 22, Ui.IVORY, 400, true))
		if not other.is_empty() and d != 0:
			h.add_child(Ui.label("%+d" % d, Ui.S_SMALL, Ui.GOOD if d > 0 else Ui.BAD, 500))
		h.add_child(Ui.spacer())
		h.add_child(Ui.label(DB.RARITY_NAMES[clampi(rare, 0, 3)], Ui.S_SMALL, item_color(it)))
		v.add_child(h)
		var cl: Array = it.get("classes", [])
		var mine := cl.is_empty() or String(Game.char.get("cls", "")) in cl
		v.add_child(Ui.wrap(Ui.label("All classes" if cl.is_empty() else class_names(cl), Ui.S_SMALL, Ui.GOOD if mine else Ui.BAD), 310))
		_line(v)
		var g := GridContainer.new()
		g.columns = 3
		g.add_theme_constant_override("h_separation", 14)
		g.add_theme_constant_override("v_separation", 0)
		g.mouse_filter = MOUSE_FILTER_IGNORE
		var a: Dictionary = it.get("stats", {})
		var b: Dictionary = other.get("stats", {})
		for k in STAT_NAMES:
			var x := int(a.get(k, 0))
			var y := int(b.get(k, 0))
			if x == 0 and (y == 0 or other.is_empty()):
				continue
			var nm := Ui.label(STAT_NAMES[k], Ui.S_BODY, Ui.MUTED)
			nm.custom_minimum_size.x = 100
			g.add_child(nm)
			g.add_child(Ui.label("+%d" % x, Ui.S_BODY, Ui.IVORY, 500))
			var df := x - y
			g.add_child(Ui.label("" if other.is_empty() or df == 0 else "%+d" % df, Ui.S_BODY, Ui.GOOD if df > 0 else Ui.BAD, 500))
		v.add_child(g)
	if String(it.get("desc", "")) != "":
		_line(v)
		v.add_child(Ui.wrap(Ui.label(it.desc, Ui.S_SMALL, Color("cfc4a4")), 310))
	if price >= 0 or hint != "":
		_line(v)
		var h2 := Ui.hbox(6)
		if price >= 0:
			h2.add_child(Ui.label(price_label, Ui.S_SMALL, Ui.MUTED))
			h2.add_child(Ui.label(Ui.num(price), Ui.S_SMALL, Ui.COIN, 500))
			h2.add_child(Icons.rect("gold", 16))
		h2.add_child(Ui.spacer())
		if hint != "":
			h2.add_child(Ui.label(hint, Ui.S_SMALL, Ui.SKY))
		v.add_child(h2)
	return s[0]


## `buying` shows the shop price instead of the resale value.
static func show_item(c: Control, it: Dictionary, hint := "", buying := false) -> void:
	if it.is_empty():
		return
	var slot := String(it.get("slot", ""))
	var worn := {}
	if slot in DB.SLOTS and Game.char.has("equipment"):
		var u: Variant = Game.char.equipment.get(slot, -1)
		if int(u) != int(it.get("uid", -2)):
			worn = Game.item(u)
	var price := int(it.get("price", 0)) if buying else Game.sell_price(it)
	var panels := [_item_panel(it, worn, "", hint, "Price" if buying else "Sells for", price)]
	if not worn.is_empty():
		panels.append(_item_panel(worn, {}, "Currently worn", "", "", -1))
	_show(c, panels)


## Hairline between the parts of a tooltip.
class Line extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(0, 7)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		Ui.rule(self, Vector2(size.x * 0.5, 3.5), size.x * 0.5, Color(Ui.BRONZE, 0.65))


## Icon in the bevelled slot frame, with a rarity rim.
class Framed extends Control:
	var _i := ""
	var _rim := Color.TRANSPARENT

	func _init(icon: String, px: float, rim := Color.TRANSPARENT) -> void:
		_i = icon
		_rim = rim
		custom_minimum_size = Vector2(px, px)
		size_flags_vertical = SIZE_SHRINK_CENTER
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, custom_minimum_size)
		Icons.draw(self, _i, r.grow(-1.5))
		Ui.patch(self, "slot_over", r)
		if _rim.a > 0.0:
			Ui.patch(self, "slot_rim", r, _rim)
