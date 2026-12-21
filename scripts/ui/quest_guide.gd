class_name QuestGuide
extends RefCounted
## Finds where the player should go next for a quest.

## Returns {pos: Vector3} or {} when the goal is not in the world.
static func goal(q: String) -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var d: Dictionary = DB.QUESTS.get(q, {})
	if d.is_empty():
		return {}
	var st: String = Game.quest_state(q)
	if st == "available":
		return _npc(tree, d.giver)
	if st == "ready":
		return _npc(tree, d.turn_in)
	if st != "active":
		return {}
	var counts: Array = Game.char.quests[q].count
	for i in d.objectives.size():
		var o: Dictionary = d.objectives[i]
		if int(counts[i]) >= int(o.count):
			continue
		return _npc(tree, o.target) if o.type == "talk" else _monster(tree, o.target)
	return {}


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
