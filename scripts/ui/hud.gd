class_name HUD
extends CanvasLayer
## In-game interface. Boot adds it after the player exists; it listens to Game signals and reads units directly.
## Mouse: only visible panels and buttons take events, everything else falls through to the camera.
## Every piece can be moved and scaled by the player (Settings, "Arrange interface"); offsets live in Game.settings.hud.

const SLOT_KEYS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0]
## window id, name, key label, keycode
const MENU := [["character", "Character", "C", KEY_C], ["inventory", "Inventory", "I", KEY_I], ["abilities", "Abilities", "K", KEY_K], ["classes", "Classes", "L", KEY_L], ["wardrobe", "Wardrobe", "O", KEY_O],
	["journal", "Journal", "J", KEY_J], ["map", "Map", "M", KEY_M], ["social", "Social", "U", KEY_U], ["bounties", "Bounties", "B", KEY_B], ["achievements", "Achievements", "H", KEY_H], ["emotes", "Emotes", "X", KEY_X], ["pause", "System", "Esc", KEY_ESCAPE]]
const ZONE_SUB := {"akropolis": "City on the cliff", "southern_groves": "Levels 1 to 5", "northern_pass": "Levels 5 to 10", "kolossus_arena": "Level 10. Bring potions",
	"nephele": "Village above the weather", "skylands": "Levels 10 to 15", "aello_stage": "Level 15. Standing room only", "palace_gate": "Levels 16 to 20", "ink_garden": "Mind the borders", "clock_hall": "You are late", "throne": "Level 20. Unfinished business"}

static var inst: HUD

var plates: Plates
var numbers: Numbers
var actions: ActionBlock
var target: TargetBar
var boss: TargetBar
var minimap: RoundMap
var party: PartyList
var strip: QuestStrip
var duty: DutyList
var chat: ChatBox
var corner: CornerBlock
var loot: Notices
var errors: Notices
var herald: Herald
var dialogue: DialogueBox
var death: DeathScreen
var arrange: HudArrange
var windows := {}
var pieces := {} ## id -> {node, anchor, offset, name}

var _root: Control
var _play: Control ## everything that steps aside for dialogue
var _win_layer: Control
var _shade: ColorRect
var _hint: HintLine
var _vignette: Vignette
var _seen_uid := -1
var _merchant := ""
var _fake_mouse := false ## set by tests that push synthetic events


func _enter_tree() -> void:
	inst = self


