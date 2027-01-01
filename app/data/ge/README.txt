GoldenEye 007 (US) - native build of the 007xb port
original source: https://github.com/Darkone83/007xb

Controls with a two-stick pad (watch menu: "1.5 Two sticks"):
left stick = move, right stick = look, L2 / R2 = fire, L1 / R1 = aim, left face button = use / reload,
top or bottom face button = next weapon, right face button = previous weapon, left stick click (held) = crouch,
D-pad up / down while aiming = a scope's zoom, left + top face button = set off remote mines, Start = the watch / pause.
The N64's own control styles (1.1 Honey to 2.4 Goodhead) are in the watch menu too; the right stick is the C buttons there.
The console's own pad has one stick and plays with 1.1 Honey: stick = walk and turn; Select held + stick = look up / down, step aside.
Remap the buttons on the AGSP Game Tool's Controls tab (it puts a buttons.txt next to the game; delete it for the
built-in layout).
Exit the game: hold Home ~1 second.

Multiplayer: 2 to 4 pads on one console (split screen), or 2 to 4 consoles on one network, one player on each.
LAN: every console needs this same build, a pad, and a network connection (Wi-Fi, or a USB network adapter) to the same router or
switch. Multiplayer -> LAN -> one HOSTs, the others JOIN; everybody chooses READY, then the host presses Start.
If a network doesn't let the consoles find each other, put lanfind=ADDRESS in ge007.ini on each (the address of the other console:
it is shown on the LAN page).

ge007.dat was made from your own ROM on your own PC; do not share it.
ge007hd.dat holds finer textures, made from the GoldenEye 007 HD pack by intermissionfb, GhostlyDark and dickalan
(https://github.com/GhostlyDark/GoldenEye-007-HD). It is for your own use; without the file, or with hdtextures=0, the game has its
own textures.
Your progress is in ge007.eep.

ge007.ini:
renderheight=720   lines the picture is drawn with: 720 is the sharpest, 480 is easier on the console
renderwidth=0      how wide it is drawn, 0 = as the picture's shape asks for
widescreen=1       1 = the picture fills a 16:9 screen, with more to see at the sides; 0 = the game's own 4:3 picture
fps=0              pictures a second: 0 = 60 where the console manages it, else 30; or always 60, 30 or 20
hdtextures=1       1 = the finer textures, if ge007hd.dat is there; 0 = the game's own
audiolatency=60    the sound chip's own buffer, in milliseconds
novsync=0          1 = don't wait for the television (the picture can tear)
Delete a line to get the standard value.
Logs: ge007.log (this run), ge007.prev.log (the last one).
