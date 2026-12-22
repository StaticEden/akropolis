class_name Soc
extends RefCounted
## The interface's only door to the `Social` autoload. Everything has a quiet answer when it is missing.

const CHANNELS := ["say", "party", "guild", "shout"]
const NAMES := {"say": "Say", "party": "Party", "guild": "Guild", "shout": "Shout", "system": "System", "combat": "Battle"}
const COLORS := {"say": Color("f3eee0"), "party": Color("7fd6f0"), "guild": Color("a9dcae"), "shout": Color("f0a86a"), "system": Color("d3cdbb"), "combat": Color("e3c9a0")}


static func node() -> Node:
	var t := Engine.get_main_loop() as SceneTree
	return t.root.get_node_or_null("Social") if t else null


static func _call(m: String, args := [], dflt: Variant = null) -> Variant:
	var n := node()
	if n == null or not n.has_method(m):
		return dflt
	var v: Variant = n.callv(m, args)
	return dflt if v == null and dflt != null else v


static func players() -> Array:
	return _call("players", [], [])


## You first, always. Works alone too.
static func party() -> Array:
	var p: Array = _call("party", [], [])
	if p.is_empty() and is_instance_valid(Game.player):
		p = [{"id": "you", "name": Game.char.get("name", ""), "cls": Game.char.get("cls", ""), "level": Game.char.get("level", 1), "node": Game.player}]
	return p


static func in_party(id: Variant) -> bool:
	return party().any(func(m: Dictionary) -> bool: return m.get("id") == id)


static func invite(id: Variant) -> String:
	return String(_call("invite", [id], "Nobody is listening."))


static func kick(id: Variant) -> void:
	_call("kick", [id])


static func leave() -> void:
	_call("leave_party")


static func inspect(id: Variant) -> Dictionary:
	return _call("inspect", [id], {})


static func guild() -> Dictionary:
	return _call("guild", [], {})


static func hunts() -> Array:
	return _call("hunts", [], [])


static func say(ch: String, s: String) -> bool:
	if node() == null or not node().has_method("say"):
		return false
	_call("say", [ch, s])
	return true


static func history(ch: String) -> Array:
	return _call("history", [ch], [])


static func link(sig: String, cb: Callable) -> void:
	var n := node()
	if n and n.has_signal(sig) and not n.is_connected(sig, cb):
		n.connect(sig, cb)


## The entry of players() that belongs to a unit in the world, or {}.
static func of(u: Object) -> Dictionary:
	if not is_instance_valid(u):
		return {}
	for p: Dictionary in players():
		if p.get("node") == u:
			return p
	return {}


## What a unit is to you; decides every colour: self, party, player, npc, pet, hunt, foe.
static func relation(u: Object) -> String:
	if u == Game.player:
		return "self"
	if u.get("hostile") == true:
		return "hunt" if u.get("hunt") == true or u.is_in_group("hunt") else "foe"
	if u.is_in_group("adventurer") or u.get("tag") != null and u.get("cls") != null:
		for m: Dictionary in party():
			if m.get("node") == u:
				return "party"
		return "player"
	return "pet" if u.is_in_group("pet") else "npc"


static func color(rel: String) -> Color:
	match rel:
		"self", "party": return Ui.PARTY_CYAN
		"player": return Ui.PLAYER_BLUE
		"foe": return Ui.FOE
		"hunt": return Ui.HUNT
		"pet": return Ui.PET_WHITE
	return Ui.NPC_GREEN
