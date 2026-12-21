# AKROPOLIS - shared contract (read fully before working)

Single-player 3D RPG in Godot 4.8 (Forward+), FF14-*style* systems (tab-target, 2.5 s GCD, castbars, ground
telegraphs, hotbar, quests, visible gear) with an entirely ORIGINAL world, names, art. Player PC: RTX 3070.
All in-game text is ENGLISH, dry and funny, never punching at real groups or people. No assets, names, logos,
icons or characters copied from existing games. Everything is made by us with code (Blender 4.0 python, GDScript, shaders).

Look: stylised but rich. Sun-bleached marble, terracotta, bronze, deep teal sea, violet shadows, golden late-afternoon light.
Smooth/bevelled shapes, strong silhouettes, layered detail. NOT grey boxes, NOT raw primitives stuck together.

Units: metres. Y up. NORTH = -Z, SOUTH = +Z. Characters and monsters FACE +Z in Godot in the model file
(i.e. face -Y in Blender with standard glTF export); code rotates them.

## Tools
- Blender: `blender -b --python-exit-code 1 --python script.py -- args` (4.0.2, no GPU: preview with Cycles CPU at <=16 samples + denoise off, or Workbench; <=960px).
- Godot binary (being compiled from source, 2 cores): /home/claude/godotengine/godot/bin/godot.linuxbsd.editor.x86_64 . Until it exists, write code and
  models without it. NEVER rebuild it, edit its source or kill its process.
