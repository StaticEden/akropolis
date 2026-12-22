extends Node
## Visual test bench: puts every screen into realistic and extreme states and saves screenshots.
## xvfb-run -a -s "-screen 0 1280x720x24" $G --path . --resolution 1280x720 res://scenes/ui/ui_test.tscn -- --shots [only=a,b] [out=dir]
## photo=<png> puts a screenshot behind the interface and switches the main 3D picture off (much faster; live portraits still render).
## Without --shots it stays open for playing around (player, monsters and NPCs are the real classes on a mock world).

var out := "res://shots/ui"
var only: PackedStringArray = []
var hud: HUD
var _photo: CanvasLayer
var world: MockWorld
var photo := "res://shots/ui/backdrop.png"


func _ready() -> void:
	var shots := false
	for a in OS.get_cmdline_user_args():
		if a == "--shots":
			shots = true
		elif a.begins_with("only="):
			only = a.trim_prefix("only=").split(",")
		elif a.begins_with("out="):
			out = a.trim_prefix("out=")
		elif a.begins_with("photo="):
			photo = a.trim_prefix("photo=")
	seed(7)
	if OS.get_cmdline_user_args().has("real"):
		await _real()
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("grab"): # clean picture of the real game without interface, for photo=
		var b := Node.new()
		b.set_script(load("res://scripts/core/boot.gd"))
		add_child(b)
		await get_tree().process_frame
		Game.start_new({"name": "Bot", "race": "fennari", "cls": "vagabond"})
		while Game.player == null or b._hud == null:
			await get_tree().process_frame
		b._hud.visible = false
		Game.player.warp(Vector3(0, 28.5, 36))
		Game.player.cam_yaw = 0.0
		Game.player.arm.spring_length = 6.0
		await _snap("backdrop", 12)
		get_tree().quit()
		return
	if photo != "" and FileAccess.file_exists(photo):
		var cl := CanvasLayer.new()
		cl.layer = 5
		var tr := TextureRect.new()
		tr.texture = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(photo)))
		tr.set_anchors_preset(Control.PRESET_FULL_RECT)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		cl.add_child(tr)
		add_child(cl)
		_photo = cl
		get_viewport().disable_3d = true
	if shots:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
		await _all()
		print("UI_TEST done")
		get_tree().quit()
	else:
		_game("vagabond", "Test Hero", 6)


func _bake(h: Node) -> void:
	for c in h.get_children():
		if c is MapBaker:
			var g := 0
			while not MapBaker.done and g < 4000:
				g += 1
				c._physics_process(0.02)
				if g % 200 == 0:
					await get_tree().process_frame
			print("REAL map baked ", MapBaker.done, " after ", g, " rect ", MapBaker.rect)


## The real game from start to a second map, with real key presses.
func _real() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var b := Node.new()
	b.set_script(load("res://scripts/core/boot.gd"))
	add_child(b)
	await get_tree().process_frame
	Game.settings["quality"] = 0
	Game.start_new({"name": "Bot", "race": "fennari", "cls": "dancer", "hair": 4, "hair_color": Color("ff8fc0")})
	while Game.player == null or b._hud == null:
		await get_tree().process_frame
	await _wait(10)
	await _bake(b._hud)
	await _snap("real_hud", 10)
	var hm: CharacterModel = b._hud.card._mv.model
	print("REAL hair ", hm.hair_nodes.map(func(m: MeshInstance3D) -> String: return "%s vis=%s aabb=%s skel=%s" % [m.name, m.is_visible_in_tree(), m.get_aabb().size, m.skeleton]), " look ", hm.look.get("hair"), " gear ", hm.gear_nodes.keys(), " hidden ", hm._hidden)
	var hb := hm.skel.find_bone("head")
	print("REAL head scale ", hm.skel.get_bone_pose_scale(hb), " global ", hm.skel.get_bone_global_pose(hb).basis.get_scale(), " anim ", hm.current, " playing ", hm.player_anim.is_playing(), " models in view ", b._hud.card._mv._pivot.get_child_count(), " bodies ", hm.get_child_count())
	b._hud.card._mv.fps = 0.0
	b._hud.card._mv._vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await _snap("real_hud_always", 6)
	b._hud.card.dirty()
	await _snap("real_hud_again", 6)
	if OS.get_cmdline_user_args().has("short"):
		return
	for k: Array in [[KEY_M, "real_map"], [KEY_X, "real_emotes"], [KEY_P, "real_photo"]]:
		for n in 2:
			var e := InputEventKey.new()
			e.physical_keycode = k[0]
			e.keycode = k[0]
			e.pressed = true
			get_viewport().push_input(e)
			await _wait(8)
			if n == 0:
				await _snap(k[1], 2)
		print("REAL ", k[1], " open left: ", Game._ui_open)
	Game.char["quests"]["mq9"] = {"step": 0, "count": [5, 1], "done": true}
	if Game.travel("skylands", "arrival"):
		var g := 0
		while Game.map_id != "skylands" and g < 600:
			g += 1
			await get_tree().process_frame
		while not is_instance_valid(Game.player) or not is_instance_valid(b._hud):
			await get_tree().process_frame
		await _wait(10)
		await _bake(b._hud)
		await _snap("sky_hud", 8)
		b._hud.toggle("map")
		await _snap("sky_map", 6)


