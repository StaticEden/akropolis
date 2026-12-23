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
var photo := ""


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
	if OS.get_cmdline_user_args().has("grab"): # pictures of the real city for the title screen: assets/ui/title_*.jpg
		await _grab()
		print("SHOT titles")
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("night"):
		MockWorld.night = true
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
		print("SHOT all states")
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


## [camera, looks at, hour, field of view]
const TITLE_VIEWS := [[Vector3(4, 29.0, 40), Vector3(-2, 33, -20), 18.3, 50.0], [Vector3(66, 40, 44), Vector3(-10, 30, -24), 17.4, 46.0], [Vector3(70, 28.5, 12), Vector3(121, 34, 6), 19.0, 48.0], [Vector3(-20, 27.6, 16), Vector3(12, 30, -14), 20.6, 52.0]]


func _grab() -> void:
	var b := Node.new()
	b.set_script(load("res://scripts/core/boot.gd"))
	add_child(b)
	await get_tree().process_frame
	Game.settings["quality"] = 3
	Game.start_new({"name": "Bot", "race": "akropolitan", "cls": "vagabond"})
	while Game.player == null or b._hud == null:
		await get_tree().process_frame
	b._hud.visible = false
	Game.player.visible = false
	Game.player.warp(TITLE_VIEWS[0][0])
	var cam := Camera3D.new()
	cam.far = 2200
	Game.world.add_child(cam)
	cam.make_current()
	for i in TITLE_VIEWS.size():
		var v: Array = TITLE_VIEWS[i]
		cam.fov = v[3]
		cam.look_at_from_position(v[0], v[1])
		if Game.world.has_method("set_time_of_day"):
			Game.world.set_time_of_day(v[2])
		await _wait(14)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://assets/ui/title_%d.jpg" % (i + 1), 0.9)
		print("title ", i + 1)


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
	for c: Array in [["creation_vagabond", "akropolitan", "vagabond", 0, ""], ["creation_wizard", "marmoreal", "wizard", 0, "Orestis"], ["creation_crackhead", "fennari", "crackhead", 0, "X"], ["creation_dancer", "cindral", "dancer", 0, "Xanthe the Magnificen"], ["creation_samurai", "cindral", "vagabond", 1, "Theon"], ["creation_face", "akropolitan", "wizard", 2, "Theon"]]:
		if _want(c[0]) or only.has("creation"):
			var cr: Node = load("res://scenes/ui/creation.tscn").instantiate()
			add_child(cr)
			cr._name.text = c[4]
			cr._pick_race(c[1])
			cr._pick_class(c[2])
			cr._set_outfit(c[3])
			cr._check()
			if c[0] == "creation_face":
				cr._zoom_to = 1.0; cr._zoom = 1.0; cr.look.face = 3; cr.look.mark = 2; cr._mark_all(); cr._apply()
			await _snap(c[0], 20)
			cr.queue_free()
			await _wait(2)
	_backdrop(true)
	var hud_states := ["perf", "plaza", "hud", "combat", "low", "npc", "dialogue", "options", "inventory", "tooltip", "character", "fitting", "inspect", "social", "social_party", "social_guild", "social_hunts", "many", "journal", "abilities", "map", "shop", "pause", "settings", "arrange", "death", "boss", "zone", "level", "limit", "duty", "chapter", "quest", "job", "crowd", "tip_ability", "dancer", "crack", "empty", "classes", "class_locked", "wardrobe", "wardrobe_try", "wardrobe_face", "wardrobe_pet", "pieces", "boutique", "fountain", "fountain_won", "bounties", "achievements", "emotes", "photo", "waves", "input"]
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
	if folk > 0:
		await _people(folk)
	hud = load("res://scenes/ui/hud.tscn").instantiate()
	add_child(hud)
	Game.quests_changed.emit()
	Game.stats_changed.emit()
	Game.inventory_changed.emit()
	await _wait(4)


var folk := 0 ## how many adventurers the next _game() puts on the plaza
var social: MockSocial