func _exit_tree() -> void:
	if inst == self:
		inst = null


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	SettingsPanel.apply()
	_root = _full(self)
	_root.theme = Ui.theme()
	_play = _full(_root)
	plates = Plates.new()
	_play.add_child(plates)
	numbers = Numbers.new()
	_play.add_child(numbers)
	_vignette = Vignette.new()
	_root.add_child(_vignette)
	_root.move_child(_vignette, 0)
	add_child(MapBaker.new())

	strip = QuestStrip.new()
	strip.pressed.connect(toggle.bind("journal"))
	place("quest", strip, Vector2(0, 0), Vector2(34, 26), "Main quest")
	party = PartyList.new()
	place("party", party, Vector2(0, 0), Vector2(52, 104), "Party list")
	target = TargetBar.new()
	place("target", target, Vector2(0.5, 0), Vector2(116, 78), "Target")
	boss = TargetBar.new(true)
	place("boss", boss, Vector2(0.5, 0), Vector2(0, 26), "Boss")
	minimap = RoundMap.new()
	minimap.pressed.connect(toggle.bind("map"))
	place("map", minimap, Vector2(1, 0), Vector2(-24, 24), "Map and clock")
	duty = DutyList.new()
	place("duty", duty, Vector2(1, 0), Vector2(-26, 330), "Quest list")
	actions = ActionBlock.new()
	actions.window_wanted.connect(toggle)
	place("actions", actions, Vector2(0.5, 1), Vector2(0, -8), "Actions")
	chat = ChatBox.new()
	place("chat", chat, Vector2(0, 1), Vector2(30, -22), "Chat")
	corner = CornerBlock.new()
	corner.wanted.connect(toggle)
	place("corner", corner, Vector2(1, 1), Vector2(-28, -16), "Bag and menu")
	loot = Notices.new()
	place("loot", loot, Vector2(1, 1), Vector2(-30, -146), "Obtained items")
	errors = Notices.new(true)
	place("errors", errors, Vector2(0.5, 1), Vector2(0, -392), "Messages")
	place("waves", WaveCount.new(), Vector2(0.5, 0), Vector2(0, 150), "Afterparty")
	_hint = HintLine.new()
	place("hint", _hint, Vector2(0.5, 1), Vector2(0, -372), "Interaction")
	herald = Herald.new()
	_root.add_child(herald)
	dialogue = DialogueBox.new()
	_root.add_child(dialogue)

	_win_layer = _full(_root)
	death = DeathScreen.new()
	_root.add_child(death)
	_shade = ColorRect.new()
	_shade.color = Color(0.02, 0.025, 0.035, 0.55)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.visible = false
	_root.add_child(_shade)
	for f: String in ["inventory", "character", "journal", "map", "abilities", "shop", "classes", "wardrobe", "fountain", "bounties", "achievements", "social", "inspect", "fitting", "emotes", "pause"]:
		var file := "res://scripts/ui/windows/%s_window.gd" % {"bounties": "bounty"}.get(f, f)
		if not ResourceLoader.exists(file):
			continue
		var w: Control = (load(file) as GDScript).new()
		windows[f] = w
		(_root if f == "pause" else _win_layer).add_child(w)
	if windows.has("pause"):
		windows.pause.visibility_changed.connect(func() -> void: _shade.visible = windows.pause.visible)
	if windows.has("shop"):
		windows.shop.closed.connect(func() -> void:
			_merchant = ""
			windows.inventory.shop_open = false
			windows.inventory.mark_dirty())
	arrange = HudArrange.new(self)
	_root.add_child(arrange)
	_root.add_child(CtxMenu.new())
	_root.add_child(UITip.new())
	_play.resized.connect(relayout)
	relayout()
	_connect_game()
	_refresh_all()
	if Game.zone != "":
		_on_zone(Game.zone)


func _full(parent: Node) -> Control:
	var c := Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(c)
	return c


# --- layout ----------------------------------------------------------------

func place(id: String, c: Control, anchor: Vector2, offset: Vector2, title: String) -> void:
	pieces[id] = {"node": c, "anchor": anchor, "offset": offset, "name": title}
	_play.add_child(c)


## user entry: [dx, dy, scale]
func user(id: String) -> Array:
	var h: Variant = Game.settings.get("hud", {})
	var e: Variant = h.get(id) if h is Dictionary else null
	return e if e is Array and e.size() == 3 else [0.0, 0.0, 1.0]


func relayout() -> void:
	var a := _play.size
	if a.x < 10.0:
		return
	for id in pieces:
		var p: Dictionary = pieces[id]
		var c: Control = p.node
		var u := user(id)
		var s := c.size
		c.pivot_offset = s * (p.anchor as Vector2)
		c.scale = Vector2.ONE * float(u[2])
		var at: Vector2 = (a - s) * (p.anchor as Vector2) + (p.offset as Vector2) + Vector2(u[0], u[1])
		c.position = at.round()


# --- signals ---------------------------------------------------------------

