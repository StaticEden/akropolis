@tool
class_name LacquerBox
extends StyleBox
## Chamfered lacquer panel with a hairline bronze edge. Drawn, not textured, so it is crisp at any scale.

var top := Color("1e1b28", 0.95)
var bottom := Color("14121c", 0.97)
var line := Color("a87a45")
var line_width := 1.5
var cut := 10.0
var inner := false
var shadow := 0.0
var grow := 0.0
var accent := Color.TRANSPARENT ## optional 4 px bar on the left edge


func set_margins(h: float, v: float) -> void:
	content_margin_left = h
	content_margin_right = h
	content_margin_top = v
	content_margin_bottom = v


static func outline(r: Rect2, c: float) -> PackedVector2Array:
	c = minf(c, minf(r.size.x, r.size.y) * 0.5)
	var e := r.end
	return PackedVector2Array([
		Vector2(r.position.x + c, r.position.y), Vector2(e.x - c, r.position.y),
		Vector2(e.x, r.position.y + c), Vector2(e.x, e.y - c),
		Vector2(e.x - c, e.y), Vector2(r.position.x + c, e.y),
		Vector2(r.position.x, e.y - c), Vector2(r.position.x, r.position.y + c)])


func _draw(ci: RID, rect: Rect2) -> void:
	var r := rect.grow(grow)
	if r.size.x < 2.0 or r.size.y < 2.0:
		return
	if shadow > 0.0:
		for i in 10:
			var k := shadow * (i + 1) / 10.0
			RenderingServer.canvas_item_add_polygon(ci, outline(Rect2(r.position + Vector2(0, shadow * 0.25), r.size).grow(k), cut + k),
				PackedColorArray([Color(0, 0, 0, 0.042)]))
	var pts := outline(r, cut)
	if top.a > 0.0 or bottom.a > 0.0:
		var cols := PackedColorArray()
		for p in pts:
			cols.append(top.lerp(bottom, clampf((p.y - r.position.y) / r.size.y, 0.0, 1.0)))
		RenderingServer.canvas_item_add_polygon(ci, pts, cols)
	if accent.a > 0.0:
		RenderingServer.canvas_item_add_rect(ci, Rect2(r.position + Vector2(0, cut), Vector2(4, r.size.y - cut * 2.0)), accent)
	if line.a > 0.0 and line_width > 0.0:
		pts.append(pts[0])
		RenderingServer.canvas_item_add_polyline(ci, pts, PackedColorArray([line]), line_width, true)
	if inner:
		var q := outline(r.grow(-6.0), cut - 2.0)
		q.append(q[0])
		RenderingServer.canvas_item_add_polyline(ci, q, PackedColorArray([Color(line, line.a * 0.28)]), 1.0, true)
