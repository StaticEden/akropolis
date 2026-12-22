class_name Ui
extends RefCounted
## The look of the interface: palette, two typefaces, the Theme, and the few things every piece draws with.
## Slate glass, bronze hairlines, ivory text with a soft dark halo. Everything is laid out in the 1920x1080 design space.

const INK := Color("080b10")
const SLATE := Color("171b21")
const SLATE_HI := Color("2a3038")
const WELL := Color("07090c")
const BRONZE := Color("a5865a")
const BRONZE_HI := Color("dcc498")
const BRONZE_LO := Color("5b4a33")
const IVORY := Color("f3eee0")
const GOLD := Color("ecdcae") ## pale gold: headings, own name, quest names
const MUTED := Color("b9b4a6")
const FAINT := Color("7f7c73")
const SKY := Color("a9cfee") ## links, objectives, adventurers
const TEAL := Color("9ad4cf")
const HP := Color("8cb84a")
const HP_LOW := Color("d8543a")
const MP := Color("c06a8c")
const PALE_HP := Color("eef4f2")
const FOE := Color("f0803c")
const HUNT := Color("f2b844")
const CAST := Color("e8c67c")
const XP := Color("d9ab4e")
const COIN := Color("e9cf8c")
const DUST := Color("a8d4f2")
const GOOD := Color("9ad37a")
const BAD := Color("ee7c62")

const PLAYER_BLUE := Color("a8cdf0")
const PARTY_CYAN := Color("d6f6fb")
const NPC_GREEN := Color("d3e3a6")
const PET_WHITE := Color("e9e7e0")

const RARITY := [Color("dcd8cc"), Color("8fd07f"), Color("6fb0f0"), Color("c793f2")]
const ROLE := {"vagabond": Color("7a4a34"), "samurai": Color("7a3a34"), "crackhead": Color("6d5a2c"), "dancer": Color("34506e"), "wizard": Color("4a3a72"), "magical": Color("3f6a4a"), "grill": Color("35508a")}

const S_TINY := 13
const S_SMALL := 15
const S_BODY := 16
const S_LEAD := 19
const S_HEAD := 24
const S_TITLE := 38

static var _theme: Theme
static var _fonts := {}
static var _tex := {}


static func tex(n: String) -> Texture2D:
	if not _tex.has(n):
		var p := "res://assets/ui/%s.png" % n
		_tex[n] = load(p) if ResourceLoader.exists(p) else null
	return _tex[n]


## Text: Commissioner 400..700. Headings and large numerals: Marcellus SC.
static func font(weight := 500, display := false) -> Font:
	var key := "MarcellusSC-400" if display else "Commissioner-%d" % clampi(int(round(weight / 100.0)) * 100, 400, 700)
	if _fonts.has(key):
		return _fonts[key]
	var base := load("res://assets/fonts/%s.ttf" % key) as Font
	if base == null:
		return ThemeDB.fallback_font
	var fv := FontVariation.new()
	fv.base_font = base
	var fb: Array[Font] = []
	for part in ["latin-ext", "greek", "cyrillic"]:
		var p := "res://assets/fonts/%s-%s.ttf" % [key, part]
		if ResourceLoader.exists(p):
			fb.append(load(p))
	if display:
		fb.append(font(500))
	fv.fallbacks = fb
	fv.spacing_space = 1 if display else 2
	_fonts[key] = fv
	return fv


# --- drawing ---------------------------------------------------------------

static func width(s: String, fs: int, weight := 500, display := false) -> float:
	return font(weight, display).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x


## One line of text with a soft dark halo. `at` is the baseline; align -1 left, 0 centre, 1 right. Returns the width.
static func text(ci: CanvasItem, at: Vector2, s: String, fs: int, col := IVORY, weight := 500, align := -1, display := false, halo := 1.0, max_w := 0.0) -> float:
	if s == "":
		return 0.0
	var f := font(weight, display)
	if max_w > 0.0:
		s = fit(s, f, fs, max_w)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := at - Vector2(w * (0.0 if align < 0 else (0.5 if align == 0 else 1.0)), 0)
	if halo > 0.0:
		var k := fs / 16.0
		ci.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, int(8 * k), Color(INK, 0.20 * halo * col.a))
		ci.draw_string_outline(f, p + Vector2(0, 0.6), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, maxi(3, int(3.6 * k)), Color(INK, 0.68 * halo * col.a))
	ci.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
	return w


