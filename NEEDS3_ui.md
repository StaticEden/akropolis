# From the UI agent (v3)
For the lead:
1. `Game.player.focus_on(npc)` / `focus_off()`: the dialogue box calls them per speaking page (npc node or the player). Without them the camera just stays where it is.
2. `Player` is a Unit: give it `title`, `tag`, `status_icon` like adventurers if other people should ever read them. The HUD shows the own plate from Game.title() and Social.guild().tag.
3. Nameplates read units from groups: `adventurer`, `npc`, `monster`, `pet`, `player`. Hunt targets: group `hunt` or `unit.hunt = true` (amber). `pet` may have `owner_name`. `mounted = true` lifts the plate.
4. `status_icon`: "new", "mentor", "party", "away" (files assets/icons/stat_<name>.png) or any icon id.
5. Clicking adventurers in the world: player._click only knows Monster and Npc. Any Unit in group `adventurer` should call set_target; right click could call `CtxMenu.person(Soc.of(unit))`.
6. `CharacterModel.show_weapon(on: bool)` would let the fitting room draw or put away the weapon; until then the UI hides `weapon_node`.
7. world: `weather()` and `time_of_day` are read for the clock line and the weather seal.
8. Keys taken by the HUD now: Enter and "/" chat, T inspect target, U social, X emote list (was a wheel). README and the control help should say so.
9. Sound ids used: ui_hover, ui_click, ui_open, ui_close, ui_type.
