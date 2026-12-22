# AKROPOLIS v2 - "Anime rework" contract. Read CONTRACT.md first, then this. Where they differ, THIS wins.

Goal: the player opens it tomorrow and it looks and feels like a polished ANIME action RPG. Original designs only: no characters, names, logos,
emotes or outfits from existing games, shows or brands. English in-game text, dry and warm humour. All characters are adults; nothing sexualised.

## Look
Flat colour bands with coloured shadows (never grey or black), ink outlines, clean shapes, big readable silhouettes, saturated but harmonious colour,
painted textures rather than photo detail, huge clouds, glowing magic. Reference mood: a bright summer adventure anime by the sea.
Foundation (exists, use it): shaders/toon.gdshaderinc (toon_ramp, globals toon_ambient/toon_sky), shaders/toon_char.gdshader, shaders/toon_outline.gdshader,
scripts/actors/toon.gd (Toon.material / Toon.toonify convert imported glTF materials by name at runtime), world shaders with their own light().

## Tools (on PATH: export PATH=$PATH:/home/claude/bin)
- `gi`  import the project and print script/shader errors. Run after adding assets or scripts.
- `gl res://tests/look.tscn -- who=akropolitan:samurai... ` FAST look (11 s, 1 GB). Read tests/look.gd for all options (cam=face|full|back|side, anim=, t=, out=, name=, mon:<id>, npc:<id>).
- `gl res://tests/shot.tscn -- --playtest shots=city,groves out=<you>` in-game views (40 s, 1.6 GB). OpenGL look is close to the real one, minus SSAO, volumetric fog and normal-buffer effects.
- `gv ...` same but real Vulkan renderer: 3 minutes and 6 GB, whole machine. Only the lead uses gv.
- gi/gl/gv share one lock and queue by themselves. Blender: at most one per agent, wrapped as `flock /tmp/bl.lock blender -b ...`, renders <= 700 px. Prefer `gl look` over Blender renders, it shows the true shading.
- 2 CPU cores, 7 GB for everyone. Look at results with Read. No git commits. Touch only your own files. Screenshots under shots/<you>/. Never kill others' processes.

