class_name ClassesWindow
extends GameWindow
## One hero, many careers: roster on the left, the chosen class striking its signature pose, facts and the switch button on the right.

const POSE := {"vagabond": "attack_3", "samurai": "iaijutsu", "crackhead": "twitch_idle", "dancer": "dance_1", "wizard": "cast_loop", "magical": "sparkle_cast", "grill": "shield_bash"}
const FACE := {"vagabond": "neutral", "samurai": "focused", "crackhead": "surprised", "dancer": "happy", "wizard": "smug", "magical": "happy", "grill": "smug"}

var _list: VBoxContainer
var _plate: BurstPlate
var _tag: BurstPlate.Tag
var _info: VBoxContainer
var _go: Button
var _why: Label
var _sel := ""
var _shown := ""


func _init() -> void:
	super("classes", "Classes", Vector2(1480, 780))


func build() -> void:
	var row := UIStyle.hbox(22)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	_list = UIStyle.vbox(7)
	_list.custom_minimum_size.x = 470
	row.add_child(_list)
	var mid := Control.new()
	mid.custom_minimum_size = Vector2(450, 650)
	mid.mouse_filter = MOUSE_FILTER_IGNORE
	row.add_child(mid)
	_plate = BurstPlate.new(Vector2(450, 640))
	_plate.size = Vector2(450, 640)
	mid.add_child(_plate)
	_tag = BurstPlate.Tag.new()
	_tag.position = Vector2(0, 606)
	_tag.size = Vector2(430, 54)
	mid.add_child(_tag)
	var right := UIStyle.vbox(10)
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(right)
	_info = UIStyle.vbox(9)
	_info.size_flags_vertical = SIZE_EXPAND_FILL
	right.add_child(_info)
	_why = UIStyle.wrap(UIStyle.label("", UIStyle.S_SMALL, UIStyle.MUTED, 700), 380)
	right.add_child(_why)
	_go = UIStyle.button("Switch", _switch)
	_go.custom_minimum_size.y = 62
	_go.add_theme_font_size_override("font_size", 28)
	right.add_child(_go)


func open() -> void:
	_sel = String(Game.char.get("cls", "vagabond"))
	_shown = ""
	super()


func _switch() -> void:
	if Game.switch_class(_sel):
		close()
	else:
		refresh()


func refresh() -> void:
	if Game.char.is_empty():
		return
	if _sel == "":
		_sel = Game.char.cls
	UIStyle.clear(_list)
	for c in DB.CLASSES:
		_list.add_child(_row(c))
	_show()


func _row(c: String) -> Control:
	var d: Dictionary = DB.CLASSES[c]
	var i: Dictionary = Game.class_info(c)
	var card := Card.new(d, i, c == _sel, c == Game.char.cls, func() -> void:
		if _sel != c:
			_sel = c
			refresh())
	return card


## Equipment this class would step out with.
static func class_items(c: String) -> Dictionary:
	var out := {}
	var e: Dictionary = Game.char.get("classes", {}).get(c, {})
	var src: Dictionary = Game.char.equipment if c == Game.char.cls else e.get("equipment", {})
	for s in src:
		var it: Dictionary = Game.item(src[s])
		if not it.is_empty():
			out[s] = it
	if out.is_empty():
		for s in DB.CLASSES[c].start_gear:
			out[s] = DB.ITEMS.get(DB.CLASSES[c].start_gear[s], {})
	return out


static func best_pose(m: CharacterModel, c: String) -> String:
	var want: String = POSE.get(c, "combat_idle")
	if m and m.player_anim and m.player_anim.has_animation("c/" + want):
		return want
	return "combat_idle" if c in ["samurai", "vagabond", "grill"] else "cast_loop"


