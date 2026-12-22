class_name UIStyle
extends RefCounted
## Shared look of the interface: palette, fonts, the Theme and small factory helpers.
## Everything is laid out in the 1920x1080 design space (project stretch mode canvas_items).

const INK := Color("0f0a22") ## violet ink, never pure black
const LACQUER := Color("1a1538")
const LACQUER_HI := Color("2e2566")
const WELL := Color("110c26")
const BRONZE := Color("d8983c")
const BRONZE_HI := Color("ffd36e")
const BRONZE_LO := Color("64508c")
const PAPER := Color("fff3da")
const IVORY := Color("fff8ea")
const MUTED := Color("cbc2e2")
const FAINT := Color("948ab8")
const TEAL := Color("4fe6d4")
const CORAL := Color("ff5a5f")
const SKY := Color("5cc4ff")
const PINK := Color("ff86c8")
const HP := Color("4fd97f")
const HP_LOW := Color("ff5148")
const MP := Color("4f9dff")
const FOE := Color("ff5a4a")
const CAST := Color("ffc247")
const XP := Color("ffc857")
const GOLD := Color("ffd24d")
const STARDUST := Color("9fd8ff")
const GOOD := Color("7df0a0")
const BAD := Color("ff7f74")

const RARITY := {
	"common": Color("e2ddf0"), "uncommon": Color("6fe88a"), "rare": Color("58b4ff"),
	"epic": Color("cf83ff"), "legendary": Color("ffb03a"), "junk": Color("a49dbd"),
}

const S_TINY := 16
const S_SMALL := 18
const S_BODY := 20
const S_LEAD := 24
const S_HEAD := 32
const S_TITLE := 46

static var _theme: Theme
static var _fonts := {}


static func rarity_color(r: Variant) -> Color:
	if r is int or r is float:
		return RARITY.values()[clampi(int(r), 0, 4)]
	return RARITY.get(String(r).to_lower(), RARITY.common)


## weight: 400, 500, 700, 800 for body (M PLUS Rounded); display is Kanit italic, 700 or 800.
static func font(weight := 500, display := false) -> Font:
	var key := "Kanit-%d" % maxi(weight, 700) if display else "MPlus-%d" % weight
	if _fonts.has(key):
		return _fonts[key]
	var base: Font = load("res://assets/fonts/%s.ttf" % key) as Font
	if base == null:
		return ThemeDB.fallback_font
	var fv := FontVariation.new()
	fv.base_font = base
	var fb: Array[Font] = []
	for part in (["latin-ext"] if display else ["latin-ext", "greek", "cyrillic"]):
		var ext := load("res://assets/fonts/%s-%s.ttf" % [key, part]) as Font
		if ext:
			fb.append(ext)
	if display: # Kanit has no Greek or Cyrillic; names may
		fb.append(font(800))
	fv.fallbacks = fb
	_fonts[key] = fv
	return fv


static func box(kind := "panel") -> LacquerBox:
	var b := LacquerBox.new()
	b.diagonal = true
	match kind:
		"panel":
			b.ink = 2.0
			b.set_margins(20, 16)
		"window":
			b.cut = 34.0
			b.top = Color("2b2260", 0.985)
			b.bottom = Color("17122f", 0.99)
			b.line = BRONZE_HI
			b.line_width = 3.0
			b.ink = 3.0
			b.shadow = 12.0
			b.dots = Color(0.62, 0.45, 1.0, 0.10)
			b.set_margins(28, 24)
		"hud":
			b.top = Color("2a2158", 0.86)
			b.bottom = Color("15102e", 0.90)
			b.line = Color(BRONZE_HI, 0.85)
			b.ink = 1.5
			b.cut = 14.0
			b.set_margins(16, 10)
		"tip":
			b.top = Color("251d50", 0.985)
			b.bottom = Color("140f2b", 0.985)
			b.line = PAPER
			b.ink = 2.5
			b.cut = 16.0
			b.shadow = 7.0
			b.set_margins(20, 16)
		"well":
			b.top = Color(WELL, 0.72)
			b.bottom = Color(WELL, 0.55)
			b.line = Color("5b4a9a", 0.75)
			b.line_width = 1.5
			b.cut = 16.0
			b.set_margins(14, 12)
		"row":
			b.top = Color(1, 1, 1, 0.06)
			b.bottom = Color(1, 1, 1, 0.035)
			b.line = Color("6a58ad", 0.6)
			b.line_width = 1.5
			b.cut = 10.0
			b.set_margins(14, 10)
		"strip": # ink ribbon over the 3D picture, fades to the right
			b.top = Color(INK, 0.66)
			b.bottom = Color(INK, 0.66)
			b.line = Color.TRANSPARENT
			b.skew = 10.0
			b.fade = 0.55
			b.set_margins(18, 4)
		"paper": # light plate with ink text
			b.top = PAPER
			b.bottom = Color("f3dcae")
			b.cel = 0.62
			b.line = INK
			b.line_width = 3.0
			b.skew = 14.0
			b.set_margins(26, 4)
	return b


