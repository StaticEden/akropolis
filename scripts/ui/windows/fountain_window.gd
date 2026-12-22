class_name FountainWindow
extends GameWindow
## The Fortune Fountain: 10 Stardust, one cosmetic you do not own yet, odds in plain sight. No real money anywhere.

var _art: FountainArt
var _odds: VBoxContainer
var _dust: Label
var _go: Button
var _wear: Button
var _msg: Label
var _won := ""


func _init() -> void:
	super("fountain", "Fortune Fountain", Vector2(1160, 740))


func build() -> void:
	head_right.add_child(Icons.rect("stardust", 30))
	_dust = UIStyle.label("0", UIStyle.S_LEAD, UIStyle.STARDUST, 800)
	head_right.add_child(_dust)
	var row := UIStyle.hbox(24)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	_art = FountainArt.new()
	_art.custom_minimum_size = Vector2(680, 600)
	_art.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(_art)
	var r := UIStyle.vbox(12)
	r.custom_minimum_size.x = 390
	row.add_child(r)
	r.add_child(UIStyle.section("Your odds"))
	_odds = UIStyle.vbox(7)
	r.add_child(_odds)
	r.add_child(UIStyle.wrap(UIStyle.label("The fountain only gives things you do not own. It never repeats itself, unlike some philosophers.", UIStyle.S_SMALL, UIStyle.MUTED), 380))
	r.add_child(UIStyle.wrap(UIStyle.label("Stardust comes from quests, bounties, chests, achievements and star shards. It cannot be bought.", UIStyle.S_SMALL, UIStyle.MUTED), 380))
	r.add_child(UIStyle.spacer())
	_msg = UIStyle.wrap(UIStyle.label("", UIStyle.S_BODY, UIStyle.PAPER, 700), 380)
	r.add_child(_msg)
	_wear = UIStyle.button("Wear it now", func() -> void:
		Game.cos_wear(_won)
		_wear.visible = false
		_msg.text = "It suits you.")
	_wear.visible = false
	r.add_child(_wear)
	_go = UIStyle.button("Toss in %d Stardust" % Game.FOUNTAIN_COST, _draw_one)
	_go.custom_minimum_size.y = 64
	_go.add_theme_font_size_override("font_size", 26)
	r.add_child(_go)


func open() -> void:
	_won = ""
	if _art:
		_art.reset()
		_msg.text = ""
		_wear.visible = false
	super()


func refresh() -> void:
	if not Game.char.has("cos"):
		return
	_dust.text = UIStyle.num(Game.char.stardust)
	UIStyle.clear(_odds)
	var left := 0
	for o: Dictionary in Game.fountain_odds():
		_odds.add_child(OddsRow.new(int(o.rarity), float(o.chance), int(o.left)))
		left += int(o.left)
	_go.disabled = left == 0 or int(Game.char.stardust) < Game.FOUNTAIN_COST or _art.busy()
	if left == 0:
		_go.text = "You own everything"
	elif int(Game.char.stardust) < Game.FOUNTAIN_COST and _won == "":
		_msg.text = "You need %d more Stardust." % (Game.FOUNTAIN_COST - int(Game.char.stardust))


func _draw_one() -> void:
	var id: String = Game.fountain_draw()
	if id == "":
		return
	_won = id
	_wear.visible = false
	_msg.text = ""
	_art.reveal(DB.COSMETICS[id], func() -> void:
		_msg.text = "%s! %s" % [DB.COSMETICS[id].name, DB.COSMETICS[id].desc]
		_wear.visible = true
		mark_dirty())
	mark_dirty()