func _connect_game() -> void:
	Game.char_changed.connect(_refresh_all)
	Game.stats_changed.connect(_on_stats)
	Game.inventory_changed.connect(_on_inventory)
	Game.equipment_changed.connect(_on_stats)
	Game.quests_changed.connect(_on_quests)
	Game.target_changed.connect(_on_target)
	Game.log_line.connect(_on_log)
	Game.toast.connect(_on_toast)
	Game.level_up.connect(func(lv: int) -> void: herald.push("level", "Level %d" % lv, "HP and MP restored", Ui.GOLD))
	Game.job_changed.connect(_on_job)
	Game.damage_number.connect(numbers.add)
	Game.dialogue_opened.connect(_on_dialogue)
	Game.dialogue_closed.connect(dialogue.hide_dialogue)
	Game.shop_opened.connect(func(id: String) -> void: windows.shop.open_shop(id))
	Game.zone_changed.connect(_on_zone)
	Game.player_died.connect(_on_died)
	Game.player_respawned.connect(func() -> void: death.visible = false)
	Game.cast_ended.connect(_on_cast_ended)
	Game.boss_engaged.connect(_on_boss)
	Game.class_switched.connect(_on_job)
	Game.cosmetics_changed.connect(_on_cosmetics)
	Game.stardust_changed.connect(_on_cosmetics)
	Game.limit_cutin.connect(func(_c: String, move: String, shout: String, col: Color) -> void: herald.push("limit", move, "“%s”" % shout if shout != "" else "", col.lerp(Color("f0b468"), 0.5)))
	Game.combo_changed.connect(actions.chain.hit)
	Game.chapter_card.connect(func(t: String, s: String) -> void: herald.push("chapter", s, t, Ui.GOLD))
	Game.achievement_unlocked.connect(_on_achievement)
	Game.bounties_changed.connect(_on_quests)
	Game.open_board.connect(func() -> void: windows.bounties.open())
	Game.open_boutique.connect(_on_boutique)
	Game.boss_ended.connect(_on_boss_end)
	_link_social()


func _link_social() -> void:
	if Soc.node() == null:
		return
	Soc.link("party_changed", _on_party)
	Soc.link("players_changed", _dirty.bind(["social"]))
	Soc.link("guild_changed", _dirty.bind(["social"]))
	Soc.link("hunt_changed", func(_id: Variant) -> void: duty.refresh(); _dirty(["social"]))


func _on_party() -> void:
	party.refresh()
	_dirty(["social", "inspect"])


func _player_target() -> Object:
	var p: Object = Game.player
	if not is_instance_valid(p):
		return null
	var t: Variant = p.get("target")
	return t if is_instance_valid(t) else null


func _refresh_all() -> void:
	_on_stats()
	_on_inventory()
	_on_quests()


func _on_log(s: String, kind: String) -> void:
	chat.add(s, kind)
	if kind == "error":
		errors.add("", s, Color("ff9d86"))


func _on_toast(t: String, s: String) -> void:
	if t.begins_with("Achievement"):
		return # drawn by _on_achievement
	if t == "Quest complete" or t == "Bounty complete":
		herald.push("quest", s, t, Ui.GOLD)
	elif t == "Quest accepted":
		herald.push("quest", s, t, Ui.SKY)
	elif "look" in t:
		loot.add("menu_wardrobe", s if s != "" else t, Ui.TEAL)
	elif t.begins_with("New ability"):
		herald.push("quest", t.trim_prefix("New ability: "), "New ability. " + s, Ui.SKY)
	else:
		herald.push("quest", t, s, Ui.GOLD)


func _on_job(c: String) -> void:
	var d: Dictionary = DB.CLASSES[c]
	herald.push("class", String(d.get("short", d.name)), "Level %d.  %s" % [int(Game.char.level), d.blurb], (d.color as Color).lerp(Ui.GOLD, 0.45))
	_refresh_all()
	_dirty(["classes", "wardrobe", "fitting"])


func _on_cosmetics() -> void:
	_dirty(["wardrobe", "fountain", "classes", "shop", "character", "inventory", "fitting"])


func _on_achievement(id: String) -> void:
	var a: Dictionary = DB.ACHIEVEMENTS.get(id, {})
	herald.push("quest", String(a.get("name", id)), "Achievement. " + String(a.get("desc", "")), Ui.GOLD)
	_dirty(["achievements"])


func _on_boutique(page: String) -> void:
	match page:
		"classes": windows.classes.open()
		"fountain": windows.fountain.open()
		_:
			windows.wardrobe.set_shop(true)
			windows.wardrobe.open()


