class_name Gauntlet
extends Node3D
## The Afterparty: endless waves in the arena of the current map, scaled to your level. Ends when you fall or walk away.
## Start with Gauntlet.start(). Best wave is kept in char.stats.best_wave.

const POOL := {1: ["grove_boar", "amphora_crab", "bronze_cicada"], 5: ["frost_ram", "snow_harpy", "marble_sentinel"], 10: ["cloud_ray", "paper_wasp", "sakura_treant", "storm_fox"], 16: ["eclipse_knight", "clock_jester", "ink_wraith"]}
const TWISTS := [["Double Espresso", "Everyone is faster. Everyone."], ["Glass Everything", "You both hit 50% harder."], ["Encore", "Twice the guests."], ["VIP Night", "One very important, very large guest."], ["Lights Out", "It is dark. Watch the floor."], ["Happy Hour", "You heal as you fight."]]
static var current: Gauntlet = null
var wave := 0
var alive: Array = []
var center := Vector3.ZERO
var twist := -1
var _pause := 2.5
var _hour := 15.0

static func start() -> void:
	if current or Game.player == null: return
	var g := Gauntlet.new()
	g.center = Vector3(0, 0, -400) if Game.map_id == "akropolis" else Game.player.global_position
	g.center.y = Game.world.ground_height(g.center.x, g.center.z)
	Game.world.add_child(g)
	current = g
	Game.player.warp(g.center + Vector3(0, 0.3, 6))
	Game.toast.emit("The Afterparty", "Survive as many waves as you can. Leave the ring to stop.")
	Sfx.music("finale")
	if "time_of_day" in Game.world: g._hour = Game.world.time_of_day

func _ready() -> void:
	Game.player_died.connect(_over)
	for m in get_tree().get_nodes_in_group("monster"):   # the usual resident has the night off
		if m.global_position.distance_to(center) < 40.0 and not m.dead: m.visible = false; m.set_physics_process(false); m.collision_layer = 0; m.set_meta("off", true); m.remove_from_group("monster")

func _process(dt: float) -> void:
	if Game.player == null: return
	if Game.player.global_position.distance_to(center) > 42.0: _over(); return
	alive = alive.filter(func(m): return is_instance_valid(m) and not m.dead)
	if twist == 5 and Game.player.in_combat(): Game.player.hp = minf(Game.player.max_hp, Game.player.hp + Game.player.max_hp * 0.015 * dt)
	if alive.is_empty():
		_pause -= dt
		if _pause <= 0.0: _next()

func _next() -> void:
	if wave > 0:
		Game.stat_max("best_wave", wave)
		Game.add_stardust(1 + wave / 3)
		Game.add_xp(roundi(Game.xp_needed(Game.char["level"]) * 0.05))
		Game.player.receive_heal(Game.player.max_hp * 0.25)
	wave += 1
	_pause = 3.0
	twist = randi() % TWISTS.size() if wave % 3 == 0 else -1
	if Game.world.has_method("set_time_of_day"): Game.world.set_time_of_day(23.0 if twist == 4 else _hour)
	Game.toast.emit("Wave %d" % wave, TWISTS[twist][0] + ": " + TWISTS[twist][1] if twist >= 0 else "")
	Sfx.play("quest")
	var lv: int = Game.char["level"]
	var pool: Array = []
	for k in POOL: if lv >= k: pool = POOL[k]
	var n := mini(2 + wave / 2, 7) * (2 if twist == 2 else 1)
	if twist == 3: n = 1
	for i in n:
		var a := TAU * i / n + randf()
		var q := center + Vector3(cos(a), 0, sin(a)) * 12.0
		q.y = Game.world.ground_height(q.x, q.z) + 0.3
		var m := Monster.new(); Game.world.add_child(m); m.global_position = q
		m.setup(pool.pick_random(), clampi(lv + wave / 4 - 1, 1, 24), center, 14.0)
		m.guest = true
		m.max_hp *= (6.0 if twist == 3 else 0.62) * (1.0 + wave * 0.05); m.hp = m.max_hp
		if twist == 3: m.scale = Vector3.ONE * 1.7; m.add_status("enraged", 999.0)
		if twist == 0: m.add_status("glimmer", 999.0); m.add_status("zoom", 999.0)
		if twist == 1: m.add_status("motivated", 999.0)
		Fx.poof(q + Vector3.UP, Color("ff5cc8"))
		m.engage()
		alive.append(m)
	if twist == 1: Game.player.add_status("motivated", 60.0)

func _over() -> void:
	if current != self: return
	current = null
	Game.stat_max("best_wave", wave - 1)
	Game.toast.emit("The party is over", "You lasted %d waves. Best: %d." % [wave - 1, int(Game.char["stats"].get("best_wave", 0))])
	for m in alive: if is_instance_valid(m): m.queue_free()
	for m in Game.world.get_children(): if m is Monster and m.has_meta("off"): m.visible = true; m.set_physics_process(true); m.collision_layer = 4; m.add_to_group("monster")
	if Game.world.has_method("set_time_of_day"): Game.world.set_time_of_day(_hour)
	Sfx.music(Game.zone)
	Game.save_game()
	queue_free()