func _people(n: int) -> void:
	if social == null:
		var old := get_tree().root.get_node_or_null("Social")
		if old: # the real one: keep it out of the staged shots
			old.name = "SocialReal"
		social = MockSocial.new()
		social.name = "Social"
		get_tree().root.add_child.call_deferred(social)
		await get_tree().process_frame
	social.people = []
	social.mates = []
	var spots := [Vector3(-2.4, 0, -3.6), Vector3(-4.2, 0, -5.2), Vector3(2.3, 0, -4.4), Vector3(5.4, 0, -6.2), Vector3(3.4, 0, -8.6), Vector3(-6.6, 0, -8.8), Vector3(7.8, 0, -9.6), Vector3(-1.2, 0, -9.8), Vector3(0.9, 0, -12.5), Vector3(-9.5, 0, -12.0)]
	for i in mini(n, MockSocial.PEOPLE.size()):
		var q: Array = MockSocial.PEOPLE[i]
		var d := {"id": "p%d" % i, "name": q[0], "title": q[1], "tag": q[2], "guild": {"OWL": "Order of the Overdue Owl", "SALT": "Salt and Silver", "BREAD": "The Upper Crust"}.get(q[2], ""), "cls": q[3], "level": q[4], "race": q[5], "icon": q[6], "online": true, "activity": ["Resting", "Looking for a party", "At the fountain", "Hunting"][i % 4], "node": null}
		social.people.append(d)
		var a := MockAdventurer.new()
		world.add_child(a)
		a.position = spots[i]
		a.rotation.y = [0.5, 0.9, -0.6, -0.9, -0.3, 0.6, -0.8, 0.2, 0.1, 0.7][i]
		var r: Dictionary = social.inspect(d.id)
		a.setup(d, r.look, r.equipment, ["idle", "talk", "wave", "idle", "sit", "idle", "talk", "idle", "idle", "idle"][i])
		d.node = a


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


