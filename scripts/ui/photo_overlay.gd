class_name PhotoOverlay
extends Control
## Viewfinder for photo mode: fine corners, thirds, key legend. Photo mode keeps its own keys and tells this what to show.

const KEYS := [["Drag", "orbit"], ["Right-drag", "move"], ["Wheel", "distance"], ["Shift + wheel", "zoom"], ["1-0", "pose"], ["F", "face"], ["Q / E", "tilt"], ["T", "time of day"], ["B", "film bars"], ["H", "hide this"], ["Enter", "save"], ["P", "leave"]]
var pose := ""
var face := ""
var note := ""
var _flash := 0.0


func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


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
		_flash = maxf(0.0, _flash - dt * 2.0)
		queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var m := 40.0
	for q: Array in [[Vector2(m, m), 1, 1], [Vector2(w - m, m), -1, 1], [Vector2(m, h - m), 1, -1], [Vector2(w - m, h - m), -1, -1]]:
		var pts := PackedVector2Array([q[0] + Vector2(48 * q[1], 0), q[0], q[0] + Vector2(0, 48 * q[2])])
		draw_polyline(pts, Color(Ui.INK, 0.5), 4.0, true)
		draw_polyline(pts, Ui.IVORY, 1.4, true)
	for i in [1, 2]:
		draw_line(Vector2(w * i / 3.0, m), Vector2(w * i / 3.0, h - m), Color(1, 1, 1, 0.12), 1.0)
		draw_line(Vector2(m, h * i / 3.0), Vector2(w - m, h * i / 3.0), Color(1, 1, 1, 0.12), 1.0)
	Ui.text(self, Vector2(m + 18, m + 34), "Photo Mode", 24, Ui.GOLD, 400, -1, true)
	Ui.text(self, Vector2(m + 18, m + 58), "Pose  %s" % pose.replace("_", " ").capitalize(), 15, Ui.IVORY)
	Ui.text(self, Vector2(m + 18, m + 78), "Face  %s" % face.capitalize(), 15, Ui.IVORY)
	var tw := 0.0
	for k: Array in KEYS:
		tw += maxf(24.0, Ui.width(k[0], 14, 600) + 14.0) + Ui.width(k[1], 14) + 22.0
	var x := maxf(m, (w - tw) * 0.5)
	var y := h - m - 40.0
	draw_texture_rect(Ui.tex("soft"), Rect2(x - 160, y - 34, tw + 320, 92), false, Color(Ui.INK, 0.8))
	for k: Array in KEYS:
		x += HUD.keycap(self, Vector2(x, y), k[0]) + 6.0
		x += Ui.text(self, Vector2(x, y + 17), k[1], 14, Ui.IVORY) + 16.0
	if note != "":
		Ui.text(self, Vector2(w * 0.5, m + 34), "Saved: " + note, 15, Ui.GOOD, 500, 0)
	if _flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash * 0.8))
