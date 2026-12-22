class_name ActionBlock
extends Control
## Bottom centre: own statuses and class gauge, three rows of twelve actions, HP and MP, experience.
## Rows 1 and 2 are the class abilities (1-0, Shift+1-0). Their last two columns and row 3 hold dodge, limit break, mount, items and habits.

const PX := 44.0
const PITCH := 48.0
const ROW := 55.0
const W := PITCH * 12.0 - 4.0
const KEYS := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]
const ROW3 := [["item", "potion"], ["item", "tonic"], [], ["emote", "wave"], ["emote", "sit"], ["emote", "dance_1"], ["emote", "cheer"], [], [], ["window", "map"], ["window", "wardrobe"], ["photo", ""]]

signal window_wanted(id: String)

var rows: Array = [[], [], []] ## bottom row first
var gauge: ClassGauge
var status: StatusIcons
var cast: CastLine
var chain: ChainCount
var _vit: Vitals
var _xp: XpLine
var _t := 0.0


func _init() -> void:
	theme = Ui.theme()
	mouse_filter = MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(W, 306)
	size = custom_minimum_size
	status = StatusIcons.new(28, 11)
	status.position = Vector2(0, 8)
	status.size = Vector2(340, 44)
	add_child(status)
	gauge = ClassGauge.new()
	gauge.position = Vector2(W - 214, 2)
	add_child(gauge)
	cast = CastLine.new(300)
	cast.position = Vector2((W - 300) * 0.5, -52)
	cast.size = Vector2(300, 34)
	add_child(cast)
	chain = ChainCount.new()
	chain.position = Vector2(W - 200, -30)
	add_child(chain)
	for r in 3:
		for i in 12:
			var k := ""
			if r < 2 and i < 10:
				k = KEYS[i]
			elif i >= 10 and r < 2:
				k = [["Q", "V"], ["G", "R"]][r][i - 10]
			elif r == 2:
				k = {9: "M", 10: "O", 11: "P"}.get(i, "")
			var s := ActionSlot.new(PX, k, r == 1 and i < 10)
			s.position = Vector2(i * PITCH, 58 + (2 - r) * ROW)
			s.activated.connect(_use)
			rows[r].append(s)
			add_child(s)
	_vit = Vitals.new()
	_vit.position = Vector2(0, 58 + ROW * 3 - 6)
	add_child(_vit)
	_xp = XpLine.new()
	_xp.position = Vector2(20, 58 + ROW * 3 + 40)
	add_child(_xp)
	_fixed(rows[0][10], "dodge", "Dodge", "A quick roll. Nothing can hurt you in the middle of it. Two charges.", "dodge")
	_fixed(rows[0][11], "limit", "Limit Break", "Fills while you deal and take damage. When it is full, one enormous move.", "limit")
	_fixed(rows[1][10], "mount", "Mount", "Call your mount, or send it home.", "mount")
	_fixed(rows[1][11], "autorun", "Sprint on", "Keep running until you say otherwise.", "sprint")
	for i in 12:
		var d: Array = ROW3[i]
		if d.is_empty():
			continue
		var s: ActionSlot = rows[2][i]
		match String(d[0]):
			"item": s.put("item", d[1], DB.ITEMS[d[1]])
			"emote": _fixed(s, "emote:" + d[1], Game.EMOTES.get(d[1], d[1]), "Emote. Type /%s in the chat." % String(d[1]).get_slice("_", 0), _emote_icon(d[1]))
			"window": _fixed(s, "window:" + d[1], String(d[1]).capitalize(), "", "menu_" + d[1])
			"photo": _fixed(s, "photo", "Photo mode", "Stop time, pose, frame, keep.", "menu_photo")


static func _emote_icon(e: String) -> String:
	if Icons.has("emote_" + e):
		return "emote_" + e
	return {"dance_1": "noodle_legs", "dance_2": "elbow_storm", "dance_3": "moon_shuffle", "dance_4": "lobster_groove", "dance_5": "victory_lap", "dance_6": "encore"}.get(e, "emote_wave")


func _fixed(s: ActionSlot, i: String, nm: String, desc: String, icon: String) -> void:
	s.put("action", i, {"name": nm, "desc": desc, "icon": icon})


