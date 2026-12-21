extends SceneTree
## xvfb-run godot --path . --rendering-driver vulkan -s tools/world/bake.gd (needs a real renderer: Texture2DArray is read back from it) : packs tools/world/out/* into .res files
const O := "res://tools/world/out/"
const D := "res://assets/models/world/tex/"
func img(n: String) -> Image: return Image.load_from_file(ProjectSettings.globalize_path(O + n))
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(D))
	for p in ["a", "n"]:
		var arr: Array[Image] = []
		for i in 13:
			var im := img("%s%02d.png" % [p, i]); im.convert(Image.FORMAT_RGBA8 if p == "a" else Image.FORMAT_RGB8); im.generate_mipmaps(); arr.append(im)
		var t := Texture2DArray.new(); t.create_from_images(arr); print(ResourceSaver.save(t, D + ("alb.res" if p == "a" else "nrm.res"), ResourceSaver.FLAG_COMPRESS))
	for l in ["olive", "broad", "pine", "cypress", "lavender", "poppy"]:
		var im := img("leaf_%s.png" % l); im.convert(Image.FORMAT_RGBA8); im.generate_mipmaps(); ResourceSaver.save(ImageTexture.create_from_image(im), D + "leaf_%s.res" % l, ResourceSaver.FLAG_COMPRESS)
	var sn := img("skynoise.png"); sn.convert(Image.FORMAT_L8); sn.generate_mipmaps(); ResourceSaver.save(ImageTexture.create_from_image(sn), D + "skynoise.res", ResourceSaver.FLAG_COMPRESS)
	for n in ["splat", "tnormal"]: ResourceSaver.save(ImageTexture.create_from_image(img(n + ".png")), D + n + ".res", ResourceSaver.FLAG_COMPRESS)
	var f := FileAccess.get_file_as_bytes(O + "height.f32"); var h := Image.create_from_data(449, 961, false, Image.FORMAT_RF, f); print("height ", ResourceSaver.save(h, D + "height.res", ResourceSaver.FLAG_COMPRESS))
	quit()
