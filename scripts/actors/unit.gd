class_name Unit
extends CharacterBody3D
## Shared combat body for the player and monsters.

var id := ""
var display_name := ""
var level := 1
var hp := 100.0
var max_hp := 100.0
var mp := 0.0
var max_mp := 0.0
var statuses: Array = []     # {id,name,icon,good,time,duration,power}
var casting: Dictionary = {} # {name,t,total,...}
var dead := false
var hostile := false
var is_boss := false
var radius := 0.4
var height := 1.8
var _dot_t := 0.0

func has_status(sid: String) -> bool:
	return statuses.any(func(s): return s["id"] == sid)

func add_status(sid: String, secs: float, power := 0.0) -> void:
	var d: Dictionary = DB.STATUSES[sid]
	if is_boss and (d.get("stun", false) or d.get("speed", 1.0) < 1.0): return
	for s in statuses:
		if s["id"] == sid:
			s["time"] = secs; s["duration"] = secs; s["power"] = maxf(power, s["power"])
			return
	statuses.append({"id": sid, "name": d["name"], "icon": d["icon"], "good": d["good"], "time": secs, "duration": secs, "power": power})

func remove_status(sid: String) -> void:
	statuses = statuses.filter(func(s): return s["id"] != sid)

func mod(key: String) -> float:
	var m := 1.0
	for s in statuses: m *= float(DB.STATUSES[s["id"]].get(key, 1.0))
	return m

func add_mod(key: String) -> float:
	var m := 0.0
	for s in statuses: m += float(DB.STATUSES[s["id"]].get(key, 0.0))
	return m

func flag(key: String) -> bool:
	return statuses.any(func(s): return DB.STATUSES[s["id"]].get(key, false))

func center() -> Vector3:
	return global_position + Vector3.UP * height * 0.55

func tick_statuses(dt: float) -> void:
	var expired := []
	for s in statuses:
		s["time"] -= dt
		if s["time"] <= 0.0: expired.append(s)
	for s in expired:
		statuses.erase(s)
		var a: Array = DB.STATUSES[s["id"]].get("after", [])
		if not a.is_empty() and not dead: add_status(a[0], a[1])
	_dot_t += dt
	if _dot_t >= 1.0:
		_dot_t -= 1.0
		var heal := add_mod("hot")
		if heal > 0.0: receive_heal(max_hp * heal)
		for s in statuses.duplicate():
			if dead: return
			var d: Dictionary = DB.STATUSES[s["id"]]
			if d.get("dot_flat", false): take_damage(s["power"], null, "dot")
			elif d.has("dot"): hp = maxf(1.0, hp - max_hp * d["dot"])

func receive_heal(n: float) -> void:
	if dead or hp >= max_hp: return
	hp = minf(max_hp, hp + n)
	if not self is Adventurer or (self as Adventurer).in_party(): Game.damage_number.emit(center() + Vector3.UP * 0.6, roundi(n), "heal")

func take_damage(n: float, from, kind := "hit") -> float:
	if dead: return 0.0
	if flag("invuln"):
		if self is Player and has_status("dodge") and from != null: (self as Player).on_perfect_dodge()
		Game.damage_number.emit(center() + Vector3.UP * 0.5, 0, "miss")
		return 0.0
	n = maxf(1.0, n * mod("taken"))
	hp -= n
	if not kind.begins_with("ally"): Game.damage_number.emit(center() + Vector3.UP * 0.5, roundi(n), kind)
	on_hurt(n, from)
	if hp <= 0.0:
		hp = 0.0
		dead = true
		statuses.clear()
		casting = {}
		on_death(from)
	return n

func on_hurt(_n: float, _from) -> void: pass
func on_death(_from) -> void: pass
