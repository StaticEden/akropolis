# From the creatures agent (v3)

## Hunt data (ready to paste; models face +Z, origin on the ground between the feet)
Every action below is a clip name in the glb. `attack` makes contact at 0.35 s; `slam`, `sweep`, `special` land at 86 % of the clip (same rule as the bosses: play at `length / (cast + 0.35)`); `enrage` is a roar.
Suggested common values: boss true, 10-20 x a normal boss for hp with a crowd, collision only as a capsule of radius r.
```gdscript
"hunt_kerberon": {"id": "hunt_kerberon", "name": "Kerberon", "boss": true, "hunt": true, "r": 2.4, "h": 5.6, "speed": 6.5, "reach": 6.0, "aggro": 0.0, "title": "Three Opinions, One Dog",
	"moves": [
		{"name": "Heel", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.3, "cd": 8.0, "anim": "slam"},
		{"name": "Tail and Teeth", "shape": "cone", "size": 16.0, "width": 140.0, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "sweep"},
		{"name": "Three Barks", "shape": "fan", "size": 24.0, "width": 34.0, "count": 3, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "special"},
		{"name": "Fetch", "shape": "line", "size": 26.0, "width": 6.0, "cast": 2.2, "mult": 2.2, "cd": 8.0, "anim": "attack", "dash": true, "phase": 1},
		{"name": "Buried Bones", "shape": "rain", "size": 4.6, "count": 9, "cast": 2.4, "mult": 1.9, "cd": 7.0, "anim": "slam", "phase": 1}]},
"hunt_boreas": {"id": "hunt_boreas", "name": "Boreas", "boss": true, "hunt": true, "r": 2.3, "h": 4.6, "speed": 5.5, "reach": 6.0, "aggro": 0.0, "title": "The Reason You Own a Coat",
	"moves": [
		{"name": "Cold Front", "shape": "cone", "size": 20.0, "width": 110.0, "cast": 2.8, "mult": 2.2, "cd": 7.0, "anim": "special"},
		{"name": "First Snow", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.3, "cd": 8.0, "anim": "slam"},
		{"name": "Long Tail of Winter", "shape": "donut", "size": 18.0, "inner": 6.0, "cast": 2.7, "mult": 2.2, "cd": 7.0, "anim": "sweep"},
		{"name": "Hail", "shape": "rain", "size": 4.2, "count": 10, "cast": 2.2, "mult": 1.8, "cd": 6.0, "anim": "enrage", "phase": 1},
		{"name": "Draught Under the Door", "shape": "line", "size": 30.0, "width": 7.0, "cast": 2.4, "mult": 2.2, "cd": 7.0, "anim": "special", "phase": 1}]},
"hunt_keraunos": {"id": "hunt_keraunos", "name": "Keraunos", "boss": true, "hunt": true, "r": 2.4, "h": 4.4, "speed": 6.0, "reach": 6.0, "aggro": 0.0, "title": "Struck Twice, Out of Spite",
	"moves": [
		{"name": "Thunderclap", "shape": "circle", "size": 12.0, "cast": 2.8, "mult": 2.3, "cd": 7.0, "anim": "slam"},
		{"name": "Forked Tongue", "shape": "line", "size": 32.0, "width": 6.0, "cast": 2.2, "mult": 2.2, "cd": 6.0, "anim": "special"},
		{"name": "Wingbeat", "shape": "cone", "size": 18.0, "width": 160.0, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "sweep"},
		{"name": "Eye of the Storm", "shape": "donut", "size": 22.0, "inner": 6.5, "cast": 2.8, "mult": 2.3, "cd": 7.0, "anim": "enrage", "phase": 1},
		{"name": "Static", "shape": "rain", "size": 4.0, "count": 12, "cast": 2.0, "mult": 1.8, "cd": 6.0, "anim": "slam", "phase": 1}]},
```
(final clip lengths follow in the table at the bottom when the last models are in)

## Materials: three small wishes for mats.gd
1. Feathers, fur, membranes and molten cores are glTF materials with their own texture and alphaMode MASK (names `Feather`, `CFur`, `Membrane`, `Molten` ...). `Mats.apply` leaves scissor materials alone, which is right for the look. They only miss the hit flash and the dissolve: on death they stay until the model is hidden. A tiny wrapper shader (albedo, normal, orm, emission texture, scissor, COLOR.rgb as multiplier, char_fx) would fix that.
2. Opaque creature materials without a dot (`Marble`, `Horn`, `Shank` ...) go through the "own texture" branch with vc = 0: COLOR.rgb is a paint multiplier with the ambient occlusion already inside. Please keep that branch.
3. assets/textures/pbr/*.import and textures/hair have `mipmaps/generate=false`: scanned leather and steel will shimmer at a distance. Mine are imported with mipmaps and VRAM compression.
