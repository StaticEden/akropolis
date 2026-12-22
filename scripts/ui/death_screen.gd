class_name DeathScreen
extends Control

const LINES := ["The marble is cold. You had noticed.", "Someone will tell this story. Not flatteringly.", "Your ancestors are pretending not to know you.",
	"The gods saw that. All of them.", "Technically, you are now part of the scenery."]

var _sub: Label
var _box: VBoxContainer


func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	theme = UIStyle.theme()
	visible = false
	mouse_filter = MOUSE_FILTER_STOP
	var c := CenterContainer.new()
	c.set_anchors_preset(PRESET_FULL_RECT)
	c.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(c)
	_box = UIStyle.vbox(16)
	c.add_child(_box)
	var t := UIStyle.world_label("You have fallen", 84, UIStyle.PAPER, 800, true)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(t)
	var m := MeanderRule.new()
	m.color = Color("b35a48")
	m.unit = 16
	m.custom_minimum_size = Vector2(560, 20)
	_box.add_child(m)
	_sub = UIStyle.world_label("", UIStyle.S_LEAD, UIStyle.IVORY, 500)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(_sub)
	var b := UIStyle.button("Return to the nearest Aetherstone", func() -> void: Game.respawn(), 420)
	b.size_flags_horizontal = SIZE_SHRINK_CENTER
	_box.add_child(b)
	var n := UIStyle.world_label("You keep your gear, gold and experience.", UIStyle.S_SMALL, UIStyle.MUTED, 500)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(n)


func appear() -> void:
	_sub.text = LINES.pick_random()
	visible = true
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.24)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.10, 0.02, 0.16, 0.70))
	var c := size * 0.5 + Vector2(0, -52)
	var w := size.x
	draw_colored_polygon(PackedVector2Array([Vector2(0, c.y - 96), Vector2(w, c.y - 176), Vector2(w, c.y + 26), Vector2(0, c.y + 106)]), UIStyle.CORAL)
	draw_colored_polygon(PackedVector2Array([Vector2(0, c.y - 82), Vector2(w, c.y - 162), Vector2(w, c.y + 12), Vector2(0, c.y + 92)]), Color("1a0f2c"))