func _show() -> void:
	var d: Dictionary = DB.CLASSES[_sel]
	var i: Dictionary = Game.class_info(_sel)
	var mine: bool = _sel == Game.char.cls
	var sig := _sel + str(Game.char.equipment if mine else 0)
	if _shown != sig:
		_shown = sig
		var a := ModelView.player_look()
		_plate.view.show_character(a.look, class_items(_sel), {})
		_plate.color = d.color
		_plate.view.set_yaw(0.3, true)
		_plate.view.face(FACE.get(_sel, "neutral"))
		_plate.pose(best_pose(_plate.view.model, _sel))
	_plate.modulate = Color.WHITE if i.unlocked else Color(0.62, 0.58, 0.8)
	_tag.put("\"%s\"" % d.blurb, d.color)
	UIStyle.clear(_info)
	var nm := UIStyle.wrap(UIStyle.label(String(d.get("short", d.name)), 40, (d.color as Color).lightened(0.3), 800, true), 420)
	_info.add_child(nm)
	if d.has("short"):
		_info.add_child(UIStyle.wrap(UIStyle.label(d.name, UIStyle.S_SMALL, UIStyle.MUTED, 700), 420))
	_info.add_child(UIStyle.wrap(UIStyle.label(d.role, UIStyle.S_BODY, UIStyle.TEAL, 700), 420))
	_info.add_child(UIStyle.wrap(UIStyle.label(d.desc, UIStyle.S_BODY), 420))
	var p := UIStyle.panel("row")
	(p.get_theme_stylebox("panel") as LacquerBox).accent = d.color
	(p.get_theme_stylebox("panel") as LacquerBox).content_margin_left = 20
	var v := UIStyle.vbox(1)
	v.add_child(UIStyle.label(d.resource, UIStyle.S_BODY, (d.color as Color).lightened(0.3), 700, true))
	v.add_child(UIStyle.wrap(UIStyle.label(d.resource_desc, UIStyle.S_SMALL, UIStyle.MUTED), 380))
	p.add_child(v)
	_info.add_child(p)
	var ls: Array = DB.LIMITS.get(_sel, [])
	if not ls.is_empty():
		var h := UIStyle.hbox(8)
		h.add_child(UIStyle.label("Limit", UIStyle.S_SMALL, UIStyle.CORAL.lightened(0.2), 700, true))
		h.add_child(UIStyle.ellipsis(UIStyle.label(ls[0], UIStyle.S_BODY, UIStyle.PAPER, 700, true)))
		_info.add_child(h)
	var ab := HFlowContainer.new()
	ab.add_theme_constant_override("h_separation", 7)
	ab.add_theme_constant_override("v_separation", 7)
	for id in d.hotbar + d.get("hotbar2", []):
		if id == "" or id == "potion" or not DB.ABILITIES.has(id):
			continue
		var ic := AbilityIcon.new(DB.ABILITIES[id], int(DB.ABILITIES[id].level) > int(i.level))
		ab.add_child(ic)
	_info.add_child(ab)
	var st := _stats(_sel, int(i.level))
	var g := UIStyle.hbox(18)
	for k: Array in [["Max HP", st.hp], ["Power", st.power], ["Item level", st.ilvl]]:
		var b := UIStyle.vbox(-4)
		b.add_child(UIStyle.label(k[0], UIStyle.S_TINY, UIStyle.MUTED, 700))
		b.add_child(UIStyle.label(UIStyle.num(k[1]), 28, UIStyle.PAPER, 800, true))
		g.add_child(b)
	_info.add_child(g)
	_go.disabled = mine or not i.unlocked
	_go.text = "Current class" if mine else ("Switch class" if i.unlocked else "Locked")
	var fight: bool = is_instance_valid(Game.player) and Game.player.in_combat()
	_why.text = String(i.hint) if not i.unlocked else ("Not during a fight." if fight and not mine else ("Level, gear and experience are kept for every class." if not mine else ""))
	_why.add_theme_color_override("font_color", UIStyle.BAD if fight or not i.unlocked else UIStyle.MUTED)


## Same formula as Game.total_stats, for a class that is not active.
static func _stats(c: String, lv: int) -> Dictionary:
	var pw := 3 + lv * 2
	var vit := 4 + lv * 2
	var il := 0
	var b: Dictionary = DB.RACES[Game.char.race].bonus
	pw += int(b.get("power", 0))
	vit += int(b.get("vitality", 0))
	for it: Dictionary in class_items(c).values():
		pw += int(it.stats.get("power", 0))
		vit += int(it.stats.get("vitality", 0))
		il += int(it.ilvl)
	return {"hp": 200 + lv * 60 + vit * 8, "power": pw, "ilvl": roundi(il / 6.0)}


class AbilityIcon extends Control:
	var _a := {}
	var _lock := false

	func _init(a: Dictionary, lock: bool) -> void:
		_a = a
		_lock = lock
		custom_minimum_size = Vector2(42, 42)
		mouse_filter = MOUSE_FILTER_PASS
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: UITip.show_ability(self, _a))
		mouse_exited.connect(func() -> void: UITip.hide_for(self))

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		Icons.draw(self, _a.icon, r, Color(0.45, 0.42, 0.6) if _lock else Color.WHITE)
		draw_rect(r, UIStyle.INK, false, 5.0)
		draw_rect(r, Color(UIStyle.PAPER, 0.4 if _lock else 1.0), false, 2.0)


