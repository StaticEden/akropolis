class_name EmoteWheel
extends Control
## Radial emote picker. Hold X, point, let go; or tap X and click. Never pauses anything.

const R0 := 92.0
const R1 := 268.0
const ICONS := {"dance_1": "noodle_legs", "dance_2": "elbow_storm", "dance_3": "moon_shuffle", "dance_4": "lobster_groove", "dance_5": "victory_lap", "dance_6": "encore"} ## others: emote_<id>

var _ids: Array = []
var _sel := -1
var _t := 0.0
var _held := false


func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	mouse_force_pass_scroll_events = false
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	visible = false


func open() -> void:
	var p: Object = Game.player
	if visible or not is_instance_valid(p) or p.dead:
		return
	if p.in_combat() or p.mounted:
		Game.log_line.emit("Now is not the time to express yourself.", "error")
		return
	_ids = Game.EMOTES.keys()
	_sel = -1
	_t = 0.0
	_held = true
	visible = true
	Game.set_ui_open("emotes", true)
	UIStyle.sfx("ui_open")


func close(pick := false) -> void:
	if not visible:
		return
	visible = false
	Game.set_ui_open("emotes", false)
	if pick and _sel >= 0 and is_instance_valid(Game.player):
		Game.player.emote(_ids[_sel])


## Key let go: after a real hold the pointed emote plays; after a tap the wheel stays for the mouse.
func released() -> void:
	if visible and _held:
		_held = false
		if _t > 0.28:
			close(true)


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	var v := get_local_mouse_position() - size * 0.5
	var n := -1
	if v.length() > R0 * 0.7:
		n = int(fposmod(v.angle() + PI * 0.5 + PI / _ids.size(), TAU) / TAU * _ids.size())
	if n != _sel:
		_sel = n
		if n >= 0:
			UIStyle.sfx("ui_hover")
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		accept_event()
		close(e.button_index == MOUSE_BUTTON_LEFT)


func _draw() -> void:
	var c := size * 0.5
	var k := Banner._out(_t / 0.18)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.06, 0.03, 0.18, 0.34 * k))
	var n := _ids.size()
	for i in n:
		var a0 := TAU * (i - 0.5) / n - PI * 0.5 + 0.022
		var a1 := TAU * (i + 0.5) / n - PI * 0.5 - 0.022
		var on := i == _sel
		var r1 := (R1 + (20.0 if on else 0.0)) * k
		var pts := PackedVector2Array()
		for j in 7:
			pts.append(c + Vector2.from_angle(lerpf(a0, a1, j / 6.0)) * r1)
		for j in 7:
			pts.append(c + Vector2.from_angle(lerpf(a1, a0, j / 6.0)) * R0 * k)
		draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 8.0, true)
		draw_colored_polygon(pts, Color("ffc247") if on else (Color("372c7c", 0.96) if i % 2 else Color("2a2160", 0.96)))
		draw_polyline(LacquerBox.closed(pts), UIStyle.PAPER, 3.5 if on else 2.0, true)
		var m := c + Vector2.from_angle((a0 + a1) * 0.5) * (r1 + R0 * k) * 0.535
		var s := 60.0 if on else 52.0
		Icons.draw(self, ICONS.get(_ids[i], "emote_" + String(_ids[i])), Rect2(m - Vector2(s, s) * 0.5, Vector2(s, s)))
		draw_rect(Rect2(m - Vector2(s, s) * 0.5, Vector2(s, s)), UIStyle.INK, false, 4.0)
	draw_circle(c, (R0 - 10) * k, UIStyle.INK, true, -1.0, true)
	draw_circle(c, (R0 - 14) * k, UIStyle.CORAL if _sel >= 0 else UIStyle.LACQUER, true, -1.0, true)
	draw_arc(c, (R0 - 14) * k, 0, TAU, 48, UIStyle.PAPER, 3.0, true)
	var f := UIStyle.font(800, true)
	var ls := CosCard._wrap2(f, String(Game.EMOTES[_ids[_sel]]) if _sel >= 0 else "Emotes", 19, 142.0, 3)
	for i in ls.size():
		HudParts.text_c(self, f, c + Vector2(0, 8 + (i - (ls.size() - 1) * 0.5) * 23), ls[i], 19, UIStyle.PAPER, 0)
