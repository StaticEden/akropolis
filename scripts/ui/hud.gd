class_name HUD
extends CanvasLayer
## In-game interface. Boot adds it after the player exists; it listens to Game signals and reads units directly.
## Mouse: only visible panels and buttons take events, everything else falls through to the camera.

const SLOT_KEYS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0]
const DODGE_KEY := "Q"
const DODGE_REFILL := 6.0
## window id, name, key label, keycode
const MENU := [["inventory", "Inventory", "I", KEY_I], ["character", "Character", "C", KEY_C], ["classes", "Classes", "L", KEY_L], ["abilities", "Abilities", "K", KEY_K], ["wardrobe", "Wardrobe", "O", KEY_O],
	["journal", "Quest journal", "J", KEY_J], ["map", "Map", "M", KEY_M], ["bounties", "Bounties", "B", KEY_B], ["achievements", "Achievements", "H", KEY_H], ["pause", "Menu", "Esc", KEY_ESCAPE]]
const MENU_ICONS := {"pause": "menu_settings"}
const ZONE_SUB := {"akropolis": "City on the cliff", "southern_groves": "Levels 1 to 5", "northern_pass": "Levels 5 to 10", "kolossus_arena": "Level 10. Bring potions",
	"nephele": "Village above the weather", "skylands": "Levels 10 to 15", "aello_stage": "Level 15. Standing room only", "palace_gate": "Levels 16 to 20", "ink_garden": "Mind the borders", "clock_hall": "You are late", "throne": "Level 20. Unfinished business"}

var overlay: WorldOverlay
var frame: PlayerFrame
var target: UnitFrame
var boss: UnitFrame
var minimap: Minimap
var tracker: QuestTracker
var log_panel: LogPanel
var loot: Toasts
var notes: Toasts
var banner: Banner
var dialogue: DialogueBox
var death: DeathScreen
var cinema: Cinema
var card: HeroCard
var combo: HudParts.ComboCounter
var emotes: EmoteWheel
var windows := {}

var _root: Control
var _play: Control ## everything that steps aside for dialogue
var _entered := 0.0
var _win_layer: Control
var _shade: ColorRect
var _hint: PanelContainer
var _hint_label: Label
var _vignette: Vignette
var _seen_uid := -1
var _merchant := ""
var _fake_mouse := false ## set by tests that push synthetic events


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	SettingsPanel.apply()
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = UIStyle.theme()
	add_child(_root)

	_play = Control.new()
	_play.set_anchors_preset(Control.PRESET_FULL_RECT)
	_play.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_play)
	overlay = WorldOverlay.new()
	_play.add_child(overlay)
	_vignette = Vignette.new()
	_root.add_child(_vignette)
	add_child(MapBaker.new())

	frame = PlayerFrame.new()
	_place(frame, Control.PRESET_CENTER_BOTTOM, Vector2(0, -12))
	card = HeroCard.new()
	card.pressed.connect(toggle.bind("classes"))
	_place(card, Control.PRESET_TOP_LEFT, Vector2(14, 12))
	target = UnitFrame.new()
	_place(target, Control.PRESET_CENTER_TOP, Vector2(0, 16))
	boss = UnitFrame.new(true)
	_place(boss, Control.PRESET_CENTER_TOP, Vector2(0, 14))
	minimap = Minimap.new()
	_place(minimap, Control.PRESET_TOP_RIGHT, Vector2(-14, 8))
	tracker = QuestTracker.new()
	_place(tracker, Control.PRESET_TOP_RIGHT, Vector2(0, 300))
	combo = HudParts.ComboCounter.new()
	combo.visible = false
	_place(combo, Control.PRESET_CENTER_LEFT, Vector2(24, -70))
	log_panel = LogPanel.new()
	_place(log_panel, Control.PRESET_BOTTOM_LEFT, Vector2(10, -14))
	_place(HudParts.WaveCounter.new(), Control.PRESET_TOP_LEFT, Vector2(18, 290))
	loot = Toasts.new()
	_place(loot, Control.PRESET_BOTTOM_RIGHT, Vector2(-16, -146))
	notes = Toasts.new()
	notes.centered = true
	notes.limit = 3
	notes.alignment = BoxContainer.ALIGNMENT_BEGIN
	_place(notes, Control.PRESET_CENTER_TOP, Vector2(0, 326))
	_build_menu()
	_build_hint()
	banner = Banner.new()
	_play.add_child(banner)
	dialogue = DialogueBox.new()
	_root.add_child(dialogue)

	_win_layer = Control.new()
	_win_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_win_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_win_layer)
	emotes = EmoteWheel.new()
	_root.add_child(emotes)
	cinema = Cinema.new()
	_root.add_child(cinema)
	death = DeathScreen.new()
	_root.add_child(death)
	_shade = ColorRect.new()
	_shade.color = Color(0.03, 0.03, 0.06, 0.55)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.visible = false
	_root.add_child(_shade)
	for w: GameWindow in [InventoryWindow.new(), CharacterWindow.new(), JournalWindow.new(), MapWindow.new(), AbilitiesWindow.new(), ShopWindow.new(), ClassesWindow.new(), WardrobeWindow.new(), FountainWindow.new(), BountyWindow.new(), AchievementsWindow.new()]:
		windows[w.id] = w
		_win_layer.add_child(w)
	var pw := PauseWindow.new()
	windows["pause"] = pw
	_root.add_child(pw)
	pw.visibility_changed.connect(func() -> void: _shade.visible = pw.visible)
	(windows.shop as GameWindow).closed.connect(func() -> void:
		_merchant = ""
		(windows.inventory as InventoryWindow).shop_open = false
		(windows.inventory as InventoryWindow).mark_dirty())
	_root.add_child(UITip.new())
	_connect_game()
	_refresh_all()
	if Game.zone != "":
		_on_zone(Game.zone)


