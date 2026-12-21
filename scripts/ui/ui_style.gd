class_name UIStyle
extends RefCounted
## Shared look of the interface: palette, fonts, the Theme and small factory helpers.
## Everything is laid out in the 1920x1080 design space (project stretch mode canvas_items).

const INK := Color("0b0a11")
const LACQUER := Color("14121c")
const LACQUER_HI := Color("23202f")
const WELL := Color("0d0c13")
const BRONZE := Color("a87a45")
const BRONZE_HI := Color("e2bd84")
const BRONZE_LO := Color("5c4329")
const IVORY := Color("f5ecd9")
const MUTED := Color("bdb29d")
const FAINT := Color("857b6c")
const TEAL := Color("4cc2b8")
const HP := Color("63bf78")
const HP_LOW := Color("e0583f")
const MP := Color("6a94ea")
const FOE := Color("d2523f")
const CAST := Color("e8b65c")
const XP := Color("d9ab62")
const GOLD := Color("f2cb6c")
const GOOD := Color("86d68c")
const BAD := Color("ef7a62")

const RARITY := {
	"common": Color("d8d0c0"), "uncommon": Color("77cf83"), "rare": Color("62a8f2"),
	"epic": Color("c084f5"), "legendary": Color("f5a94a"), "junk": Color("938b80"),
}

const S_TINY := 17
const S_SMALL := 19
const S_BODY := 22
const S_LEAD := 26
const S_HEAD := 30
const S_TITLE := 42

static var _theme: Theme
static var _fonts := {}


static func rarity_color(r: Variant) -> Color:
	if r is int or r is float:
		return RARITY.values()[clampi(int(r), 0, 4)]
	return RARITY.get(String(r).to_lower(), RARITY.common)


## weight: 400, 500, 700, 800 for body; 500 or 700 for "display".
static func font(weight := 500, display := false) -> Font:
	var key := ("Cinzel-%d" if display else "AlegreyaSans-%d") % weight
	if _fonts.has(key):
		return _fonts[key]
	var base: Font = load("res://assets/fonts/%s.ttf" % key) as Font
	if base == null:
		return ThemeDB.fallback_font
	var fv := FontVariation.new()
	fv.base_font = base
	if not display:
		# The family defaults to old-style figures; bars and stats need lining, tabular ones.
		var ts := TextServerManager.get_primary_interface()
		fv.opentype_features = {ts.name_to_tag("lnum"): 1, ts.name_to_tag("tnum"): 1}
	var ext := load("res://assets/fonts/%s-ext.ttf" % key) as Font
	if ext:
		fv.fallbacks = [ext]
	_fonts[key] = fv
	return fv


static func box(kind := "panel") -> LacquerBox:
	var b := LacquerBox.new()
	match kind:
		"panel":
			b.set_margins(20, 16)
		"window":
			b.cut = 14.0
			b.top = Color(LACQUER_HI, 0.98)
			b.bottom = Color(LACQUER, 0.985)
			b.inner = true
			b.shadow = 26.0
			b.set_margins(28, 22)
		"hud":
			b.top = Color(LACQUER_HI, 0.80)
			b.bottom = Color(LACQUER, 0.86)
			b.line = Color(BRONZE, 0.75)
			b.cut = 8.0
			b.set_margins(14, 10)
		"tip":
			b.top = Color("1c1925", 0.98)
			b.bottom = Color("110f18", 0.98)
			b.line = Color(BRONZE, 0.95)
			b.cut = 7.0
			b.shadow = 12.0
			b.set_margins(18, 14)
		"well":
			b.top = Color(WELL, 0.75)
			b.bottom = Color(WELL, 0.55)
			b.line = Color(BRONZE_LO, 0.7)
			b.cut = 6.0
			b.set_margins(14, 12)
		"row":
			b.top = Color(1, 1, 1, 0.035)
			b.bottom = Color(1, 1, 1, 0.02)
			b.line = Color(BRONZE_LO, 0.55)
			b.cut = 5.0
			b.set_margins(14, 10)
	return b


