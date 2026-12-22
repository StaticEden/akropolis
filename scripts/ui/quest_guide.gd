class_name QuestGuide
extends RefCounted
## Finds where the player should go next for a quest.

## Things that live on another map than Akropolis; everything else is assumed to be home.
const FAR := {"skylands": ["elder_nimbus", "trader_zephyra", "bellringer_io", "rival_kassandros_sky", "lykos_sky", "cloud_ray", "paper_wasp", "sakura_treant", "storm_fox", "aello", "wind_bell", "cherry_bento", "aello_stage", "nephele"],
	"eclipse_palace": ["rival_kassandros_end", "theano_end", "eclipse_knight", "clock_jester", "ink_wraith", "mnemon", "ink_seal", "palace_gate", "ink_garden", "clock_hall", "throne"]}
const MAP_NAMES := {"akropolis": "Akropolis", "skylands": "Skylands", "eclipse_palace": "Palace"}


static func map_of(target: String) -> String:
	for m in FAR:
		if target in FAR[m]:
			return m
	return "akropolis"


## Returns {pos: Vector3, note?: String} or {}. A goal on another map leads to the portal that goes there.
static func goal(q: String) -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var d: Dictionary = DB.QUESTS.get(q, {})
	if d.is_empty():
		var b: Dictionary = Game.char.get("bounties", {}).get(q, {})
		return _far(tree, String(b.target), _monster(tree, b.target)) if not b.is_empty() else {}
	var st: String = Game.quest_state(q)
	if st == "available":
		return _far(tree, d.giver, _npc(tree, d.giver))
	if st == "ready":
		return _far(tree, d.turn_in, _npc(tree, d.turn_in))
	if st != "active":
		return {}
	var counts: Array = Game.char.quests[q].count
	for i in d.objectives.size():
		var o: Dictionary = d.objectives[i]
		if int(counts[i]) >= int(o.count):
			continue
		var g := {}
		match String(o.type):
			"talk": g = _npc(tree, o.target)
			"reach": g = _marker(tree, "landmark", "landmark_id", o.target)
			"collect": g = _pickup(tree, o.target)
			_: g = _monster(tree, o.target)
		return _far(tree, o.target, g)
	return {}


static func _far(tree: SceneTree, target: String, g: Dictionary) -> Dictionary:
	if not g.is_empty():
		return g
	var want := map_of(target)
	if want == Game.map_id:
		return {}
	var via := {}
	for p in tree.get_nodes_in_group("pickup"):
		if p.get("kind") == "portal":
			if p.get("id") == want:
				via = {"pos": p.global_position}
				break
			if via.is_empty() or p.get("id") == "skylands":
				via = {"pos": p.global_position}
	if via.is_empty():
		via = _marker(tree, "portal", "to_map", want)
	if not via.is_empty():
		via.note = "To " + String(MAP_NAMES.get(want, want))
	return via


static func _near(list: Array) -> Dictionary:
	var p: Node3D = Game.player
	var best := INF
	var out := {}
	for n: Node3D in list:
		var d := p.global_position.distance_squared_to(n.global_position) if is_instance_valid(p) else 0.0
		if d < best:
			best = d
			out = {"pos": n.global_position}
	return out


static func _marker(tree: SceneTree, group: String, key: String, id: String) -> Dictionary:
	return _near(tree.get_nodes_in_group(group).filter(func(n: Node) -> bool: return n is Node3D and String(n.get_meta(key, "")) == id))


static func _pickup(tree: SceneTree, id: String) -> Dictionary:
	return _near(tree.get_nodes_in_group("pickup").filter(func(n: Node) -> bool: return n.get("kind") == "object" and n.get("id") == id and n.visible))


static func _npc(tree: SceneTree, id: String) -> Dictionary:
	for n in tree.get_nodes_in_group("npc"):
		if n.get("id") == id:
			return {"pos": n.global_position}
	return {}


static func _monster(tree: SceneTree, id: String) -> Dictionary:
	var p: Node3D = Game.player
	if not is_instance_valid(p):
		return {}
	var best := INF
	var out := {}
	for m in tree.get_nodes_in_group("monster"):
		if m.get("id") == id and not m.dead:
			var d: float = p.global_position.distance_squared_to(m.global_position)
			if d < best:
				best = d
				out = {"pos": m.global_position}
	if out.is_empty():
		for m in tree.get_nodes_in_group("monster_spawn"):
			if m.get_meta("monster_id", "") == id:
				var d2: float = p.global_position.distance_squared_to(m.global_position)
				if d2 < best:
					best = d2
					out = {"pos": m.global_position}
	return out


## Main story first; when nothing is accepted, the next quest that waits for the player.
static func current() -> String:
	var t: Array = Game.tracked_quests()
	for q in t:
		if q.main:
			return q.id
	for q in DB.QUESTS:
		if DB.QUESTS[q].main and Game.quest_state(q) == "available":
			return q
	return t[0].id if not t.is_empty() else ""