func _place(c: Control, preset: Control.LayoutPreset, off: Vector2) -> void:
	_play.add_child(c)
	c.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE)
	var right := preset in [Control.PRESET_TOP_RIGHT, Control.PRESET_BOTTOM_RIGHT, Control.PRESET_CENTER_RIGHT]
	var mid := preset in [Control.PRESET_CENTER_TOP, Control.PRESET_CENTER_BOTTOM]
	var low := preset in [Control.PRESET_BOTTOM_LEFT, Control.PRESET_BOTTOM_RIGHT, Control.PRESET_CENTER_BOTTOM]
	c.grow_horizontal = Control.GROW_DIRECTION_BOTH if mid else (Control.GROW_DIRECTION_BEGIN if right else Control.GROW_DIRECTION_END)
	c.grow_vertical = Control.GROW_DIRECTION_BEGIN if low else Control.GROW_DIRECTION_END
	c.position += off


## Two interlocking rows in the corner.
func _build_menu() -> void:
	var v := UIStyle.vbox(5)
	for row: Array in [MENU.slice(0, 5), MENU.slice(5)]:
		var h := UIStyle.hbox(-3)
		h.alignment = BoxContainer.ALIGNMENT_END
		for m: Array in row:
			h.add_child(MenuButtonIcon.new(MENU_ICONS.get(m[0], "menu_" + m[0]), m[1], m[2], func() -> void: toggle(m[0])))
		v.add_child(h)
	_place(v, Control.PRESET_BOTTOM_RIGHT, Vector2(-14, -12))


func _build_hint() -> void:
	_hint = UIStyle.panel("hud")
	_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(_hint.get_theme_stylebox("panel") as LacquerBox).set_margins(16, 7)
	var h := UIStyle.hbox(12)
	h.add_child(KeyCap.new("F"))
	_hint_label = UIStyle.label("", 22, UIStyle.IVORY, 700, true)
	h.add_child(_hint_label)
	_hint.add_child(h)
	_place(_hint, Control.PRESET_CENTER_BOTTOM, Vector2(0, -350))
	_hint.visible = false


