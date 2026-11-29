Super Smash Bros. (SSB-X native port) - extract at the ROOT of the SD card. Hold Home ~1 s to quit.

Controls (by position; DualSense names): Square = Attack, Circle = Special, Cross = Jump in a match / A (confirm) in menus,
Triangle or right stick = Smash Attack, L1/R1 = Shield, L2/R2 = Grab, D-pad = Taunt (and costume in character select), Options = Start.
Console pad: A = Attack, B = Special, bumpers = Shield / Grab.

ssbx.ini: "depth16 rgb565" (the picture is drawn at 640x480 and stretched over the whole screen). Add "keep43" to keep the 4:3 shape with side bars,
"nopace" to switch the game-speed clock off, or "crop=N" to zoom in (N = pixels cut from each side of the 640 wide picture, default 0).
The GPU is clocked up from 304 to 400 MHz while the game runs and put back when you leave (add "noboost" to ssbx.ini to switch that off).


joymap.txt: the console's own pad as a raw joystick. Five button numbers, in this order: A (Attack), B (Special), L (Shield), R (Grab), Start.
Default "1 3 17 0 6". Edit the numbers to remap; delete the file to use the defaults. It is kept if you convert again.