static func _btn(top: Color, bottom: Color, line: Color, w := 2.0) -> LacquerBox:
	var b := LacquerBox.new()
	b.top = top
	b.bottom = bottom
	b.cel = 0.55
	b.line = line
	b.line_width = w
	b.ink = 2.0
	b.skew = 12.0
	b.set_margins(26, 7)
	return b


static func lef_cut(b: LacquerBox) -> void:
	b.cut = 10.0
	b.top.a = 0.95
	b.bottom.a = 0.9


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	_theme = t
	t.default_font = font(500)
	t.default_font_size = S_BODY
	t.set_color("font_color", "Label", IVORY)
	t.set_stylebox("panel", "PanelContainer", box("panel"))
	t.set_stylebox("panel", "Panel", box("panel"))

	t.set_font("font", "Button", font(700, true))
	t.set_font_size("font_size", "Button", S_BODY)
	t.set_color("font_color", "Button", IVORY)
	t.set_color("font_hover_color", "Button", INK)
	t.set_color("font_pressed_color", "Button", INK)
	t.set_color("font_hover_pressed_color", "Button", INK)
	t.set_color("font_focus_color", "Button", IVORY)
	t.set_color("font_disabled_color", "Button", Color(FAINT, 0.8))
	t.set_stylebox("normal", "Button", _btn(Color("463a92"), Color("352a76"), BRONZE_HI))
	t.set_stylebox("hover", "Button", _btn(Color("ffe08a"), Color("ffc34d"), PAPER, 2.5))
	t.set_stylebox("pressed", "Button", _btn(Color("ffc34d"), Color("f5a52f"), PAPER, 2.5))
	t.set_stylebox("hover_pressed", "Button", _btn(Color("ffd873"), Color("ffb73c"), PAPER, 2.5))
	t.set_stylebox("disabled", "Button", _btn(Color("272146", 0.85), Color("211b3c", 0.85), Color(BRONZE_LO, 0.6)))
	var focus := _btn(Color.TRANSPARENT, Color.TRANSPARENT, Color(IVORY, 0.65), 1.5)
	focus.ink = 0.0
	focus.grow = 4.0
	t.set_stylebox("focus", "Button", focus)

	var le := box("well")
	le.line = BRONZE
	le.line_width = 2.0
	lef_cut(le)
	le.set_margins(16, 9)
	var lef := box("well")
	lef.line = BRONZE_HI
	lef.line_width = 3.0
	lef_cut(lef)
	lef.set_margins(16, 9)
	t.set_stylebox("normal", "LineEdit", le)
	t.set_stylebox("focus", "LineEdit", lef)
	t.set_color("font_color", "LineEdit", IVORY)
	t.set_color("font_placeholder_color", "LineEdit", FAINT)
	t.set_color("caret_color", "LineEdit", BRONZE_HI)
	t.set_color("selection_color", "LineEdit", Color(BRONZE, 0.5))
	t.set_font_size("font_size", "LineEdit", S_LEAD)

	var track := StyleBoxFlat.new()
	track.bg_color = WELL
	track.border_color = BRONZE_LO
	track.set_border_width_all(1)
	track.set_corner_radius_all(4)
	track.content_margin_top = 4
	track.content_margin_bottom = 4
	var area := track.duplicate() as StyleBoxFlat
	area.bg_color = CORAL
	area.border_color = Color("ff9a7a")
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", area)
	t.set_stylebox("grabber_area_highlight", "HSlider", area)
	t.set_icon("grabber", "HSlider", _diamond(28, BRONZE_HI))
	t.set_icon("grabber_highlight", "HSlider", _diamond(28, IVORY))
	t.set_icon("grabber_disabled", "HSlider", _diamond(28, FAINT))

	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0.35)
	sb.set_corner_radius_all(4)
	sb.content_margin_left = 4
	sb.content_margin_right = 4
	var g := StyleBoxFlat.new()
	g.bg_color = Color("7d69cf")
	g.set_corner_radius_all(4)
	var gh := g.duplicate() as StyleBoxFlat
	gh.bg_color = BRONZE_HI
	for c in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", c, sb)
		t.set_stylebox("scroll_focus", c, sb)
		t.set_stylebox("grabber", c, g)
		t.set_stylebox("grabber_highlight", c, gh)
		t.set_stylebox("grabber_pressed", c, gh)
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())

	t.set_font("normal_font", "RichTextLabel", font(500))
	t.set_font("bold_font", "RichTextLabel", font(800))
	t.set_font_size("normal_font_size", "RichTextLabel", S_BODY)
	t.set_font_size("bold_font_size", "RichTextLabel", S_BODY)
	t.set_color("default_color", "RichTextLabel", IVORY)
	return t