func _connect_game() -> void:
	Game.char_changed.connect(_refresh_all)
	Game.stats_changed.connect(_on_stats)
	Game.inventory_changed.connect(_on_inventory)
	Game.equipment_changed.connect(_on_stats)
	Game.quests_changed.connect(_on_quests)
	Game.target_changed.connect(_on_target)
	Game.log_line.connect(log_panel.add)
	Game.toast.connect(_on_toast)
	Game.level_up.connect(_on_level)
	Game.job_changed.connect(_on_job)
	Game.damage_number.connect(overlay.add_number)
	Game.dialogue_opened.connect(_on_dialogue)
	Game.dialogue_closed.connect(dialogue.hide_dialogue)
	Game.shop_opened.connect(_on_shop)
	Game.zone_changed.connect(_on_zone)
	Game.player_died.connect(_on_died)
	Game.player_respawned.connect(func() -> void: death.visible = false)
	Game.cast_ended.connect(_on_cast_ended)
	Game.boss_engaged.connect(_on_boss)
	Game.class_switched.connect(_on_class)
	Game.cosmetics_changed.connect(_on_cosmetics)
	Game.stardust_changed.connect(_on_cosmetics)
	Game.limit_cutin.connect(_on_cutin)
	Game.combo_changed.connect(combo.hit)
	Game.chapter_card.connect(func(t: String, s: String) -> void: cinema.chapter(t, s))
	Game.achievement_unlocked.connect(_on_achievement)
	Game.bounties_changed.connect(_on_quests)
	Game.open_board.connect(func() -> void: (windows.bounties as GameWindow).open())
	Game.open_boutique.connect(_on_boutique)
	Game.boss_ended.connect(func() -> void: boss.set_unit(null); _on_target(_player_target()))


func _player_target() -> Node:
	var p: Object = Game.player
	if not is_instance_valid(p):
		return null
	var t: Variant = p.get("target")
	return t if is_instance_valid(t) else null


func _refresh_all() -> void:
	_on_stats()
	_on_inventory()
	_on_quests()


func _on_toast(t: String, s: String) -> void:
	if t.begins_with("Achievement"):
		return # drawn by _on_achievement
	var icon := "xp"
	var col := Color("ffe39a")
	if "uest" in t or "Return" in s or "ounty" in t:
		icon = "quest_main"
	elif "look" in t:
		icon = "menu_wardrobe"
		col = UIStyle.PINK.lightened(0.3)
	elif "lasses" in t:
		icon = "menu_classes"
	notes.add(icon, t, s, col)


func _on_class(c: String) -> void:
	var d: Dictionary = DB.CLASSES[c]
	card.dirty()
	card.mood("happy", 2.0)
	banner.push("job", String(d.get("short", d.name)), "Level %d. %s" % [int(Game.char.level), d.blurb], d.color, 1.7)
	_refresh_all()
	_dirty(["classes", "wardrobe"])


func _on_cosmetics() -> void:
	card.dirty()
	_dirty(["wardrobe", "fountain", "classes", "shop", "character", "inventory"])


func _on_cutin(_cls: String, move: String, shout: String, col: Color) -> void:
	cinema.cutin(move, shout, col)


func _on_achievement(id: String) -> void:
	var a: Dictionary = DB.ACHIEVEMENTS.get(id, {})
	notes.add("achievement", "Achievement: %s" % a.get("name", id), String(a.get("desc", "")), UIStyle.GOLD)
	card.mood("smug", 2.5)
	_dirty(["achievements"])


func _on_boutique(page: String) -> void:
	match page:
		"classes": (windows.classes as GameWindow).open()
		"fountain": (windows.fountain as GameWindow).open()
		_:
			(windows.wardrobe as WardrobeWindow).set_shop(true)
			(windows.wardrobe as GameWindow).open()


func _dirty(ids: Array) -> void:
	for i in ids:
		(windows[i] as GameWindow).mark_dirty()


func _on_stats() -> void:
	_dirty(["inventory", "character", "abilities", "shop", "classes"])


## Loot toasts come from comparing uids, so every source of items is covered.
func _on_inventory() -> void:
	_dirty(["inventory", "character", "shop"])
	var top := _seen_uid
	var fresh := {}
	for e in Game.char.get("inventory", []):
		var u := int(e.uid)
		if u > _seen_uid:
			top = maxi(top, u)
			if _seen_uid >= 0:
				fresh[e.id] = int(fresh.get(e.id, 0)) + 1
	_seen_uid = maxi(top, 0)
	for id in fresh:
		var it: Dictionary = DB.ITEMS.get(id, {})
		if not it.is_empty():
			loot.add(it.icon, it.name + (" x%d" % fresh[id] if fresh[id] > 1 else ""), "", UITip.item_color(it))


func _on_quests() -> void:
	tracker.refresh()
	_dirty(["journal", "bounties"])


func _on_target(t: Variant) -> void:
	var u: Node = t if is_instance_valid(t) else null
	target.set_unit(null if u != null and u == boss.unit else u)


