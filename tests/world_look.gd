extends Node3D
## Look at a map without the game: gl res://tests/world_look.tscn -- map=world shots=city,groves hour=15 q=2 out=world [cam=x,y,z at=x,y,z name=foo] [fov=62] [chars=1]
## y values below 3 are relative to the ground. map = world | skylands | eclipse_palace. Prints draw calls and primitives.
const VIEWS := {
	"world": {"city": [Vector3(0, 28.5, 36), Vector3(0, 30, 0)], "temple": [Vector3(14, 26.5, 14), Vector3(0, 36, -40)], "southgate": [Vector3(4, 2, 100), Vector3(-6, 3, 150)], "groves": [Vector3(6, 2.6, 190), Vector3(-10, 2, 240)], "ruins": [Vector3(10, 2.6, 296), Vector3(-6, 2, 340)], "ruins2": [Vector3(-40, 2.6, 330), Vector3(-84, 2, 352)],
		"pass": [Vector3(4, 2.6, -180), Vector3(0, 2, -240)], "arena": [Vector3(6, 2.6, -372), Vector3(0, 2, -400)], "over": [Vector3(120, 95, 150), Vector3(0, 20, 0)], "sea": [Vector3(76, 26.5, 5), Vector3(200, 14, 50)], "street": [Vector3(38, 26.5, -30), Vector3(40, 28, -60)], "creek": [Vector3(20, 2.6, 236), Vector3(-10, 0, 246)]},
	"skylands": {}, "eclipse_palace": {}}
var a := {}
func _ready() -> void:
	for s in OS.get_cmdline_user_args(): if "=" in s: a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var map: String = a.get("map", "world"); Game.settings["quality"] = int(a.get("q", "2"))
	RenderingServer.render_loop_enabled = false   # loading and settling cost nothing, only the last frames are drawn
	var t0 := Time.get_ticks_msec()
	var w: Node = (load("res://scenes/world.tscn" if map == "world" else "res://scenes/maps/%s.tscn" % map) as PackedScene).instantiate(); add_child(w)
	print("LOAD %d ms" % (Time.get_ticks_msec() - t0))
	if a.has("hour"): w.set_time_of_day(float(a["hour"]))
	if a.has("wx"): w.set_weather(a["wx"], 0.0)
	get_viewport().msaa_3d = Viewport.MSAA_2X
	var c := Camera3D.new(); add_child(c); c.fov = float(a.get("fov", "62")); c.far = 1800; c.near = 0.08; c.make_current()
	var views: Dictionary = VIEWS[map].duplicate()
	if FileAccess.file_exists("res://tests/world_views.json"): views.merge(JSON.parse_string(FileAccess.get_file_as_string("res://tests/world_views.json")).get(map, {}), true)
	var list: PackedStringArray = String(a.get("shots", "")).split(",", false)
	if a.has("cam"): views["cam"] = [_v(a["cam"]), _v(a["at"])]; list.append("cam")
	if list.has("all"): list = PackedStringArray(views.keys())
	for n in list:
		var v: Array = views[n]; var p: Vector3 = v[0] if v[0] is Vector3 else Vector3(v[0][0], v[0][1], v[0][2]); var l: Vector3 = v[1] if v[1] is Vector3 else Vector3(v[1][0], v[1][1], v[1][2])
		if p.y < 6.0: p.y += w.ground_height(p.x, p.z)
		if l.y < 6.0: l.y += w.ground_height(l.x, l.z)
		c.position = p; c.look_at(l); w.update_player(p + (l - p).normalized() * 6.0); w._dirty = true; w._blend(1.0)
		if a.has("chars"): _stand_in(w, p, l)
		for i in 6: await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		for i in int(a.get("frames", "4")) + (8 if n == list[0] else 0): await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dir := "res://shots/%s/" % a.get("out", "world"); DirAccess.make_dir_recursive_absolute(dir)
		get_viewport().get_texture().get_image().save_png(dir + (a["name"] if a.has("name") else map.left(3) + "_" + n + a.get("tag", "")) + ".png")
		RenderingServer.render_loop_enabled = false
		print("SHOT %s draws %d prims %dk vram %d" % [n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576)])
	print("DONE"); get_tree().quit()
var _m: CharacterModel
func _stand_in(w: Node, p: Vector3, l: Vector3) -> void:
	if _m == null: _m = CharacterModel.new(); add_child(_m); _m.setup({"race": "akropolitan", "hair": 3, "skin": DB.RACES["akropolitan"]["skin"][0], "hair_color": "3a2a20", "eye_color": "4aa3df", "accent": "e0b040", "build": 0.3}); _m.set_equipment({"body": DB.ITEMS["ragged_body"], "legs": DB.ITEMS["ragged_legs"], "feet": DB.ITEMS["ragged_feet"]}); _m.play("idle")
	var d := l - p; d.y = 0; d = d.normalized(); var q := p + d * 5.0; q.y = w.ground_height(q.x, q.z); _m.position = q; _m.rotation.y = atan2(d.x, d.z)
func _v(s: String) -> Vector3: var f := s.split_floats(","); return Vector3(f[0], f[1], f[2])