func _dirty(ids: Array) -> void:
	for i in ids:
		if windows.has(i):
			windows[i].mark_dirty()


func _on_stats() -> void:
	_dirty(["inventory", "character", "abilities", "shop", "classes"])


## Loot lines come from comparing uids, so every source of items is covered.
func _on_inventory() -> void:
	_dirty(["inventory", "character", "shop", "fitting"])
	corner.refresh()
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
			loot.add(it.icon, it.name + (" x%d" % fresh[id] if fresh[id] > 1 else ""), UITip.item_color(it))


func _on_quests() -> void:
	strip.refresh()
	duty.refresh()
	_dirty(["journal", "bounties"])


func _on_target(t: Variant) -> void:
	var u: Object = t if is_instance_valid(t) else null
	if boss.unit != null: # the boss bar takes the top; other targets sit below it
		pieces.target.offset = Vector2(116, 128)
	else:
		pieces.target.offset = Vector2(116, 78)
	relayout()
	target.set_unit(null if u != null and u == boss.unit else u)


func _on_boss(b: Node) -> void:
	if b != boss.unit:
		var d: Dictionary = DB.MONSTERS.get(String(b.get("id")), {})
		var nm := String(d.get("name", b.get("display_name")))
		var sub := String(d.get("title", ""))
		if ", " in nm:
			if sub == "":
				sub = nm.get_slice(", ", 1)
				sub = sub[0].to_upper() + sub.substr(1)
			nm = nm.get_slice(", ", 0)
		herald.push("boss", nm, sub, Color("f0a070"))
	boss.set_unit(b)
	_on_target(_player_target())


func _on_boss_end() -> void:
	var b := boss.unit
	if is_instance_valid(b) and b.get("dead") == true:
		herald.push("duty", "Duty Complete", String(b.display_name) + " has fallen", Ui.GOLD)
	boss.set_unit(null)
	_on_target(_player_target())


func _on_cast_ended(who: Object, ok: bool) -> void:
	if who == Game.player:
		actions.cast.finish(ok)
	if who == target.unit:
		target.finish_cast(ok)
	if who == boss.unit:
		boss.finish_cast(ok)


func _on_zone(z: String) -> void:
	if Game.ZONE_NAMES.has(z):
		herald.push("zone", Game.ZONE_NAMES[z], ZONE_SUB.get(z, ""), Color("f0a070") if z in ["kolossus_arena", "aello_stage", "throne"] else Ui.GOLD)


func _on_dialogue(npc: String, pages: Array, options: Array) -> void:
	for k in windows:
		windows[k].close()
	_merchant = npc
	dialogue.show_dialogue(npc, pages, options)


func _on_died() -> void:
	for k in windows:
		windows[k].close()
	if dialogue.visible:
		Game.close_dialogue()
	death.appear()


# --- windows ---------------------------------------------------------------

func toggle(id: String) -> void:
	if not windows.has(id):
		return
	var w: Control = windows[id]
	if id == "wardrobe" and not w.visible:
		w.set_shop(false)
	if w.visible:
		w.close()
	elif not dialogue.visible and (not death.visible or id == "pause"):
		w.open()


static func open(id: String) -> void:
	if inst and inst.windows.has(id) and not inst.windows[id].visible:
		inst.toggle(id)


static func inspect(id: Variant) -> void:
	if inst and inst.windows.has("inspect"):
		inst.windows.inspect.show_person(id)


## Item or cosmetic on the live model.
static func try_on(d: Dictionary) -> void:
	if inst and inst.windows.has("fitting"):
		inst.windows.fitting.try_on(d)


static func invite(id: Variant) -> void:
	var r := Soc.invite(id)
	if r != "":
		Game.log_line.emit(r, "error")


func _inspect_target() -> void:
	var t := _player_target()
	var p := Soc.of(t)
	if not p.is_empty():
		inspect(p.id)
	elif t == null or t == Game.player:
		errors.add("", "Pick an adventurer to look at first.", Color("ff9d86"))
	else:
		errors.add("", "%s would rather not be inspected." % t.get("display_name"), Color("ff9d86"))


