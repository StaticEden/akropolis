# UI needs (for the lead; nothing here is required to run)

Sound ids the interface plays through `Sfx.play()`; missing files are silently ignored by Sfx:
`ui_hover`, `ui_click`, `ui_open`, `ui_close` (short, dry, quiet).

Extra keys the settings panel stores in `Game.settings`: `ui_scale`, `nameplates`, `damage_numbers`, `fullscreen`, `vsync`.
Nothing else has to read them.
