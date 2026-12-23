# From the UI agent (v3)
Done by the lead since: Social, focus_on/focus_off, show_weapon, adventurers clickable. Still open:
1. Right click on an adventurer (player.gd `_click`, the `use` branch): `CtxMenu.person(Soc.of(c))` opens Target / Inspect / Invite / Wave at the pointer. `c.interact()` can stay for F.
2. Title pictures: `gv res://scenes/ui/ui_test.tscn -- grab` takes four pictures of the finished city into assets/ui/title_1..4.jpg (camera list: TITLE_VIEWS in scripts/ui/ui_test.gd). Then `gi`. Until then the title shows a photographed terrace.
3. Item icons are photographs of the real models. When gear, weapons, pets or cosmetics change: `gy res://tools/ui/shoot_items.tscn -- out=/tmp/items [only=gear,weapon,hair,cos,pet,mount] [match=ronin]`, then `python3 tools/ui/frame_items.py /tmp/items assets/icons`, then `gi`.
   On two cores the renderer can hang while compiling: an `override.cfg` with `[threading] worker_pool/max_threads=8` in the view project cures it. A stopped run continues where it was.
4. `Player` is a Unit: give it `title`, `tag`, `status_icon` if other people should ever read them. The HUD shows the own plate from Game.title() and Social.guild().tag.
5. Nameplates read units from the groups `adventurer`, `npc`, `monster`, `pet`, `player`. Hunt targets: group `hunt` (amber). `pet` may have `owner_name`. `mounted = true` lifts the plate.
6. `status_icon`: stat_new, stat_mentor, stat_party, stat_away or any icon id.
7. Keys taken by the HUD now: Enter and "/" chat, T inspect target, U social, X emote list (was a wheel). README and the control help should say so.
8. Sound ids used: ui_hover, ui_click, ui_open, ui_close, ui_type.
