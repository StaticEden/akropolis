extends Node3D
## Weapon rack for looking at weapons: rack.tscn -- ids=a,b out=lead name=x
func _ready() -> void:
	var a := {"out": "lead", "name": "rack", "ids": ""}
	for s in OS.get_cmdline_user_args(): if s.contains("="): a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var ids: PackedStringArray = a["ids"].split(",", false)
	if ids.is_empty(): for f in DirAccess.get_files_at("res://assets/models/weapons"): if f.ends_with(".glb"): ids.append(f.get_basename())
	var we := WorldEnvironment.new(); var e := Environment.new(); var sky := Sky.new(); var pan := PanoramaSkyMaterial.new(); pan.panorama = load("res://assets/textures/env/studio.hdr"); pan.energy_multiplier = 0.5; sky.sky_material = pan; e.sky = sky
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("24262b"); e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.glow_enabled = true; e.glow_hdr_threshold = 1.2; we.environment = e; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-30, 35, 0); sun.light_energy = 2.2; add_child(sun)
	var per := int(a.get("per", "9")); var rows := ceili(ids.size() / float(per))
	for i in ids.size():
		var n: Node3D = load("res://assets/models/weapons/%s.glb" % ids[i]).instantiate(); Mats.apply(n, {"Glow": Color("7a4cff") if i % 2 == 0 else Color("ff7a2c")}); add_child(n)
		n.position = Vector3((i % per - (per - 1) * 0.5) * 0.62, -(i / per) * 2.35 + (rows - 1) * 1.17 - 0.25, 0); n.rotation.y = 0.5
	var c := Camera3D.new(); add_child(c); c.fov = 26; c.position = Vector3(0, 0, float(a.get("dist", str(maxf(rows * 5.3, per * 0.8))))); c.current = true; get_viewport().msaa_3d = Viewport.MSAA_4X
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var p := "res://shots/%s/%s.png" % [a["out"], a["name"]]; get_viewport().get_texture().get_image().save_png(p); print("SHOT ", p); get_tree().quit()