class OddsRow extends Control:
	var _r := 0
	var _c := 0.0
	var _l := 0

	func _init(r: int, c: float, l: int) -> void:
		_r = r
		_c = c
		_l = l
		custom_minimum_size = Vector2(380, 46)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var col := CosCard.rarity(_r)
		var p := LacquerBox.slab(Rect2(0, 2, size.x, 42), 12)
		draw_colored_polygon(p, Color(UIStyle.INK, 0.6))
		var w := maxf(16.0, (size.x) * _c)
		if _c > 0.0:
			draw_colored_polygon(LacquerBox.slab(Rect2(0, 2, w, 42), 12), Color(col.darkened(0.35), 0.9))
		draw_polyline(LacquerBox.closed(p), Color(col, 0.9), 2.0, true)
		var f := UIStyle.font(700, true)
		draw_string_outline(f, Vector2(22, 31), DB.RARITY_NAMES[_r], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, 7, UIStyle.INK)
		draw_string(f, Vector2(22, 31), DB.RARITY_NAMES[_r], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, col.lightened(0.2))
		var g := UIStyle.font(700)
		var s := "%d left" % _l if _l > 0 else "all yours"
		draw_string_outline(g, Vector2(178, 30), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 6, UIStyle.INK)
		draw_string(g, Vector2(178, 30), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UIStyle.MUTED)
		var t := "%.1f%%" % (_c * 100.0)
		var tw := UIStyle.font(800).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
		draw_string_outline(UIStyle.font(800), Vector2(size.x - tw - 22, 31), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 21, 7, UIStyle.INK)
		draw_string(UIStyle.font(800), Vector2(size.x - tw - 22, 31), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 21, UIStyle.PAPER)


