class_name FountainWindow
extends GameWindow
## The Fortune Fountain: 10 Stardust, one look you do not own yet, odds in plain sight. No real money anywhere.

var _art: Water
var _odds: VBoxContainer
var _dust: Label
var _go: Button
var _wear: Button
var _msg: Label
var _won := ""


func _init() -> void:
	super("fountain", "Fortune Fountain", Vector2(760, 0), Vector2(0.5, 0.36))


func build() -> void:
	_dust = Ui.label("0", 19, Ui.DUST, 400, true)
	head_right.add_child(_dust)
	head_right.add_child(Icons.rect("stardust", 20))
	var row := Ui.hbox(18)
	body.add_child(row)
	var p := Ui.panel("well", 2, 2)
	_art = Water.new()
	p.add_child(_art)
	row.add_child(p)
	var r := Ui.vbox(9)
	r.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(r)
	r.add_child(Ui.section("Your odds"))
	_odds = Ui.vbox(4)
	r.add_child(_odds)
	r.add_child(Ui.wrap(Ui.label("It only gives what you do not own, and never repeats itself, unlike some philosophers.", Ui.S_SMALL, Ui.MUTED), 280))
	r.add_child(Ui.wrap(Ui.label("Stardust comes from quests, bounties, chests, achievements and star shards. It cannot be bought.", Ui.S_SMALL, Ui.MUTED), 280))
	r.add_child(Ui.spacer())
	_msg = Ui.wrap(Ui.label("", Ui.S_BODY, Ui.IVORY), 280)
	r.add_child(_msg)
	_wear = Ui.button("Wear it now", func() -> void:
		Game.cos_wear(_won)
		_wear.visible = false
		_msg.text = "It suits you.")
	_wear.visible = false
	r.add_child(_wear)
	_go = Ui.button("Toss in %d Stardust" % Game.FOUNTAIN_COST, _draw_one, 0, 42)
	r.add_child(_go)


func open() -> void:
	_won = ""
	if _art:
		_art.reset()
		_msg.text = ""
		_wear.visible = false
	super()


func refresh() -> void:
	if not Game.char.has("cos"):
		return
	_dust.text = Ui.num(Game.char.stardust)
	Ui.clear(_odds)
	var left := 0
	for o: Dictionary in Game.fountain_odds():
		var b := ThinBar.new(Ui.RARITY[int(o.rarity)])
		b.put(float(o.chance), "%s, %s" % [DB.RARITY_NAMES[int(o.rarity)], "%d left" % int(o.left) if int(o.left) > 0 else "all yours"], "%.1f%%" % (float(o.chance) * 100.0))
		_odds.add_child(b)
		left += int(o.left)
	_go.disabled = left == 0 or int(Game.char.stardust) < Game.FOUNTAIN_COST or _art.busy()
	if left == 0:
		_go.text = "You own everything"
	elif int(Game.char.stardust) < Game.FOUNTAIN_COST and _won == "":
		_msg.text = "You need %d more Stardust." % (Game.FOUNTAIN_COST - int(Game.char.stardust))


func _draw_one() -> void:
	var i: String = Game.fountain_draw()
	if i == "":
		return
	_won = i
	_wear.visible = false
	_msg.text = ""
	_art.reveal(DB.COSMETICS[i], func() -> void:
		_msg.text = "%s. %s" % [DB.COSMETICS[i].name, DB.COSMETICS[i].desc]
		_wear.visible = true
		mark_dirty())
	mark_dirty()


## Dark water seen from above: rings, drifting light, and what comes up.
class Water extends ColorRect:
	var _rt := -1.0
	var _item := {}
	var _cb := Callable()
	var _top: Control

	func _init() -> void:
		custom_minimum_size = Vector2(400, 420)
		mouse_filter = MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/ui_water.gdshader")
		material = m
		_top = Control.new()
		_top.set_anchors_preset(PRESET_FULL_RECT)
		_top.mouse_filter = MOUSE_FILTER_IGNORE
		_top.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_top.draw.connect(_draw_top)
		add_child(_top)

	func reset() -> void:
		_item = {}
		_rt = -1.0
		material.set_shader_parameter("drop", -1.0)
		_top.queue_redraw()

	func busy() -> bool:
		return _rt >= 0.0 and _rt < 2.2

	func reveal(it: Dictionary, cb: Callable) -> void:
		_item = it
		_cb = cb
		_rt = 0.0
		material.set_shader_parameter("tint", Ui.RARITY[clampi(int(it.rarity), 0, 3)])

	func _process(dt: float) -> void:
		if _rt < 0.0:
			return
		var was := _rt
		_rt += dt
		material.set_shader_parameter("drop", _rt)
		if _rt < 3.2:
			_top.queue_redraw()
		if was < 2.2 and _rt >= 2.2 and _cb.is_valid():
			_cb.call()

	func _draw_top() -> void:
		if _item.is_empty() or _rt < 1.1:
			return
		var k := Herald._ease((_rt - 1.1) / 1.1)
		var c := size * 0.5 + Vector2(0, 26.0 * (1.0 - k) - 14.0)
		var s := 128.0 * (0.86 + 0.14 * k)
		var col: Color = Ui.RARITY[clampi(int(_item.rarity), 0, 3)]
		_top.draw_texture_rect(Ui.tex("soft"), Rect2(c - Vector2(170, 170), Vector2(340, 340)), false, Color(col, 0.5 * k))
		var r := Rect2(c - Vector2(s, s) * 0.5, Vector2(s, s))
		Icons.draw(_top, String(_item.icon), r.grow(-2), Color(1, 1, 1, k))
		Ui.patch(_top, "slot_over", r, Color(1, 1, 1, k))
		Ui.patch(_top, "slot_rim", r, Color(col, k))
		Ui.text(_top, c + Vector2(0, s * 0.5 + 40), String(_item.name), 25, Color(col.lightened(0.2), k), 400, 0, true, 1.2)
		Ui.rule(_top, c + Vector2(0, s * 0.5 + 52), 120.0 * k, Color(Ui.BRONZE_HI, 0.8 * k))
