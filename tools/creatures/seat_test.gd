extends SceneTree
## godot --headless --path . -s res://tools/creatures/seat_test.gd : imported mounts expose Seat where the saddle is
func _init() -> void:
	for n in ["mount_cloud", "mount_stag", "mount_swan", "mount_broom", "mount_nightwing", "mount_airship"]:
		var m: Node3D = (load("res://assets/models/mounts/%s.glb" % n) as PackedScene).instantiate(); root.add_child(m)
		var s: Node3D = m.find_child("Seat", true, false); await process_frame
		print(n, " Seat: ", s.get_parent().get_class() if s else "MISSING", " ", s.global_position if s else "", " fwd ", s.global_basis.z if s else "")
	quit()
