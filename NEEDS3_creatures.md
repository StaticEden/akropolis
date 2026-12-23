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
Real shoulder / head heights: kerberon 4.7 / 6.0 m, boreas 2.7 / 4.6 m, keraunos 2.2 / 4.1 m (wings spread 11.4 m). Final clip lengths are in the table at the bottom.

## Materials: three small wishes for mats.gd
1. Feathers, fur, membranes and molten cores are glTF materials with their own texture and alphaMode MASK (names `Feather`, `CFur`, `Membrane`, `Molten` ...). `Mats.apply` leaves scissor materials alone, which is right for the look. They only miss the hit flash and the dissolve: on death they stay until the model is hidden. A tiny wrapper shader (albedo, normal, orm, emission texture, scissor, COLOR.rgb as multiplier, char_fx) would fix that.
2. Opaque creature materials without a dot (`Marble`, `Horn`, `Shank` ...) go through the "own texture" branch with vc = 0: COLOR.rgb is a paint multiplier with the ambient occlusion already inside. Please keep that branch.
3. assets/textures/pbr/*.import and textures/hair have `mipmaps/generate=false`: scanned leather and steel will shimmer at a distance. Mine are imported with mipmaps and VRAM compression.

## Mounts
`Seat` (and `Seat2` on the airship) are direct children of the model root and mark the SURFACE people sit on, straight in the middle, +Z forward. The bounce of the body is not in the marker. Actions: idle, run, fly (stag has no fly). In `fly` the model itself lifts about 0.35-0.55 m, so lower the rider pose or ignore it; the propellers of the airship are bones and turn in every clip.
Riders: legs astride for stag, nightwing, cloud (wind serpent), broom, swan. Seated on a chair for the airship.

## Suggested texts for new shop items
mount_nightwing "Nightwing": "It eats lamplight. Please walk it regularly." / mount_airship "Two-Seat Sky Launch": "The second seat is for whoever has to read the map." / pet_moth "Lantern Moths": "A pair. They will not be separated, and neither will you and the lamp." / pet_cat "Palace Cat": "The collar is real gold. The affection is on loan."
mount_cloud is now a storm-grey wind serpent: a name such as "Storm Serpent" fits better than anything with cloud in it. mount_swan is a black war swan, mount_broom a gnarled heath broom with a lantern.

## Final table (y is up; radius to use = r in DB unless the hunts above say otherwise)
| model | size x / y(up) / z m | tris | clips (seconds) |
|---|---|---|---|
| aello | 3.2 / 4.9 / 3.5 | 46k | idle 5.50, walk 1.07, attack 1.30, special 2.60, slam 2.80, sweep 2.60, enrage 3.00, hit 0.50, die 2.80 |
| amphora_crab | 1.6 / 1.0 / 1.7 | 27k | idle 4.00, walk 0.57, attack 1.00, special 2.10, hit 0.50, die 1.90 |
| bronze_cicada | 1.4 / 1.0 / 2.0 | 22k | idle 4.00, walk 0.50, attack 1.07, special 2.30, hit 0.50, die 1.90 |
| clock_jester | 1.2 / 1.9 / 1.1 | 45k | idle 4.00, walk 0.63, attack 1.00, special 2.30, hit 0.50, die 2.20 |
| cloud_ray | 3.1 / 0.6 / 3.6 | 13k | idle 3.20, walk 1.50, attack 1.07, special 1.80, hit 0.50, die 2.00 |
| eclipse_knight | 1.6 / 2.6 / 1.6 | 42k | idle 5.00, walk 1.00, attack 1.20, special 2.20, hit 0.50, die 2.20 |
| frost_ram | 0.8 / 1.5 / 2.2 | 17k | idle 5.00, walk 0.73, attack 1.10, special 1.90, hit 0.50, die 2.10 |
| grove_boar | 0.6 / 1.0 / 1.9 | 20k | idle 4.50, walk 0.60, attack 1.07, special 1.90, hit 0.50, die 2.00 |
| hunt_boreas | 3.3 / 4.8 / 10.4 | 42k | idle 6.00, walk 1.70, attack 1.30, special 2.80, hit 0.53, die 2.60, slam 3.00, sweep 2.77, enrage 2.80 |
| hunt_keraunos | 11.4 / 4.2 / 9.0 | 35k | idle 6.00, walk 1.13, attack 1.30, hit 0.53, slam 3.00, sweep 2.77, special 2.60, enrage 2.90, die 2.80 |
| hunt_kerberon | 6.5 / 6.9 / 14.5 | 51k | idle 5.50, walk 1.07, attack 1.30, special 3.00, slam 3.00, sweep 2.77, enrage 2.90, hit 0.53, die 2.80 |
| ink_wraith | 1.2 / 2.4 / 1.1 | 27k | idle 5.00, walk 1.40, attack 1.10, special 2.20, hit 0.50, die 2.20 |
| kolossus | 5.7 / 7.0 / 4.7 | 37k | idle 6.00, walk 1.70, attack 1.40, special 3.00, slam 3.00, sweep 2.50, enrage 3.20, hit 0.60, die 3.20 |
| marble_sentinel | 2.2 / 2.4 / 1.8 | 27k | idle 6.00, walk 1.13, attack 1.20, special 2.80, hit 0.50, die 2.20 |
| mnemon | 4.6 / 7.2 / 3.2 | 35k | idle 7.00, walk 1.60, attack 1.30, special 2.80, slam 2.90, sweep 2.60, chisel 2.00, enrage 3.20, hit 0.60, die 3.40 |
| paper_wasp | 1.7 / 0.9 / 1.7 | 7k | idle 2.00, walk 1.20, attack 1.00, special 1.50, hit 0.47, die 1.80 |
| sakura_treant | 2.5 / 3.4 / 2.0 | 20k | idle 7.00, walk 1.60, attack 1.30, special 2.50, hit 0.53, die 2.80 |
| snow_harpy | 0.8 / 1.9 / 0.8 | 23k | idle 4.50, walk 0.53, attack 1.10, special 2.30, hit 0.50, die 2.00 |
| storm_fox | 1.0 / 1.5 / 3.0 | 28k | idle 4.00, walk 0.47, attack 1.00, hit 0.47, die 2.00, special 1.70 |
| mount_airship | 4.2 / 1.9 / 5.7 | 41k | idle 4.00, run 2.00, fly 2.00 ; Seat y=1.16 z=-0.12 Seat2 y=1.16 z=-0.78 |
| mount_broom | 1.1 / 1.1 / 3.3 | 20k | idle 3.60, run 1.40, fly 2.00 ; Seat y=1.13 z=-0.10 |
| mount_cloud | 1.0 / 1.6 / 5.8 | 24k | idle 4.00, run 1.40, fly 2.00 ; Seat y=1.22 z=-0.02 |
| mount_nightwing | 7.8 / 2.1 / 4.3 | 46k | idle 5.00, run 0.63, fly 1.27 ; Seat y=1.26 z=-0.10 |
| mount_stag | 1.3 / 3.4 / 2.4 | 36k | idle 5.00, run 0.57 ; Seat y=1.40 z=-0.06 |
| mount_swan | 1.2 / 2.4 / 3.0 | 27k | idle 5.00, run 0.53, fly 1.20 ; Seat y=1.11 z=-0.06 |
| pet_cat | 0.2 / 0.4 / 0.5 | 15k | idle 4.00, walk 0.53, happy 1.80 |
| pet_ember | 0.2 / 0.3 / 0.3 | 16k | idle 3.60, walk 0.47, happy 1.00 |
| pet_kolossling | 0.3 / 0.4 / 0.2 | 18k | idle 4.00, walk 0.63, happy 1.20 |
| pet_mochi | 0.3 / 0.4 / 0.4 | 11k | idle 3.40, walk 0.80, happy 1.00 |
| pet_moth | 0.9 / 0.4 / 0.4 | 9k | idle 3.20, walk 1.60, happy 1.60 |
| pet_owlet | 0.2 / 0.4 / 0.2 | 7k | idle 4.00, walk 0.70, happy 1.00 |
| pet_sprout | 0.4 / 0.5 / 0.4 | 6k | idle 4.00, walk 0.50, happy 1.10 |
total MB 54.652104
