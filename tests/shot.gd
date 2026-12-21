extends Node
func _ready() -> void:
	var b := Node.new(); b.set_script(load("res://scripts/core/boot.gd")); add_child(b)
	await get_tree().process_frame
	pass
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	Game.settings["quality"] = 0
	Game.start_new({"name": "Bot", "race": "fennari", "cls": "vagabond"})
	while Game.player == null: await get_tree().process_frame
	Game.char["pos"] = null
	await _snap("city")
	for l in 9: Game.add_xp(Game.xp_needed(Game.char["level"]))
	for m in get_tree().get_nodes_in_group("monster"):
		if m.id == "grove_boar":
			Game.player.warp(m.global_position + Vector3(0, 0, 4)); Game.player.cam_yaw = 0.5; Game.player.set_target(m); Game.player.use_slot(0); break
	await _snap("south")
	get_tree().quit()
func _snap(n: String) -> void:
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://shots/%s.png" % n); print("SHOT ", n)