## The banner at the moment the light passes over it.
func _herald(s: String) -> void:
	await _wait(6)
	hud.herald.set_process(false)
	hud.herald._t = 0.95
	hud.herald.queue_redraw()
	await _snap(s, 3)
	hud.herald.set_process(true)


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
		"plaza":
			folk = 10
			await _game("samurai", "Theon Halvard", 14)
			folk = 0
			hud.herald.clear()
			var pz: Player = Game.player
			pz.set_physics_process(false)
			social.mates = ["p0", "p1", "p2", "p4", "p5", "p7"]
			var ps: Array = social.people
			ps[0].node.hp *= 0.62
			ps[1].node.add_status("stubborn", 9.0); ps[1].node.add_status("hyped", 14.0)
			ps[4].node.casting = {"name": "Glitter Sheet", "t": 1.1, "total": 2.0}
			ps[4].node.mp = 5200.0
			ps[5].node.hp *= 0.21
			ps[7].node.global_position.z = -60.0
			for q in ["mq1", "mq2", "mq3"]: _quest(q, [9], true)
			_quest("mq4", [2]); _quest("sq1", [1]); _quest("sq2", [2])
			Game.quests_changed.emit()
			for l: Array in [["say", "Corvin Ashgrove", "is that bench taken or is it art"], ["say", "Mirelle Okta", "everything here is art. sit carefully"], ["shout", "Isaura Lind", "Gilded Boar at the olive press, two minutes, bring a friend"], ["party", "Halvard Reyne", "I am sitting. This is me being ready."], ["guild", "Ariadne Voss", "who took the guild ladder. it was a gift"], ["say", "Osric Fenn", "nice coat"]]:
				hud.chat.line(l[0], l[1], l[2])
			Game.log_line.emit("Quest accepted: Statue of Limitations", "quest")
			ChatBox.emote("wave")
			Game.log_line.emit("You obtain Heroic Ronin's Lamellar.", "loot")
			pz.set_target(ps[3].node)
			ps[3].node.target = ps[2].node
			pz.combo = "first_cut"; pz.combo_left = 99.0
			pz.resource = 64.0; pz.limit = 72.0; pz.dodge_charges = 1
			pz.cooldowns = {"crane_step": 9.4, "second_wind": 27.0}
			pz.hp = pz.max_hp * 0.86
			for st in ["stance", "hyped"]: pz.add_status(st, 21.0)
			await _snap(s, 40)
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
			hud.herald.clear()
			await _snap(s, 10)
		"combat", "crowd":
			await _game("samurai", "Test Hero", 10)
			var p: Player = Game.player
			hud.herald.clear()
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
			hud.actions.press(1)
			for m2 in hud.numbers._l: m2.t = 0.35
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
			hud.herald.clear()
			var pd: Player = Game.player
			pd.set_physics_process(false)
			pd.steps = ["noodle", "elbow", "lobster"]; pd.resource = 54.0
			await _snap(s, 10)
		"crack":
			await _game("crackhead", "Rocky", 10)
			hud.herald.clear()
			var pc: Player = Game.player
			pc.set_physics_process(false)
			pc.resource = 91.0
			for st4 in ["glimmer", "zoom", "rust", "god"]: pc.add_status(st4, 9.0)
			await _snap(s, 10)
		"npc":
			await _game("vagabond", "Test Hero", 1)
			hud.herald.clear()
			var n1 := get_tree().get_nodes_in_group("npc")[0] as Node3D
			Game.player.position = n1.position + Vector3(1.4, 0.1, 3.0)
			Game.player.set_target(n1)
			await _snap(s, 40)
		"dialogue", "options":
			await _game("vagabond", "Test Hero", 1)
			hud.herald.clear()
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
			hud.herald.clear()
			_fill_bag()
			hud.loot.clear()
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
			hud.herald.clear()
			for q in ["mq1", "mq2", "mq3", "mq4", "mq5"]: _quest(q, [9], true)
			_quest("mq6", [4, 2]); _quest("sq1", [3])
			Game.quests_changed.emit()
			hud.toggle("journal")
			(hud.windows.journal as JournalWindow)._sel = "mq6"
			hud.windows.journal.refresh()
			await _snap(s, 12)
		"abilities":
			await _game("wizard", "Test Hero", 5)
			hud.herald.clear()
			hud.toggle("abilities")
			await _snap(s, 12)
			await _game("vagabond", "Test Hero", 5)
			hud.toggle("abilities")
			await _snap("abilities_vagabond", 12)
		"tip_ability":
			await _game("wizard", "Test Hero", 5)
			hud.herald.clear()
			UITip.show_ability(hud.actions.rows[0][8], hud.actions.rows[0][8].data)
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
			hud.herald.clear()
			for id in ["junk_tusk", "junk_tusk", "junk_marble", "hoplite_body_u", "grove_head_e"]: Game._grant(id)
			Game.inventory_changed.emit()
			Game.set_ui_open("shop", true)
			Game.shop_opened.emit("pallas")
			await _snap(s, 14)
		"pause", "settings":
			await _game("vagabond", "Test Hero", 2)
			hud.herald.clear()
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
			hud.herald.clear()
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
			hud.herald.clear()
			hud.toggle("classes")
			if s == "class_locked":
				(hud.windows.classes as ClassesWindow)._sel = "grill"
				hud.windows.classes.refresh()
			await _snap(s, 30)
		"wardrobe", "wardrobe_try", "wardrobe_face", "wardrobe_pet", "pieces", "boutique":
			await _game("samurai", "Test Hero", 12)
			hud.herald.clear()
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
			hud.herald.clear()
			Game.open_boutique.emit("fountain")
			if s == "fountain_won":
				(hud.windows.fountain as FountainWindow)._draw_one()
				hud.windows.fountain._art._rt = 2.0
			await _snap(s, 14)
		"bounties":
			await _game("vagabond", "Test Hero", 7)
			hud.herald.clear()
			Game.bounties()
			Game.accept_bounty("b1")
			Game.char.bounties.b1.have = 2
			Game.open_board.emit()
			await _snap(s, 24)
		"achievements":
			await _game("vagabond", "Test Hero", 7)
			hud.herald.clear()
			hud.toggle("achievements")
			await _snap(s, 12)
		"perf":
			folk = 10
			await _game("samurai", "Theon Halvard", 14)
			folk = 0
			social.mates = ["p0", "p1", "p2", "p3", "p4", "p5", "p6"]
			hud.herald.clear()
			for a in get_tree().get_nodes_in_group("adventurer") + get_tree().get_nodes_in_group("npc") + get_tree().get_nodes_in_group("monster"):
				if a.get("model"):
					a.model.process_mode = Node.PROCESS_MODE_DISABLED
			var pp: Player = Game.player
			pp.set_target(_mon("grove_boar"))
			OS.low_processor_usage_mode = false
			Engine.max_fps = 0
			for mode in ["with", "without", "with", "without", "with", "without"]:
				hud.process_mode = Node.PROCESS_MODE_ALWAYS if mode == "with" else Node.PROCESS_MODE_DISABLED
				hud.visible = mode == "with"
				await _wait(20)
				var t0 := Time.get_ticks_usec()
				for i in 300:
					pp.cam_yaw += 0.01          # camera turning: every plate and the map move
					pp.gcd_left = fmod(i * 0.016, 2.4)
					pp.gcd_total = 2.4
					pp.hp = pp.max_hp * (0.5 + 0.4 * sin(i * 0.05))
					if i % 10 == 0:
						Game.damage_number.emit(pp.center(), 100 + i, "hit")
					await get_tree().process_frame
				print("PERF ", mode, " hud: frame ", snappedf((Time.get_ticks_usec() - t0) / 300000.0, 0.001), " ms")
			hud.process_mode = Node.PROCESS_MODE_ALWAYS
			hud.visible = true
			var hits := {}
			for n in hud.find_children("*", "CanvasItem", true, false):
				n.draw.connect(func() -> void:
					var k := "%s < %s" % [n.get_script().resource_path.get_file() if n.get_script() else n.get_class(), n.get_parent().get_script().resource_path.get_file() if n.get_parent().get_script() else n.get_parent().get_class()]
					hits[k] = int(hits.get(k, 0)) + 1)
			for i in 200:
				pp.cam_yaw += 0.01
				pp.gcd_left = fmod(i * 0.016, 2.4)
				await get_tree().process_frame
			print("PERF redraws in 200 frames: ", hits)
			# what each piece costs by itself: time its own work, no engine noise
			var parts := {"plates": hud.plates, "numbers": hud.numbers}
			for k in hud.pieces: parts[k] = hud.pieces[k].node
			for k in parts:
				var nodes: Array = [parts[k]] + parts[k].find_children("*", "", true, false)
				nodes = nodes.filter(func(n: Node) -> bool: return n.has_method("_process"))
				var t1 := Time.get_ticks_usec()
				for i in 200:
					pp.cam_yaw += 0.01
					pp.gcd_left = fmod(i * 0.016, 2.4)
					for n in nodes:
						if n.is_visible_in_tree() or n == parts[k]: n._process(0.016)
				print("PERF piece ", k, " ", snappedf((Time.get_ticks_usec() - t1) / 200000.0, 0.001), " ms (", nodes.size(), " nodes)")
		"fitting", "inspect", "social", "social_party", "social_guild", "social_hunts", "many":
			folk = 10
			await _game("samurai", "Theon Halvard", 14)
			folk = 0
			hud.herald.clear()
			Game.player.set_physics_process(false)
			_fill_bag()
			hud.loot.clear()
			social.mates = ["p0", "p1", "p2"]
			match s:
				"fitting":
					HUD.try_on(DB.ITEMS.get("frost_body_e"))
					hud.windows.fitting._pour(Color("7a2a2a"))
				"inspect": HUD.inspect("p1")
				"social": hud.toggle("social"); hud.windows.social._pick("p4")
				"social_party": hud.toggle("social"); hud.windows.social._tabs.pick("party")
				"social_guild": hud.toggle("social"); hud.windows.social._tabs.pick("guild")
				"social_hunts": hud.toggle("social"); hud.windows.social._tabs.pick("hunts")
				"many":
					HUD.inspect("p1")
					HUD.try_on(DB.ITEMS.get("ronin_body_r"))
					hud.toggle("inventory")
			await _snap(s, 24)
		"limit", "chapter", "duty", "quest":
			await _game("samurai", "Test Hero", 14)
			hud.herald.clear()
			match s:
				"limit": Game.limit_cutin.emit("samurai", DB.LIMITS.samurai[0], DB.LIMITS.samurai[1], Color(DB.LIMITS.samurai[4]))
				"chapter": Game.chapter_card.emit("Chapter 2", "The Sky Is Also Unfinished")
				"duty": hud.herald.push("duty", "Duty Complete", "Kolossus has fallen", Ui.GOLD)
				"quest": Game.toast.emit("Quest complete", "Statue of Limitations")
			await _herald(s)
		"emotes":
			await _game("dancer", "Test Hero", 8)
			hud.herald.clear()
			hud.toggle("emotes")
			await _snap(s, 14)
		"arrange":
			await _game("samurai", "Test Hero", 14)
			hud.herald.clear()
			hud.arrange.start()
			await _snap(s, 12)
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
			hud.herald.clear()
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
			hud.herald.clear()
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
			hud.herald.clear()
			if s == "level":
				Game.level_up.emit(10)
				Game.toast.emit("New ability: Stubborn", "Take 40% less damage for 10 seconds.")
			elif s == "job":
				Game.job_changed.emit("samurai")
			else:
				Game.zone_changed.emit("southern_groves")
			await _herald(s)