static func fit(s: String, f: Font, fs: int, max_w: float) -> String:
	if f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= max_w:
		return s
	while s.length() > 1 and f.get_string_size(s + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > max_w:
		s = s.left(-1)
	return s.strip_edges() + "…"


static func patch(ci: CanvasItem, art: String, r: Rect2, col := Color.WHITE) -> void:
	SkinBox.patch(ci.get_canvas_item(), art, r, col)


## Hairline that is strongest at `a` and gone at `b`.
static func ray(ci: CanvasItem, a: Vector2, b: Vector2, col: Color, w := 1.0) -> void:
	ci.draw_polyline_colors(PackedVector2Array([a, a.lerp(b, 0.55), b]), PackedColorArray([col, Color(col, col.a * 0.6), Color(col, 0.0)]), w, true)


## Hairline that fades out at both ends.
static func rule(ci: CanvasItem, c: Vector2, half: float, col: Color, w := 1.0) -> void:
	ray(ci, c, c - Vector2(half, 0), col, w)
	ray(ci, c, c + Vector2(half, 0), col, w)


## Thin bar straight on the picture: dark halo, track, shaded fill. `ghost` is the part that was just lost.
static func bar(ci: CanvasItem, r: Rect2, f: float, col: Color, ghost := 0.0, a := 1.0) -> void:
	ci.draw_rect(r.grow(2.0), Color(INK, 0.22 * a))
	ci.draw_rect(r.grow(1.0), Color(INK, 0.72 * a))
	ci.draw_rect(r, Color(0.13, 0.15, 0.17, 0.80 * a))
	if ghost > f + 0.002:
		ci.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(ghost, 0, 1), r.size.y)), Color(1.0, 0.86, 0.62, 0.75 * a))
	if f > 0.0:
		var w := maxf(1.0, r.size.x * clampf(f, 0.0, 1.0))
		ci.draw_texture_rect(tex("fill"), Rect2(r.position, Vector2(w, r.size.y)), false, Color(col, a))
		if f < 0.999:
			ci.draw_rect(Rect2(r.position + Vector2(w - 1.0, 0), Vector2(1.0, r.size.y)), Color(1, 1, 1, 0.65 * a))


# --- theme -----------------------------------------------------------------

static func box(kind := "tip", h := 12.0, v := 8.0) -> SkinBox:
	return SkinBox.make(kind, h, v)


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	_theme = t
	t.default_font = font(400)
	t.default_font_size = S_BODY
	t.set_color("font_color", "Label", IVORY)
	t.set_color("font_shadow_color", "Label", Color(INK, 0.55))
	t.set_constant("shadow_offset_x", "Label", 0)
	t.set_constant("shadow_offset_y", "Label", 1)
	t.set_stylebox("panel", "PanelContainer", box("tip", 16, 12))
	t.set_stylebox("panel", "Panel", box("tip"))

	t.set_font("font", "Button", font(500))
	t.set_font_size("font_size", "Button", S_BODY)
	for c: Array in [["font_color", IVORY], ["font_hover_color", Color("fff6dc")], ["font_pressed_color", GOLD], ["font_hover_pressed_color", GOLD], ["font_focus_color", IVORY], ["font_disabled_color", Color(MUTED, 0.45)]]:
		t.set_color(c[0], "Button", c[1])
	t.set_color("font_outline_color", "Button", Color(INK, 0.6))
	t.set_constant("outline_size", "Button", 3)
	for s: Array in [["normal", "btn"], ["hover", "btn_hover"], ["pressed", "btn_down"], ["hover_pressed", "btn_hover"], ["disabled", "btn_off"]]:
		t.set_stylebox(s[0], "Button", box(s[1], 18, 6))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())

	t.set_stylebox("normal", "LineEdit", box("well", 10, 6))
	t.set_stylebox("focus", "LineEdit", box("well", 10, 6))
	t.set_color("font_color", "LineEdit", IVORY)
	t.set_color("font_placeholder_color", "LineEdit", FAINT)
	t.set_color("caret_color", "LineEdit", BRONZE_HI)
	t.set_color("selection_color", "LineEdit", Color(BRONZE, 0.5))
	t.set_font_size("font_size", "LineEdit", S_BODY)

	var track := StyleBoxFlat.new()
	track.bg_color = Color(WELL, 0.9)
	track.border_color = BRONZE_LO
	track.set_border_width_all(1)
	track.set_corner_radius_all(2)
	track.content_margin_top = 3
	track.content_margin_bottom = 3
	var area := track.duplicate() as StyleBoxFlat
	area.bg_color = Color("8f7750")
	area.border_color = BRONZE
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", area)
	t.set_stylebox("grabber_area_highlight", "HSlider", area)
	var g := grabber()
	for k in ["grabber", "grabber_highlight", "grabber_disabled"]:
		t.set_icon(k, "HSlider", g)

	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0.30)
	sb.set_corner_radius_all(2)
	sb.content_margin_left = 3
	sb.content_margin_right = 3
	var gr := StyleBoxFlat.new()
	gr.bg_color = Color(BRONZE, 0.75)
	gr.set_corner_radius_all(2)
	var gh := gr.duplicate() as StyleBoxFlat
	gh.bg_color = BRONZE_HI
	for c in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", c, sb)
		t.set_stylebox("scroll_focus", c, sb)
		t.set_stylebox("grabber", c, gr)
		t.set_stylebox("grabber_highlight", c, gh)
		t.set_stylebox("grabber_pressed", c, gh)
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())

	t.set_font("normal_font", "RichTextLabel", font(400))
	t.set_font("bold_font", "RichTextLabel", font(600))
	t.set_font_size("normal_font_size", "RichTextLabel", S_BODY)
	t.set_font_size("bold_font_size", "RichTextLabel", S_BODY)
	t.set_color("default_color", "RichTextLabel", IVORY)
	t.set_stylebox("normal", "RichTextLabel", StyleBoxEmpty.new())
	t.set_stylebox("focus", "RichTextLabel", StyleBoxEmpty.new())
	return t