## Night sky, tiered bronze fountain with running starlight, and the prize rising out of it.
class FountainArt extends Control:
	var _t := 0.0
	var _rt := -1.0
	var _item := {}
	var _cb := Callable()
	var _done := true

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		clip_contents = true
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func reset() -> void:
		_rt = -1.0
		_item = {}
		_done = true

	func busy() -> bool:
		return not _done

	func reveal(it: Dictionary, cb: Callable) -> void:
		_item = it
		_cb = cb
		_rt = 0.0
		_done = false

	func _process(dt: float) -> void:
		if not is_visible_in_tree():
			return
		_t += dt
		if _rt >= 0.0:
			_rt += dt
			if _rt > 1.7 and not _done:
				_done = true
				UIStyle.sfx("quest_done")
				_cb.call()
		queue_redraw()

	func _bowl(c: Vector2, w: float, h: float, col: Color) -> void:
		var pts := PackedVector2Array()
		for i in 21:
			var a := PI * i / 20.0
			pts.append(c + Vector2(cos(a) * w, sin(a) * h))
		var lip := LacquerBox.slab(Rect2(c - Vector2(w + 12, 10), Vector2(w * 2 + 24, 18)), 0.01)
		draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 9.0, true)
		draw_colored_polygon(pts, col.darkened(0.25))
		var hi := PackedVector2Array()
		for i in 21:
			var a := PI * i / 20.0
			hi.append(c + Vector2(cos(a) * w * 0.98 - w * 0.06, sin(a) * h * 0.72))
		draw_colored_polygon(hi, col)
		draw_polyline(LacquerBox.closed(lip), UIStyle.INK, 8.0, true)
		draw_colored_polygon(lip, col.lightened(0.35))
		draw_colored_polygon(LacquerBox.below(lip, c.y), col.lightened(0.08))

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var fr := LacquerBox.new()
		fr.diagonal = true
		fr.cut = 30
		var p := fr.shape(Rect2(4, 4, w - 8, h - 8))
		draw_polyline(LacquerBox.closed(p), UIStyle.INK, 10.0, true)
		var cs := PackedColorArray()
		for q in p:
			cs.append(Color("1a1450").lerp(Color("8a3f9a"), q.y / h))
		draw_polygon(p, cs)
		for i in 46: # stars
			var s := Vector2(fmod(i * 173.0, w - 40) + 20, fmod(i * 97.0, h * 0.62) + 20)
			var tw := 0.5 + 0.5 * sin(_t * 2.0 + i)
			HudParts.star(self, s, 2.5 + 4.0 * tw * float(i % 5 == 0) + 1.5 * tw, Color(1, 1, 0.9, 0.35 + 0.5 * tw))
		draw_circle(Vector2(w * 0.80, h * 0.19), 52, Color("fff2cf"), true, -1.0, true)
		draw_circle(Vector2(w * 0.80 - 20, h * 0.19 - 10), 46, Color("33206c"), true, -1.0, true)
		var c := Vector2(w * 0.5, h * 0.80)
		var brz := Color("dd9a3e")
		var hot := _rt >= 0.0 and _rt < 1.2
		var glow: Color = CosCard.rarity(int(_item.get("rarity", 0))) if _rt >= 0.0 else UIStyle.STARDUST
		# pedestal
		var ped := PackedVector2Array([c + Vector2(-40, -70), c + Vector2(40, -70), c + Vector2(58, 82), c + Vector2(-58, 82)])
		draw_polyline(LacquerBox.closed(ped), UIStyle.INK, 9.0, true)
		draw_colored_polygon(ped, Color("e9dcc8"))
		draw_colored_polygon(PackedVector2Array([ped[1] + Vector2(-26, 0), ped[1], ped[2], ped[2] + Vector2(-34, 0)]), Color("b69ac4"))
		_bowl(c + Vector2(0, -40), 210, 78, brz)
		_bowl(c + Vector2(0, -170), 112, 48, brz)
		# falling starlight
		for side: float in [-1.0, 1.0]:
			for j in 3:
				var st := PackedVector2Array()
				for i in 13:
					var u := i / 12.0
					st.append(c + Vector2(side * (100 + j * 8 + u * (52 + j * 14)), -180 + u * u * 138))
				draw_polyline(st, Color(glow.lightened(0.3), 0.75 - j * 0.18), 9.0 - j * 2.0, true)
		for i in 9:
			var u2 := fmod(_t * (2.2 if hot else 0.7) + i / 9.0, 1.0)
			var a := -PI * 0.5 + (i - 4) * 0.13
			var q2 := c + Vector2(0, -190) + Vector2(cos(a), sin(a)) * u2 * 130 + Vector2(0, u2 * u2 * 90)
			HudParts.star(self, q2, (13.0 if hot else 9.0) * (1.0 - u2) + 3.0, Color(glow.lightened(0.45), 1.0 - u2 * 0.7), _t + i)
		if _rt < 0.0:
			return
		var center := Vector2(w * 0.5, h * 0.40)
		if _rt < 1.2: # the coin falls in, the light climbs
			var k := clampf(_rt / 0.45, 0.0, 1.0)
			if k < 1.0:
				Icons.draw(self, "stardust", Rect2(c + Vector2(-24, -300 + k * k * 120 - 24), Vector2(48, 48)))
			var b := clampf((_rt - 0.45) / 0.75, 0.0, 1.0)
			var bw := 30.0 + 110.0 * b * b
			if b > 0.0:
				draw_polygon(PackedVector2Array([Vector2(c.x - bw, 8), Vector2(c.x + bw, 8), Vector2(c.x + 60, c.y - 180), Vector2(c.x - 60, c.y - 180)]), PackedColorArray([Color(glow, 0.0), Color(glow, 0.0), Color(1, 1, 1, 0.9 * b), Color(1, 1, 1, 0.9 * b)]))
			return
		var e := clampf((_rt - 1.2) / 0.35, 0.0, 1.0)
		var back := 1.0 + 2.2 * pow(e - 1.0, 3.0) + 1.2 * pow(e - 1.0, 2.0)
		for i in 16:
			var a3 := TAU * i / 16.0 + _t * 0.3
			draw_colored_polygon(PackedVector2Array([center, center + Vector2.from_angle(a3 - 0.09) * 300 * e, center + Vector2.from_angle(a3 + 0.09) * 300 * e]), Color(glow.lightened(0.2), 0.34))
		if _rt < 1.36:
			draw_colored_polygon(p, Color(1, 1, 1, 1.0 - (_rt - 1.2) / 0.16))
		var sz := Vector2(210, 262) * back
		var cd := fr.shape(Rect2(center - sz * 0.5, sz))
		draw_polyline(LacquerBox.closed(cd), UIStyle.INK, 14.0, true)
		draw_colored_polygon(cd, glow.darkened(0.45))
		draw_polyline(LacquerBox.closed(cd), glow, 6.0, true)
		if e >= 0.9:
			Icons.draw(self, String(_item.icon), Rect2(center - Vector2(78, 108), Vector2(156, 156)))
			draw_rect(Rect2(center - Vector2(78, 108), Vector2(156, 156)), UIStyle.PAPER, false, 3.0)
			var f := UIStyle.font(800, true)
			var ls := CosCard._wrap2(f, String(_item.name), 21, 184)
			for i in ls.size():
				HudParts.text_c(self, f, center + Vector2(0, 80 + i * 25), ls[i], 21, UIStyle.PAPER, 9)
			HudParts.text_c(self, UIStyle.font(700), center + Vector2(0, -114), DB.RARITY_NAMES[int(_item.rarity)], 16, glow.lightened(0.4), 7)
