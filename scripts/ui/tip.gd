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
	theme = UIStyle.theme()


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
	_row.position = p.clamp(Vector2(8, 8), (area - s - Vector2(8, 8)).max(Vector2(8, 8))).round()


static func _show(owner_c: Control, panels: Array) -> void:
	if inst == null:
		return
	inst._close()
	inst._owner = owner_c
	inst._row = UIStyle.hbox(8)
	for p in panels:
		(p as Control).size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		(p as Control).mouse_filter = MOUSE_FILTER_IGNORE
		inst._row.add_child(p)
	inst.add_child(inst._row)
	inst._row.modulate.a = 0.0
	inst.create_tween().tween_property(inst._row, "modulate:a", 1.0, 0.09)
	inst._place()


static func _shell(width := 360.0) -> Array:
	var p := UIStyle.panel("tip")
	var v := UIStyle.vbox(6)
	v.custom_minimum_size.x = width
	p.add_child(v)
	return [p, v]


static func _head(v: Control, icon_id: String, title: String, col: Color, sub: String) -> void:
	var h := UIStyle.hbox(12)
	h.add_child(Icons.rect(icon_id, 54))
	var t := UIStyle.vbox(0)
	t.size_flags_horizontal = SIZE_EXPAND_FILL
	t.alignment = BoxContainer.ALIGNMENT_CENTER
	var l := UIStyle.wrap(UIStyle.label(title, UIStyle.S_LEAD, col, 700), 280)
	t.add_child(l)
	if sub != "":
		t.add_child(UIStyle.label(sub, UIStyle.S_SMALL, UIStyle.MUTED))
	h.add_child(t)
	v.add_child(h)


static func _facts(v: Control, facts: Array) -> void:
	if facts.is_empty():
		return
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 20)
	f.add_theme_constant_override("v_separation", 2)
	f.mouse_filter = MOUSE_FILTER_IGNORE
	for x in facts:
		var h := UIStyle.hbox(6)
		h.add_child(UIStyle.label(x[0], UIStyle.S_SMALL, UIStyle.MUTED))
		h.add_child(UIStyle.label(x[1], UIStyle.S_SMALL, UIStyle.IVORY, 700))
		f.add_child(h)
	v.add_child(f)


static func show_text(c: Control, title: String, text: String) -> void:
	var s := _shell(300)
	s[1].add_child(UIStyle.label(title, UIStyle.S_LEAD, UIStyle.BRONZE_HI, 700))
	if text != "":
		s[1].add_child(UIStyle.wrap(UIStyle.label(text), 300))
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
		f.append(["MP", UIStyle.num(a.mp)])
	if int(a.get("combo_potency", 0)) > 0:
		f.append(["Potency", "%d (combo %d)" % [int(a.potency), int(a.combo_potency)]])
	elif int(a.get("potency", 0)) > 0:
		f.append(["Potency", str(int(a.potency))])
	return f


static func show_ability(c: Control, a: Dictionary) -> void:
	var s := _shell(380)
	var lv := int(a.get("level", 1))
	var sub := "Off the global cooldown" if not bool(a.get("gcd", true)) else "Ability"
	_head(s[1], String(a.get("icon", a.get("id", ""))), String(a.get("name", "?")), UIStyle.IVORY, sub)
	s[1].add_child(UIStyle.wrap(UIStyle.label(String(a.get("desc", ""))), 380))
	_facts(s[1], ability_facts(a))
	if lv > int(Game.char.get("level", 1)):
		s[1].add_child(UIStyle.label("Unlocks at level %d" % lv, UIStyle.S_SMALL, UIStyle.BAD, 700))
	_show(c, [s[0]])


static func show_status(c: Control, st: Dictionary) -> void:
	var key := "%s" % st.get("id", "")
	if inst and inst._owner == c and inst._row and inst._row.get_meta("key", "") == key:
		return
	var s := _shell(300)
	var good := bool(st.get("good", true))
	_head(s[1], String(st.get("icon", "")), String(st.get("name", "?")), UIStyle.GOOD if good else UIStyle.BAD, "")
	var lines := status_lines(DB.STATUSES.get(String(st.get("id", "")), {}))
	if not lines.is_empty():
		s[1].add_child(UIStyle.wrap(UIStyle.label("\n".join(lines)), 300))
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
	var s := _shell(340)
	var v: Control = s[1]
	var slot := String(it.get("slot", ""))
	var gear := slot in DB.SLOTS
	if tag != "":
		v.add_child(UIStyle.label(tag, UIStyle.S_SMALL, UIStyle.TEAL, 700))
	var rar: String = DB.RARITY_NAMES[clampi(int(it.get("rarity", 0)), 0, 3)]
	_head(v, String(it.get("icon", "")), String(it.get("name", "?")), item_color(it), ("%s %s" % [rar, String(SLOT_NAMES.get(slot, slot)).to_lower()]) if gear else String(SLOT_NAMES.get(slot, slot)))
	if gear:
		var d := int(it.get("ilvl", 0)) - int(other.get("ilvl", 0))
		var h := UIStyle.hbox(8)
		h.add_child(UIStyle.label("Item level %d" % int(it.get("ilvl", 0)), UIStyle.S_BODY, UIStyle.IVORY, 700))
		if not other.is_empty() and d != 0:
			h.add_child(UIStyle.label("%+d" % d, UIStyle.S_BODY, UIStyle.GOOD if d > 0 else UIStyle.BAD, 700))
		v.add_child(h)
		var g := GridContainer.new()
		g.columns = 3
		g.add_theme_constant_override("h_separation", 16)
		g.add_theme_constant_override("v_separation", 0)
		g.mouse_filter = MOUSE_FILTER_IGNORE
		var a: Dictionary = it.get("stats", {})
		var b: Dictionary = other.get("stats", {})
		for k in STAT_NAMES:
			var x := int(a.get(k, 0))
			var y := int(b.get(k, 0))
			if x == 0 and (y == 0 or other.is_empty()):
				continue
			g.add_child(UIStyle.label(STAT_NAMES[k], UIStyle.S_BODY, UIStyle.MUTED))
			g.add_child(UIStyle.label("+%d" % x, UIStyle.S_BODY, UIStyle.IVORY, 700))
			var df := x - y
			g.add_child(UIStyle.label("" if other.is_empty() or df == 0 else "(%+d)" % df, UIStyle.S_BODY, UIStyle.GOOD if df > 0 else UIStyle.BAD, 700))
		v.add_child(g)
		var cl: Array = it.get("classes", [])
		var mine := cl.is_empty() or String(Game.char.get("cls", "")) in cl
		v.add_child(UIStyle.wrap(UIStyle.label("Any class" if cl.is_empty() else class_names(cl), UIStyle.S_SMALL, UIStyle.MUTED if mine else UIStyle.BAD), 340))
	if String(it.get("desc", "")) != "":
		v.add_child(UIStyle.wrap(UIStyle.label(it.desc, UIStyle.S_BODY, Color("d8c9a6")), 340))
	if price >= 0:
		var h2 := UIStyle.hbox(6)
		h2.add_child(UIStyle.label(price_label, UIStyle.S_SMALL, UIStyle.MUTED))
		h2.add_child(Icons.rect("gold", 20))
		h2.add_child(UIStyle.label(UIStyle.num(price), UIStyle.S_SMALL, UIStyle.GOLD, 700))
		v.add_child(h2)
	if hint != "":
		v.add_child(UIStyle.label(hint, UIStyle.S_SMALL, UIStyle.TEAL))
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