func _use(s: ActionSlot) -> void:
	var p: Object = Game.player
	if not is_instance_valid(p):
		return
	match s.kind:
		"ability":
			var r := 0 if s in rows[0] else 1
			Game.use_ability(rows[r].find(s) + r * 10)
		"item":
			for e in Game.char.inventory:
				if e.id == s.id:
					Game.use_item(e.uid)
					return
			Game.log_line.emit("You have no %s left." % String(s.data.name), "error")
		"action":
			if s.id == "dodge": p.dodge()
			elif s.id == "limit": p.use_limit()
			elif s.id == "mount": p.toggle_mount()
			elif s.id == "autorun": p.autorun = not p.autorun
			elif s.id == "photo": _key(KEY_P)
			elif s.id.begins_with("emote:"): ChatBox.emote(s.id.trim_prefix("emote:"))
			elif s.id.begins_with("window:"): window_wanted.emit(s.id.trim_prefix("window:"))


func _key(k: int) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k as Key
	e.keycode = k as Key
	e.pressed = true
	Input.parse_input_event(e)


## Feedback only; the player script acts on the key.
func press(i: int, second := false) -> void:
	if i >= 0 and i < 10:
		(rows[1 if second else 0][i] as ActionSlot).press()


func ability_slot(id: String) -> ActionSlot:
	for r in 2:
		for s: ActionSlot in rows[r]:
			if s.id == id:
				return s
	return null


func _process(dt: float) -> void:
	var p: Object = Game.player
	if not is_instance_valid(p) or Game.char.is_empty():
		return
	cast.unit = p
	status.unit = p
	_abilities(p, rows[0], p.hotbar)
	_abilities(p, rows[1], p.hotbar2)
	var ch := int(p.dodge_charges)
	(rows[0][10] as ActionSlot).tick(ch > 0, false, false, clampf(float(p.dodge_t) / 6.0, 0.0, 1.0) if ch == 0 else 0.0, float(p.dodge_t) if ch == 0 else 0.0, "", Ui.IVORY, str(ch))
	var lim := float(p.limit)
	var ls: ActionSlot = rows[0][11]
	ls.fill(1.0 if lim >= 100.0 else lim / 100.0)
	ls.tick(true, false, lim >= 100.0, 0.0, 0.0, "" if lim >= 100.0 else "%d%%" % int(lim))
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.2
	(rows[1][10] as ActionSlot).tick(not p.in_combat(), false, false)
	(rows[1][11] as ActionSlot).tick(true, false, bool(p.autorun))
	for i in 12:
		var s: ActionSlot = rows[2][i]
		if s.kind == "item":
			var n := Game.count_item(s.id)
			var cd := float(p.cooldowns.get(s.id, 0.0))
			s.tick(n > 0, false, false, clampf(cd / 20.0, 0.0, 1.0), cd, "", Ui.IVORY, "x%d" % n)
		elif s.kind == "action":
			s.tick(true)


func _abilities(p: Object, row: Array, hot: Array) -> void:
	for i in 10:
		var s: ActionSlot = row[i]
		var id: String = hot[i] if i < hot.size() else ""
		var d: Dictionary = DB.ABILITIES.get(id, {})
		if d.is_empty():
			s.put("", "", {})
			continue
		s.put("ability", id, d)
		var st: Dictionary = p.ability_state(id)
		var left := float(st.get("cd_left", 0.0))
		var corner := ""
		var cc := Color("e6a9c4")
		if int(d.get("mp", 0)) > 0:
			corner = str(int(d.mp))
		elif int(d.get("res", 0)) < 0:
			corner = str(-int(d.res))
			cc = Ui.GOLD
		var count := ""
		if d.has("item"):
			count = "x%d" % Game.count_item(d.item)
		s.tick(bool(st.get("usable", true)), bool(st.get("locked", false)), bool(st.get("glow", false)), clampf(left / float(st.get("cd_total", 1.0)), 0.0, 1.0) if left > 0.0 else 0.0, float(p.cooldowns.get(id, 0.0)), corner, cc, count)


