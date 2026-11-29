Diddy Kong Racing (native console port)
=======================================
Built from the Diddy-Kong-Racing-X decompilation (Team Resurgent) with a new
OpenGL ES 2.0 / SDL2 platform layer for this console. Works with the USA 1.0 and 1.1 ROMs (the
converter picks the matching build). data/ holds the game's own assets sliced
from your ROM; nothing else of the ROM is needed.

Run "Diddy Kong Racing" from the Native Launcher core. Hold the console Home
button for about a second to leave. Saves go to save/ in this folder.

Controls (by position; the game's A is the bottom face button, B the left one)
  bottom face (Cross / A) ...... A   accelerate, select
  left face (Square / X) ....... B   brake, reverse, back
  right face (Circle / B) ...... Z   fire the weapon
  top face (Triangle / Y) ...... C-up   camera
  L1 / L2 ...................... Z
  R1 / R2 ...................... R   hop, powerslide
  left stick / D-pad ........... steer, menus
  right stick .................. C buttons
  Start ........................ Start
  Select / Back ................ the port's own menu (widescreen (on by default), frame rate,
                                 rumble, controls...). On the console's own pad
                                 the menu is also L + R + Start together.
The menu's Controls page can move any N64 button to any input.

dkr.ini
  renderheight=480   lower it if the game runs slowly (e.g. 360), 0 = full size
joymap.txt: console pad buttons for A, B, L, R, Start and Select.

dkr.log in this folder records the start-up and, every ten seconds, the average
and longest frame time. Send it if something is slow or broken.