func _want(n: String) -> bool:
	return only.is_empty() or only.has(n)


func _wait(n := 6) -> void:
	for i in n:
		await get_tree().process_frame


func _snap(n: String, frames := 6) -> void:
	await _wait(frames)
	if hud:
		for k in hud.windows:
			var w: Control = hud.windows[k]
			if w.visible and (w.size.x > 1590 or w.size.y > 890 or w.position.x < 0):
				print("ERROR wide window ", k, " ", w.size, " ", w.get_combined_minimum_size())
				for c in w.find_children("*", "Control", true, false):
					if c.get_combined_minimum_size().x > 700: print("  ", c.get_path(), " ", c.get_combined_minimum_size())
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n])
	print("shot ", n)


## Title and creation bring their own picture.
func _backdrop(on: bool) -> void:
	if _photo:
		_photo.visible = on
		get_viewport().disable_3d = on


func _all() -> void:
	_backdrop(false)
	if _want("title"):
		var t: Node = load("res://scenes/ui/title.tscn").instantiate()
		add_child(t)
		for f in ([0.20, 1.12, 2.5] if only.has("title") else []):
			t._op = f
			t.set_process(false)
			t._process(0.0)
			await _snap("title_op_%d" % int(f * 10), 3)
			t.set_process(true)
		t._finish_opening(false)
		await _snap("title", 25)
		t.queue_free()
		await _wait(2)
	if _want("title_save"):
		Game.char = {}
		_char("wizard", "Bartholomew Longname", 10)
		Game.save_game()
		var t2: Node = load("res://scenes/ui/title.tscn").instantiate()
		add_child(t2)
		t2._finish_opening(false)
		await _wait(14)
		t2._settings.visible = true
		await _snap("title_settings")
		t2._settings.visible = false
		t2._confirm.visible = true
		await _snap("title_save")
		t2.queue_free()
		await _wait(2)
	for c: Array in [["creation_vagabond", "akropolitan", "vagabond", 0, ""], ["creation_wizard", "marmoreal", "wizard", 0, "Orestis"], ["creation_crackhead", "fennari", "crackhead", 0, "X"], ["creation_dancer", "cindral", "dancer", 0, "Xanthe the Magnificen"], ["creation_samurai", "cindral", "vagabond", 1, "Theon"]]:
		if _want(c[0]) or only.has("creation"):
			var cr: Node = load("res://scenes/ui/creation.tscn").instantiate()
			add_child(cr)
			cr._name.text = c[4]
			cr._pick_race(c[1])
			cr._pick_class(c[2])
			cr._set_outfit(c[3])
			cr._check()
			await _snap(c[0], 14)
			cr.queue_free()
			await _wait(2)
	_backdrop(true)
	var hud_states := ["hud", "combat", "low", "npc", "dialogue", "options", "inventory", "tooltip", "character", "journal", "abilities", "map", "shop", "pause", "settings", "death", "boss", "level", "job", "zone", "crowd", "tip_ability", "dancer", "crack", "empty", "classes", "class_locked", "wardrobe", "wardrobe_try", "wardrobe_face", "wardrobe_pet", "pieces", "boutique", "fountain", "fountain_won", "bounties", "achievements", "vn_player", "cutin", "chapter", "bossintro", "combo", "perfect", "emotes", "photo", "waves", "input"]
	for s in hud_states:
		if _want(s):
			await _state(s)


