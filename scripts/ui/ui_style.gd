class_name UIStyle
extends RefCounted
## Old name of the style class, kept for callers outside the interface (boot.gd). New code uses `Ui`.

static func font(weight := 500, display := false) -> Font:
	return Ui.font(weight, display)


static func theme() -> Theme:
	return Ui.theme()
