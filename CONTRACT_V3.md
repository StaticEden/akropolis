# AKROPOLIS v3 - "Grounded high fantasy" contract. This WINS over CONTRACT.md and CONTRACT_V2.md wherever they differ.
APIs, bone names, slots, marker groups, signals and file names from the older contracts stay valid unless this file changes them.

## Why
The owner hates the anime version: big eyes, ink outlines, flat colour bands, candy colours, cute shapes, speed lines, cut-ins, petals everywhere. He sent 8 screenshots from the MMO he
plays (paths below, LOOK at them with Read before starting) and wants our game to look and feel as close to that quality and mood as we can. The game itself stays ours: original names, places,
characters, outfits, logos, icons, UI art. Match the CRAFT and the MOOD, never copy a specific character, costume, creature, building, logo or UI graphic. Never use a player name seen in the screenshots.
1 /mnt/user-data/uploads/5476b592-image.webp  night portrait: dark red leather coat with buckled high collar, natural face, stranded hair, small pet, moody lamps
2 /mnt/user-data/uploads/c61d1e1c-image.png   hero shot: black worn plate and leather, engraved silver edges, crossed belts, great blade on the back, stained glass hall
3 /mnt/user-data/uploads/e7fe37d6-image.png   shared airship mount, full HUD, party list
4 /mnt/user-data/uploads/cb0f61ec-image.png   crowd gathered around a huge hunt monster, golden meadow, autumn bush, rocks
5 /mnt/user-data/uploads/b7ea9464-image.png   harbour plaza in hard sunlight, worn pale stone, crowd with titles and guild tags, target bar, chat
6 /mnt/user-data/uploads/9a7a1a17-image.png   beach party, clear shallow water, lush hill, ship, huts
7 /mnt/user-data/uploads/8ae9358b-image.png   night rain, black winged mount with glowing violet membranes, castle in mist
8 /mnt/user-data/uploads/55c21e43-image.png   overcast plaza, crowd sitting on benches, fitting room window, inspect window

## The look, in rules
- MATERIALS FIRST. Everything is physically based: albedo + normal + roughness/metal, real texture detail at 1 m distance, dirt in creases, bright worn edges. Leather, engraved steel, tarnished brass, heavy cloth, pale weathered stone.
- PALETTE: grounded. Blacks, charcoal, oxblood, tobacco, slate, bone, dull gold. Saturated colour only where it means something: magic, glass, flowers, sea, banners. No pastel, no candy, no white plastic.
- LIGHT carries the mood: strong key, real shadows, dark but readable shade, warm lamps against blue dusk, fog with depth, light shafts, wet stone in rain. ACES/AgX filmic, slight contrast, subtle bloom on real light sources only.
- PEOPLE: natural proportions (7.5-8 heads), small natural eyes, sculpted noses and lips, slim athletic, handsome and a little cool. Relaxed poses with weight on one leg. Hair in layered strands.
- SHAPES: asymmetry, layers, straps, buckles, trims, overlapping plates, long coats, high collars, one bold silhouette idea per piece.
- FORBIDDEN: outlines, toon ramps, painted faces, blush, sparkles, speed lines, diagonal comic panels, chibi (except small collectible pets, and those are textured too), petals as default, huge manga clouds, bouncy UI, exclamation graphics.
- The dry humour stays in names, quests and dialogue. The picture is played straight. The joke works better that way.
- Everyone is an adult and dressed; swimwear is fine for a beach outfit, nothing sexualised.

