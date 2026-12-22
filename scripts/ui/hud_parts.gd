class_name HudParts
extends RefCounted
## Small drawn pieces of the battle HUD: limit gauge, dodge pips, combo counter, key caps.


static func text_c(ci: CanvasItem, f: Font, c: Vector2, s: String, fs: int, col: Color, outline := 8, ink := UIStyle.INK) -> void:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := c - Vector2(w * 0.5, 0)
	if outline > 0:
		ci.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, outline, Color(ink, ink.a * col.a))
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


static func keycap(ci: CanvasItem, r: Rect2, k: String, fs := 20, a := 1.0) -> void:
	var pts := LacquerBox.outline(r, 6)
	var low := LacquerBox.outline(Rect2(r.position + Vector2(0, 4), r.size), 6)
	ci.draw_colored_polygon(low, Color("a8702c", a))
	ci.draw_polyline(LacquerBox.closed(low), Color(UIStyle.INK, a), 4.0, true)
	ci.draw_polyline(LacquerBox.closed(pts), Color(UIStyle.INK, a), 4.0, true)
	ci.draw_colored_polygon(pts, Color(UIStyle.PAPER, a))
	var f := UIStyle.font(800)
	var w := f.get_string_size(k, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	ci.draw_string(f, Vector2(r.position.x + (r.size.x - w) * 0.5, r.get_center().y + fs * 0.36), k, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(UIStyle.INK, a))


## Four-point sparkle.
static func star(ci: CanvasItem, c: Vector2, r: float, col: Color, rot := 0.0, points := 4, inner := 0.28) -> void:
	if r < 1.0:
		return
	var pts := PackedVector2Array()
	for i in points * 2:
		var a := rot + PI * i / points - PI * 0.5
		pts.append(c + Vector2.from_angle(a) * (r if i % 2 == 0 else r * inner))
	ci.draw_colored_polygon(pts, col)


## Limit Break gauge: a slanted shard that fills from the bottom; full = burning edge and a V prompt.
class LimitGauge extends Control:
	var value := 0.0
	var color := UIStyle.CORAL
	var _shown := 0.0
	var _t := 0.0
	var _pop := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(104, 122)
		mouse_filter = MOUSE_FILTER_PASS
		mouse_entered.connect(func() -> void: UITip.show_text(self, "Limit Break  (V)", "Fills when you deal and take damage. At 100% you may name a move out loud."))
		mouse_exited.connect(func() -> void: UITip.hide_for(self))

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			var p: Object = Game.player
			if e.pressed and is_instance_valid(p) and p.has_method("use_limit"):
				p.use_limit()

	func _process(dt: float) -> void:
		if value >= 100.0 and _shown < 99.5:
			_pop = 1.0
		_shown = lerpf(_shown, value, 1.0 - exp(-dt * 9.0)) if absf(value - _shown) > 0.1 else value
		_pop = move_toward(_pop, 0.0, dt * 1.6)
		_t += dt
		queue_redraw()

	func _shape(g: float) -> PackedVector2Array:
		var r := Rect2(12, 6, 78, 106).grow(g)
		var e := r.end
		return PackedVector2Array([Vector2(r.position.x + 30, r.position.y), Vector2(e.x + 4, r.position.y), Vector2(e.x - 12, r.get_center().y - 4), Vector2(e.x - 2, r.get_center().y), Vector2(e.x - 32, e.y), Vector2(r.position.x - 6, e.y), Vector2(r.position.x + 12, r.get_center().y + 4), Vector2(r.position.x + 2, r.get_center().y)])

	func _draw() -> void:
		var full := _shown >= 99.5
		var c := size * 0.5
		if full: # rays and burning outline
			for i in 10:
				var a := TAU * i / 10.0 + _t * 0.7
				var l := 62.0 + 8.0 * sin(_t * 9.0 + i * 2.1)
				var d := Vector2.from_angle(a)
				var n := d.orthogonal() * 8.0
				draw_colored_polygon(PackedVector2Array([c + d * 26 + n, c + d * l, c + d * 26 - n]), Color(color.lightened(0.25), 0.55))
			for i in 3:
				draw_polyline(LacquerBox.closed(_shape(5.0 + i * 3.5 + 2.0 * sin(_t * 8.0))), Color(1.0, 0.86, 0.4, 0.65 - i * 0.2), 4.0, true)
		var s := _shape(0.0)
		draw_polyline(LacquerBox.closed(s), UIStyle.INK, 9.0, true)
		draw_colored_polygon(s, Color("201848"))
		var y := lerpf(112.0, 6.0, _shown / 100.0)
		if _shown > 1.0:
			var w := PackedVector2Array()
			for i in 13:
				w.append(Vector2(-10 + i * 10.4, y + sin(_t * 5.0 + i * 0.9) * (0.0 if full else 2.5)))
			w.append(Vector2(130, 130))
			w.append(Vector2(-10, 130))
			var hot := color.lerp(Color("ffd84a"), 0.5 + 0.5 * sin(_t * 6.0)) if full else color
			for p in Geometry2D.intersect_polygons(w, s):
				if p.size() > 2:
					draw_colored_polygon(p, hot)
			for p in Geometry2D.intersect_polygons(PackedVector2Array([Vector2(48, y + 3), Vector2(130, y + 3), Vector2(130, 130), Vector2(20, 130)]), s):
				if p.size() > 2:
					draw_colored_polygon(p, Color(hot.darkened(0.25), 0.55))
		draw_polyline(LacquerBox.closed(s), UIStyle.PAPER, 2.5, true)
		var f := UIStyle.font(800, true)
		if full:
			var k := 1.0 + 0.08 * sin(_t * 8.0) + _pop * 0.6
			draw_set_transform(c, 0.0, Vector2(k, k))
			HudParts.keycap(self, Rect2(-20, -26, 40, 40), "V", 28)
			draw_set_transform(Vector2.ZERO)
			HudParts.text_c(self, f, c + Vector2(-6, 42), "LIMIT!", 24, Color("fff1b0"), 10)
		else:
			HudParts.text_c(self, f, c + Vector2(0, 8), "%d" % int(_shown), 32, UIStyle.PAPER, 10)
			HudParts.text_c(self, UIStyle.font(700, true), c + Vector2(-5, 30), "LIMIT", 16, UIStyle.MUTED, 8)


## Dodge charges: slanted chevrons that refill one by one.
class DodgePips extends Control:
	var charges := 2
	var maximum := 2
	var refill := 0.0 ## 0..1 progress of the next charge
	var key := "Ctrl"
	var _sig := ""

	func _init() -> void:
		custom_minimum_size = Vector2(120, 40)
		mouse_filter = MOUSE_FILTER_IGNORE

	func update(c: int, m: int, r: float, k: String) -> void:
		var s := "%d|%d|%.2f|%s" % [c, m, r, k]
		if s != _sig:
			_sig = s
			charges = c
			maximum = maxi(m, 1)
			refill = r
			key = k
			custom_minimum_size.x = 48 + maximum * 26
			queue_redraw()

	func _chev(x: float, f: float) -> PackedVector2Array:
		var w := 14.0 * f
		return PackedVector2Array([Vector2(x, 9), Vector2(x + w, 9), Vector2(x + w + 9, 21), Vector2(x + w, 33), Vector2(x, 33), Vector2(x + 9, 21)])

	func _draw() -> void:
		for i in maximum:
			var x := size.x - 28 - i * 26.0
			draw_polyline(LacquerBox.closed(_chev(x, 1.0)), UIStyle.INK, 7.0, true)
			draw_colored_polygon(_chev(x, 1.0), Color("2a2158"))
			if i < charges:
				draw_colored_polygon(_chev(x, 1.0), UIStyle.TEAL)
			elif i == charges and refill > 0.05:
				draw_colored_polygon(_chev(x, refill), Color(UIStyle.TEAL.darkened(0.35), 0.9))
			draw_polyline(LacquerBox.closed(_chev(x, 1.0)), UIStyle.PAPER, 2.0, true)
		HudParts.keycap(self, Rect2(size.x - 34 - (maximum - 1) * 26.0 - 38, 7, 25, 24), key, 16)


## "27 HITS": punches in on every hit, bleeds away when the chain drops.
class ComboCounter extends Control:
	const WORDS := [[0, ""], [10, "Nice"], [25, "Stylish"], [50, "Dramatic"], [80, "Heroic"], [120, "Theatrical"], [150, "Mythological"]]
	const COLS := ["ffffff", "8fe6ff", "7df0a0", "ffe066", "ffa63c", "ff6f6f", "ff8fd8"]
	var n := 0
	var _punch := 0.0
	var _gone := 1.0
	var _t := 0.0
	var _idle := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(330, 150)
		mouse_filter = MOUSE_FILTER_IGNORE
		pivot_offset = Vector2(300, 80)

	func hit(v: int) -> void:
		if v >= 3 or n >= 3:
			if v > n:
				_punch = 1.0
			if v > 0:
				n = v
				_gone = 0.0
				_idle = 0.0
			else:
				_gone = maxf(_gone, 0.001)
		else:
			n = v if _gone <= 0.0 or v > 0 else n

	func _process(dt: float) -> void:
		if n < 3 and _gone <= 0.0:
			return
		_t += dt
		_idle += dt
		_punch = move_toward(_punch, 0.0, dt * 7.0)
		if _gone > 0.0 and _gone < 1.0:
			_gone = minf(1.0, _gone + dt * 2.4)
			if _gone >= 1.0:
				n = 0
		visible = n >= 3 and _gone < 1.0
		queue_redraw()

	func _draw() -> void:
		var rank := 0
		for i in WORDS.size():
			if n >= WORDS[i][0]:
				rank = i
		var col := Color(COLS[rank])
		var a := 1.0 - _gone
		var o := Vector2(_gone * 80.0, 0)
		var f := UIStyle.font(800, true)
		var s := str(n)
		var fs := int(74 * (1.0 + _punch * 0.35))
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var x := size.x - 118
		# ink slash behind the number
		var band := LacquerBox.slab(Rect2(x - w - 46, 40, w + 170, 46), 26)
		for i in band.size():
			band[i] += o
		draw_colored_polygon(band, Color(UIStyle.INK, 0.62 * a))
		var thin := LacquerBox.slab(Rect2(x - w - 60, 88, w + 150, 6), 4)
		for i in thin.size():
			thin[i] += o
		draw_colored_polygon(thin, Color(col, a))
		var p := Vector2(x - w, 88) + o
		draw_string_outline(f, p + Vector2(4, 4), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 14, Color(UIStyle.INK, a))
		draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 14, Color(UIStyle.INK, a))
		draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(col.lerp(Color.WHITE, _punch), a))
		draw_string_outline(f, Vector2(x + 8, 78) + o, "HITS", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, 11, Color(UIStyle.INK, a))
		draw_string(f, Vector2(x + 8, 78) + o, "HITS", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(UIStyle.PAPER, a))
		if WORDS[rank][1] != "":
			var g := UIStyle.font(700, true)
			var ww := g.get_string_size(WORDS[rank][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			var q := Vector2(size.x - 20 - ww, 122) + o
			draw_string_outline(g, q, WORDS[rank][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 10, Color(UIStyle.INK, a))
			draw_string(g, q, WORDS[rank][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(col, a))


## Wave counter for the endless arena, under the target frame's corner of the screen.
class WaveCounter extends Control:
	var _w := 0
	var _left := 0
	var _tw := ""
	var _punch := 0.0
	var _tick := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(300, 96)
		mouse_filter = MOUSE_FILTER_IGNORE
		visible = false

	func _process(dt: float) -> void:
		_punch = move_toward(_punch, 0.0, dt * 3.0)
		_tick -= dt
		if _tick <= 0.0:
			_tick = 0.15
			var g := Gauntlet.current
			visible = is_instance_valid(g)
			if visible:
				if g.wave != _w:
					_w = g.wave
					_punch = 1.0
				_left = g.alive.size()
				_tw = String(Gauntlet.TWISTS[g.twist][0]) if g.twist >= 0 and g.twist < Gauntlet.TWISTS.size() else ""
		if visible:
			queue_redraw()

	func _draw() -> void:
		var f := UIStyle.font(800, true)
		var g := UIStyle.font(700)
		var p := LacquerBox.slab(Rect2(4, 6, 200, 56), 18)
		draw_colored_polygon(LacquerBox.slab(Rect2(12, 14, 200, 56), 18), UIStyle.CORAL)
		draw_polyline(LacquerBox.closed(p), UIStyle.INK, 7.0, true)
		draw_colored_polygon(p, UIStyle.LACQUER.lerp(UIStyle.CORAL, _punch))
		draw_polyline(LacquerBox.closed(p), UIStyle.PAPER, 2.5, true)
		draw_string(f, Vector2(28, 46), "Wave %d" % _w, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, UIStyle.PAPER)
		var s := ("%d left" % _left if _left > 0 else "Get ready") + ("   " + _tw if _tw != "" else "")
		draw_string_outline(g, Vector2(14, 90), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 8, UIStyle.INK)
		draw_string(g, Vector2(14, 90), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.BRONZE_HI)