func _top_window() -> Control:
	if windows.has("pause") and windows.pause.visible:
		return windows.pause
	for i in range(_win_layer.get_child_count() - 1, -1, -1):
		var w := _win_layer.get_child(i) as Control
		if w and w.visible:
			return w
	return null


# --- input -----------------------------------------------------------------

## A press that no panel took starts a camera drag. Until every button is up again the interface ignores the
## mouse completely, so dragging across a window or the hotbar never interrupts the camera.
func _world_drag(on: bool) -> void:
	_root.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED if on else Control.MOUSE_BEHAVIOR_INHERITED


func _input(e: InputEvent) -> void:
	if e is InputEventMouseButton and not e.pressed and e.button_mask == 0:
		_world_drag.call_deferred(false)
	elif e is InputEventMouseButton and e.pressed and chat.typing() and not chat.get_global_rect().has_point(e.position):
		chat.leave()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		_world_drag(true)
		return
	if not (e is InputEventKey) or not e.pressed or e.echo or e.ctrl_pressed or e.alt_pressed or e.meta_pressed:
		return
	var k: int = e.physical_keycode if e.physical_keycode != 0 else e.keycode
	var used := true
	if arrange.visible:
		if k == KEY_ESCAPE:
			arrange.done()
	elif dialogue.handle_key(k):
		pass
	elif k == KEY_ESCAPE:
		var w := _top_window()
		if w:
			w.close()
		elif _player_target() != null and not death.visible:
			Game.set_target(null)
		else:
			toggle("pause")
	elif windows.has("pause") and windows.pause.visible:
		pass
	elif death.visible:
		if k in [KEY_ENTER, KEY_KP_ENTER, KEY_F]:
			Game.respawn()
	elif k in [KEY_ENTER, KEY_KP_ENTER]:
		chat.focus()
	elif e.unicode == 47: # a slash starts a command on every keyboard layout
		chat.focus("/")
	elif k == KEY_T:
		_inspect_target()
	else:
		used = false
		for m: Array in MENU:
			if m[3] == k and not e.shift_pressed:
				toggle(m[0])
				used = true
		if not used:
			actions.press(SLOT_KEYS.find(k), e.shift_pressed) # feedback only, the player script acts on the key
	if used:
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	var a := 0.0 if dialogue.visible else 1.0
	if _play.modulate.a != a:
		_play.modulate.a = move_toward(_play.modulate.a, a, dt * 5.0)
		_play.visible = _play.modulate.a > 0.01
	var p: Object = Game.player
	if not is_instance_valid(p):
		return
	if Engine.get_process_frames() % 5 == 0:
		_hint.put(p.interact_hint() if p.has_method("interact_hint") and not Game.any_ui_open() and not death.visible else "")
	if Input.get_mouse_button_mask() == 0 and _root.mouse_behavior_recursive == Control.MOUSE_BEHAVIOR_DISABLED and not _fake_mouse:
		_world_drag(false) # focus loss can eat the release event
	_vignette.level = 0.0 if p.dead else clampf(1.0 - (p.hp / maxf(p.max_hp, 1.0)) / 0.3, 0.0, 1.0)
	# walk away from the stall and the shop closes
	if _merchant != "" and windows.has("shop") and windows.shop.visible and Engine.get_process_frames() % 20 == 0:
		for n in get_tree().get_nodes_in_group("npc"):
			if n.get("id") == _merchant and n.global_position.distance_to(p.global_position) > 9.0:
				windows.shop.close()
				break