## Flat ground with a few boxes and the functions Game and HUD expect from the real world.
class MockWorld extends Node3D:
	static var night := false
	var bare := false
	var time_of_day := 21.4 if night else 15.7
	var weather := "clear"

	func _init() -> void:
		var env := Environment.new()
		var pano: String = "/home/claude/src/ui/hdr/%s_4k.jpg" % ("cobblestone_street_night" if night else "rhodes_memorial")
		if FileAccess.file_exists(pano): # CC0 photograph, only on the development machine, only behind test shots
			var sm := PanoramaSkyMaterial.new()
			sm.panorama = ImageTexture.create_from_image(Image.load_from_file(pano))
			var sky := Sky.new()
			sky.sky_material = sm
			sky.process_mode = Sky.PROCESS_MODE_QUALITY
			sky.radiance_size = Sky.RADIANCE_SIZE_64
			env.background_mode = Environment.BG_SKY
			env.sky = sky
			env.sky_rotation = Vector3(0, deg_to_rad(200.0 if night else 118.0), 0)
			bare = true
		else:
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
		l.light_color = Color("8fa8d8") if night else Color("ffe6bf")
		l.light_energy = 0.35 if night else 1.0
		if night: env.ambient_light_energy = 0.25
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
		m.visible = not bare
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