## HP and MP: thin rounded tubes, large calm numerals.
class Vitals extends Control:
	const BW := 178.0
	var _sig := ""
	var _hp := 1.0
	var _ghost := 1.0
	var _mp := 1.0

	func _init() -> void:
		custom_minimum_size = Vector2(ActionBlock.W, 44)
		size = custom_minimum_size
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(dt: float) -> void:
		var p: Object = Game.player
		if not is_instance_valid(p):
			return
		var h := clampf(p.hp / maxf(p.max_hp, 1.0), 0.0, 1.0)
		var m := clampf(p.mp / maxf(p.max_mp, 1.0), 0.0, 1.0)
		_hp = h if absf(h - _hp) < 0.002 else lerpf(_hp, h, 1.0 - exp(-dt * 16.0))
		_mp = m if absf(m - _mp) < 0.002 else lerpf(_mp, m, 1.0 - exp(-dt * 16.0))
		_ghost = maxf(_hp, move_toward(_ghost, _hp, dt * 0.35))
		var s := "%d|%d|%.3f|%.3f|%.3f" % [ceili(p.hp), int(p.mp), _hp, _mp, _ghost]
		if s != _sig:
			_sig = s
			queue_redraw()

	func _draw() -> void:
		var p: Object = Game.player
		if not is_instance_valid(p):
			return
		var c := size.x * 0.5
		var low := _hp < 0.25
		_tube(Rect2(c - BW - 6, 4, BW, 8), _hp, Ui.HP_LOW if low else Ui.HP, _ghost)
		_tube(Rect2(c + 6, 4, BW, 8), _mp, Ui.MP, 0.0)
		Ui.text(self, Vector2(c - BW - 4, 31), "HP", 15, Ui.IVORY, 400, -1, true)
		Ui.text(self, Vector2(c - 12, 34), str(ceili(p.hp)), 28, Color("ffb9a4") if low else Ui.IVORY, 400, 1, true)
		Ui.text(self, Vector2(c + 8, 31), "MP", 15, Ui.IVORY, 400, -1, true)
		Ui.text(self, Vector2(c + BW, 34), str(int(p.mp)), 28, Ui.IVORY, 400, 1, true)

	func _tube(r: Rect2, f: float, col: Color, ghost: float) -> void:
		draw_rect(r.grow(2.5), Color(Ui.INK, 0.20))
		Ui.patch(self, "bar", r.grow(1.0))
		var i := r.grow(-1.0)
		if ghost > f + 0.002:
			draw_rect(Rect2(i.position, Vector2(i.size.x * ghost, i.size.y)), Color(1.0, 0.84, 0.60, 0.8))
		if f > 0.0:
			draw_texture_rect(Ui.tex("fill"), Rect2(i.position, Vector2(maxf(1.0, i.size.x * f), i.size.y)), false, col)


## Experience as one hairline with class, level and numbers underneath.
class XpLine extends Control:
	const LW := 532.0
	var _sig := ""

	func _init() -> void:
		custom_minimum_size = Vector2(LW, 24)
		size = custom_minimum_size
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(_dt: float) -> void:
		if Engine.get_process_frames() % 12 != 0 or Game.char.is_empty():
			return
		var s := "%s%d%d" % [Game.char.cls, Game.char.level, Game.char.xp]
		if s != _sig:
			_sig = s
			queue_redraw()

	func _draw() -> void:
		if Game.char.is_empty():
			return
		var lv := int(Game.char.level)
		var need := Game.xp_needed(lv)
		var cap := lv >= Game.level_cap()
		var f := 1.0 if cap else clampf(float(Game.char.xp) / need, 0.0, 1.0)
		draw_rect(Rect2(-1, 1, LW + 2, 4), Color(Ui.INK, 0.45))
		draw_rect(Rect2(0, 2, LW, 2), Color(0.62, 0.55, 0.42, 0.55))
		draw_rect(Rect2(0, 2, LW * f, 2), Ui.XP.lightened(0.15))
		if f > 0.0 and f < 1.0:
			draw_texture_rect(Ui.tex("soft"), Rect2(LW * f - 9, -3, 18, 12), false, Color(1, 0.9, 0.6, 0.75))
		for i in range(1, 10):
			draw_rect(Rect2(LW * i / 10.0, 1.5, 1, 3), Color(Ui.INK, 0.7))
		var x := Ui.text(self, Vector2(0, 19), String(DB.CLASSES[Game.char.cls].get("short", DB.CLASSES[Game.char.cls].name)), 14, Ui.IVORY, 500)
		x += Ui.text(self, Vector2(x + 8, 19), "Lv%d" % lv, 14, Ui.GOLD, 500) + 8
		Ui.text(self, Vector2(x + 14, 19), "EXP  -/-" if cap else "EXP %s/%s" % [Ui.num(Game.char.xp), Ui.num(need)], 14, Ui.IVORY, 500)


## Hits in a row, said quietly.
class ChainCount extends Control:
	var n := 0
	var _a := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(200, 28)
		size = custom_minimum_size
		mouse_filter = MOUSE_FILTER_IGNORE
		modulate.a = 0.0

	func hit(v: int) -> void:
		if v >= 3:
			n = v
			queue_redraw()
		_a = 1.0 if v >= 3 else 0.0

	func _process(dt: float) -> void:
		if modulate.a != _a:
			modulate.a = move_toward(modulate.a, _a, dt * (8.0 if _a > 0.0 else 1.5))

	func _draw() -> void:
		var w := Ui.text(self, Vector2(200, 20), "chain", 14, Ui.MUTED, 500, 1)
		Ui.text(self, Vector2(200 - w - 7, 21), str(n), 26, Ui.GOLD if n < 50 else Ui.HUNT, 400, 1, true)
