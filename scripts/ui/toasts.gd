class_name Toasts
extends VBoxContainer
## Short notices stacked from the bottom up. Used twice: loot (right) and quest messages (centre).

var limit := 5
var hold := 4.0
var centered := false


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", 6)
	alignment = ALIGNMENT_END
	theme = UIStyle.theme()


func add(icon: String, title: String, sub: String, col: Color) -> void:
	while get_child_count() >= limit:
		var old := get_child(0)
		remove_child(old)
		old.queue_free()
	var p := UIStyle.panel("hud")
	var b := p.get_theme_stylebox("panel") as LacquerBox
	b.accent = col
	b.set_margins(14, 7)
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = SIZE_SHRINK_CENTER if centered else SIZE_SHRINK_END
	var h := UIStyle.hbox(12)
	p.add_child(h)
	if icon != "":
		h.add_child(Icons.rect(icon, 46 if sub != "" else 36))
	var v := UIStyle.vbox(-2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var max_w := 460.0 if centered else 330.0
	for l: Label in [UIStyle.label(title, UIStyle.S_BODY, col, 700)] + ([UIStyle.label(sub, UIStyle.S_SMALL, UIStyle.IVORY)] if sub != "" else []):
		if l.get_combined_minimum_size().x > max_w:
			UIStyle.wrap(l, max_w)
		v.add_child(l)
	h.add_child(v)
	add_child(p)
	p.modulate.a = 0.0
	var t := p.create_tween()
	t.tween_property(p, "modulate:a", 1.0, 0.15)
	t.tween_interval(hold)
	t.tween_property(p, "modulate:a", 0.0, 0.25)
	t.tween_callback(p.queue_free)
