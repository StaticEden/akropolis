extends Node
## Plays the synthesised sounds in assets/sfx and crossfades zone music.
var _pool: Array[AudioStreamPlayer] = []
var _cache := {}
var _m: Array[AudioStreamPlayer] = []
var _mi := 0
var _cur := ""
var _last := {}
const MUSIC := {"akropolis": "city", "southern_groves": "groves", "northern_pass": "pass", "kolossus_arena": "pass", "boss": "boss", "title": "title", "nephele": "sky", "skylands": "sky", "aello_stage": "sky", "palace_gate": "palace", "ink_garden": "palace", "clock_hall": "palace", "throne": "palace", "finale": "finale"}
const ALIAS := {"petal": "slash", "moon": "whoosh", "note": "dance", "buff": "buff", "fire": "bolt", "coinrain": "coin", "drug": "drink", "dawn": "dawn", "star": "dance", "stars": "buff", "laser": "dawn", "firering": "burst", "transform": "level"}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 14:
		var p := AudioStreamPlayer.new(); add_child(p); _pool.append(p)
	for i in 2:
		var p := AudioStreamPlayer.new(); p.volume_db = -60; add_child(p); _m.append(p)

func _get_stream(n: String) -> AudioStream:
	if not _cache.has(n):
		var path := "res://assets/sfx/%s.wav" % n
		if not ResourceLoader.exists(path): path = "res://assets/sfx/%s.ogg" % n
		_cache[n] = load(path) if ResourceLoader.exists(path) else null
	return _cache[n]

func play(n: String, vol := 0.0) -> void:
	n = ALIAS.get(n, n)
	var now := Time.get_ticks_msec()
	if now - _last.get(n, -999) < 45: return
	_last[n] = now
	var s := _get_stream(n)
	if s == null: return
	for p in _pool:
		if not p.playing:
			p.stream = s
			p.pitch_scale = randf_range(0.94, 1.06)
			p.volume_db = linear_to_db(maxf(0.0001, Game.settings["volume"])) + vol
			p.play()
			return

func music(zone: String) -> void:
	var n: String = MUSIC.get(zone, "")
	if n == _cur: return
	_cur = n
	_mi = 1 - _mi
	var a := _m[_mi]; var b := _m[1 - _mi]
	var s := _get_stream("music_" + n) if n != "" else null
	var tw := create_tween().set_parallel()
	tw.tween_property(b, "volume_db", -60.0, 2.5)
	if s:
		if s is AudioStreamOggVorbis: s.loop = true
		a.stream = s; a.volume_db = -40; a.play()
		tw.tween_property(a, "volume_db", _mvol(), 2.0)
	tw.chain().tween_callback(b.stop)

func _mvol() -> float: return linear_to_db(maxf(0.0001, Game.settings["music"])) - 6.0
func apply_settings() -> void:
	if _m[_mi].playing: _m[_mi].volume_db = _mvol()
