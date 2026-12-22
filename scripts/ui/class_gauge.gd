class_name ClassGauge
extends Control
## The class resource as a small crafted piece: seal with the class emblem, a channel of moving light, the number beside it.
## Dancers also get their three steps as set stones.

const STEP_ICONS := {"noodle": "noodle_legs", "elbow": "elbow_storm", "moon": "moon_shuffle", "lobster": "lobster_groove", "slide": "gravity_slide"}
const HINTS := [""]

var _light: TextureRect
var _mat: ShaderMaterial
var _top: Control
var _cls := ""
var _v := -1
var _shown := 0.0
var _steps: Array = []


func _init() -> void:
	custom_minimum_size = Vector2(214, 50)
	mouse_filter = MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_light = TextureRect.new()
	_light.texture = Ui.tex("gauge_mask")
	_light.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_light.size = Vector2(214, 50)
	_light.mouse_filter = MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/ui_glass.gdshader")
	var n := FastNoiseLite.new()
	n.frequency = 0.02
	n.fractal_octaves = 3
	var nt := NoiseTexture2D.new()
	nt.noise = n
	nt.seamless = true
	nt.width = 128
	nt.height = 128
	_mat.set_shader_parameter("noise_tex", nt)
	_mat.set_shader_parameter("f", 0.0)
	_light.material = _mat
	add_child(_light)
	_top = Control.new()
	_top.mouse_filter = MOUSE_FILTER_IGNORE
	_top.draw.connect(_draw_top)
	add_child(_top)
	mouse_entered.connect(func() -> void:
		var c: Dictionary = DB.CLASSES.get(_cls, {})
		UITip.show_text(self, String(c.get("resource", "")), String(c.get("resource_desc", ""))))
	mouse_exited.connect(func() -> void: UITip.hide_for(self))


func _process(dt: float) -> void:
	var p: Object = Game.player
	if not is_instance_valid(p) or not is_visible_in_tree():
		return
	var cls := String(Game.char.cls)
	if cls != _cls:
		_cls = cls
		var c: Color = DB.CLASSES[cls].color
		_mat.set_shader_parameter("col", Color.from_hsv(c.h, minf(1.0, c.s * 1.15), c.v))
		_top.queue_redraw()
	var v := float(p.resource)
	if absf(v - _shown) > 0.05:
		_shown = lerpf(_shown, v, 1.0 - exp(-dt * 10.0))
		if absf(v - _shown) < 0.1:
			_shown = v
		_mat.set_shader_parameter("f", _shown / 100.0)
	if int(v) != _v:
		_v = int(v)
		_mat.set_shader_parameter("hot", 1.0 if (_v >= 100 or cls == "crackhead" and _v >= 80) else 0.0)
		_top.queue_redraw()
	if cls == "dancer" and p.steps != _steps:
		_steps = p.steps.duplicate()
		_top.queue_redraw()


func _draw() -> void:
	draw_texture_rect(Ui.tex("gauge_bed"), Rect2(0, 0, 214, 50), false)


func _draw_top() -> void:
	_top.draw_texture_rect(Ui.tex("gauge"), Rect2(0, 0, 214, 50), false)
	Icons.draw(_top, "emblem_" + _cls if Icons.has("emblem_" + _cls) else "class_" + _cls, Rect2(8, 8, 34, 34))
	Ui.text(_top, Vector2(196, 47), str(maxi(_v, 0)), 19, Ui.IVORY, 400, 1, true)
	Ui.text(_top, Vector2(64, 46), String(DB.CLASSES.get(_cls, {}).get("resource", "")), 13, Ui.GOLD, 500)
	if _cls == "dancer":
		for i in 3:
			var c := Vector2(76 + i * 30, 4)
			_top.draw_circle(c, 11, Color(Ui.INK, 0.85), true, -1, true)
			if i < _steps.size():
				Icons.draw(_top, String(STEP_ICONS.get(_steps[i], "")), Rect2(c - Vector2(8, 8), Vector2(16, 16)))
			_top.draw_arc(c, 10, 0, TAU, 28, Ui.BRONZE_HI if i < _steps.size() else Ui.BRONZE_LO, 1.6, true)