- Test: `cd /home/claude/akropolis && G=/home/claude/godotengine/godot/bin/godot.linuxbsd.editor.x86_64; $G --headless --import` ; visual shots under
  `xvfb-run -a -s "-screen 0 1280x720x24" $G --path . --rendering-driver vulkan ...` (software Vulkan, slow: few frames, 960x540).
  Class reference: /home/claude/godotengine/godot/doc/classes/*.xml. Do not run two Godot imports at once: use `flock /tmp/godot.lock`.
- Only 2 CPU cores and 7 GB RAM shared by everybody. Keep renders small; one Blender at a time per agent.
- Do not git commit; the lead does. Touch only files you own. Put screenshots in shots/<yourname>/ .

## Ownership
| Who | Files |
|---|---|
| designer | tools/designer/, assets/models/{characters,gear,weapons,monsters}/ |
| world | tools/world/, assets/models/world/, scripts/world/, shaders/world_*, scenes/world.tscn |
| ui | scripts/ui/, scenes/ui/, assets/fonts/, assets/icons/, shaders/ui_*, tools/ui/ |
| lead | everything else: data/, scripts/core, scripts/combat, scripts/actors, scenes/boot.tscn, tests/ |

## Character models (designer)
ONE shared skeleton for all four races, NPCs and gear. Object name `Rig`. Identical rest pose for every file (A-pose, 1.80 m tall).
Bones (exact names): root, hips, spine, chest, neck, head, shoulder_L/R, upper_arm_L/R, lower_arm_L/R, hand_L/R, fingers_L/R,
upper_leg_L/R, lower_leg_L/R, foot_L/R, toe_L/R, cloth_front_1/2, cloth_back_1/2, tail_1/2/3.  Bone at grip: weapon_R, weapon_L (children of hands).
- `characters/race_<race>.glb`  race in: akropolitan (human), marmoreal (living marble, gold kintsugi seams), fennari (fox-eared, tailed), cindral (horned, cooled-lava skin, ember cracks).
  Skinned meshes named: Head, Torso, Arms, Hands, Legs, Feet, Hair_1..Hair_4, Extra (ears/horns/tail). Under-clothes modelled on Torso/Legs so a naked character is decent.
  Two body builds via shape key `build` on body meshes AND all gear (0 = lean, 1 = broad). Material names EXACT: Skin, Hair, Eyes, Accent, Cloth (code recolours Skin/Hair/Eyes/Accent).
- `characters/anims.glb`  same Rig, one action each, 30 fps, no root motion:
  idle, walk, run, combat_idle, combat_run, jump, fall, attack_1, attack_2, attack_3, cast_loop, cast_release, consume, hit, die, sit, talk, transform,
  iaijutsu (samurai draw-cut), twitch_idle, dance_1..dance_6 (ORIGINAL silly dances of our own choreography, never recreations of existing emotes), wave, cheer.
  Loops: idle walk run combat_idle combat_run cast_loop fall sit talk twitch_idle dance_*. Feet planted, real weight, anticipation and follow-through.
- `gear/<set>_<slot>.glb` slot in head, body, hands, legs, feet. Skinned to the same Rig. Material names: Primary, Secondary, Metal, Trim, Glow (code dyes Primary/Secondary).
  Body parts under gear are hidden by code: body hides Torso+Arms, hands hides Hands, legs hides Legs, feet hides Feet, head hides hair unless item says keep_hair. So a body piece must show its own arms (Skin material) where bare.
  Sets: ragged (vagabond), ronin (samurai lvl 10, spectacular), tweaker (crackhead), hype (dancer streetwear-meets-chiton), shadow (Shadow Wizard: big hat, robe, gold chain),
  hoplite (bronze), grove (olive leather and leaves), frost (pelts and ice crystal), kolossus (boss loot: cracked marble and gold).
- `weapons/<id>.glb` static, grip at origin, blade/head along +Y, front +Z:
  staff_branch, staff_bronze, katana_iron, katana_dawn(glow), pipe_glass, pipe_bent, bat_nail, boombox_small, boombox_gold, mic_ribbon, wand_bone, tome_shadow, staff_moon.

## Monsters (designer)  `monsters/<id>.glb`, own rigs, actions: idle, walk, attack, special, hit, die (loop idle/walk)
grove_boar (0.9 m, olive-branch tusks), amphora_crab (hermit crab living in a painted amphora), bronze_cicada (1 m, hovering, metal wings),
frost_ram (1.5 m, ice horns), marble_sentinel (2.4 m broken statue, floating missing pieces), snow_harpy (2 m wings),
kolossus (BOSS, 7 m, cracked marble giant with gold molten core and a fallen column as a club; extra action `slam`, `sweep`, `enrage`).

## World (world agent)  scenes/world.tscn, root script `World` (class_name World) in scripts/world/world.gd
One continuous map ~420 m wide x 900 m long, no loading. City on a marble cliff around (0,?,0), radius ~90 m, sea visible to the east.
South gate at z=+90 to olive groves and ruins (z 100..430). North gate at z=-90 to a rising mountain pass with fog and snow (z -100..-400), boss arena (radius 28 m, flat) near (0,?,-400).
Must provide:
- `func ground_height(x: float, z: float) -> float`, `func zone_at(p: Vector3) -> String` returns "akropolis" | "southern_groves" | "northern_pass" | "kolossus_arena"
- `func set_time_of_day(h: float)` (0..24, default 17.5) and fog/light blending by zone as the player moves: `func update_player(p: Vector3)`
- Marker3D nodes in groups: `player_spawn` (1); `npc_spawn` with meta npc_id; `monster_spawn` with meta monster_id, count(int), radius(float), level(int); `aetherstone` with meta stone_id (city, south, north) placed on a big original floating bronze-ring waystone model.
- npc_ids: captain_ione (quest giver, main plaza), merchant_pallas (shop stall), old_kostas (tavern steps), sage_theano (temple steps, class trainer), guard_south, guard_north, dj_orpheus (small stage in the plaza), scout_lykos (first camp in the north pass)
- south spawns lvl 1-5: grove_boar, amphora_crab, bronze_cicada. north lvl 5-10: frost_ram, snow_harpy, marble_sentinel. boss kolossus lvl 10, count 1.
- StaticBody3D collision on layer 1 for terrain and buildings. Player capsule r=0.4 h=1.8, slopes <= 45 deg on routes, no traps.
- Budget at 1080p on RTX 3070: 90+ fps. MultiMesh for grass/trees/rocks, visibility ranges, shared materials.

## Data and runtime API (lead)  - UI talks ONLY to these
`DB` (autoload): dictionaries keyed by String id: RACES, CLASSES, ABILITIES, ITEMS, MONSTERS, NPCS, QUESTS, SHOPS. Read data/README in db.gd.
`Game` (autoload) state:
- `Game.player` (Player or null), `Game.char: Dictionary` {name, race, cls, build(0..1), height(0.92..1.08), hair(1..4), skin/hair_color/eye_color/accent: Color, level, xp, gold, equipment:{slot:item_uid}, inventory:[{uid,id}], quests:{id:{step,count,done}}}
- signals: char_changed, stats_changed, inventory_changed, equipment_changed, quests_changed, target_changed(target), log_line(text, kind), toast(title, subtitle), level_up(level), job_changed(cls),
  damage_number(world_pos: Vector3, amount: int, kind: String), dialogue_opened(npc_id, pages: Array, options: Array), shop_opened(shop_id), zone_changed(zone), player_died, cast_started(who, name, time), cast_ended(who, ok), boss_engaged(boss), boss_ended, ui_mode_changed(bool)
- Read scripts/core/game.gd for the full, authoritative list. Extra signals: dialogue_closed, player_respawned, title_requested.
- funcs: start_new(char_dict), save_game(), load_game() -> bool, has_save() -> bool, xp_needed(level)->int, item(uid)->Dictionary (merged DB data), equip(uid), unequip(slot), sell(uid), buy(shop_id,item_id)->bool, choose_dialogue(option_id), close_dialogue(), use_ability(slot:int), respawn(), teleport(stone_id), set_ui_open(name, bool), dance_combo etc. see game.gd
- Unit interface (Player and Monster both): vars display_name, level, hp, max_hp, mp, max_mp, statuses:Array[{id,name,time,duration,icon,good}], casting:{name,t,total} or {}, dead, hostile. Player also: gcd_left, gcd_total, cooldowns:{ability_id:secs}, resource:float 0..100, resource_name.
- Hotbar: `Game.player.hotbar: Array[String]` 10 ability ids ("" = empty); ability dict: {id,name,desc,icon,cast,gcd:bool,cd,mp,range,level,color}. `Game.player.ability_state(id) -> {usable, cd_left, cd_total, glow(combo ready), locked}`
`CharacterModel` (class_name, scripts/actors/character_model.gd, Node3D): `setup(char_dict)`, `set_equipment({slot:item_dict})`, `play(anim, speed=1.0, blend=0.15)`; used for creation preview, paperdoll and NPCs.

## UI (ui agent)
scenes/ui/title.tscn (new game/continue/quit), scenes/ui/creation.tscn (race, class, sliders, colours, name; live 3D preview on a lit marble stage; on finish call Game.start_new(dict)), scenes/ui/hud.tscn (CanvasLayer added by boot).
HUD: hp/mp/resource, xp bar, 10-slot hotbar with radial GCD/cooldown sweep and keybinds (1-9,0), castbar, target frame with castbar and statuses, floating damage numbers, nameplates incl. quest markers, quest tracker, combat log,
minimap/compass with zone name, zone banner, level-up and class-change banners, dialogue box, shop, inventory + paperdoll with rotating model and rarity colours/tooltips/compare, character sheet, quest journal, map/teleport, death screen, boss bar, settings/pause (Esc).
Keys: I inventory, C character, J journal, M map, K abilities, Esc close/pause. Own original visual style: dark lacquer panels, thin bronze meander trim, ivory text. Code-drawn vector icons for abilities and items (`Icons.draw`/generated textures), no emoji.