## Stand-in for the lead's autoload: the same calls, eight made-up people.
class MockSocial extends Node:
	signal chat_line(channel, who, text)
	signal party_changed
	signal guild_changed
	signal hunt_changed(id)
	signal players_changed
	const PEOPLE := [["Ariadne Voss", "Keeper of the Ninth Step", "OWL", "wizard", 14, "fennari", "stat_new"], ["Halvard Reyne", "Statue of Limitations", "OWL", "samurai", 20, "akropolitan", ""], ["Mirelle Okta", "Of the Silver Awning", "SALT", "dancer", 17, "marmoreal", "stat_away"],
		["Corvin Ashgrove", "Professional Bystander", "", "vagabond", 6, "cindral", "stat_new"], ["Tamsin Bell", "Unpaid Intern", "OWL", "magical", 12, "fennari", "stat_party"], ["Dorian Pell", "Warden of the Good Bench", "BREAD", "grill", 19, "cindral", "stat_mentor"],
		["Isaura Lind", "Late Again", "SALT", "crackhead", 11, "marmoreal", ""], ["Bastian Crow", "Three Drachma Hero", "", "samurai", 15, "akropolitan", "stat_party"], ["Yvaine Marsh", "Listener at Doors", "OWL", "wizard", 18, "akropolitan", ""], ["Osric Fenn", "Second Favourite", "BREAD", "dancer", 9, "fennari", ""]]
	var people := []
	var mates := []
	var lines := {}

	func players() -> Array[Dictionary]:
		var o: Array[Dictionary] = []
		o.assign(people)
		return o

	func party() -> Array[Dictionary]:
		var o: Array[Dictionary] = [{"id": "you", "name": Game.char.name, "cls": Game.char.cls, "level": Game.char.level, "node": Game.player}]
		for p in people:
			if p.id in mates:
				o.append(p)
		return o

	func invite(id: Variant) -> String:
		if mates.size() >= 7: return "The party is full."
		mates.append(id); party_changed.emit(); return ""

	func kick(id: Variant) -> void:
		mates.erase(id); party_changed.emit()

	func leave_party() -> void:
		mates.clear(); party_changed.emit()

	func inspect(id: Variant) -> Dictionary:
		for p in people:
			if p.id == id:
				var st: String = {"wizard": "shadow", "samurai": "ronin", "dancer": "hype", "vagabond": "ragged", "magical": "intern", "grill": "grill", "crackhead": "tweaker"}[p.cls]
				var eq := {}
				for sl in ["head", "body", "hands", "legs", "feet"]:
					var k := "%s_%s%s" % [st, sl, ["", "_u", "_r", "_e"][(hash(p.name + sl) % 4 + 4) % 4]]
					if DB.ITEMS.has(k): eq[sl] = DB.ITEMS[k]
				eq["weapon"] = DB.ITEMS[DB.WEAPON_TIERS[p.cls][mini(5, int(p.level) / 4)]]
				var r: Dictionary = p.duplicate()
				r.merge({"look": {"race": p.race, "build": 0.4, "height": 1.0, "hair": hash(p.name) % 12 + 1 if hash(p.name) > 0 else 3, "skin": Color("e0b088"), "hair_color": Color("3a2a26"), "eye_color": Color("5a8f6a"), "accent": Color("a5865a")}, "equipment": eq, "bio": "Looking for a bench with a view and people who do not count the wine."})
				return r
		return {}

	func guild() -> Dictionary:
		return {"name": "Order of the Overdue Owl", "tag": "OWL", "motto": "Wisdom, eventually.", "rank": "Fledgling", "members": people.filter(func(p: Dictionary) -> bool: return p.tag == "OWL").map(func(p: Dictionary) -> Dictionary: return {"name": p.name, "cls": p.cls, "level": p.level, "online": p.online})}

	func say(ch: String, s: String) -> void:
		chat_line.emit(ch, Game.char.name, s)

	func history(ch: String) -> Array:
		return lines.get(ch, [])

	func hunts() -> Array:
		return [{"id": "h1", "name": "The Gilded Boar", "rank": "A", "zone": "southern_groves", "state": "gathering", "starts_in": 154.0, "gathered": 14}, {"id": "h2", "name": "Old Mother Marble", "rank": "S", "zone": "northern_pass", "state": "waiting", "starts_in": 1520.0, "gathered": 0}]


## A person standing around, as the lead's Adventurer will.
class MockAdventurer extends Unit:
	var title := ""
	var tag := ""
	var cls := ""
	var status_icon := ""
	var target = null
	var model: CharacterModel

	func setup(d: Dictionary, look: Dictionary, eq: Dictionary, anim: String) -> void:
		display_name = d.name; title = d.title; tag = d.tag; cls = d.cls; level = d.level; status_icon = d.icon
		max_hp = 900.0 + level * 420.0; hp = max_hp; max_mp = 10000.0; mp = 10000.0
		add_to_group("adventurer")
		model = CharacterModel.new()
		add_child(model)
		model.setup(look)
		model.set_equipment(eq)
		model.play(anim)
