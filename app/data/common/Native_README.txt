Native ports (.arm programs)
Put each game in its own folder under /Games/Native on the SD card (as in this zip).
In RetroArch: Load Content -> Games/Native/<game>/<name>.arm  (the "Native Launcher" core runs it).
Exit a game: hold the console Home button (or PS button on a DualSense) for about 1 second.
Each game writes <name>.err and launch.log next to itself; send those if something fails.
Needs firmware v251 or newer.

Super Mario 64, Star Fox 64: built-in pad layout (see README.txt in the folder), settings in the .ini file.
Super Smash Bros., Smash Remix, Diddy Kong Racing, Banjo-Kazooie, Mario Kart 64, Ocarina of Time, Doom 64: see README.txt in each folder.

Button remapping: a buttons.txt in a game's folder (made by the converter's Controls tab) replaces that game's pad layout; delete it for the built-in one.
