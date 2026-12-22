class_name MapBaker
extends Node
## Paints the world map from the real terrain: samples ground height and collision from above, a few ms per frame.
## Flat map colours with one light and one violet shadow tone. Finished maps are kept for the session, one per country.

const HOME := Rect2(-220, -470, 440, 940) ## Akropolis: world x,z covered

static var rect := HOME
static var texture: ImageTexture
static var done := false
static var _cache := {} ## map id -> [texture, rect]

var step := 1.25
var _img: Image
var _i := 0
var _w := 0
var _h := 0
var _prev: PackedFloat32Array
var _void := -1e9
var _started := false


static func to_uv(p: Vector3) -> Vector2:
	return Vector2((p.x - rect.position.x) / rect.size.x, (p.z - rect.position.y) / rect.size.y)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	if _cache.has(Game.map_id):
		texture = _cache[Game.map_id][0]
		rect = _cache[Game.map_id][1]
		done = true
		set_physics_process(false)
		return
	done = false
	texture = null


func _begin(world: Node) -> void:
	_started = true
	rect = HOME
	if Game.map_id != "akropolis" and world.get("nx") != null and int(world.nx) > 8:
		rect = Rect2(world.ox, world.oz, world.nx, world.nz)
	if world.get("void_y") != null and float(world.void_y) > -1e8:
		_void = float(world.void_y) + 6.0
	step = maxf(1.0, sqrt(rect.get_area()) / 515.0)
	_w = int(rect.size.x / step)
	_h = int(rect.size.y / step)
	_img = Image.create(_w, _h, false, Image.FORMAT_RGBA8)
	_img.fill(Color("35b3d9") if _void < -1e8 else Color("a9d9fb"))
	texture = ImageTexture.create_from_image(_img)
	_prev.resize(_w)


func _physics_process(_dt: float) -> void:
	var world: Node = Game.world
	if world == null or not is_instance_valid(world) or not world.has_method("ground_height"):
		return
	if not _started:
		_begin(world)
	var space := (world as Node3D).get_world_3d().direct_space_state
	var end := Time.get_ticks_usec() + 1800
	var q := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, 1)
	while _i < _w * _h:
		var ix := _i % _w
		var iz := _i / _w
		var x := rect.position.x + (ix + 0.5) * step
		var z := rect.position.y + (iz + 0.5) * step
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
		_cache[Game.map_id] = [texture, rect]
		texture.update(_img)
		set_physics_process(false)
	elif Engine.get_physics_frames() % 30 == 0:
		texture.update(_img)


func _shade(x: float, z: float, g: float, top: float, slope: float) -> Color:
	if _void > -1e8:
		if top < _void:
			return Color("cdeaff") if sin(x * 0.09 + sin(z * 0.05) * 2.0) + sin(z * 0.11 + x * 0.03) > 0.7 else Color("a9d9fb")
	elif g < 0.3 and top < 0.6:
		return Color("e8fbff") if g > -0.25 else (Color("5fd0e6") if g > -1.6 else (Color("35b3d9") if g > -5.0 else Color("2492c8")))
	var c: Color
	if Game.map_id == "eclipse_palace":
		c = Color("cfc8e6")
	elif Game.map_id != "akropolis":
		c = Color("8edb7c")
	elif absf(z) <= 92.0 and Vector2(x, z).length() < 104.0:
		c = Color("f6e6bf")
	elif z < 0.0:
		c = Color("f4f8ff") if g > 52.0 and z < -90.0 else (Color("a8cfa0") if g > 36.0 else Color("86cf6e"))
	else:
		c = Color("a5dc62") if sin(x * 0.05) * sin(z * 0.04) > 0.1 else Color("8fd35c")
	if top > g + 1.8:
		c = Color("f2745a") if Game.map_id == "akropolis" and absf(z) < 92.0 else Color("d9c9b4")
	if slope > 0.9:
		return c.lightened(0.22)
	if slope < -0.9:
		return c.lerp(Color("5a4a9a"), 0.52 if slope < -2.4 else 0.30)
	return c


## Roads, water and trees come from the world layout file when it exists.
func _decorate() -> void:
	var w: Variant = Game.world.get("data") if is_instance_valid(Game.world) else null
	if not (w is Dictionary) or (w as Dictionary).is_empty():
		return
	var d: Dictionary = w
	for k in ["creek", "frozen"]:
		var pts: Array = d.get(k, [])
		for i in maxi(0, pts.size() - 1):
			_stroke(Vector2(pts[i][0], pts[i][2]), Vector2(pts[i + 1][0], pts[i + 1][2]), 3.4, Color("4fc6e4") if k == "creek" else Color("d8f2ff"))
	var rd: Variant = d.get("roads", {})
	for r: Array in (rd.values() if rd is Dictionary else rd):
		if r.is_empty() or not (r[0] is Array) or (r[0] as Array).size() < 2:
			continue
		for i in maxi(0, r.size() - 1):
			_stroke(Vector2(r[i][0], r[i][1]), Vector2(r[i + 1][0], r[i + 1][1]), 2.4, Color("fff0c4"))
	var kits: Dictionary = d.get("kits", {})
	for k: String in kits:
		var col := Color.TRANSPARENT
		var rad := 2.2
		if k.begins_with("olive"): col = Color("4fa04a")
		elif k.begins_with("cypress"):
			col = Color("2f8a58")
			rad = 1.5
		elif k.begins_with("pine"): col = Color("2f7a68")
		elif k.begins_with("sakura"): col = Color("ff9ec4")
		elif k.begins_with("broad"): col = Color("4fb04c")
		if col.a == 0.0:
			continue
		for t: Array in kits[k]:
			_blot(Vector2(t[0] + 1.2, t[2] + 1.2), rad, Color(0.28, 0.20, 0.50), 0.55)
			_blot(Vector2(t[0], t[2]), rad, col, 0.85)


func _stroke(a: Vector2, b: Vector2, r: float, c: Color) -> void:
	var n := maxi(1, ceili(a.distance_to(b) / step))
	for i in n:
		_blot(a.lerp(b, float(i) / n), r, c, 0.55)


func _blot(p: Vector2, r: float, c: Color, a: float) -> void:
	var q := (p - rect.position) / step
	var k := r / step
	for y in range(floori(q.y - k), ceili(q.y + k) + 1):
		for x in range(floori(q.x - k), ceili(q.x + k) + 1):
			if x < 0 or y < 0 or x >= _w or y >= _h:
				continue
			var f := clampf(k - Vector2(x + 0.5, y + 0.5).distance_to(q) + 0.5, 0.0, 1.0)
			if f > 0.0:
				_img.set_pixel(x, y, _img.get_pixel(x, y).lerp(c, f * a))
