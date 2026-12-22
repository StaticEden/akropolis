class_name Pet
extends Node3D
## Follows the player and has opinions. Purely cosmetic.
var _id := ""
var _m: Node3D
var _ap: AnimationPlayer
var _t := 0.0
var _anims := {}

func _ready() -> void:
	add_to_group("pet")
	top_level = true
	refresh()

func refresh() -> void:
	var want: String = Game.char["cos"]["worn"].get("pet", "")
	if want == _id: return
	_id = want
	if _m: _m.queue_free(); _m = null; _ap = null; _anims.clear()
	var path := "res://assets/models/pets/%s.glb" % want
	if want == "" or not ResourceLoader.exists(path): return
	_m = (load(path) as PackedScene).instantiate()
	Toon.toonify(_m)
	add_child(_m)
	_ap = CharacterModel.find_type(_m, "AnimationPlayer")
	if _ap:
		for n in _ap.get_animation_list():
			_anims[String(n).get_file()] = n
			_ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	if Game.player: global_position = Game.player.global_position + Vector3(1, 0.2, 1)

func _play(a: String) -> void:
	if _ap and _anims.has(a) and _ap.current_animation != _anims[a]: _ap.play(_anims[a], 0.2)

func _process(dt: float) -> void:
	var p = Game.player
	if _m == null or p == null: return
	visible = not p.mounted
	_t += dt
	var goal: Vector3 = p.global_position + Vector3(sin(p.facing + 2.5), 0, cos(p.facing + 2.5)) * 1.7
	var v := goal - global_position
	if v.length() > 25.0: global_position = goal
	var d := Vector2(v.x, v.z).length()
	if d > 0.5: global_position += Vector3(v.x, 0, v.z).normalized() * minf(d * 3.0, 9.0) * dt
	var gy: float = p.global_position.y
	if Game.world: gy = Game.world.ground_height(global_position.x, global_position.z)
	if absf(gy - p.global_position.y) > 3.0: gy = p.global_position.y
	global_position.y = lerpf(global_position.y, gy, 1.0 - exp(-12.0 * dt))
	var face: float = atan2(v.x, v.z) if d > 0.5 else p.facing
	rotation.y = lerp_angle(rotation.y, face, 1.0 - exp(-8.0 * dt))
	_play("walk" if d > 0.6 else ("happy" if fmod(_t, 14.0) > 11.0 else "idle"))
