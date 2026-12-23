# NEEDS3 - armourer
1. **Old file names in two scripts.** The old `gear/<set>_<slot>.glb` files are gone, only `_m` / `_f` exist. `scripts/core/game.gd:377` (outfit) and `scripts/ui/windows/wardrobe_window.gd:135` still test for the name without suffix, so outfits and pieces look "missing". Test `_m.glb` as game.gd:352 already does.
2. **Items for the new sets**: blackguard (head body hands legs feet), longcoat (body hands legs feet), swim (body hands legs feet). `python3 -m gear3.sets` prints dyes and keep_hair for every set as JSON.
3. **Dyes** in db.gd are still the anime colours (pink, lime, white). Recommended ones: same command.
4. **Surface `marble`** (ambientCG Marble, pale, fine veins, uv about 0.8, rough 0.45). `stone` borrows the suede texture and looks like leopard skin; kolossus uses `bone` until marble exists. To switch: replace `Primary.bone` in tools/gear3/sets/s_loot.py.
5. **Nice to have**: `lacquer` (black, smooth, slight orange peel, rough 0.25) for ronin's lamellar.
