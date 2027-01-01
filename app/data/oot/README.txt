The Legend of Zelda: Ocarina of Time (US 1.2) - native build of the Ocarina-Of-Time-X port (Ship of Harkinian 9.3.1)
original source: https://github.com/Team-Resurgent/Ocarina-Of-Time-X

Controls: A = A, left face button = B, L2 / R2 = Z (target), L1 / R1 = R (shield), Start = pause (save there),
top face button = C-up (Navi), right face button = C-down, right stick = the C buttons, left stick / D-pad = move.
The console's own pads: R = Z (target), L = R (shield), Select held + D-pad = the C buttons.
Remap the buttons on the AGSP Game Tool's Controls tab (it puts a buttons.txt next to the game; delete it for the
built-in layout).
Exit the game: hold Home ~1 second. (Save first: Start, then B.)

oot.o2r was made from your own ROM on your own PC; do not share it. soh.o2r is the port's own.
oothd.dat holds finer textures, made from GhostlyDark's OoT Reloaded pack (https://github.com/GhostlyDark/OoT-Reloaded). It is for your
own use; without the file, or with hdtextures=0, the game has its own textures.
Saves are in the save folder; the game's settings in shipofharkinian.json.

oot.ini:
renderheight=720   lines the picture is drawn with: 720 is the sharpest, 480 is easier on the console
renderwidth=0      how wide it is drawn, 0 = as the picture's shape asks for
widescreen=1       1 = the picture fills a 16:9 screen, with more to see at the sides; 0 = the game's own 4:3 picture
fps=0              pictures a second: 0 = 60 where the console manages it, else 30; or always 60, 30 or 20
hdtextures=1       1 = the finer textures, if oothd.dat is there; 0 = the game's own
audiolatency=60    the sound chip's own buffer, in milliseconds
novsync=0          1 = don't wait for the television (the picture can tear)
Delete a line to get the standard value.
Logs: oot.log (this run), oot.prev.log (the last one).