## Roster card: class colour, icon, level and progress.
class Card extends Control:
	var d := {}
	var i := {}
	var sel := false
	var active := false
	var _h := false
	var _cb: Callable

	func _init(cd: Dictionary, ci: Dictionary, s: bool, a: bool, cb: Callable) -> void:
		d = cd
		i = ci
		sel = s
		active = a
		_cb = cb
		custom_minimum_size = Vector2(470, 86)
		size_flags_vertical = SIZE_EXPAND_FILL
		mouse_filter = MOUSE_FILTER_STOP
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _h = true; UIStyle.sfx("ui_hover"); queue_redraw())
		mouse_exited.connect(func() -> void: _h = false; queue_redraw())

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			UIStyle.sfx("ui_click")
			_cb.call_deferred()

	func _draw() -> void:
		var lock: bool = not i.unlocked
		var col: Color = d.color
		if lock:
			col = col.lerp(Color("5a5080"), 0.7)
		var o := 14.0 if sel else (6.0 if _h else 0.0)
		var r := Rect2(o, 3, size.x - 20, size.y - 6)
		var p := LacquerBox.slab(r, 22)
		draw_polyline(LacquerBox.closed(p), UIStyle.INK, 8.0, true)
		draw_polygon(p, PackedColorArray([col.darkened(0.10), Color("2a2158"), Color("1d1742"), col.darkened(0.34)]))
		draw_polygon(PackedVector2Array([p[0], p[0] + Vector2(150, 0), p[3] + Vector2(90, 0), p[3]]), PackedColorArray([col, Color(col, 0.25), Color(col, 0.0), col.darkened(0.15)]))
		var c := Vector2(o + 56, size.y * 0.5)
		var ir := Rect2(c - Vector2(31, 31), Vector2(62, 62))
		Icons.draw(self, d.icon, ir, Color(0.55, 0.52, 0.7) if lock else Color.WHITE)
		draw_rect(ir, UIStyle.INK, false, 6.0)
		draw_rect(ir, UIStyle.PAPER, false, 2.5)
		var f := UIStyle.font(800, true)
		var nm := String(d.get("short", d.name))
		var tx := o + 100.0
		draw_string_outline(f, Vector2(tx, c.y - 4), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 27, 9, UIStyle.INK)
		draw_string(f, Vector2(tx, c.y - 4), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 27, Color("b3a9d6") if lock else UIStyle.PAPER)
		var g := UIStyle.font(700)
		if lock:
			draw_string_outline(g, Vector2(tx, c.y + 22), "Locked", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 7, UIStyle.INK)
			draw_string(g, Vector2(tx, c.y + 22), "Locked", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UIStyle.BAD)
		else:
			var cap: bool = int(i.level) >= int(i.cap)
			var fr := 1.0 if cap else clampf(float(i.xp) / maxf(1.0, i.xp_needed), 0.0, 1.0)
			var b := LacquerBox.slab(Rect2(tx, c.y + 9, 200, 13), 5)
			draw_polyline(LacquerBox.closed(b), UIStyle.INK, 5.0, true)
			draw_colored_polygon(b, Color("201848"))
			if fr > 0.02:
				draw_colored_polygon(LacquerBox.slab(Rect2(tx + 1, c.y + 10.5, 8 + 190 * fr, 10), 4), UIStyle.XP)
			draw_polyline(LacquerBox.closed(b), Color(UIStyle.PAPER, 0.8), 1.5, true)
			if cap:
				draw_string(UIStyle.font(700, true), Vector2(tx + 212, c.y + 23), "MAX", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UIStyle.BRONZE_HI)
			var lv := str(int(i.level))
			var w := f.get_string_size(lv, HORIZONTAL_ALIGNMENT_LEFT, -1, 44).x
			draw_string_outline(f, Vector2(r.end.x - w - 28, c.y + 16), lv, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, 11, UIStyle.INK)
			draw_string(f, Vector2(r.end.x - w - 28, c.y + 16), lv, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, UIStyle.BRONZE_HI)
			draw_string_outline(g, Vector2(r.end.x - w - 54, c.y + 14), "Lv", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 7, UIStyle.INK)
			draw_string(g, Vector2(r.end.x - w - 54, c.y + 14), "Lv", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UIStyle.PAPER)
		draw_polyline(LacquerBox.closed(p), UIStyle.BRONZE_HI if sel else (UIStyle.PAPER if _h or active else Color("8f80cc")), 4.0 if sel else 2.0, true)
		if active:
			var t := LacquerBox.slab(Rect2(o + 14, -1, 74, 22), 7)
			draw_colored_polygon(t, UIStyle.CORAL)
			draw_string(UIStyle.font(700, true), Vector2(o + 25, 16), "Active", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.PAPER)