func _char(cls: String, nm: String, lv: int) -> void:
	Game.char = {"name": nm, "race": "fennari", "cls": cls, "build": 0.4, "height": 1.0, "hair": 2, "skin": Color("e0a878"), "hair_color": Color("a5622c"), "eye_color": Color("5a8f6a"), "accent": Color("3c7a78"),
		"level": lv, "xp": 0 if lv >= 10 else int(Game.xp_needed(lv) * 0.62), "gold": 1234567 if lv >= 10 else 340, "equipment": {}, "inventory": [], "quests": {}, "playtime": 12345.0, "pos": null}
	for slot in DB.CLASSES[cls].start_gear:
		Game.char.equipment[slot] = Game._grant(DB.CLASSES[cls].start_gear[slot], true)
	for i in 3:
		Game._grant("potion")
	Game.char.merge({"stardust": 37, "eye_style": 0, "unlock_all": lv >= 5, "unlocked": [cls], "classes": {}}, true)
	Game._upgrade_char()
	if lv >= 5:
		for k: Array in [["wizard", 7, 300], ["dancer", 12, 900], ["grill", 4, 100]]:
			if k[0] != cls:
				Game.char.classes[k[0]] = {"level": k[1], "xp": k[2], "equipment": {}}
	Game.char.stats = {"kills": 73, "chests": 5, "best_combo": 41, "limits": 1, "bounties": 2}
	Game.char.ach = ["a_first", "a_chest5", "a_limit"]


func _own(ids: Array) -> void:
	for i in ids:
		if not i in Game.char.cos.owned:
			Game.char.cos.owned.append(i)


func _quest(q: String, count: Array, done := false) -> void:
	Game.char.quests[q] = {"step": 0, "count": count, "done": done}


func _game(cls: String, nm: String, lv: int) -> void:
	if world:
		world.queue_free()
		hud.queue_free()
		Game.player = null
		Game._ui_open.clear()
		await _wait(2)
	_char(cls, nm, lv)
	Game.stones = ["city"] if lv < 5 else ["city", "south"]
	world = MockWorld.new()
	add_child(world)
	Game.world = world
	Game.zone = ""
	for n: Array in [["captain_ione", Vector3(-3, 0, -7)], ["merchant_pallas", Vector3(4.5, 0, -8)], ["old_kostas", Vector3(8, 0, -3)], ["scout_lykos", Vector3(20, 0, -150)], ["sage_theano", Vector3(-9, 0, -14)]]:
		var npc := Npc.new()
		world.add_child(npc)
		npc.position = n[1]
		npc.setup(n[0])
	for m: Array in [["grove_boar", 1, Vector3(2, 0, -14)], ["amphora_crab", 3, Vector3(-6, 0, -20)], ["marble_sentinel", 9, Vector3(9, 0, -22)], ["kolossus", 10, Vector3(0, 0, -34)]]:
		var mo := Monster.new()
		world.add_child(mo)
		mo.position = m[2]
		mo.setup(m[0], m[1], m[2], 0.5)
		mo.data = mo.data.duplicate()
		mo.data["aggro"] = 0.0
	var p := Player.new()
	Game.player = p
	world.add_child(p)
	p.position = Vector3(0, 0.1, 0)
	p.facing = PI
	p.cam_yaw = 0.0
	hud = load("res://scenes/ui/hud.tscn").instantiate()
	add_child(hud)
	Game.quests_changed.emit()
	Game.stats_changed.emit()
	Game.inventory_changed.emit()
	await _wait(4)


