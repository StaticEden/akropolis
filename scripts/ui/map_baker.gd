class_name MapBaker
extends Node
## Builds the world map from the real terrain: samples ground height and collision from above, a few ms per frame.
## The finished texture is kept for the session.

const RECT := Rect2(-220, -470, 440, 940) ## world x,z covered
const STEP := 1.25

static var texture: ImageTexture
static var done := false

var _img: Image
var _i := 0
var _w := int(RECT.size.x / STEP)
var _h := int(RECT.size.y / STEP)
var _prev: PackedFloat32Array


static func to_uv(p: Vector3) -> Vector2:
	return Vector2((p.x - RECT.position.x) / RECT.size.x, (p.z - RECT.position.y) / RECT.size.y)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	if done:
		set_physics_process(false)
		return
	_img = Image.create(_w, _h, false, Image.FORMAT_RGBA8)
	_img.fill(Color("2f6f80"))
	texture = ImageTexture.create_from_image(_img)
	_prev.resize(_w)


func _physics_process(_dt: float) -> void:
	var world: Node = Game.world
	if world == null or not is_instance_valid(world) or not world.has_method("ground_height"):
		return
	var space := (world as Node3D).get_world_3d().direct_space_state
	var end := Time.get_ticks_usec() + 1800
	var q := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, 1)
	while _i < _w * _h:
		var ix := _i % _w
		var iz := _i / _w
		var x := RECT.position.x + (ix + 0.5) * STEP
		var z := RECT.position.y + (iz + 0.5) * STEP
		var g: float = world.ground_height(x, z)
		q.from = Vector3(x, 400, z)
		q.to = Vector3(x, -80, z)
		var hit := space.intersect_ray(q)
		var top: float = maxf(g, hit.position.y) if not hit.is_empty() else g
		var left: float = _prev[ix - 1] if ix > 0 else top
		var up: float = _prev[ix]
		_prev[ix] = top
		_img.set_pixel(ix, iz, _shade(x, z, g, top, clampf((top - left) + (top - up), -4.0, 4.0)))
		_i += 1
		if Time.get_ticks_usec() > end:
			break
	if _i >= _w * _h:
		_decorate()
		done = true
		texture.update(_img)
		set_physics_process(false)
	elif Engine.get_physics_frames() % 30 == 0:
		texture.update(_img)


func _shade(x: float, z: float, g: float, top: float, slope: float) -> Color:
	if g < 0.3 and top < 0.6:
		return Color("3b8794").lerp(Color("1f5870"), clampf(-g / 9.0, 0.0, 1.0))
	var c: Color
	var snow := clampf((g - 44.0) / 34.0, 0.0, 1.0) if z < -90.0 else 0.0
	if absf(z) <= 92.0 and Vector2(x, z).length() < 104.0:
		c = Color("dccfae")
	elif z < 0.0:
		c = Color("93996f").lerp(Color("eef1f3"), snow)
	else:
		c = Color("a9a665").lerp(Color("cdb882"), clampf(sin(x * 0.05) * sin(z * 0.04) * 0.5 + 0.4, 0.0, 1.0))
	if top > g + 1.8:
		c = Color("bd6644") if absf(z) < 92.0 else Color("a59b88")
	return c.lightened(clampf(slope * 0.10, 0.0, 0.35)) if slope > 0.0 else c.darkened(clampf(-slope * 0.13, 0.0, 0.45))


## Roads, water and trees come from the world layout file when it exists.
func _decorate() -> void:
	const LAYOUT := "res://assets/models/world/layout.json"
	if not ResourceLoader.exists(LAYOUT):
		return
	var js := load(LAYOUT) as JSON
	if js == null or not (js.data is Dictionary):
		return
	var d: Dictionary = js.data
	for k in ["creek", "frozen"]:
		var pts: Array = d.get(k, [])
		for i in maxi(0, pts.size() - 1):
			_stroke(Vector2(pts[i][0], pts[i][2]), Vector2(pts[i + 1][0], pts[i + 1][2]), 3.4, Color("4d95a3") if k == "creek" else Color("b9dcea"))
	var roads: Dictionary = d.get("roads", {})
	for r in roads.values():
		for i in maxi(0, r.size() - 1):
			_stroke(Vector2(r[i][0], r[i][1]), Vector2(r[i + 1][0], r[i + 1][1]), 2.3, Color("f0e2bd"))
	var kits: Dictionary = d.get("kits", {})
	for k: String in kits:
		var col := Color.TRANSPARENT
		var rad := 2.2
		if k.begins_with("olive"): col = Color("6f8248")
		elif k.begins_with("cypress"):
			col = Color("3f5f3d")
			rad = 1.5
		elif k.begins_with("pine"): col = Color("4a6a5c")
		if col.a == 0.0:
			continue
		for t: Array in kits[k]:
			_blot(Vector2(t[0] + 1.2, t[2] + 1.2), rad, Color(0.15, 0.12, 0.2), 0.35)
			_blot(Vector2(t[0], t[2]), rad, col, 0.85)


func _stroke(a: Vector2, b: Vector2, r: float, c: Color) -> void:
	var n := maxi(1, ceili(a.distance_to(b) / STEP))
	for i in n:
		_blot(a.lerp(b, float(i) / n), r, c, 0.55)


func _blot(p: Vector2, r: float, c: Color, a: float) -> void:
	var q := (p - RECT.position) / STEP
	var k := r / STEP
	for y in range(floori(q.y - k), ceili(q.y + k) + 1):
		for x in range(floori(q.x - k), ceili(q.x + k) + 1):
			if x < 0 or y < 0 or x >= _w or y >= _h:
				continue
			var f := clampf(k - Vector2(x + 0.5, y + 0.5).distance_to(q) + 0.5, 0.0, 1.0)
			if f > 0.0:
				_img.set_pixel(x, y, _img.get_pixel(x, y).lerp(c, f * a))