func _on_boss(b: Node) -> void:
	if b != boss.unit:
		var id := String(b.get("id"))
		var d: Dictionary = DB.MONSTERS.get(id, {})
		var nm := String(d.get("name", b.get("display_name")))
		var sub := String(d.get("title", ""))
		if ", " in nm:
			if sub == "":
				sub = nm.get_slice(", ", 1)
				sub = sub[0].to_upper() + sub.substr(1)
			nm = nm.get_slice(", ", 0)
		cinema.boss(id, nm, sub)
	boss.set_unit(b)
	_on_target(_player_target())


func _on_cast_ended(who: Object, ok: bool) -> void:
	if who == Game.player:
		frame.cast.finish(ok)
	if who == target.unit:
		target.finish_cast(ok)
	if who == boss.unit:
		boss.finish_cast(ok)


func _on_level(lv: int) -> void:
	banner.push("level", "Level %d!" % lv, "HP and MP restored", UIStyle.GOLD, 1.6)
	card.mood("happy", 3.0)


func _on_job(c: String) -> void:
	var d: Dictionary = DB.CLASSES[c]
	card.dirty()
	banner.push("job", "You are now a %s" % d.get("short", d.name), d.blurb, d.color, 3.0)


func _on_zone(z: String) -> void:
	if Game.ZONE_NAMES.has(z):
		banner.push("zone", Game.ZONE_NAMES[z], ZONE_SUB.get(z, ""), UIStyle.CORAL if z in ["kolossus_arena", "aello_stage", "throne"] else UIStyle.TEAL)


func _on_dialogue(npc: String, pages: Array, options: Array) -> void:
	for k in windows:
		(windows[k] as GameWindow).close()
	_merchant = npc
	dialogue.show_dialogue(npc, pages, options)


func _on_shop(id: String) -> void:
	(windows.shop as ShopWindow).open_shop(id)


func _on_died() -> void:
	for k in windows:
		(windows[k] as GameWindow).close()
	if dialogue.visible:
		Game.close_dialogue()
	death.appear()


func toggle(id: String) -> void:
	var w: GameWindow = windows[id]
	if id == "wardrobe" and not w.visible:
		(w as WardrobeWindow).set_shop(false)
	if w.visible:
		w.close()
	elif not dialogue.visible and (not death.visible or id == "pause"):
		w.open()


func _top_window() -> GameWindow:
	if windows.pause.visible:
		return windows.pause
	for i in range(_win_layer.get_child_count() - 1, -1, -1):
		var w := _win_layer.get_child(i) as GameWindow
		if w and w.visible:
			return w
	return null


## A press that no panel took starts a camera drag. Until every button is up again the interface ignores the
## mouse completely, so dragging across a window or the hotbar never interrupts the camera.
func _world_drag(on: bool) -> void:
	_root.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED if on else Control.MOUSE_BEHAVIOR_INHERITED


func _input(e: InputEvent) -> void:
	if e is InputEventMouseButton and not e.pressed and e.button_mask == 0:
		_world_drag.call_deferred(false)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and not e.pressed and e.physical_keycode == KEY_X:
		emotes.released()
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		_world_drag(true)
		return
	if not (e is InputEventKey) or not e.pressed or e.echo or e.ctrl_pressed or e.alt_pressed or e.meta_pressed:
		return
	var k: int = e.physical_keycode if e.physical_keycode != 0 else e.keycode
	var used := true
	if dialogue.handle_key(k):
		pass
	elif emotes.visible:
		if k in [KEY_X, KEY_ESCAPE]:
			emotes.close()
	elif k == KEY_X and not Game.any_ui_open():
		emotes.open()
	elif k == KEY_ESCAPE:
		var w := _top_window()
		if w:
			w.close()
		elif _player_target() != null and not death.visible:
			Game.set_target(null)
		else:
			toggle("pause")
	elif windows.pause.visible:
		pass
	elif death.visible:
		if k in [KEY_ENTER, KEY_KP_ENTER, KEY_F]:
			Game.respawn()
	else:
		used = false
		for m: Array in MENU:
			if m[3] == k and not e.shift_pressed:
				toggle(m[0])
				used = true
		if not used:
			frame.press(SLOT_KEYS.find(k), e.shift_pressed) # feedback only, the player script acts on the key
	if used:
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	_play.modulate.a = move_toward(_play.modulate.a, 0.0 if dialogue.visible else 1.0, dt * 6.0)
	_play.visible = _play.modulate.a > 0.01
	var p: Object = Game.player
	if not is_instance_valid(p):
		return
	_entered += dt
	if _entered > 1.0 and _entered - dt <= 1.0:
		cinema.prepare()
	var txt := ""
	if p.has_method("interact_hint") and not Game.any_ui_open() and not death.visible:
		txt = p.interact_hint()
	_hint.visible = txt != ""
	if txt != "" and _hint_label.text != txt:
		_hint_label.text = txt
		_hint.reset_size()
	if Input.get_mouse_button_mask() == 0 and _root.mouse_behavior_recursive == Control.MOUSE_BEHAVIOR_DISABLED and not _fake_mouse:
		_world_drag(false) # focus loss can eat the release event
	_vignette.level = 0.0 if p.dead else clampf(1.0 - (p.hp / maxf(p.max_hp, 1.0)) / 0.3, 0.0, 1.0)
	# walk away from the stall and the shop closes
	if windows.shop.visible and _merchant != "":
		for n in get_tree().get_nodes_in_group("npc"):
			if n.get("id") == _merchant and n.global_position.distance_to(p.global_position) > 9.0:
				(windows.shop as GameWindow).close()
				break


