class_name DeathScreen
extends Control

const LINES := ["The marble is cold. You had noticed.", "Someone will tell this story. Not flatteringly.", "Your ancestors are pretending not to know you.",
	"The gods saw that. All of them.", "Technically, you are now part of the scenery."]

var _sub: Label


func _init() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	theme = Ui.theme()
	visible = false
	mouse_filter = MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var c := CenterContainer.new()
	c.set_anchors_preset(PRESET_FULL_RECT)
	c.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(c)
	var v := Ui.vbox(14)
	c.add_child(v)
	v.add_child(Ui.gap(150))
	_sub = Ui.halo("", Ui.S_LEAD, Ui.IVORY, 400)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(_sub)
	var b := Ui.button("Return to the nearest Aetherstone", func() -> void: Game.respawn(), 340, 42)
	b.size_flags_horizontal = SIZE_SHRINK_CENTER
	v.add_child(b)
	var n := Ui.halo("You keep your gear, gold and experience.", Ui.S_SMALL, Ui.MUTED, 400)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)


func appear() -> void:
	_sub.text = LINES.pick_random()
	visible = true
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.9)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.012, 0.012, 0.66))
	var c := size * 0.5 - Vector2(0, 70)
	draw_texture_rect(Ui.tex("soft"), Rect2(c - Vector2(900, 260), Vector2(1800, 520)), false, Color(0.0, 0.0, 0.0, 0.7))
	var f := Ui.font(400, true)
	var s := "You have fallen"
	var x := 0.0
	var w := 0.0
	for ch in s:
		w += f.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x + 7.0
	for ch in s:
		draw_string(f, c + Vector2(x - w * 0.5, 14), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, 64, Color("d8a08c"))
		x += f.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x + 7.0
	Ui.ray(self, c + Vector2(-62, 44), c + Vector2(-420, 44), Color("a05a48"), 1.3)
	Ui.ray(self, c + Vector2(62, 44), c + Vector2(420, 44), Color("a05a48"), 1.3)
	draw_texture_rect(Ui.tex("rule"), Rect2(c + Vector2(-60, 32), Vector2(120, 24)), false)
