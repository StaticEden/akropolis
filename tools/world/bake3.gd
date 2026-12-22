extends SceneTree
## godot --headless --path . -s tools/world/bake3.gd -- [layers|floors|sky|leaf|maps] : packs tools/world/out3 into compressed .res files
const O := "res://tools/world/out3/"
const D := "res://assets/models/world/tex/"
func img(p: String) -> Image: return Image.load_from_file(ProjectSettings.globalize_path(p))
func bc7(im: Image, mips := true) -> Image:
	im.convert(Image.FORMAT_RGBA8)
	if mips: im.generate_mipmaps()
	print("  err ", im.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC)); return im
func sv(r: Resource, p: String) -> void: print(p, " ", ResourceSaver.save(r, p, ResourceSaver.FLAG_COMPRESS))
func one(src: String, dst: String) -> void: sv(ImageTexture.create_from_image(bc7(img(src))), D + dst)
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	if "layers" in a:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(D + "pbr"))   # single layers: the array is put together at load time
		for k in ["a", "n"]:
			for i in 24:
				var im := bc7(img(O + "%s%02d.png" % [k, i])); sv(im, D + "pbr/%s%02d.res" % [k, i])
	if "floors" in a:
		for n in ["plaza", "royal"]: one(O + n + "_a00.png", n + "_a.res"); one(O + n + "_n00.png", n + "_n.res")
	if "waves" in a:
		var im := img(O + "waves.png"); im.convert(Image.FORMAT_RGBA8); im.generate_mipmaps(); sv(ImageTexture.create_from_image(im), D + "waves.res")
	if "leaf" in a:
		for f in DirAccess.get_files_at(O):
			if f.begins_with("leaf_") and f.ends_with(".png") and (a.size() == 1 or f.get_basename().substr(5).trim_suffix("_n") in a): one(O + f, f.get_basename() + ".res")
	if "sky" in a:
		for n in ["clear", "fair", "gold", "overcast", "storm", "night"]:
			var im := Image.load_from_file("/home/claude/src/world/sky/%s.png" % n); sv(ImageTexture.create_from_image(bc7(im)), D + "sky_%s.res" % n)
	if "maps" in a:
		for m in ["", "skylands", "eclipse_palace"]:
			var src: String = "res://tools/world/out/" + (m + "/" if m else ""); var dst: String = D if m == "" else "res://assets/models/world/" + m + "/"; var g := ProjectSettings.globalize_path(src)
			if not FileAccess.file_exists(g + "height.f32"): continue
			var sz := FileAccess.get_file_as_string(g + "size.txt").split_floats(" ") if FileAccess.file_exists(g + "size.txt") else PackedFloat64Array([449, 961])
			sv(Image.create_from_data(int(sz[0]), int(sz[1]), false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(g + "height.f32")), dst + "height.res")
			for n in ["splat", "splat2", "tnormal"]:
				if FileAccess.file_exists(g + n + ".png"): var im := img(src + n + ".png"); im.convert(Image.FORMAT_RGBA8); sv(ImageTexture.create_from_image(im), dst + n + ".res")
	quit()