class Vignette extends Control:
	var level := 0.0
	var _s := -1.0
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _process(dt: float) -> void:
		_t += dt
		var v := level * (0.75 + 0.25 * sin(_t * 5.0))
		if absf(v - _s) > 0.004:
			_s = v
			queue_redraw()

	func _draw() -> void:
		if _s <= 0.01:
			return
		var c := Color(0.75, 0.06, 0.05, 0.55 * _s)
		var o := Color(c, 0.0)
		var d := size.y * 0.24
		var w := size.x
		var h := size.y
		for q: Array in [[Vector2(0, 0), Vector2(w, 0), Vector2(w - d, d), Vector2(d, d)], [Vector2(w, 0), Vector2(w, h), Vector2(w - d, h - d), Vector2(w - d, d)],
			[Vector2(w, h), Vector2(0, h), Vector2(d, h - d), Vector2(w - d, h - d)], [Vector2(0, h), Vector2(0, 0), Vector2(d, d), Vector2(d, h - d)]]:
			draw_polygon(PackedVector2Array(q), PackedColorArray([c, c, o, o]))


class KeyCap extends Control:
	var _k := ""

	func _init(k: String) -> void:
		_k = k
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(32, 34)
		size_flags_vertical = SIZE_SHRINK_CENTER

	func _draw() -> void:
		HudParts.keycap(self, Rect2(1, 0, 30, 30), _k, 20)


class MenuButtonIcon extends Control:
	const S := 54.0
	var _icon := ""
	var _key := ""
	var _hover := false
	var _cb: Callable

	func _init(icon: String, title: String, key: String, cb: Callable) -> void:
		_icon = icon
		_key = key
		_cb = cb
		custom_minimum_size = Vector2(S + 9, S)
		mouse_filter = MOUSE_FILTER_PASS
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: _hover = true; queue_redraw(); UITip.show_text(self, "%s  (%s)" % [title, key], ""))
		mouse_exited.connect(func() -> void: _hover = false; queue_redraw(); UITip.hide_for(self))

	func _has_point(p: Vector2) -> bool:
		var x := p.x - 9.0 * (1.0 - p.y / S)
		return p.y >= 0.0 and p.y <= S and x >= 0.0 and x <= S

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			if e.pressed:
				UIStyle.sfx("ui_click")
				_cb.call()

	func _draw() -> void:
		var r := Rect2(1, 1, S + 7, S - 2)
		var pts := LacquerBox.slab(r, 9)
		draw_polyline(LacquerBox.closed(pts), UIStyle.INK, 6.0, true)
		draw_colored_polygon(pts, UIStyle.BRONZE_HI if _hover else Color("3a2f7e", 0.94))
		draw_colored_polygon(LacquerBox.below(pts, S * 0.6), Color("ffb53a") if _hover else Color("2a2160", 0.94))
		draw_polyline(LacquerBox.closed(pts), UIStyle.PAPER, 2.0, true)
		Icons.draw(self, _icon, Rect2(12, 4, 40, 40))
		var f := UIStyle.font(800)
		var fs := 15
		var w := f.get_string_size(_key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string_outline(f, Vector2(S - w - 3, S - 6), _key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 8, UIStyle.INK)
		draw_string(f, Vector2(S - w - 3, S - 6), _key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.PAPER)
