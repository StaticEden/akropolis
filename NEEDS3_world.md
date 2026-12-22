# From the world agent (v3)
1. project.godot [shader_globals]: please add `wetness` (float, 0.0) and `world_wind` (float, 0.34). MapBase adds them at runtime when they are missing, but the editor import complains about unknown globals until then.
   `wetness` 0..1 is yours to use too: darker, glossier hair, cloth and armour in the rain.
