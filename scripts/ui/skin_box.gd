@tool
class_name SkinBox
extends StyleBox
## Nine-patch drawn from assets/ui at two pixels per interface unit, so hairlines stay hairlines at every interface scale.

## name -> [border kept unstretched, how far the art reaches outside the box]
const META := {"window": [34.0, 12.0], "tip": [16.0, 8.0], "hud": [14.0, 8.0], "well": [6.0, 0.0], "row": [5.0, 0.0], "row_hover": [5.0, 0.0], "row_sel": [5.0, 0.0],
	"btn": [12.0, 2.0], "btn_hover": [12.0, 2.0], "btn_down": [12.0, 2.0], "btn_off": [12.0, 2.0], "tab": [9.0, 0.0], "tab_hover": [9.0, 0.0], "tab_on": [9.0, 0.0],
	"slot_empty": [10.0, 1.5], "slot_over": [10.0, 1.5], "slot_hover": [10.0, 1.5], "slot_rim": [10.0, 1.5], "glow": [24.0, 11.0], "bar": [4.0, 1.0], "ribbon": [16.0, 2.0]}

var art := "tip"
var tint := Color.WHITE


static func make(a: String, h := 12.0, v := 8.0, t := Color.WHITE) -> SkinBox:
	var b := SkinBox.new()
	b.art = a
	b.tint = t
	b.set_margins(h, v)
	return b


func set_margins(h: float, v: float) -> void:
	content_margin_left = h
	content_margin_right = h
	content_margin_top = v
	content_margin_bottom = v


func _draw(ci: RID, rect: Rect2) -> void:
	patch(ci, art, rect, tint)


static func patch(ci: RID, a: String, rect: Rect2, col := Color.WHITE) -> void:
	var t := Ui.tex(a)
	if t == null:
		return
	var meta: Array = META.get(a, [8.0, 0.0])
	var r := rect.grow(meta[1])
	if r.size.x < 2.0 or r.size.y < 2.0:
		return
	var m := minf(meta[0], minf(r.size.x, r.size.y) * 0.5)
	var s := Vector2(t.get_size())
	var k := float(meta[0]) * 2.0
	var x := [r.position.x, r.position.x + m, r.end.x - m, r.end.x]
	var y := [r.position.y, r.position.y + m, r.end.y - m, r.end.y]
	var u := [0.0, k, s.x - k, s.x]
	var v := [0.0, k, s.y - k, s.y]
	var id := t.get_rid()
	for j in 3:
		if y[j + 1] - y[j] < 0.01:
			continue
		for i in 3:
			if x[i + 1] - x[i] < 0.01:
				continue
			RenderingServer.canvas_item_add_texture_rect_region(ci, Rect2(x[i], y[j], x[i + 1] - x[i], y[j + 1] - y[j]), id, Rect2(u[i], v[j], u[i + 1] - u[i], v[j + 1] - v[j]), col, false, false)