## Edges of the picture redden when you are close to falling.
class Vignette extends Control:
	var level := 0.0
	var _s := 0.0
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_preset(PRESET_FULL_RECT)

	func _process(dt: float) -> void:
		if level <= 0.0 and _s <= 0.0:
			return
		_t += dt
		var v := level * (0.8 + 0.2 * sin(_t * 3.2))
		if absf(v - _s) > 0.006 or v == 0.0:
			_s = v
			queue_redraw()

	func _draw() -> void:
		if _s <= 0.01:
			return
		var c := Color(0.42, 0.03, 0.02, 0.55 * _s)
		var o := Color(c, 0.0)
		var d := size.y * 0.26
		var w := size.x
		var h := size.y
		for q: Array in [[Vector2(0, 0), Vector2(w, 0), Vector2(w - d, d), Vector2(d, d)], [Vector2(w, 0), Vector2(w, h), Vector2(w - d, h - d), Vector2(w - d, d)],
			[Vector2(w, h), Vector2(0, h), Vector2(d, h - d), Vector2(w - d, h - d)], [Vector2(0, h), Vector2(0, 0), Vector2(d, d), Vector2(d, h - d)]]:
			draw_polygon(PackedVector2Array(q), PackedColorArray([c, c, o, o]))


## "F  Talk to Captain Ione"
class HintLine extends Control:
	var _s := ""
	var _a := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(460, 34)
		size = custom_minimum_size
		mouse_filter = MOUSE_FILTER_IGNORE
		modulate.a = 0.0

	func put(s: String) -> void:
		_a = 1.0 if s != "" else 0.0
		if s != "" and s != _s:
			_s = s
			queue_redraw()

	func _process(dt: float) -> void:
		if modulate.a != _a:
			modulate.a = move_toward(modulate.a, _a, dt * 6.0)

	func _draw() -> void:
		var w := Ui.width(_s, 17) + 34
		var x := (size.x - w) * 0.5
		draw_texture_rect(Ui.tex("soft"), Rect2(x - 70, -14, w + 140, 60), false, Color(Ui.INK, 0.6))
		HUD.keycap(self, Vector2(x, 5), "F")
		Ui.text(self, Vector2(x + 34, 23), _s, 17, Ui.IVORY, 500)


## Small engraved key. Returns its width.
static func keycap(ci: CanvasItem, at: Vector2, k: String, a := 1.0) -> float:
	var w := maxf(24.0, Ui.width(k, 14, 600) + 14.0)
	Ui.patch(ci, "slot_over", Rect2(at, Vector2(w, 24)), Color(1, 1, 1, a))
	ci.draw_rect(Rect2(at + Vector2(2, 2), Vector2(w - 4, 20)), Color(Ui.SLATE, 0.8 * a))
	Ui.patch(ci, "slot_over", Rect2(at, Vector2(w, 24)), Color(1, 1, 1, a))
	Ui.text(ci, at + Vector2(w * 0.5, 17), k, 14, Color(Ui.GOLD, a), 600, 0)
	return w


## Endless waves at the Afterparty.
class WaveCount extends Control:
	var _sig := ""
	var _w := 0
	var _left := 0
	var _tw := ""

	func _init() -> void:
		custom_minimum_size = Vector2(360, 60)
		size = custom_minimum_size
		mouse_filter = MOUSE_FILTER_IGNORE
		visible = false

	func _process(_dt: float) -> void:
		if Engine.get_process_frames() % 10 != 0:
			return
		var g := Gauntlet.current
		var on := is_instance_valid(g)
		visible = on
		if on:
			_w = g.wave
			_left = g.alive.size()
			_tw = String(Gauntlet.TWISTS[g.twist][0]) if g.twist >= 0 and g.twist < Gauntlet.TWISTS.size() else ""
			var s := "%d|%d|%s" % [_w, _left, _tw]
			if s != _sig:
				_sig = s
				queue_redraw()

	func _draw() -> void:
		Ui.text(self, Vector2(180, 24), "Wave %d" % _w, 26, Ui.GOLD, 400, 0, true, 1.2)
		Ui.rule(self, Vector2(180, 32), 120, Color(Ui.BRONZE_HI, 0.8))
		Ui.text(self, Vector2(180, 50), ("%d left" % _left if _left > 0 else "Get ready") + ("   " + _tw if _tw != "" else ""), 15, Ui.IVORY, 500, 0)
