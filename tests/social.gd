extends Node
## The simulated community in a real world: crowd, chat, party, a fight together, a whole hunt. godot --headless res://tests/social.tscn -- --playtest crowd
var bad := 0
func ok(c: bool, t: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", t)
func secs(s: float) -> void: await get_tree().create_timer(s, true, true).timeout
func _ready() -> void:
	Game.bot = true; Game.settings["quality"] = 1; Social.density = 0.6; Engine.time_scale = 2.0
	var b := Node.new(); b.set_script(load("res://scripts/core/boot.gd")); add_child(b); await get_tree().process_frame
	Game.start_new({"name": "Tess Tester", "race": "fennari", "cls": "samurai"})
	Game.char["level"] = 12
	while Game.player == null: await get_tree().process_frame
	await secs(4.0)
	var p = Game.player; p.refresh_stats(true)
	ok(Social.players().size() >= 6, "a crowd is here (%d)" % Social.players().size())
	var got := []; Social.chat_line.connect(func(ch, who, t): got.append([ch, who, t]))
	Social.say("say", "hello everyone"); await secs(6.0)
	ok(got.size() >= 1, "say is echoed"); print("     ", got.slice(0, 3))
	var ps := Social.players().slice(0, 3)
	for q in ps: ok(Social.invite(q["id"]) == "", q["name"] + " joins")
	ok(Social.invite(ps[0]["id"]) != "", "no double invite"); ok(Social.party().size() == 4, "party of four")
	ok(not Social.inspect(ps[0]["id"]).get("equipment", {}).is_empty(), "inspect shows gear")
	var gu := Social.guild(); ok(gu["members"].size() > 5, "guild has members")
	var m: Monster = null
	for x in get_tree().get_nodes_in_group("monster"): if x.id == "grove_boar": m = x; break
	p.warp(m.global_position + Vector3(0, 0.3, 6)); await secs(3.0)
	var near := Social.party().filter(func(q): return q["node"].global_position.distance_to(p.global_position) < 16.0).size()
	ok(near == 4, "the party came along (%d)" % near)
	m.max_hp = 60000.0; m.hp = m.max_hp; m.engage(); p.set_target(m); var h0 := m.hp
	for i in 18:
		await secs(0.5)
		if OS.get_cmdline_user_args().has("dbg"): print("DBG ", m.state, " ", Social.party().slice(1).map(func(q): return [q["cls"], q["node"].state, q["node"].model.current, snappedf(q["node"].global_position.distance_to(m.global_position), 0.1), snappedf(q["node"]._hit, 0.1), m.danger_at(q["node"].global_position)]), " ", h0 - m.hp)
	ok(m.hp < h0, "the party fights by itself (%d damage)" % (h0 - m.hp)); m.take_damage(99999, p); p.set_target(null)
	if OS.get_cmdline_user_args().has("dbg"): get_tree().quit(); return
	Social.leave_party(); ok(Social.party().size() == 1, "party disbands")
	var hs := Social.hunts(); ok(hs.size() == 3, "three hunts listed")
	Social.hunt["left"] = 0.0; await secs(1.0)
	ok(Social.hunt["state"] == "gathering", "a hunt is called: %s" % Social.hunt["id"])
	if Social.hunt["state"] == "gathering":
		var s := Social._hunt_spot(Social.hunt["id"]); p.warp(s.global_position + Vector3(0, 0.5, 15)); Social.hunt["left"] = 40.0
		await secs(36.0); ok(Social._crowd().size() >= 5, "they gather (%d)" % Social._crowd().size())
		await secs(8.0); ok(is_instance_valid(Social.hunt_beast), "the beast is there")
		var be: Monster = Social.hunt_beast; var g0: int = Game.char["gold"]; var t := 0.0; var downs := 0
		if be:
			while is_instance_valid(be) and not be.dead and t < 220.0: await secs(2.0); t += 2.0; be.take_damage(p.power_base() * 0.6, p); p.hp = p.max_hp; downs = maxi(downs, Social._crowd().filter(func(a): return a.dead).size())
			ok(t < 220.0, "the beast falls after %d s, at most %d down at once" % [t, downs]); await secs(2.0)
			ok(Game.char["gold"] > g0, "a reward for taking part"); ok(Social.hunt["state"] == "waiting", "next hunt is waiting")
	print("RESULT ", "OK" if bad == 0 else "FAILED %d" % bad); get_tree().quit(bad)
