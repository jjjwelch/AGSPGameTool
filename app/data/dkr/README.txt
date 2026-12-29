Diddy Kong Racing (US 1.0 / 1.1) - native build of the Diddy-Kong-Racing-X port
original source: https://github.com/Team-Resurgent/Diddy-Kong-Racing-X

Controls: A = A (accelerate, select), left face button = B (brake, reverse, back),
right face button / L1 / L2 = Z (fire the weapon), R1 / R2 = R (hop, powerslide),
top face button = C-up (camera), right stick = C buttons, left stick / D-pad = steer, Start = pause.
Select (Share / Create on a PlayStation pad) opens the port's own menu: widescreen, frame rate, rumble,
textures, controls and leaving the game. It is kept in the save folder.
Player 1 is the first pad that is plugged in or paired; the console's own pads come after those. Up to four players.
Remap the buttons on the AGSP Game Tool's Controls tab (it puts a buttons.txt next to the game; delete it for the
built-in layout), or in the port's menu under Controls.
Exit the game: hold Home ~1 second, or "Leave the game" in the port's menu.

All the game's data (the data folder) was made from your own ROM on your own PC; do not share it.
Saves are in the save folder.

dkr.ini:
renderheight=720   lines the picture is drawn with: 720 is the sharpest, 480 is easier on the console
renderwidth=0      how wide it is drawn, 0 = as the picture's shape asks for
audioahead=90      sound made ahead, in milliseconds (the game raises it by itself when the sound runs out)
audiolatency=60    the sound chip's own buffer, in milliseconds
renderthread=1     draw on the second processor core; 0 = everything on one
novsync=0          1 = don't wait for the television (the picture can tear)
Delete a line to get the standard value.
Logs: dkr.log (this run), dkr.prev.log (the last one).
