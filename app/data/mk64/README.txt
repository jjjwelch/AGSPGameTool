Mario Kart 64 (US 1.0) - native build of the Mario-Kart-64-X port
original source: https://github.com/Team-Resurgent/Mario-Kart-64-X

Controls: A = A (accelerate, select), left face button = B (brake, reverse, back), L2 / R2 = Z (use the item),
R1 = R (hop, drift), L1 = L (music louder / softer, Option), top face button = C-up (camera),
right face button = C-down, right stick = C buttons (right: map, speed), left stick / D-pad = steer, Start = pause.
The console's own pads: L = Z (item), R = R (hop, drift), Select held + D-pad = C buttons.
Player 1 is the first pad that is plugged in or paired; the console's own pads come after those. Up to four players.
Remap the buttons on the AGSP Game Tool's Controls tab (it puts a buttons.txt next to the game; delete it for the
built-in layout).
Exit the game: hold Home ~1 second.

All the game's data (the program and the dc_data folder) was made from your own ROM on your own PC; do not share it.
mk64hd.dat holds finer textures, made from GhostlyDark's MK64 Reloaded pack (https://github.com/GhostlyDark/MK64-Reloaded). It is for your
own use; without the file, or with hdtextures=0, the game has its own textures.
Saves are in the save folder: mk64.eep (cups, records, options), mk64.gho (time trial ghosts).

mk64.ini:
renderheight=720   lines the picture is drawn with: 720 is the sharpest, 480 is easier on the console
renderwidth=0      how wide it is drawn, 0 = as the picture's shape asks for
widescreen=1       1 = the race fills a 16:9 screen, with more to see at the sides; 0 = the game's own 4:3 picture
fps60=1            1 = 60 pictures a second with one player (the original has 30); 0 = 30
hdtextures=1       1 = the finer textures, if mk64hd.dat is there; 0 = the game's own
audioahead=90      sound made ahead, in milliseconds (the game raises it by itself when the sound runs out)
audiolatency=60    the sound chip's own buffer, in milliseconds
renderthread=1     draw on the second processor core; 0 = everything on one
novsync=0          1 = don't wait for the television (the picture can tear)
Delete a line to get the standard value.
Logs: mk64.log (this run), mk64.prev.log (the last one).
