Banjo-Kazooie (console port of Banjo-Kazooie-X / Lighthouse)
Run "Banjo-Kazooie" from the Native Launcher core. Hold the console Home button (PS button on a DualSense) for about a second to leave.
Game data (bk.o2r) was made from your own USA Rev1 ROM; saves go in this folder.

Built-in controls (a buttons.txt next to the game, made by the AGSP Game Tool's Controls tab, replaces them; delete it to come back to these)
Banjo's A is the bottom face button and B the left one on a standard pad.

  Xbox, Switch Pro and other standard pads
    moves (N64 stick)  left stick
    A                  A  [jump]
    B                  X  [attack]
    Z                  LT (trigger) or RT (trigger)  [crouch]
    L                  (nothing)
    R                  Right stick click  [camera behind Banjo]
    Start              Menu  [pause]
    C-Up               Y or Right stick up
    C-Down             B or Right stick down
    C-Left             Right stick left
    C-Right            Right stick right
    D-Pad Up           D-pad up
    D-Pad Down         D-pad down
    D-Pad Left         D-pad left
    D-Pad Right        D-pad right
    Select (extra)     View  [tap: camera menu]
    Talon Trot (extra) LB  [for as long as it is held]
    Beak Barge (extra) RB  [R while flying or swimming]

  PlayStation 4 / 5 pad
    moves (N64 stick)  left stick
    A                  Cross  [jump]
    B                  Square  [attack]
    Z                  L2 (trigger) or R2 (trigger)  [crouch]
    L                  (nothing)
    R                  Right stick click  [camera behind Banjo]
    Start              Options  [pause]
    C-Up               Triangle or Right stick up
    C-Down             Circle or Right stick down
    C-Left             Right stick left
    C-Right            Right stick right
    D-Pad Up           D-pad up
    D-Pad Down         D-pad down
    D-Pad Left         D-pad left
    D-Pad Right        D-pad right
    Select (extra)     Share / Create  [tap: camera menu]
    Talon Trot (extra) L1  [for as long as it is held]
    Beak Barge (extra) R1  [R while flying or swimming]

  The console's own pad
    moves (N64 stick)  the stick
    A                  A button  [jump]
    B                  B (top of stick)  [attack]
    Z                  Trigger (R bumper)  [crouch]
    L                  (nothing)
    R                  Menu (L bumper)  [camera behind Banjo]
    Start              Start  [pause]
    C-Up               Stick up + Select
    C-Down             Stick down + Select
    C-Left             Stick left + Select
    C-Right            Stick right + Select
    D-Pad Up           Stick up
    D-Pad Down         Stick down
    D-Pad Left         Stick left
    D-Pad Right        Stick right
    Select (extra)     (nothing)  [tap: camera menu]
    Talon Trot (extra) (nothing)  [for as long as it is held]
    Beak Barge (extra) (nothing)  [R while flying or swimming]

On pads with a right stick, that stick presses the C buttons too.

Move buttons (once Banjo has learned the move)
  L1 / LB   Talon Trot: from standing or running, no crouch needed. It lasts as long as you hold it, through jumps too.
  R1 / RB   Beak Barge: hold it for the long one, tap it for the short one. It works out of the Talon Trot as well.
            While flying or swimming, and until the move is learned, it is the N64's R (tight turns, camera behind Banjo).
  The old ways (crouch + C-Left, crouch + B) work as before. The Controls tab of the tool can put both on other buttons.

Camera menu
  Tap Select (Back / View / Share / Create, or Select on the console's own pad) while playing: the game stops, and you pick FREE CAMERA or
  STOCK CAMERA with the stick and A. The choice is kept for the next time (freelook= in bk.ini).
  Free camera: the right stick turns the camera around Banjo; Select + the D-pad does too, and on the console's own pad Select + its stick.
  The C buttons that are real buttons work as before (look around, zoom). While Banjo crouches the right stick is the C buttons
  again, for eggs, Wonderwing and the Talon Trot.
  Stock camera: the game's own, with the right stick as the C buttons.

Leaving the game
  The screen stays on (black) until RetroArch is back. exit.log says how that went: send it along if the screen stays dark.

HD textures
  bkhd.dat holds finer pictures for the letters, the icons, the pause menu and the things you collect, made from GhostlyDark's BK Reloaded pack
  (https://github.com/GhostlyDark/BK-Reloaded; the worlds aren't in the pack yet). It is for your own use; without the file, or with hdtextures=0, the
  game has its own.

bk.ini
  freelook                     the camera: 1 free, 0 the game's own (the camera menu changes it).
  hdtextures=1                 the finer pictures, if bkhd.dat is there; 0 = the game's own.
  native=1                     draws with the console's own code; 0 = the old way (slower), to compare if something looks wrong.
  renderwidth / renderheight   the size the game is drawn at (480 x 360 by default, stretched to the whole screen). 640 x 480 is
                               sharper but drops below 30 fps in busy places.
  dynres=1                     the picture starts at renderwidth x renderheight and shrinks (down to dynmin wide) only while
                               frames run late, then grows back when the game has time again.
  warmarchive=1                reads the game's data files once in the background at start, so a map change does not wait on the
                               storage (uses about 25 MB of the console's memory for the cache; 0 turns it off).
  audiolatency                 raise it if the sound crackles.
  log=1                        writes bk.log (the speed every 10 seconds and any errors); the last run is kept as bk.prev.log.
  The other lines are speed experiments: leave them as they are unless asked.
shaders.txt, nshaders.txt (made by the game)  graphics programs the game needed that were not built at start; the next start builds them up front.
