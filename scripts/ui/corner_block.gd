class_name CornerBlock
extends Control
## Bottom right: the bag as a field of tiny lights, the menu row, what you own in coin.

signal wanted(id: String)

const W := 392.0
const COLS := 16
const ROWS := 3
const DOT := 7.0

var _sig := ""
var _bag := []
var _gold := -1.0
var _dust := -1.0
var _t := 0.0


func _init() -> void:
	theme = Ui.theme()
	custom_minimum_size = Vector2(W, 118)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var x := W - HUD.MENU.size() * 30.0
	for m: Array in HUD.MENU:
		var b := RoundButton.new("glyph_" + String(m[0]), 28, m[1], m[2])
		b.position = Vector2(x, 46)
		b.pressed.connect(func() -> void: wanted.emit(m[0]))
		add_child(b)
		x += 30.0


func refresh() -> void:
	_bag = Game.bag().map(func(e: Dictionary) -> int: return int(DB.ITEMS.get(e.id, {}).get("rarity", 0))) if not Game.char.is_empty() else []
	queue_redraw()


func _process(dt: float) -> void:
	if Game.char.is_empty():
		return
	var g := float(Game.char.gold)
	var d := float(Game.char.stardust)
	if _gold < 0.0:
		_gold = g
		_dust = d
		queue_redraw()
	if _gold != g or _dust != d:
		_gold = g if absf(g - _gold) < 1.5 else lerpf(_gold, g, 1.0 - exp(-dt * 9.0))
		_dust = d if absf(d - _dust) < 1.0 else lerpf(_dust, d, 1.0 - exp(-dt * 9.0))
		queue_redraw()


func _draw() -> void:
	var o := Vector2(W - COLS * DOT - 3 * 5.0 - 4, 12)
	for i in Game.BAG_SIZE:
		var c := i % COLS
		var p := o + Vector2(c * DOT + (c / 4) * 5.0, (i / COLS) * DOT)
		draw_rect(Rect2(p - Vector2(0.7, 0.7), Vector2(6.4, 6.4)), Color(Ui.INK, 0.6))
		var col := Color(0.36, 0.38, 0.40, 0.75)
		if i < _bag.size():
			col = [Color("8fc3cf"), Color("86c878"), Color("5f9fe8"), Color("b985ea")][clampi(_bag[i], 0, 3)]
		draw_rect(Rect2(p, Vector2(5, 5)), col)
	var x := W - 6.0
	Icons.draw(self, "gold", Rect2(x - 26, 82, 26, 26))
	x -= 33 + Ui.text(self, Vector2(x - 33, 103), Ui.num(_gold), 21, Ui.COIN, 400, 1, true)
	Icons.draw(self, "stardust", Rect2(x - 40, 84, 22, 22))
	Ui.text(self, Vector2(x - 46, 103), Ui.num(_dust), 21, Ui.DUST, 400, 1, true)
