class_name QuestStrip
extends Control
## Top left: the main story quest you are on, a seal and a plate. The first side quest waits underneath in small print.

signal pressed

const W := 326.0
var _name := ""
var _side := ""
var _hover := false


func _init() -> void:
	custom_minimum_size = Vector2(W, 78)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_entered.connect(func() -> void: _hover = true; queue_redraw())
	mouse_exited.connect(func() -> void: _hover = false; queue_redraw())


func _has_point(p: Vector2) -> bool:
	return Rect2(0, 6, W, 46).has_point(p)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		pressed.emit()


func refresh() -> void:
	var m := ""
	var s := ""
	if not Game.char.is_empty():
		for q: Dictionary in Game.tracked_quests():
			if q.main and m == "":
				m = q.name
			elif not q.main and s == "":
				s = q.name
		if m == "":
			var c := QuestGuide.current()
			if DB.QUESTS.has(c):
				m = DB.QUESTS[c].name
	if m != _name or s != _side:
		_name = m
		_side = s
		queue_redraw()


func _draw() -> void:
	Ui.text(self, Vector2(56, 13), "Current Main Quest", 14, Ui.IVORY, 500)
	Ui.patch(self, "ribbon", Rect2(34, 20, W - 36, 28), Color(1.25, 1.22, 1.15) if _hover else Color.WHITE)
	draw_texture_rect(Ui.tex("medal"), Rect2(0, 3, 58, 58), false)
	Ui.text(self, Vector2(64, 39), _name if _name != "" else "The road is quiet", 16, Ui.GOLD, 500, -1, false, 0.5, W - 96)
	if _side != "":
		draw_texture_rect(Ui.tex("diamond"), Rect2(62, 57, 12, 12), false)
		Ui.text(self, Vector2(80, 68), _side, 14, Ui.IVORY, 500, -1, false, 1.0, W - 100)
