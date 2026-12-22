class_name PhotoOverlay
extends Control
## Viewfinder for photo mode: frame corners, thirds, key legend. Photo mode keeps its own keys and tells this what to show.

const KEYS := [["Drag", "orbit"], ["Right-drag", "move"], ["Wheel", "distance"], ["Shift + wheel", "zoom"], ["1-0", "pose"], ["F", "face"], ["Q / E", "tilt"], ["T", "time of day"], ["B", "film bars"], ["H", "hide this"], ["Enter", "save"], ["P", "leave"]]
var pose := ""
var face := ""
var note := ""
var _flash := 0.0


func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


func put(p: String, f: String) -> void:
	pose = p
	face = f
	queue_redraw()


func saved(path: String) -> void:
	note = path
	_flash = 1.0
	queue_redraw()


func _process(dt: float) -> void:
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - dt * 2.5)
		queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var m := 46.0
	var l := 70.0
	for q: Array in [[Vector2(m, m), 1, 1], [Vector2(w - m, m), -1, 1], [Vector2(m, h - m), 1, -1], [Vector2(w - m, h - m), -1, -1]]:
		var pts := PackedVector2Array([q[0] + Vector2(l * q[1], 0), q[0], q[0] + Vector2(0, l * q[2])])
		draw_polyline(pts, Color(UIStyle.INK, 0.8), 9.0, true)
		draw_polyline(pts, UIStyle.PAPER, 4.0, true)
	for i in [1, 2]:
		draw_line(Vector2(w * i / 3.0, m), Vector2(w * i / 3.0, h - m), Color(1, 1, 1, 0.16), 1.5)
		draw_line(Vector2(m, h * i / 3.0), Vector2(w - m, h * i / 3.0), Color(1, 1, 1, 0.16), 1.5)
	var f := UIStyle.font(800, true)
	var g := UIStyle.font(700)
	var tab := LacquerBox.slab(Rect2(m + 20, m + 16, 220, 48), 14)
	draw_polyline(LacquerBox.closed(tab), UIStyle.INK, 7.0, true)
	draw_colored_polygon(tab, UIStyle.BRONZE_HI)
	draw_string(f, Vector2(m + 46, m + 51), "Photo mode", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, UIStyle.INK)
	var y := m + 96.0
	for s: Array in [["Pose", pose], ["Face", face]]:
		draw_string_outline(g, Vector2(m + 26, y), s[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 8, UIStyle.INK)
		draw_string(g, Vector2(m + 26, y), s[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.MUTED)
		var t := String(s[1]).replace("_", " ").capitalize()
		draw_string_outline(f, Vector2(m + 84, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 9, UIStyle.INK)
		draw_string(f, Vector2(m + 84, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UIStyle.PAPER)
		y += 32.0
	# legend along the bottom
	var tw := 0.0
	for k: Array in KEYS:
		tw += _kw(g, k) + 14.0
	var x := maxf(m + 10.0, (w - tw) * 0.5)
	var by := h - m - 46.0
	draw_colored_polygon(LacquerBox.slab(Rect2(x - 24, by - 8, tw + 40, 46), 14), Color(UIStyle.INK, 0.66))
	for k: Array in KEYS:
		var kw := g.get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 14.0
		HudParts.keycap(self, Rect2(x, by, kw, 24), k[0], 15)
		draw_string(g, Vector2(x + kw + 7, by + 19), k[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIStyle.PAPER)
		x += _kw(g, k) + 14.0
	if note != "":
		var nt := "Saved: " + note
		var nw := g.get_string_size(nt, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		draw_colored_polygon(LacquerBox.slab(Rect2((w - nw) * 0.5 - 30, m + 18, nw + 60, 38), 12), Color(UIStyle.CORAL, 0.95))
		draw_string(g, Vector2((w - nw) * 0.5, m + 43), nt, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.PAPER)
	if _flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash))


static func _kw(g: Font, k: Array) -> float:
	return g.get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 21.0 + g.get_string_size(k[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