## Rasterised once: a bevelled lozenge used as slider grabber.
static func _diamond(size: int, col: Color) -> ImageTexture:
	var ss := 4
	var img := Image.create(size * ss, size * ss, false, Image.FORMAT_RGBA8)
	var c := size * ss * 0.5
	for y in size * ss:
		for x in size * ss:
			var d := (absf(x + 0.5 - c) + absf(y + 0.5 - c)) / c
			if d < 1.0:
				var k := col if d < 0.72 else INK
				if d < 0.72 and y > c:
					k = col.darkened(0.25)
				img.set_pixel(x, y, k)
	img.resize(size, size, Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(img)


# --- factories -------------------------------------------------------------

static func label(text := "", size := S_BODY, col := IVORY, weight := 500, display := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight, display))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Label that sits directly on the 3D picture: gets a dark outline.
static func world_label(text := "", size := S_BODY, col := IVORY, weight := 700, display := false) -> Label:
	var l := label(text, size, col, weight, display)
	l.add_theme_constant_override("outline_size", 9)
	l.add_theme_color_override("font_outline_color", Color(INK, 0.95))
	return l


static func wrap(l: Label, width := 0.0) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if width > 0.0:
		l.custom_minimum_size.x = width
	return l


static func ellipsis(l: Label) -> Label:
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func button(text: String, cb := Callable(), min_w := 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_w, 46)
	b.focus_mode = Control.FOCUS_NONE
	if cb.is_valid():
		b.pressed.connect(cb)
	b.mouse_entered.connect(func() -> void: sfx("" if b.disabled else "ui_hover"))
	b.pressed.connect(func() -> void: sfx("ui_click"))
	return b


static func hbox(sep := 10) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h


static func vbox(sep := 10) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return v


static func panel(kind := "panel") -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", box(kind))
	return p


static func spacer() -> Control:
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func section(text: String, col := BRONZE_HI) -> Control:
	return SectionHead.new(text, col)


static func scroll(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_right", 12)
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.add_child(child)
	s.add_child(m)
	return s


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


static func sfx(id: String) -> void:
	if id == "":
		return
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null:
		return
	var n := tree.root.get_node_or_null("Sfx")
	if n and n.has_method("play"):
		n.call("play", id)


## Section heading: two slashes, bold italic text and a rule that runs out to the right.
class SectionHead extends Control:
	var _t := ""
	var _c := BRONZE_HI

	func _init(text: String, col: Color) -> void:
		_t = text
		_c = col
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(UIStyle.font(700, true).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, S_LEAD).x + 60, 34)

	func _draw() -> void:
		var h := size.y
		draw_colored_polygon(LacquerBox.slab(Rect2(0, 6, 16, h - 12), 8), CORAL)
		draw_colored_polygon(LacquerBox.slab(Rect2(12, 6, 13, h - 12), 8), _c)
		var f := UIStyle.font(700, true)
		draw_string(f, Vector2(32, h * 0.5 + 8), _t, HORIZONTAL_ALIGNMENT_LEFT, -1, S_LEAD, _c)
		var x := 42 + f.get_string_size(_t, HORIZONTAL_ALIGNMENT_LEFT, -1, S_LEAD).x
		if size.x > x + 20:
			draw_polyline_colors(PackedVector2Array([Vector2(x, h * 0.5 + 2), Vector2(size.x, h * 0.5 + 2)]), PackedColorArray([Color(_c, 0.7), Color(_c, 0.0)]), 2.0, true)