## Assets: what we may use
The owner approved CC0 material from exactly three places: files.makehumancommunity.org (CC0 packs only), polyhaven.com (api: https://api.polyhaven.com/files/<id> with -A akropolis; textures, models, HDRIs), ambientcg.com (https://ambientcg.com/get?file=<Id>_1K-JPG.zip).
Nothing from anywhere else. Every used asset gets a line in CREDITS.md (id, source, CC0): append, do not rewrite. Raw downloads go to /home/claude/src/<you>/, only processed files the game uses go in the repo.
Budgets: tiling textures 1K (hero surfaces 2K), jpg/webp; ORM packed (R=AO, G=roughness, B=metal). Each scanned model <= 15k tris after decimation with visibility ranges/LOD (Godot makes LODs on import). Repo growth: world 250 MB, characters 150 MB, creatures 60 MB, ui 20 MB.
Shared place: assets/textures/pbr/<name>_col.jpg, _nrm.jpg (OpenGL, Y+), _orm.jpg.

## Tools (export PATH=$PATH:/home/claude/bin)  gi / gl / gv / gs as before (v2 contract). Blender wrapped in `flock /tmp/bl.lock`, renders <= 700 px. 2 cores, 8 GB for everyone. The machine is shared by several agents: no busy loops, no long bakes in Python (use C or numpy).
Look at every result with Read next to the reference, be your own harshest critic, and iterate. Never commit. Never kill others' processes. Screenshots under shots/<you>/ (git-ignored if large).

## Ownership in v3
| Who | Files |
|---|---|
| lead | tools/human/, assets/models/characters/, scripts/actors/, scripts/core/, scripts/combat/, data, tests, project.godot, shaders/char_*, scripts/actors/mats.gd |
| world | tools/world/, assets/models/world/, assets/textures/pbr/world_*, scripts/world/, shaders/world_*, shaders/post_*, scenes/world.tscn, scenes/maps/ |
| ui | scripts/ui/, scenes/ui/, assets/fonts, assets/icons, assets/ui, shaders/ui_*, tools/ui/ |
| armourer | tools/gear3/, assets/models/gear/, assets/models/weapons/ |
| creatures | tools/creatures/, assets/models/{monsters,pets,mounts,cosmetics}/ |
Needs from someone else: write NEEDS3_<you>.md in the project root.

## Community (lead builds the data, UI shows it)
The city is full of simulated adventurers ("Adventurer" units: name, title, guild tag, class, level, status icon). They walk, sit, emote, show off mounts and pets, talk in chat, join your party, and gather for hunts. Real multiplayer comes later, so the API is written as if they were real players:
- `Social` (autoload, scripts/core/social.gd): `players() -> Array[Dictionary]` {id, name, title, guild, tag, cls, level, race, node, online, activity}; `party() -> Array[Dictionary]` (you first; id, name, cls, level, node) max 8; `invite(id) -> String` ("" ok, else reason), `kick(id)`, `leave_party()`, `inspect(id) -> Dictionary` {name,title,guild,tag,cls,level,look,equipment,bio}, `guild() -> Dictionary` {name, tag, motto, rank, members:[{name,cls,level,online}]}, `say(channel, text)`, `history(channel) -> Array`, `hunts() -> Array` {id,name,rank,zone,state,starts_in,gathered}.
  channels: say, party, guild, shout, system, combat. signals: chat_line(channel, who, text), party_changed, guild_changed, hunt_changed(id), players_changed.
- Units have `title: String`, `tag: String`, `status_icon: String` for nameplates. Nameplate colours: adventurers pale blue, party cyan-white, NPC pale green-gold, hostile red-orange, hunt target amber.

## People and gear in v3 (lead's foundation, read tools/human/*.py)
- Two bodies, `m` 1.82 m and `f` 1.70 m, from the CC0 MakeHuman mesh, one skeleton each, same bone names. `tools/human/body.py` (joints, bones, weights, basis), `mesh.py` (Part: cut, offset, smooth, thick, join, prim; skin(sex), garment(mhclo, sex), W/LR weight sums), `glbw.py` (writes .glb without Blender). Run with `cd tools && python3 -m <module>`.
- New bones per side: fingers, fingers2 (index+middle), ring, ring2 (ring+little), thumb, thumb2, ear; also hair_1, hair_2; cloth_front_1/2, cloth_back_1/2 swing with the legs; tail_1..3.
- Files: `gear/<set>_<slot>_<sex>.glb` (slot head body hands legs feet), shape key `build` (0 lean, 1 broad) on every mesh. Weapons stay one file, `weapons/<id>.glb`, grip at origin, blade +Y, front +Z. Hidden while worn: body hides Torso Arms UnderTop, hands Hands, legs Legs Under, feet Feet, head hides hair unless keep_hair. Bare skin inside a garment = a piece of mesh.skin() with material name `Skin`.
- Materials are only NAMES: `<Slot>.<surface>`. Slots: Primary and Secondary (dyeable), Metal, Trim, Glow, Fixed, Skin, Fur. Surfaces: leather hide suede quilt scale linen cloth wool silk cord felt fur steel dark silver brass gold bronze chain wood bone stone gem. Code (scripts/actors/mats.gd) gives each a scanned PBR texture. UVs are in METRES (1 unit = 1 m of surface), no textures inside the glb.
- Vertex colour: R = ambient occlusion baked (1 open, 0 deep crease), G = edge wear (0 none, 1 raw worn edge: metal shines, leather goes pale), B = dirt (0 clean, 1 muddy hem), A = 1. This is what makes it look real: always fill R and G.
- Hair/fur cards: material `Hair.<texture>` or `FurCard`, textures/hair/<texture>.png.
- Look at things with `gy res://tests/look.tscn -- who=<race>:<set>:<hair>:<weapon item id>,... sex=m|f cam=face|full|back|side anim= t= out=<you> name=<x> gap= dist= eye=` : REAL renderer, about 20 s. `mon:<id>` shows a monster. `gx` is the same in OpenGL (wrong exposure, shapes only). Import first with `gi`.
