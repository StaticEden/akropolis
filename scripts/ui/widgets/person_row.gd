class_name PersonRow
extends RowPick
## One adventurer in a list: class tile, level, name with guild tag, title or activity on the right. Right click: menu.

func _init(p: Dictionary, sel: bool, cb: Callable, note := "") -> void:
	super(sel, cb, Vector2(8, 4), func() -> void: HUD.inspect(p.get("id")))
	var cls := String(p.get("cls", ""))
	var off: bool = p.get("online", true) == false
	row.add_child(ClassTile.new(cls, 28))
	var lv := Ui.label("Lv%d" % int(p.get("level", 1)), Ui.S_SMALL, Ui.MUTED)
	lv.custom_minimum_size.x = 36
	row.add_child(lv)
	var col := Ui.FAINT if off else (Ui.PARTY_CYAN if Soc.in_party(p.get("id")) else Ui.PLAYER_BLUE)
	var tag := String(p.get("tag", ""))
	row.add_child(Ui.ellipsis(Ui.label(String(p.get("name", "")) + (" «%s»" % tag if tag != "" else ""), Ui.S_BODY, col, 500)))
	row.add_child(Ui.label(note, Ui.S_SMALL, Ui.MUTED))
	alt.connect(func() -> void: CtxMenu.person(p))


class ClassTile extends Control:
	var _c := ""

	func _init(cls: String, px: float) -> void:
		_c = cls
		custom_minimum_size = Vector2(px, px)
		size_flags_vertical = SIZE_SHRINK_CENTER
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, custom_minimum_size)
		draw_rect(r.grow(-1), Ui.ROLE.get(_c, Ui.SLATE_HI))
		Icons.draw(self, "emblem_" + _c if Icons.has("emblem_" + _c) else "class_" + _c, r.grow(-2))
		Ui.patch(self, "slot_over", r)