## The grabber art is 2x; Slider draws icons at texture size, so it gets a halved copy.
static func grabber() -> Texture2D:
	var t := tex("grabber")
	if t == null:
		return null
	var im := t.get_image()
	if im == null:
		return t
	if im.is_compressed():
		im.decompress()
	im.clear_mipmaps()
	im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(im)


# --- factories -------------------------------------------------------------

static func label(s := "", size := S_BODY, col := IVORY, weight := 400, display := false) -> Label:
	var l := Label.new()
	l.text = s
	if weight != 400 or display:
		l.add_theme_font_override("font", font(weight, display))
	if size != S_BODY:
		l.add_theme_font_size_override("font_size", size)
	if col != IVORY:
		l.add_theme_color_override("font_color", col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Label that sits directly on the 3D picture: two soft dark rings behind the letters.
static func halo(s := "", size := S_BODY, col := IVORY, weight := 500, display := false) -> Label:
	var l := label(s, size, col, weight, display)
	l.add_theme_font_override("font", font(weight, display))
	l.add_theme_constant_override("outline_size", maxi(4, int(size * 0.24)))
	l.add_theme_color_override("font_outline_color", Color(INK, 0.62))
	l.add_theme_constant_override("shadow_outline_size", int(size * 0.6))
	l.add_theme_constant_override("shadow_offset_y", 0)
	l.add_theme_color_override("font_shadow_color", Color(INK, 0.22))
	return l


static func wrap(l: Label, w := 0.0) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if w > 0.0:
		l.custom_minimum_size.x = w
	return l


static func ellipsis(l: Label) -> Label:
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func button(s: String, cb := Callable(), min_w := 0.0, h := 34.0) -> Button:
	var b := Button.new()
	b.text = s
	b.custom_minimum_size = Vector2(min_w, h)
	b.focus_mode = Control.FOCUS_NONE
	if cb.is_valid():
		b.pressed.connect(cb)
	b.mouse_entered.connect(func() -> void: sfx("" if b.disabled else "ui_hover"))
	b.pressed.connect(func() -> void: sfx("ui_click"))
	return b


static func hbox(sep := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h


static func vbox(sep := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return v


static func panel(kind := "well", h := 12.0, v := 10.0) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(kind, h, v))
	return p


static func spacer() -> Control:
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func gap(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(h, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func section(s: String) -> Control:
	return Head.new(s)


static func scroll(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_right", 10)
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.mouse_filter = Control.MOUSE_FILTER_PASS
	m.add_child(child)
	s.add_child(m)
	return s


static func pic(art: String, px: Vector2) -> TextureRect:
	var r := TextureRect.new()
	r.texture = tex(art)
	r.custom_minimum_size = px
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return r


static func clear(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()


static func num(v: float) -> String:
	var s := str(int(round(absf(v))))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(-3)
	return ("-" if v < 0 else "") + s + out


static func clock(h: float) -> String:
	var m := int(fposmod(h, 24.0) * 60.0)
	return "%d:%02d" % [m / 60, m % 60]


static func sfx(id: String) -> void:
	if id == "":
		return
	var tree := Engine.get_main_loop() as SceneTree
	var n := tree.root.get_node_or_null("Sfx") if tree else null
	if n and n.has_method("play"):
		n.call("play", id)


## Section heading: roman small caps in pale gold, a stud and a hairline that runs out to the right.
class Head extends Control:
	var _s := ""
	var right := "":
		set(v):
			right = v
			queue_redraw()

	func _init(s: String) -> void:
		_s = s
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(Ui.width(s, 18, 400, true) + 40, 26)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func put(s: String) -> void:
		_s = s
		queue_redraw()

	func _draw() -> void:
		var w := Ui.text(self, Vector2(0, 18), _s, 18, Ui.GOLD, 400, -1, true, 0.5)
		var x := w + 10
		var e := size.x
		if right != "":
			e -= Ui.text(self, Vector2(size.x, 18), right, Ui.S_SMALL, Ui.MUTED, 400, 1, false, 0.0) + 10
		if e > x + 12:
			draw_texture_rect(Ui.tex("diamond"), Rect2(x, 9, 8, 8), false)
			Ui.ray(self, Vector2(x + 10, 13), Vector2(e, 13), Color(Ui.BRONZE, 0.85))