func _mouse(pos: Vector2, button := 0, down := false, rel := Vector2.ZERO) -> void:
	var e: InputEventMouse
	if button:
		var b := InputEventMouseButton.new()
		b.button_index = button as MouseButton
		b.pressed = down
		b.button_mask = (1 << (button - 1)) as MouseButtonMask if down and button < 4 else 0 as MouseButtonMask
		e = b
	else:
		var m := InputEventMouseMotion.new()
		m.relative = rel
		m.button_mask = MOUSE_BUTTON_MASK_RIGHT if rel != Vector2.ZERO else 0 as MouseButtonMask
		e = m
	e.position = pos
	e.global_position = pos
	get_viewport().push_input(e, true)


## Camera must get wheel and right-drag everywhere except on an open window.
func _input_check() -> void:
	await _game("samurai", "Test Hero", 14)
	hud._fake_mouse = true
	var p: Player = Game.player
	p.set_physics_process(false)
	var vs := get_viewport().get_visible_rect().size
	var bad := 0
	for open_w in [false, true]:
		if open_w:
			hud.toggle("wardrobe")
			await _wait(8)
		var wr: Rect2 = hud.windows.wardrobe.get_global_rect()
		for s: Array in [["middle", 0.5, 0.45], ["hero card", 0.06, 0.08], ["minimap", 0.92, 0.12], ["tracker", 0.88, 0.32], ["combo", 0.08, 0.47], ["log", 0.1, 0.9], ["hotbar", 0.45, 0.94], ["limit", 0.76, 0.92], ["menu", 0.92, 0.95]]:
			var at := Vector2(vs.x * s[1], vs.y * s[2])
			var inside: bool = open_w and wr.has_point(at)
			var d0 := p.cam_dist
			var y0 := p.cam_yaw
			_mouse(at)
			_mouse(at, MOUSE_BUTTON_WHEEL_DOWN, true)
			var wheel := p.cam_dist != d0
			p.cam_dist = 6.0
			_mouse(at, MOUSE_BUTTON_RIGHT, true)
			for i in 5:
				_mouse(at + Vector2(9 * i, 0), 0, false, Vector2(9, 0))
			var drag := p.cam_yaw != y0
			_mouse(at, MOUSE_BUTTON_RIGHT, false)
			await _wait(2)
			var ok: bool = (not wheel and not drag) if inside else (wheel and drag)
			bad += 0 if ok else 1
			print("INPUT window=", open_w, " ", s[0], " inside=", inside, " wheel=", wheel, " drag=", drag, "" if ok else "  <-- WRONG")
	hud.windows.wardrobe.close()
	# every key opens and closes its window
	for m: Array in HUD.MENU:
		for n in 2:
			var k := InputEventKey.new()
			k.physical_keycode = m[3] if n == 0 or m[0] == "pause" else m[3]
			k.keycode = k.physical_keycode
			k.pressed = true
			get_viewport().push_input(k)
			await _wait(3)
			if hud.windows[m[0]].visible != (n == 0):
				bad += 1
				print("INPUT key ", m[2], " press ", n + 1, "  <-- WRONG")
	print("INPUT problems: ", bad)


func _mon(id: String) -> Monster:
	for m in get_tree().get_nodes_in_group("monster"):
		if m.id == id:
			return m
	return null


func _fill_bag() -> void:
	var ids := DB.ITEMS.keys()
	ids.shuffle()
	var i := 0
	while Game.bag().size() < Game.BAG_SIZE and i < ids.size():
		Game._grant(ids[i])
		i += 1
	Game.inventory_changed.emit()


func _logs() -> void:
	for l: Array in [["Welcome to Akropolis.", "info"], ["Quest accepted: Pork Problems", "quest"], ["Grove Boar hits you for 14.", "hurt"], ["Defeat Grove Boars (2/4)", "quest"], ["Grove Boar is defeated. 6 gold.", "loot"], ["You obtain Mythic Kolossal Visage.", "loot"], ["Out of range.", "error"], ["Three different moves. The crowd is healed.", "combat"], ["Marble Sentinel hits you for 128 and has the nerve to look bored about it.", "hurt"]]:
		Game.log_line.emit(l[0], l[1])


