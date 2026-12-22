class_name Numbers
extends Control
## Damage and healing: small, crisp, stacked beside whoever was hit. Each number is drawn once and then only moved.

const MAX := 40
const LOOK := {"hit": ["f6f1e2", 22], "crit": ["ffd98a", 28], "hurt": ["f58a6c", 22], "heal": ["a6dd8c", 22], "dot": ["d3b4ea", 17], "miss": ["c9ccd0", 17], "perfect": ["a9e6e0", 20]}

var _l: Array[Num] = []


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_FULL_RECT)


func add(pos: Vector3, amount: int, kind: String) -> void:
	if not bool(SettingsPanel.get_value("damage_numbers")):
		return
	if _l.size() >= MAX:
		_l.pop_front().queue_free()
	# numbers on the same spot queue up in a column instead of covering each other
	var slot := 0
	var foe := kind in ["hit", "crit", "dot", "miss"]
	for n in _l:
		if n.at.distance_squared_to(pos) < 2.5 and n.foe == foe and n.t < 0.5:
			slot = maxi(slot, n.slot + 1)
	var n := Num.new()
	n.at = pos
	n.foe = foe
	n.slot = slot % 7
	n.kind = kind
	var s := Ui.num(amount)
	match kind:
		"heal": s = "+" + s
		"miss": s = "Immune"
		"perfect": s = "Perfect dodge"
	n.s = s
	_l.append(n)
	add_child(n)


func _process(dt: float) -> void:
	if _l.is_empty():
		return
	var cam := get_viewport().get_camera_3d()
	var i := 0
	while i < _l.size():
		var n := _l[i]
		n.t += dt
		if n.t > 1.35 or cam == null:
			n.queue_free()
			_l.remove_at(i)
			continue
		i += 1
		n.visible = not cam.is_position_behind(n.at)
		if not n.visible:
			continue
		var side := 1.0 if n.foe else -1.0
		if n.kind == "perfect":
			side = 0.0
		var k := 1.0 - pow(1.0 - clampf(n.t / 0.18, 0.0, 1.0), 3.0)
		var p := cam.unproject_position(n.at)
		n.position = (p + Vector2(side * (34.0 + 10.0 * k), -14.0 - n.slot * 21.0 - 12.0 * n.t - 8.0 * k)).round()
		n.modulate.a = k * clampf((1.35 - n.t) / 0.4, 0.0, 1.0)


class Num extends Control:
	var at := Vector3.ZERO
	var foe := true
	var slot := 0
	var kind := "hit"
	var s := ""
	var t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var l: Array = Numbers.LOOK.get(kind, Numbers.LOOK.hit)
		var al := 0 if kind == "perfect" else (-1 if foe else 1)
		var w := Ui.text(self, Vector2.ZERO, s, l[1], Color(l[0]), 400, al, true, 1.25)
		if kind == "crit":
			Ui.text(self, Vector2(w + 5, -1), "critical", 13, Color("ffd98a"), 500)
