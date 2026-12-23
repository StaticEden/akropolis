# Akropolis (Godot 4.8, Forward+)
Grounded fantasy action RPG for one player, with a city full of simulated adventurers. Open Godot, choose Import, pick project.godot, wait for the import, press F5.

WASD move, Space jump (again in the air: double jump, hold: glide), Q dodge, G mount, hold a mouse button to turn the camera
Tab / click target, 1-0 abilities, Shift+1-0 second bar, V Limit Break, F or E talk / open / pick up
Enter or / chat (/say /party /guild /shout, /wave ...), U social (players, party, guild, hunts), T inspect target
L classes, O wardrobe, X emotes, P photo mode, B bounties, H achievements
I inventory, C character, K abilities, J journal, M map/travel, Esc menu

Tests: godot --headless --path . res://tests/systems.tscn      rules for classes, cosmetics, saves
       godot --headless --path . res://tests/social.tscn -- --playtest crowd      crowd, party, a whole hunt
       godot --headless --path . res://tests/extras.tscn -- --playtest      afterparty, mounts, travel
       godot --headless --path . res://tests/playtest.tscn -- --playtest cls=vagabond [from=mq17] [until=mq7]      a bot plays the story
NOTE: the tests overwrite the save file.