func _state(s: String) -> void:
	print("state ", s)
	match s:
		"input":
			await _input_check()
		"hud":
			await _game("vagabond", "Test Hero", 3)
			_quest("mq1", [2])
			_quest("sq1", [1])
			Game.quests_changed.emit()
			_logs()
			await _snap(s, 40)
		"empty":
			await _game("vagabond", "Al", 1)
			Game.char.inventory = Game.char.inventory.filter(func(e: Dictionary) -> bool: return Game.is_equipped(e.uid))
			hud.banner.clear()
			await _snap(s, 10)
		"combat", "crowd":
			await _game("samurai", "Test Hero", 10)
			var p: Player = Game.player
			hud.banner.clear()
			_quest("mq1", [4], true); _quest("mq6", [4, 1]); _quest("sq2", [4]); _quest("sq1", [2])
			Game.quests_changed.emit()
			_logs()
			var m := _mon("marble_sentinel")
			p.set_target(m)
			p.combo = "crosswind"; p.combo_left = 99.0
			p.resource = 72.0
			p.gcd_left = 1.7; p.gcd_total = 2.4
			p.cooldowns = {"crane_step": 9.4, "second_wind": 38.2}
			p.hp = p.max_hp * 0.63
			p.mp = 6400
			for st in ["stubborn", "still_water", "petals"]: p.add_status(st, 11.0)
			m.hp = m.max_hp * 0.44
			for st2 in ["petals", "slow", "hex", "mark"]: m.add_status(st2, 14.0, 1.0)
			if s == "crowd":
				for st3 in DB.STATUSES:
					if st3 not in ["stun", "crashed"]: p.add_status(st3, randf_range(2, 200)); m.add_status(st3, 30.0)
				m.display_name = "Marble Sentinel of the Extremely Long Name, Third of That Name"
				p.set_target(m)
			m.set_physics_process(false); p.set_physics_process(false)
			m.casting = {"name": "Pose Dramatically", "t": 1.6, "total": 2.6, "marks": []}
			p.casting = {"name": "Dawn Draw", "t": 0.7, "total": 1.3, "id": "dawn_draw", "target": m}
			await _wait(10)
			for n: Array in [[412, "hit"], [1893, "crit"], [66, "dot"]]: Game.damage_number.emit(m.center(), n[0], n[1])
			Game.damage_number.emit(p.center(), 128, "hurt")
			Game.damage_number.emit(p.center() + Vector3.UP, 340, "heal")
			Game.damage_number.emit(_mon("grove_boar").center(), 0, "miss")
			Game.give("kolossus_head_e"); Game.give("potion"); Game.give("frost_body_r")
			Game.toast.emit("Statue of Limitations", "Return to Scout Lykos")
			hud.frame.press(1)
			for m2 in hud.overlay._numbers: m2.life = 6.0; m2.t = 0.8
			await _snap(s, 3)
			p.casting = {}; m.casting = {}
		"low":
			await _game("wizard", "Mage", 10)
			var p2: Player = Game.player
			p2.set_physics_process(false)
			p2.hp = 38; p2.mp = 120; p2.resource = 100.0
			p2.set_target(_mon("grove_boar"))
			await _snap(s, 20)
		"dancer":
			await _game("dancer", "Mover", 7)
			hud.banner.clear()
			var pd: Player = Game.player
			pd.set_physics_process(false)
			pd.steps = ["noodle", "elbow", "lobster"]; pd.resource = 54.0
			await _snap(s, 10)
		"crack":
			await _game("crackhead", "Rocky", 10)
			hud.banner.clear()
			var pc: Player = Game.player
			pc.set_physics_process(false)
			pc.resource = 91.0
			for st4 in ["glimmer", "zoom", "rust", "god"]: pc.add_status(st4, 9.0)
			await _snap(s, 10)
		"npc":
			await _game("vagabond", "Test Hero", 1)
			hud.banner.clear()
			var n1 := get_tree().get_nodes_in_group("npc")[0] as Node3D
			Game.player.position = n1.position + Vector3(1.4, 0.1, 3.0)
			Game.player.set_target(n1)
			await _snap(s, 40)
		"dialogue", "options":
			await _game("vagabond", "Test Hero", 1)
			hud.banner.clear()
			await _wait(8)
			Game.talk("captain_ione")
			if s == "options":
				hud.dialogue._page = 2
				hud.dialogue._show_page()
				hud.dialogue._text.visible_characters = -1
			await _snap(s, 14)
			Game.close_dialogue()
		"inventory", "tooltip", "character":
			await _game("samurai" if s != "tooltip" else "wizard", "Wolfeschlegelsteinhaus", 10)
			hud.banner.clear()
			_fill_bag()
			hud.loot.visible = false
			hud.toggle("character" if s == "character" else "inventory")
			await _wait(8)
			if s == "tooltip":
				var iw := hud.windows.inventory as InventoryWindow
				for c in iw._cells:
					if not c.item.is_empty() and c.item.slot == "head":
						UITip.show_item(c, c.item, c.hint)
						break
			await _snap(s, 14)
		"journal":
			await _game("vagabond", "Test Hero", 7)
			hud.banner.clear()
			for q in ["mq1", "mq2", "mq3", "mq4", "mq5"]: _quest(q, [9], true)
			_quest("mq6", [4, 2]); _quest("sq1", [3])
			Game.quests_changed.emit()
			hud.toggle("journal")
			(hud.windows.journal as JournalWindow)._sel = "mq6"
			hud.windows.journal.refresh()
			await _snap(s, 12)
		"abilities":
			await _game("wizard", "Test Hero", 5)
			hud.banner.clear()
			hud.toggle("abilities")
			await _snap(s, 12)
			await _game("vagabond", "Test Hero", 5)
			hud.toggle("abilities")
			await _snap("abilities_vagabond", 12)
		"tip_ability":
			await _game("wizard", "Test Hero", 5)
			hud.banner.clear()
			UITip.show_ability(hud.frame.slots[8], hud.frame.slots[8].ability)
			await _snap(s, 10)
		"map":
			await _game("vagabond", "Test Hero", 5)
			_quest("mq1", [2])
			var guard := 0
			while not MapBaker.done and guard < 900:
				guard += 1
				await get_tree().physics_frame
			print("map baked after ", guard)
			hud.toggle("map")
			await _snap(s, 12)
		"shop":
			await _game("wizard", "Test Hero", 6)
			hud.banner.clear()
			for id in ["junk_tusk", "junk_tusk", "junk_marble", "hoplite_body_u", "grove_head_e"]: Game._grant(id)
			Game.inventory_changed.emit()
			Game.set_ui_open("shop", true)
			Game.shop_opened.emit("pallas")
			await _snap(s, 14)
		"pause", "settings":
			await _game("vagabond", "Test Hero", 2)
			hud.banner.clear()
			hud.toggle("pause")
			if s == "settings":
				hud.windows.pause._show(true)
			await _snap(s, 12)
			hud.windows.pause.close()
		"death":
			await _game("vagabond", "Test Hero", 2)
			Game.player.take_damage(99999.0, null, "hurt")
			await _snap(s, 14)
		"boss":
			await _game("samurai", "Test Hero", 10)
			hud.banner.clear()
			var k := _mon("kolossus")
			k.set_physics_process(false)
			Game.player.set_physics_process(false)
			Game.player.set_target(k)
			Game.boss_engaged.emit(k)
			k.hp = k.max_hp * 0.37
			k.add_status("enraged", 999.0)
			k.add_status("petals", 8.0, 1.0)
			k.casting = {"name": "Load-Bearing Slam", "t": 1.4, "total": 3.0, "marks": []}
			await _snap(s, 20)
		"classes", "class_locked":
			await _game("samurai", "Test Hero", 14 if s == "classes" else 3)
			hud.banner.clear()
			hud.toggle("classes")
			if s == "class_locked":
				(hud.windows.classes as ClassesWindow)._sel = "grill"
				hud.windows.classes.refresh()
			await _snap(s, 30)
		"wardrobe", "wardrobe_try", "wardrobe_face", "wardrobe_pet", "pieces", "boutique":
			await _game("samurai", "Test Hero", 12)
			hud.banner.clear()
			_own(["yukata", "cat_ears", "wings_paper", "hc_sakura", "pet_sprout", "mount_stag", "dye_pink", "aura_petals", "look_frost_body", "look_grove_legs", "look_hoplite_head"])
			Game.char.cos.worn = {"haircolor": "hc_sakura", "title": "title_newcomer"}
			if s == "boutique":
				Game.open_boutique.emit("shop")
			else:
				hud.toggle("wardrobe")
			var ww := hud.windows.wardrobe as WardrobeWindow
			match s:
				"wardrobe_try":
					ww._set_kind("back")
					for k in ["wings_neon", "techwear", "shades_star", "aura_petals"]: ww._select(k)
					ww._kind = "outfit"; ww._select("techwear")
				"wardrobe_face": ww._set_kind("hair"); ww._select("hair_09")
				"wardrobe_pet": ww._set_kind("mount"); ww._select("mount_stag")
				"pieces": ww._set_kind("pieces"); ww._select("look_frost_body")
				"boutique": ww._select("royal")
			await _snap(s, 24)
		"fountain", "fountain_won":
			await _game("wizard", "Test Hero", 8)
			hud.banner.clear()
			Game.open_boutique.emit("fountain")
			if s == "fountain_won":
				(hud.windows.fountain as FountainWindow)._draw_one()
				(hud.windows.fountain as FountainWindow)._art._rt = 1.6
			await _snap(s, 14)
		"bounties":
			await _game("vagabond", "Test Hero", 7)
			hud.banner.clear()
			Game.bounties()
			Game.accept_bounty("b1")
			Game.char.bounties.b1.have = 2
			Game.open_board.emit()
			await _snap(s, 24)
		"achievements":
			await _game("vagabond", "Test Hero", 7)
			hud.banner.clear()
			hud.toggle("achievements")
			await _snap(s, 12)
		"vn_player":
			await _game("samurai", "Wolfeschlegelsteinhaus", 10)
			hud.banner.clear()
			Game.set_ui_open("dialogue", true)
			Game.dialogue_opened.emit("rival_kassandros", Game.parse_pages("rival_kassandros", ["smug|Ah, the assistant. You may have heard me arrive.", "player:surprised|You fought Kolossus? I was under the impression that I fought Kolossus, at some length, with witnesses, a certain amount of marble in my hair and a bill from the council."]), [{"id": "bye", "text": "Farewell"}])
			await _wait(4)
			hud.dialogue._page = 1
			hud.dialogue._show_page()
			hud.dialogue._text.visible_characters = -1
			await _snap(s, 20)
			Game.close_dialogue()
		"cutin", "chapter", "bossintro":
			await _game("samurai" if s != "chapter" else "vagabond", "Test Hero", 10)
			hud.banner.clear()
			hud.cinema.prepare()
			await _wait(6)
			if s == "cutin":
				var li: Array = DB.LIMITS.samurai
				Game.limit_cutin.emit("samurai", li[0], li[1], Color(li[4]))
			elif s == "chapter":
				Game.chapter_card.emit("Chapter 2", "The Sky Is Also Unfinished")
			else:
				hud.cinema.boss("kolossus", "Kolossus", "The Unfinished")
			hud.cinema._t = 0.5 if s != "chapter" else 1.4
			hud.cinema.set_process(false)
			for i in 6:
				await _wait(1)
				hud.cinema.set_process(true); hud.cinema._process(0.03); hud.cinema.set_process(false)
			await _snap(s, 3)
			hud.cinema.set_process(true)
		"emotes":
			await _game("dancer", "Test Hero", 8)
			hud.banner.clear()
			hud.emotes.open()
			await _wait(4)
			hud.emotes.set_process(false)
			hud.emotes._t = 1.0
			hud.emotes._sel = 5
			hud.emotes.queue_redraw()
			await _snap(s, 6)
			hud.emotes.close()
			hud.emotes.set_process(true)
		"photo":
			await _game("dancer", "Test Hero", 8)
			hud.visible = false
			var pl := CanvasLayer.new()
			pl.layer = 90
			var po := PhotoOverlay.new()
			pl.add_child(po)
			add_child(pl)
			po.put("combat_idle", "surprised")
			po.saved("C:/Users/Somebody/Pictures/Akropolis/akropolis_2026-12-22.png")
			await _snap(s, 40)
			pl.queue_free()
		"waves":
			await _game("grill", "Test Hero", 12)
			hud.banner.clear()
			var ga := Gauntlet.new()
			ga.set_process(false)
			world.add_child(ga)
			ga.set_process(false)
			ga.wave = 7
			ga.twist = 1
			ga.alive = [1, 2, 3]
			Gauntlet.current = ga
			await _snap(s, 30)
			Gauntlet.current = null
		"combo", "perfect":
			await _game("grill", "Test Hero", 14)
			hud.banner.clear()
			var pg: Player = Game.player
			pg.set_physics_process(false)
			pg.limit = 100.0 if s == "combo" else 64.0
			pg.dodge_charges = 1; pg.dodge_t = 3.0
			pg.resource = 70
			pg.cooldowns = {"charcoal_dash": 8.0, "dad_joke": 21.0}
			for i in 12: Game.combo_changed.emit(87 + i)
			Game.damage_number.emit(pg.center(), 0, "perfect")
			await _snap(s, 10)
		"level", "job", "zone":
			await _game("vagabond", "Test Hero", 9)
			hud.banner.clear()
			if s == "level":
				Game.level_up.emit(10)
				Game.toast.emit("New ability: Stubborn", "Take 40% less damage for 10 seconds.")
			elif s == "job":
				Game.job_changed.emit("samurai")
			else:
				Game.zone_changed.emit("southern_groves")
			await _snap(s, 8)