static func _btn(top: Color, bottom: Color, line: Color, w := 1.5) -> LacquerBox:
	var b := LacquerBox.new()
	b.top = top
	b.bottom = bottom
	b.line = line
	b.line_width = w
	b.cut = 7.0
	b.set_margins(24, 9)
	return b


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

	t.set_font("font", "Button", font(700))
	t.set_font_size("font_size", "Button", S_BODY)
	t.set_color("font_color", "Button", IVORY)
	t.set_color("font_hover_color", "Button", Color("fff8e8"))
	t.set_color("font_pressed_color", "Button", BRONZE_HI)
	t.set_color("font_hover_pressed_color", "Button", BRONZE_HI)
	t.set_color("font_focus_color", "Button", IVORY)
	t.set_color("font_disabled_color", "Button", Color(FAINT, 0.75))
	t.set_stylebox("normal", "Button", _btn(Color("332c3b"), Color("211d29"), BRONZE))
	t.set_stylebox("hover", "Button", _btn(Color("4a3d43"), Color("2f2730"), BRONZE_HI, 2.0))
	t.set_stylebox("pressed", "Button", _btn(Color("1a1721"), Color("2a232b"), BRONZE_HI, 2.0))
	t.set_stylebox("hover_pressed", "Button", _btn(Color("241f2a"), Color("352b32"), BRONZE_HI, 2.0))
	t.set_stylebox("disabled", "Button", _btn(Color("1c1a23", 0.8), Color("17151d", 0.8), Color(BRONZE_LO, 0.5)))
	var focus := _btn(Color.TRANSPARENT, Color.TRANSPARENT, Color(IVORY, 0.65), 1.5)
	focus.grow = 3.0
	t.set_stylebox("focus", "Button", focus)

	var le := box("well")
	le.line = BRONZE
	le.set_margins(16, 9)
	var lef := box("well")
	lef.line = BRONZE_HI
	lef.line_width = 2.0
	lef.set_margins(16, 9)
	t.set_stylebox("normal", "LineEdit", le)
	t.set_stylebox("focus", "LineEdit", lef)
	t.set_color("font_color", "LineEdit", IVORY)
	t.set_color("font_placeholder_color", "LineEdit", FAINT)
	t.set_color("caret_color", "LineEdit", BRONZE_HI)
	t.set_color("selection_color", "LineEdit", Color(BRONZE, 0.5))
	t.set_font_size("font_size", "LineEdit", S_LEAD)

	var track := StyleBoxFlat.new()
	track.bg_color = Color(WELL, 0.9)
	track.border_color = BRONZE_LO
	track.set_border_width_all(1)
	track.set_corner_radius_all(4)
	track.content_margin_top = 4
	track.content_margin_bottom = 4
	var area := track.duplicate() as StyleBoxFlat
	area.bg_color = BRONZE
	area.border_color = BRONZE_HI
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", area)
	t.set_stylebox("grabber_area_highlight", "HSlider", area)
	t.set_icon("grabber", "HSlider", _diamond(24, BRONZE_HI))
	t.set_icon("grabber_highlight", "HSlider", _diamond(24, IVORY))
	t.set_icon("grabber_disabled", "HSlider", _diamond(24, FAINT))

	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0.35)
	sb.set_corner_radius_all(4)
	sb.content_margin_left = 4
	sb.content_margin_right = 4
	var g := StyleBoxFlat.new()
	g.bg_color = Color(BRONZE, 0.75)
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
	l.add_theme_constant_override("outline_size", 7)
	l.add_theme_color_override("font_outline_color", Color(INK, 0.85))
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
	var h := hbox(12)
	h.add_child(label(text, S_LEAD, col, 700, true))
	var r := MeanderRule.new()
	r.plain = true
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(r)
	return h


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
