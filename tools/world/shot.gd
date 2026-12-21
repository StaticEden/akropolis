extends SceneTree
## xvfb-run godot --path . --rendering-driver vulkan --resolution 960x540 -s tools/world/shot.gd -- name ...   (screens to shots/world)
var V := {  # player x,z, look yaw degrees (0 = north, 90 = east, 180 = south), pitch, hour
	plaza = [0, 27, 0, 2, 17.5], plaza_s = [0, 14, 180, 0, 17.5], gate_s = [0, 60, 180, 2, 17.5], gate_s_out = [0, 100, 185, -3, 17.5], gate_n = [13, -76, -42, 3, 17.5], gate_n_out = [0, -98, 0, 2, 17.5],
	groves = [-6, 182, 200, -3, 17.5], vineyard = [-48, 226, -100, -4, 17.5], camp_s = [14, 205, 100, -3, 17.5], legs = [20, 285, 185, 5, 17.5], ruins = [4, 372, 200, 0, 17.5], theatre = [-60, 345, -100, 0, 17.5], coast = [104, 196, 60, -5, 17.5],
	pass_a = [-3, -128, -20, 0, 17.5], camp_n = [-9, -140, -130, -3, 17.5], pass_b = [22, -212, 10, 2, 17.5], pass_c = [-12, -300, 5, 2, 17.5], arena_gate = [0, -352, 0, 3, 17.5], arena = [0, -380, 0, 2, 17.5],
	belvedere = [66, 6, 90, -2, 17.5], street = [-39, -30, 10, 3, 17.5], temple = [-3, -20, 5, 6, 17.5], temple_in = [0, -36, 0, 4, 17.5], tavern = [-18, 20, -75, 2, 17.5], stage = [8, 14, 125, 3, 17.5], market = [0, 34, 170, 0, 17.5], night = [0, 27, 0, 2, 20.5], noon = [0, 27, 0, 2, 12.0],
	back_to_city = [0, 170, 0, 5, 17.5], over = [], over_s = [], over_n = []}
var free_cam := {over = [Vector3(120, 95, 130), Vector3(0, 28, -10)], over_s = [Vector3(-60, 75, 95), Vector3(20, 10, 300)], over_n = [Vector3(40, 130, -60), Vector3(0, 55, -330)]}
func _init() -> void: call_deferred("_run")
func _run() -> void:
	var w: Node3D = (load("res://scenes/world.tscn") as PackedScene).instantiate(); var t := Time.get_ticks_msec(); root.add_child(w); print("build ms ", Time.get_ticks_msec() - t)
	var cam := Camera3D.new(); cam.fov = 62; cam.far = 1600; cam.near = 0.1; root.add_child(cam); cam.current = true
	var dummy := MeshInstance3D.new(); var cm := CapsuleMesh.new(); cm.radius = 0.28; cm.height = 1.8; dummy.mesh = cm; root.add_child(dummy)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://shots/world"))
	for n in OS.get_cmdline_user_args():
		if not V.has(n): continue
		var v: Array = V[n]
		if free_cam.has(n): cam.position = free_cam[n][0]; cam.look_at(free_cam[n][1]); w.set_time_of_day(17.5); w.update_player(free_cam[n][1]); dummy.visible = false
		else:
			var p := Vector3(v[0], w.ground_height(v[0], v[1]), v[1]); var a := deg_to_rad(v[2]); var f := Vector3(sin(a), 0, -cos(a)); dummy.visible = true; dummy.position = p + Vector3(0, 0.9, 0)
			cam.position = p - f * 5.0 + Vector3(0, 2.3, 0); cam.position.y = maxf(cam.position.y, w.ground_height(cam.position.x, cam.position.z) + 1.0); cam.look_at(cam.position + f * 10.0 + Vector3(0, tan(deg_to_rad(v[3])) * 10.0, 0)); w.set_time_of_day(v[4]); w.update_player(p)
		w._w = Vector3.ZERO; w._dirty = true
		w._blend(1.0)
		for i in 7: await process_frame
		await RenderingServer.frame_post_draw
		var vp := root.get_viewport_rid(); var R := RenderingServer
		print("VIEW %s draws=%d prims=%d shadow_draws=%d shadow_prims=%d" % [n, R.viewport_get_render_info(vp, R.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, R.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), R.viewport_get_render_info(vp, R.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, R.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), R.viewport_get_render_info(vp, R.VIEWPORT_RENDER_INFO_TYPE_SHADOW, R.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), R.viewport_get_render_info(vp, R.VIEWPORT_RENDER_INFO_TYPE_SHADOW, R.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)])
		root.get_texture().get_image().save_png("res://shots/world/%s.png" % n)
	quit()
