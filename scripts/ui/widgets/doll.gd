class_name Doll
extends VBoxContainer
## A person on a dark stage with equipment slots on both sides and a row of tools underneath.
## Shared by Character, Fitting Room and Inspect.

signal slot_clicked(slot: String, item: Dictionary)
signal slot_used(slot: String, item: Dictionary)

const LEFT := ["weapon", "head", "body", "hands"]
const RIGHT := ["legs", "feet", "back", "face"]
const GHOST := {"weapon": "glyph_weapon", "head": "glyph_helmet", "body": "glyph_wardrobe", "hands": "glyph_hands", "legs": "glyph_legs", "feet": "glyph_feet", "back": "glyph_cape", "face": "glyph_glasses"}

var view: ModelView
var cells := {}
var tools: HBoxContainer
var _weapon: RoundButton
var _helm: RoundButton
var _look := {}
var _sig := ""
var show_weapon := true
var show_helm := true


func _init(px := Vector2(250, 370), cell := 46.0) -> void:
	add_theme_constant_override("separation", 8)
	mouse_filter = MOUSE_FILTER_IGNORE
	var h := Ui.hbox(8)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(h)
	var a := Ui.vbox(7)
	h.add_child(a)
	var stage := Ui.panel("well", 2, 2)
	view = ModelView.new(px)
	stage.add_child(view)
	h.add_child(stage)
	var b := Ui.vbox(7)
	h.add_child(b)
	for s: String in LEFT + RIGHT:
		var c := ItemCell.new(cell)
		c.ghost = GHOST[s]
		c.level = true
		c.clicked.connect(func(it: Dictionary) -> void: slot_clicked.emit(s, it))
		c.activated.connect(func(it: Dictionary) -> void: slot_used.emit(s, it))
		cells[s] = c
		(a if s in LEFT else b).add_child(c)
	tools = Ui.hbox(6)
	tools.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(tools)
	_weapon = _tool("glyph_weapon", "Show weapon", func() -> void: show_weapon = not show_weapon; _apply_tools())
	_helm = _tool("glyph_helmet", "Show headgear", func() -> void: show_helm = not show_helm; _apply())
	_tool("glyph_rotate", "Turn around", func() -> void: view.set_yaw(view.yaw() + PI * 0.5))
	_tool("glyph_eye", "Look closer", func() -> void: view.next_zoom())
	_tool("glyph_reset", "Reset view", func() -> void: view.reset())
	_weapon.on = true
	_helm.on = true


func _tool(i: String, nm: String, cb: Callable) -> RoundButton:
	var b := RoundButton.new(i, 27, nm)
	b.pressed.connect(cb)
	tools.add_child(b)
	return b


## a: what Game.appearance() returns; shown: slot -> item for the cells (defaults to the look itself)
func put(a: Dictionary, shown := {}) -> void:
	_look = a
	var eq: Dictionary = a.get("equipment", {})
	for s in cells:
		if s in DB.SLOTS:
			(cells[s] as ItemCell).put(shown.get(s, eq.get(s, {})) if not shown.is_empty() else eq.get(s, {}))
		else:
			(cells[s] as ItemCell).put(shown.get(s, {}))
	_apply()


func _apply() -> void:
	var a := _look.duplicate()
	var eq: Dictionary = (a.get("equipment", {}) as Dictionary).duplicate()
	if not show_helm:
		eq.erase("head")
	a["equipment"] = eq
	var sig := str(a.get("look"), eq.values().map(func(i: Dictionary) -> String: return str(i.get("model", ""), i.get("dye", ""))), a.get("cosmetics"))
	if sig != _sig:
		_sig = sig
		view.show_look(a)
	_apply_tools()


func _apply_tools() -> void:
	_weapon.on = show_weapon
	_helm.on = show_helm
	view.weapon(show_weapon)