## Flat ground with a few boxes and the functions Game and HUD expect from the real world.
class MockWorld extends Node3D:
	func _init() -> void:
		var env := Environment.new()
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color("a9c6d6")
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color("c9c2d8")
		env.ambient_light_energy = 0.7
		var we := WorldEnvironment.new()
		we.environment = env
		add_child(we)
		var l := DirectionalLight3D.new()
		l.rotation_degrees = Vector3(-45, 35, 0)
		l.light_color = Color("ffe6bf")
		add_child(l)
		_box(Vector3(0, -0.5, 0), Vector3(400, 1, 880), Color("cbbd97"))
		_box(Vector3(-14, 2, -9), Vector3(6, 4, 6), Color("e9e0cd"))
		_box(Vector3(16, 2, -12), Vector3(5, 4, 8), Color("dccfb4"))
		_box(Vector3(60, 4, 40), Vector3(24, 8, 16), Color("dccfb4"))
		for s: Array in [["city", Vector3(6, 0, 3)], ["south", Vector3(0, 0, 150)], ["north", Vector3(10, 0, -160)]]:
			var n := Node3D.new()
			n.position = s[1]
			n.set_meta("stone_id", s[0])
			n.add_to_group("aetherstone")
			add_child(n)

	func _box(p: Vector3, s: Vector3, c: Color) -> void:
		var b := StaticBody3D.new()
		b.position = p
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = s
		cs.shape = sh
		b.add_child(cs)
		var m := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = s
		var mt := StandardMaterial3D.new()
		mt.albedo_color = c
		bm.material = mt
		m.mesh = bm
		b.add_child(m)
		add_child(b)

	func ground_height(x: float, z: float) -> float:
		if x > 120.0:
			return -6.0
		return maxf(0.0, -z - 120.0) * 0.18 + sin(x * 0.06) * cos(z * 0.05) * 2.0 + 2.0 if absf(z) > 100.0 else 0.5

	func zone_at(p: Vector3) -> String:
		return "akropolis" if absf(p.z) < 90.0 else ("southern_groves" if p.z > 0 else ("kolossus_arena" if p.z < -370 else "northern_pass"))

	func update_player(_p: Vector3) -> void:
		pass

	func set_quality(_q: int) -> void:
		pass
