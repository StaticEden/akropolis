class_name BountyWindow
extends GameWindow
## The bounty board: three wanted posters with the culprit posing on them.

var _row: HBoxContainer
var _sig := ""


func _init() -> void:
	super("bounties", "Bounty Board", Vector2(1240, 740))


func build() -> void:
	body.add_child(UIStyle.wrap(UIStyle.label("Honest work for any class. Take one, finish it anywhere, and the reward finds you. New notes go up as soon as old ones come down.", UIStyle.S_BODY, UIStyle.MUTED), 1160))
	_row = UIStyle.hbox(22)
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(_row)


func refresh() -> void:
	if not Game.char.has("bounties"):
		return
	var l: Array = Game.bounties()
	var sig := str(l)
	if sig == _sig:
		return
	_sig = sig
	UIStyle.clear(_row)
	for i in l.size():
		_row.add_child(Poster.new(l[i], i))


class Poster extends Control:
	const P := Vector2(368, 590)
	var _b := {}
	var _i := 0
	var _mv: ModelView

	func _init(b: Dictionary, i: int) -> void:
		_b = b
		_i = i
		custom_minimum_size = P
		mouse_filter = MOUSE_FILTER_IGNORE

	func _ready() -> void:
		_mv = ModelView.new(Vector2(300, 220))
		_mv.position = Vector2(34, 94)
		_mv.size = Vector2(300, 220)
		_mv.fps = 12.0
		add_child(_mv)
		_mv.show_prop("res://assets/models/monsters/%s.glb" % _b.target)
		_mv.set_yaw(0.5, true)
		_mv.set_zoom(1.22)
		var act := bool(_b.active)
		var bt := UIStyle.button("Give up" if act else "Accept", func() -> void:
			if act:
				Game.drop_bounty(_b.id)
			else:
				Game.accept_bounty(_b.id), 220)
		bt.position = Vector2((P.x - 220) * 0.5, P.y - 78)
		bt.size = Vector2(220, 52)
		if not act:
			bt.add_theme_stylebox_override("normal", UIStyle._btn(Color("ff6f68"), Color("ef4a5c"), UIStyle.PAPER, 2.5))
		add_child(bt)

	func _draw() -> void:
		var tilt: float = [-0.012, 0.008, -0.006][_i % 3]
		draw_set_transform(Vector2(0, 6), tilt)
		var r := Rect2(12, 8, P.x - 24, P.y - 26)
		draw_rect(Rect2(r.position + Vector2(8, 9), r.size), Color(0.03, 0.01, 0.1, 0.5))
		draw_rect(r, Color("fbe9c4"))
		draw_rect(Rect2(r.position + Vector2(0, r.size.y - 150), Vector2(r.size.x, 150)), Color("f2d9a4"))
		draw_rect(r, UIStyle.INK, false, 4.0)
		draw_rect(r.grow(-9), Color(UIStyle.INK, 0.5), false, 1.5)
		var pin := Vector2(P.x * 0.5, 12)
		var f := UIStyle.font(800, true)
		var g := UIStyle.font(700)
		HudParts.text_c(self, f, Vector2(P.x * 0.5, 62), "WANTED", 48, UIStyle.CORAL.darkened(0.15), 0)
		# picture field with burst
		var pic := Rect2(34, 80, P.x - 68, 232)
		draw_rect(pic, Color("8fd0f2"))
		var c := pic.get_center()
		for i in 12:
			var a := TAU * i / 12.0
			for q in Geometry2D.intersect_polygons(PackedVector2Array([c, c + Vector2.from_angle(a - 0.13) * 320, c + Vector2.from_angle(a + 0.13) * 320]), PackedVector2Array([pic.position, Vector2(pic.end.x, pic.position.y), pic.end, Vector2(pic.position.x, pic.end.y)])):
				if q.size() > 2:
					draw_colored_polygon(q, Color("bfe8fb"))
		draw_rect(pic, UIStyle.INK, false, 4.0)
		draw_circle(pin, 9, UIStyle.INK, true, -1.0, true)
		draw_circle(pin, 6.5, UIStyle.CORAL, true, -1.0, true)
		var nm: String = DB.MONSTERS[_b.target].name
		var fs := 32
		while fs > 18 and f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > P.x - 70:
			fs -= 1
		HudParts.text_c(self, f, Vector2(P.x * 0.5, 350), nm, fs, UIStyle.INK, 0)
		HudParts.text_c(self, g, Vector2(P.x * 0.5, 378), String(_b.text), 17, Color("6a4a5e"), 0)
		var s := "Defeat %d   (level %d)" % [_b.count, _b.level]
		if bool(_b.active):
			s = "Defeated %d of %d" % [_b.have, _b.count]
			var bar := LacquerBox.slab(Rect2(54, 418, P.x - 108, 16), 5)
			draw_colored_polygon(bar, Color("3a2a50"))
			if int(_b.have) > 0:
				draw_colored_polygon(LacquerBox.slab(Rect2(56, 420, 6 + (P.x - 118) * float(_b.have) / _b.count, 12), 4), UIStyle.CORAL)
		HudParts.text_c(self, g, Vector2(P.x * 0.5, 408), s, 19, UIStyle.INK, 0)
		# rewards
		var x := 46.0
		for w: Array in [["xp", _b.xp], ["gold", _b.gold], ["stardust", _b.stardust]]:
			Icons.draw(self, w[0], Rect2(x, 446, 34, 34))
			draw_rect(Rect2(x, 446, 34, 34), UIStyle.INK, false, 2.5)
			draw_string(UIStyle.font(800), Vector2(x + 40, 470), UIStyle.num(w[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.INK)
			x += 104.0
		draw_set_transform(Vector2.ZERO)