## Ownership
| Who | Files |
|---|---|
| characters | tools/designer/** except mon*.py and creatures/, assets/models/{characters,gear,weapons}/ , assets/textures/face/ , shaders/toon_face.gdshader, scripts/actors/character_model.gd |
| creatures | tools/designer/ak/mon*.py, tools/creatures/, assets/models/{monsters,pets,mounts,cosmetics}/ |
| world | tools/world/, assets/models/world/, scripts/world/, shaders/world_*, shaders/post_*, scenes/world.tscn, scenes/maps/ |
| ui | scripts/ui/, scenes/ui/, assets/fonts, assets/icons, shaders/ui_*, tools/ui/ |
| lead | everything else: data, scripts/core, scripts/combat, scripts/actors (rest), tests, shaders/toon* (rest), project.godot |
Need something from somebody else's area: write it in NEEDS_<you>.md in the project root; the lead reads it.

## Characters agent
1. ANIME HEAD for all four races: smooth head, soft jaw to a small chin, tiny nose, no modelled lips, LARGE eyes. Eyes, brows, mouth, blush are drawn art on slightly curved
   face cards or face UVs, from an atlas you paint with cairo (assets/textures/face/), so they are crisp at any distance. Iris takes the player's eye colour (mask channel), has gradient, pupil, two highlights,
   thick upper lash line. At least two eye styles (sharp, round). Expressions switchable at runtime: neutral, blink, happy, angry, surprised, sad, smug, hurt, dead(x-ish), focused.
   CharacterModel API: `set_face(name)`, automatic blinking every 2-6 s, mouth flap while anim == "talk". Head reads about 1.2x larger than now: scale bone `head` (hats and hair follow) or remodel; drop head scale tracks.
2. HAIR: 12 styles as shaped anime clumps with real silhouettes, shared by all races: `characters/hair_01.glb` .. `hair_12.glb` (object Hair, skinned to head; long ones may use neck/chest too), material Hair (+ HairTip optional second tone).
   Short spiky, long straight, ponytail, twin tails, bob, wild mane, braid, undercut, curly afro-puffs, side-swept, bun with needles, long wavy. `char.hair` is 1..12. Hats must not clip badly (keep_hair false hides hair but may show a `HairUnder` part).
3. Proportions: slimmer waists and limbs, a little longer legs if it does not break gear; anime hero builds. Skin and gear colours clean and bright.
4. New GEAR sets (same slots and material names as before): `intern` (Magical Intern: star-trimmed coat over office shirt and tie, ribbon, one glove), `grill` (Grillmaster tank: armoured apron, oven-mitt gauntlets, visor cap),
   `skylander` (cloud silk, feathers, sash), `eclipse` (black, white and gold, spectacular boss set), and cosmetic outfits `yukata`, `techwear`, `royal`, `cafe` (head optional).
5. New WEAPONS: wand_star, wand_star_gold, spatula_iron, fork_trident, spatula_inferno, and level 20 showpieces katana_storm, pipe_comet, boombox_nova, staff_eclipse, wand_supernova, spatula_sun.
6. New ANIMATIONS: dash (short, loopable end), air_spin (double jump), glide (loop), ride (loop, seated), swim (loop), ultimate (2.2 s hero pose then release), victory, shield_bash, sparkle_cast. Improve run and combat_run: forward lean, big readable anime poses. Existing names stay.

## Creatures agent
Restyle the 7 monsters to be cuter or cooler in anime style (clean colours, big graphic eyes, strong shapes; toon shader does the shading), then new ones. Actions as before: idle, walk, attack, special, hit, die.
- Skylands: cloud_ray (flying manta, 2 m), sakura_treant (3 m), paper_wasp (folded paper, 1.2 m), storm_fox (1.4 m). Eclipse Palace: eclipse_knight (2.4 m), clock_jester (1.8 m), ink_wraith (2 m).
- BOSSES: aello (storm idol: 4 m winged singer with a lightning mic stand; extra actions slam, sweep, enrage), mnemon (the Sculptor: 6 m, unfinished marble giant torso rising from a plinth, six arms with chisels, porcelain anime face; actions slam, sweep, enrage, chisel).
- pets/ (0.3-0.5 m, actions idle, walk, happy): pet_mochi, pet_kolossling, pet_sprout, pet_owlet, pet_ember.   mounts/ (actions idle, run; empty node `Seat`): mount_cloud, mount_stag, mount_swan, mount_broom.
- cosmetics/ static glb, origin and orientation so they sit right when attached to a bone at rest pose: head bone: glasses_round, shades_star, mask_fox, halo_gold, cat_ears, flower_crown, headphones, crown_tiny, horns_neon ; chest bone (back): wings_feather, wings_neon, wings_paper, cape_star, frog_pack, sword_huge, balloon_bunch.
  (Export with the origin at that bone's rest head position from tools/designer/ak/rig.py; check on the new anime head size together with the characters agent's model.)

## World agent
1. ANIME WORLD on the existing map: painted-looking terrain and materials (large soft colour shapes, less photo noise), lush saturated grass with colour gradients and drifting wind waves, puffy leaf-clump trees, flower fields, turquoise sea with drawn foam lines,
   sky shader with towering cumulus clouds that have flat lit and shaded sides, bigger sun, stars and a huge moon at night, distance colour that goes blue. Set the globals toon_ambient and toon_sky from _blend (RenderingServer.global_shader_parameter_set).
   Screen-space ink lines for the world (shaders/post_outline.gdshader on a full-screen quad, depth based, plus normals under #if Forward+), subtle; fade with distance. Petals on the wind. `set_quality(q)` 0..3 must really change cost (shadows, grass, fog, post, msaa).
   Fix: lamps glowing green in OpenGL, dead ends, anything a player snags on. Run world_check and extend it to walk every route.
2. NEW MAPS, same API and marker groups as World (inherit or share a base class MapBase): 
   - scenes/maps/skylands.tscn  "The Hesperid Skylands", levels 10-15: floating islands over a sea of clouds, cherry trees, waterfalls falling into nothing, bridges, a small village (Nephele) with a wind shrine, a concert ruin as boss arena (radius 26) for aello. Wide safe routes; falling off respawns you.
   - scenes/maps/eclipse_palace.tscn "The Eclipse Palace", levels 16-20: a linear, dramatic palace of black and white marble under a permanent eclipse: gate, ink garden, clock hall, throne arena (radius 30) for mnemon.
   Both provide extra: `const MAP_ID`, `func map_name()`, zone names through zone_at (skylands: "nephele", "skylands", "aello_stage"; palace: "palace_gate", "ink_garden", "clock_hall", "throne").
3. New marker groups on all maps: `portal` (meta to_map, to_marker), `map_entry` (meta entry_id), `landmark` (meta landmark_id, radius), `object_spawn` (meta object_id, count, radius), `chest_spawn` (meta chest_id, tier 0-2), `stone` groups as before (stone ids: skylands `nephele`, `aello`; palace `palace`).
   Akropolis: 1 portal at the temple top to skylands entry `arrival` (visible sky-gate ring), landmarks temple_top, lighthouse, ruin_arch, sculptor_yard; objects: star_shard x8 spread around the map, wine_jar x4 ruins, lost_poster x5 in the city; 10 chests in clever places.
   Skylands: objects wind_bell x5, star_shard x6, cherry_bento x4; 8 chests. Palace: star_shard x4, ink_seal x3; 6 chests.
   npc_ids Akropolis add: madame_chroma (boutique, a stylish storefront on the plaza), rival_kassandros (temple steps), chef_thermos (tavern kitchen), intern_mira (notice board), bounty_board (a board, use an object; still an npc_spawn).
   Skylands: elder_nimbus, trader_zephyra, bellringer_io, rival_kassandros_sky, lykos_sky. Palace: rival_kassandros_end, theano_end.

## UI agent
Read scripts/core/game.gd and db.gd (lead is extending them right now; new API is listed in the section below and will appear within the hour). Deliver, in an ANIME UI style that still fits the lacquer/bronze identity but is brighter, more dynamic: angled panels, bold type, speed-line accents, snappy motion:
1. Class switcher window (key L): every class with level, xp bar, portrait icon, locked state and how to unlock, switch button, stats preview. One character, many classes.
2. Wardrobe window (key O): live 3D model, tabs Outfits, Hair, Face, Head accessory, Back, Aura, Weapon look, Dyes, Pets, Mounts, Titles; owned/unowned, preview before owning, equip/remove, "hide helmet" switch.
3. Boutique shop window (madame_chroma): cosmetics for gold or Stardust (earned in game only, there is no real money), rarity frames, try-on preview; and the Fortune Fountain screen (10 Stardust, random cosmetic you do not own, never duplicates, odds shown on screen).
4. Dialogue: big live 3D anime portrait of the speaker with expression, name plate, typewriter text, skip; pages may be Strings or {who, text, face}. Player can be a speaker ("player").
5. Second hotbar row (Shift+1..0), Limit gauge with "V" prompt, ultimate CUT-IN (diagonal slash panel across the screen with a live or rendered face close-up, speed lines and the move name), combo counter, dodge charge pips, mount/pet buttons, boss intro title card, area intro card, quest objective markers for reach/interact, bounty board window, achievements window, chapter cards.
6. Creation screen: new hair count (12), eye style, expression preview, more colours; new class cards. Keep ui_test working and check every screen by eye at 1280x720 and 1920x1080.

## New runtime API (lead)
- Classes: `Game.char.classes = {cls: {level, xp, equipment}}` ; Game.char.cls/level/xp/equipment always mirror the active class. `Game.class_unlocked(cls)`, `Game.class_info(cls) -> {level, xp, xp_needed, unlocked, hint}`, `Game.switch_class(cls) -> bool` (not in combat), signal class_switched(cls). MAX_LEVEL 20. New class ids: `magical` (Magical Intern), `grill` (Grillmaster).
- Cosmetics: `DB.COSMETICS[id] = {id, name, desc, kind, rarity, price, currency("gold"|"stardust"|"none"), icon, model, source}`; kind in outfit, hair, haircolor, eyes, head, back, aura, weapon, dye, pet, mount, title. `Game.char.stardust:int`, `Game.char.cos = {owned: [ids], worn: {kind: id}, hide_head: bool, outfit_parts: {slot: model}}`.
  `Game.cos_owned(id)`, `Game.cos_buy(id) -> bool`, `Game.cos_wear(id)`, `Game.cos_remove(kind)`, `Game.cos_try(dict) -> look+equipment dict for previews`, `Game.fountain_draw() -> id or ""`, `Game.fountain_odds() -> Array`, signals cosmetics_changed, stardust_changed.
  Every armour piece you obtain also unlocks its look (outfit pieces `look_<set>_<slot>`).
- CharacterModel additions (characters agent implements; lead wires data): `set_face(name)`, `set_cosmetics({head: model_id, back: model_id, aura: id})`, look keys hair 1..12, eye_style 0..1.
- Combat: `Game.player.hotbar2: Array` (10), `limit: float` 0..100, `use_limit()`, `dodge()`, `dodge_charges`, signals limit_cutin(cls, move_name, color), combo_changed(n), hit_stop.
- Maps: `Game.travel(map_id, entry_id)`, `Game.map_id`, signal map_changed(map_id). Bounties: `Game.bounties() -> [{id, name, text, target, count, have, reward}]`, `accept_bounty(id)`. Achievements: `DB.ACHIEVEMENTS`, `Game.char.ach`. Signal chapter_card(title, subtitle), area cards via zone_changed.
