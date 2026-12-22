class_name Toon
## Old name, kept so scenes that still call it get the new physically based materials.
static func material(src: BaseMaterial3D, key: String, tone: Color, glow := Color.BLACK) -> Material: return Mats.material(src, key, tone, glow)
static func toonify(n: Node, _width := 1.0) -> void: Mats.apply(n)
