class_name CtxMenu
extends PanelContainer
## Small menu at the pointer for people: target, inspect, invite, wave.

static var inst: CtxMenu
var _v: VBoxContainer


func _init() -> void:
	theme = Ui.theme()
	add_theme_stylebox_override("panel", Ui.box("tip", 6, 7))
	visible = false
	z_index = 90
	_v = Ui.vbox(1)
	add_child(_v)


func _enter_tree() -> void:
	inst = self


func _exit_tree() -> void:
	if inst == self:
		inst = null


## m: {id, name, cls, level, node}
static func person(m: Dictionary) -> void:
	if inst == null:
		return
	var id: Variant = m.get("id")
	var u: Variant = m.get("node")
	var me: bool = is_instance_valid(u) and u == Game.player
	var l := []
	if is_instance_valid(u):
		l.append(["Target", func() -> void: Game.set_target(u)])
	if me:
		l.append(["Character", func() -> void: HUD.open("character")])
		if Soc.party().size() > 1:
			l.append(["Leave party", Soc.leave])
	else:
		l.append(["Inspect", func() -> void: HUD.inspect(id)])
		if Soc.in_party(id):
			l.append(["Remove from party", Soc.kick.bind(id)])
		else:
			l.append(["Invite to party", func() -> void: HUD.invite(id)])
		l.append(["Wave", func() -> void:
			if is_instance_valid(u):
				Game.set_target(u)
			ChatBox.emote("wave")])
	inst.show_list(String(m.get("name", "")), l)


func show_list(head: String, l: Array) -> void:
	Ui.clear(_v)
	var t := Ui.label(head, 14, Ui.GOLD, 500)
	var mc := MarginContainer.new()
	mc.add_theme_constant_override("margin_left", 10)
	mc.add_theme_constant_override("margin_right", 10)
	mc.add_child(t)
	_v.add_child(mc)
	_v.add_child(UITip.Line.new())
	for e: Array in l:
		var r := RowPick.new(false, func() -> void:
			visible = false
			(e[1] as Callable).call(), Vector2(10, 4))
		r.row.add_child(Ui.label(e[0]))
		r.custom_minimum_size.x = 170
		_v.add_child(r)
	visible = true
	reset_size()
	position = get_global_mouse_position().clamp(Vector2(4, 4), get_viewport_rect().size - get_combined_minimum_size() - Vector2(4, 4)).round()
	move_to_front()


func _input(e: InputEvent) -> void:
	if visible and (e is InputEventMouseButton and e.pressed and not get_global_rect().has_point(e.position) or e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE):
		visible = false
		if e is InputEventKey:
			get_viewport().set_input_as_handled()
