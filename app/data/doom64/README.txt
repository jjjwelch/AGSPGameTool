Doom 64 - native build for the AGSP console (from the Doom 64 for Dreamcast / Doom-64-DC-X source)
original source: https://github.com/jnmartin84/doom64-dc

Controls: left stick = walk and strafe, right stick = turn, R2 = fire, bottom face button (A, Cross) = use, open,
left face button or L1 = weapon before, top face button or R1 = next weapon, L2 = walk slowly (or run, by the Autorun
option), Select = map, Start = pause menu. In the menus: bottom = choose, right = back.
The console's own pads: stick = walk and turn, R = fire, A = use, L / B = weapon before / next, Select = map.
Whichever pad you pick up plays. Remap the buttons on the AGSP Game Tool's Controls tab (it puts a buttons.txt next to the
game; delete it for the built-in layout), or on the game's own Options > Gamepad page.
Exit the game: hold Home ~1 second.

All the game's data (the data folder) was made from your own ROM on your own PC; do not share it.
Saves are in the save folder: doom64 (games), doom64stg (options), doom64ctl (the Gamepad page's layout).
Those of the port before this one go on.

doom64.ini:
renderheight=720   lines the picture is drawn with: 720 is the sharpest, 480 is easier on the console
renderwidth=0      how wide it is drawn, 0 = as the screen's shape asks for
audiolatency=60    the sound chip's own buffer, in milliseconds
renderthread=1     draw on the second processor core; 0 = everything on one
novsync=0          1 = don't wait for the television (the picture can tear)
Delete a line to get the standard value.
Logs: doom64.log (this run), doom64.prev.log (the last one).
