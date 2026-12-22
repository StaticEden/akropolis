extends SceneTree
## godot --headless --path . -s tools/world/bake.gd [-- tex|leaf|sky|maps] : packs tools/world/out/* into .res files
const O := "res://tools/world/out/"
const D := "res://assets/models/world/tex/"
func img(p: String) -> Image: return Image.load_from_file(ProjectSettings.globalize_path(p))
func pack(src: String, dst: String, mips := true) -> void:
	var im := img(src); im.convert(Image.FORMAT_RGBA8)
	if mips: im.generate_mipmaps()
	print(dst, " ", ResourceSaver.save(ImageTexture.create_from_image(im), dst, ResourceSaver.FLAG_COMPRESS))
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var all := a.is_empty()
	if all or "tex" in a:
		var arr: Array[Image] = []
		for i in 14:
			var im := img(O + "a%02d.png" % i); im.convert(Image.FORMAT_RGBA8); im.generate_mipmaps(); arr.append(im)
		var t := Texture2DArray.new(); t.create_from_images(arr); print("alb ", ResourceSaver.save(t, D + "alb.res", ResourceSaver.FLAG_COMPRESS))
	if all or "leaf" in a:
		for l in ["olive", "broad", "sakura", "pine", "cypress", "lavender", "poppy", "daisy"]: pack(O + "leaf_%s.png" % l, D + "leaf_%s.res" % l)
	if all or "sky" in a:
		for n in ["skynoise", "clouds_near", "clouds_far"]: pack(O + n + ".png", D + n + ".res", n == "skynoise")
	if all or "maps" in a:
		for m in ["", "skylands", "eclipse_palace"]:
			var src: String = O + (m + "/" if m else ""); var dst: String = D if m == "" else "res://assets/models/world/" + m + "/"
			var g := ProjectSettings.globalize_path(src)
			if not FileAccess.file_exists(g + "height.f32"): continue
			var sz := FileAccess.get_file_as_string(g + "size.txt").split_floats(" ") if FileAccess.file_exists(g + "size.txt") else PackedFloat64Array([449, 961])
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dst))
			print(m, " height ", ResourceSaver.save(Image.create_from_data(int(sz[0]), int(sz[1]), false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(g + "height.f32")), dst + "height.res", ResourceSaver.FLAG_COMPRESS))
			for n in ["splat", "tnormal"]:
				if FileAccess.file_exists(g + n + ".png"): pack(src + n + ".png", dst + n + ".res", false)
	quit()
