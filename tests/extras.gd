extends Node
## Afterparty, photo mode, mounts, pets, portals, chests in the real world, headless.
var bad := 0
func ok(c: bool, t: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", t)
func w(s: float) -> void: await get_tree().create_timer(s).timeout
func _ready() -> void:
	Game.bot = true; Engine.time_scale = 4.0
	var b := Node.new(); b.set_script(load("res://scripts/core/boot.gd")); add_child(b)
	await get_tree().process_frame
	Game.start_new({"name": "T", "race": "fennari", "cls": "grill"})
	while Game.player == null: await get_tree().process_frame
	await w(1.0)
	var p = Game.player
	Game.char["level"] = 12; p.refresh_stats(true)
	for id in ["mount_stag", "pet_mochi", "aura_petals", "wings_feather", "cat_ears", "royal"]: Game.cos_give(id, true); Game.cos_wear(id)
	await w(0.5)
	p.toggle_mount(); await w(0.3); ok(p.mounted and p._mount_node != null, "mount up")
	p.dodge(); ok(not p.mounted, "dodge dismounts")
	await w(1.0)
	var pet = get_tree().get_first_node_in_group("pet"); ok(pet._m != null and pet.global_position.distance_to(p.global_position) < 6.0, "pet follows")
	var ph := PhotoMode.new(); get_tree().root.add_child(ph); await w(0.3); ok(Game.any_ui_open(), "photo mode opens"); ph.close(); await w(0.2); ok(not Game.any_ui_open() and get_viewport().get_camera_3d() == p.cam, "photo mode closes")
	p.emote("dance_1"); await w(0.3); ok(p.model.current == "dance_1", "emote plays")
	for n in get_tree().get_nodes_in_group("pickup"):
		if n.kind == "chest":
			var g: int = Game.char["gold"]; n.interact(); ok(Game.char["gold"] > g, "chest pays"); g = Game.char["gold"]; n.interact(); ok(Game.char["gold"] == g, "chest pays once"); break
	var before := get_tree().get_nodes_in_group("monster").size()
	Gauntlet.start(); await w(1.0)
	ok(Gauntlet.current != null and p.global_position.distance_to(Gauntlet.current.center) < 12.0, "afterparty starts")
	for wave in 7:
		var t := 0.0
		while (Gauntlet.current.alive.is_empty() or Gauntlet.current.wave <= wave) and t < 20.0: await w(0.25); t += 0.25
		p.hp = p.max_hp
		for m in Gauntlet.current.alive.duplicate(): if is_instance_valid(m): m.take_damage(1e9, p)
		await w(0.5)
	ok(Gauntlet.current.wave >= 7, "seven waves, at %d" % Gauntlet.current.wave)
	p.warp(Vector3(0, 27, 27)); await w(1.0)
	ok(Gauntlet.current == null and int(Game.char["stats"]["best_wave"]) >= 6, "leaving ends it, best %s" % Game.char["stats"].get("best_wave"))
	await w(2.0)
	ok(get_tree().get_nodes_in_group("monster").size() == before, "residents are back %d/%d" % [get_tree().get_nodes_in_group("monster").size(), before])
	ok(not Game.portal_open("skylands"), "sky gate closed before the quest")
	p._combat_t = 0.0
	Game.travel("skylands", "arrival"); await w(0.5)
	while Game.world == null or Game.player == null or not Game.player.is_inside_tree(): await get_tree().process_frame
	await w(2.0)
	ok(Game.map_id == "skylands" and Game.player.is_on_floor(), "skylands arrival stands on ground")
	Game.player.warp(Game.player.global_position + Vector3(400, -5, 0)); await w(6.0)
	ok(Game.player.global_position.y > -20.0, "falling puts you back, y=%.1f" % Game.player.global_position.y)
	Game.save_game(); ok(Game.load_game(), "load in skylands"); await w(1.0)
	while Game.world == null or Game.player == null: await get_tree().process_frame
	await w(1.0); ok(Game.map_id == "skylands", "save remembers the map")
	print("RESULT ", "OK" if bad == 0 else "FAILED %d" % bad); get_tree().quit(bad)
