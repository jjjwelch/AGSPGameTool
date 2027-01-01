AGSP Game Tool
==============
Turns YOUR OWN game ROMs into the folders the console's "Native Launcher" runs.
You need your own ROM of every game: the program checks it and makes the game's
data from it on your PC. Only an HD texture pack, if you ask for one, is downloaded.
What it writes is for you only; do not share it.

Games supported (US releases):
  - Super Mario 64 (US, 8 MB, SHA-1 9bef1128717f958171a4afac3ed78ee2bb4e86ce)  - Puppycam 2 build
      original source: https://github.com/sm64-port/sm64-port
  - Super Smash Bros. (US v1.0, 16 MB, SHA-1 e2929e10fccc0aa84e5776227e798abc07cedabf)  - SSB-X port
      original source: https://github.com/Team-Resurgent/SSB-X
  - Smash Remix (the Super Smash Bros. mod, a game of its own)  - recompiled for the console
      original source: https://github.com/JSsixtyfour/smashremix
      (pick the same Super Smash Bros. (US v1.0) ROM again: the mod's patch comes with this program and makes the Smash Remix ROM
       from it in a few seconds. A ready-made Smash Remix ROM works too if it is that exact version, SHA-1 aceb63b18ebcd0ad36bf0470768d897e81f2d6f8.)
  - Diddy Kong Racing (US v1.0 SHA-1 0cb115d8716dbbc2922fda38e533b9fe63bb9670, or v1.1 SHA-1 6d96743d46f8c0cd0edb0ec5600b003c89b93755; 12 MB)
      original source: https://github.com/Team-Resurgent/Diddy-Kong-Racing-X
  - Banjo-Kazooie (US Rev 1, 16 MB, SHA-1 ded6ee166e740ad1bc810fd678a84b48e245ab80)  - Banjo-Kazooie-X / Lighthouse port
      original source: https://github.com/Team-Resurgent/Banjo-Kazooie-X
      (its data is extracted from your ROM by torch.exe, included here; takes a minute or two)
  - Mario Kart 64 (US v1.0, 12 MB, MD5 3a67d9986f54eb282924fca4cd5f6dff)  - Mario Kart 64 X port
      original source: https://github.com/Team-Resurgent/Mario-Kart-64-X
      (its data is taken straight from your ROM; takes a couple of seconds)
  - Legend of Zelda Ocarina of Time (US Rev 2 / 1.2, 32 MB, SHA-1 41b3bdc48d98c48529219919015a1af22f5057c2)  - Ocarina-Of-Time-X / Ship of Harkinian port
      original source: https://github.com/Team-Resurgent/Ocarina-Of-Time-X
      (its data is extracted from your ROM by soh-torch.exe, included here; takes a few minutes)
  - Doom 64 (US v1.0 SHA-1 799a588d73da3fcce8031026a8187da92b91c817, or v1.1 SHA-1 6fb0ce9c75bbe54b6e1ede337652b0221e5f2aad; 8 MB)  - Doom-64-DC-X port
      original source: https://github.com/Team-Resurgent/Doom-64-DC-X
      (its levels, textures and sprites are extracted from your ROM by wadtool.exe, included here; takes about a minute.
       The port's own files (music as Ogg Opus, sound effects, bump maps) come with the program. Tested with v1.1.)
  - Legend of Zelda Majora's Mask (US 1.0 N64, 32 MB, SHA-1 d6133ace5afaa0882cf214cf88daba39e266c078)  - Majoras-X / 2Ship2Harkinian port
      original source: https://github.com/Team-Resurgent/Majoras-X
      (its data is extracted from your ROM by ZAPD.exe, included here; takes about a minute. 2ship.o2r, the port's own
       extras, comes with the program.)
  - Star Fox 64 (US v1.1 / Rev 1, 12 MB, SHA-1 f7475fb11e7e6830f82883412638e8390791ab87)  - Star-Fox-64-X port
      original source: https://github.com/Team-Resurgent/Star-Fox-64-X
      (its data is extracted from your ROM by torch.exe, with a tiny C compiler and an audio encoder, all included here;
       takes a few minutes.)
  - GoldenEye 007 (US, 12 MB, SHA-1 abe01e4aeb033b6c0836819f549c791b26cfde83)  - 007xb port
      original source: https://github.com/Darkone83/007xb
      (its data is taken straight from your ROM; takes a few seconds.)
ROMs may be .z64, .v64 or .n64 byte order; the program fixes the order itself.
A wrong/modified ROM is refused with a message (the SHA-1 must match).

How to use (Windows 10/11, 64-bit)
  1. Unzip this folder anywhere (keep the path short, e.g. C:\AGSPGameTool).
  2. Double-click  Convert.bat
  3. Games tab: pick your Super Mario 64, Banjo-Kazooie, Diddy Kong Racing, Mario Kart 64, Star Fox 64, Legend of Zelda Ocarina of Time,
     Legend of Zelda Majora's Mask, Doom 64, GoldenEye 007 and/or Super Smash Bros. ROM and the output folder (the SD card root, e.g. E:\ ).
     HD textures: tick them for the games you want them in (see below).
     Convert tab: press Convert.  (Controls tab: optional button remapping, see below.)
     Super Mario 64, Diddy Kong Racing, Mario Kart 64 and GoldenEye 007 take a few seconds, Smash a few minutes (about 1 GB of free disk during the run).
  4. Put the SD card in the console. Games appear under  Games\Native\<game>\
     In RetroArch: Load Content -> Games/Native/<game>/<name>.arm
     Exit a game: hold Home ~1 second.   Needs firmware v251 or newer.

Command line (same thing, no window; Smash Remix is  --remix "C:\roms\smash.z64"):
  Convert-CLI.bat --rom "C:\roms\sm64.z64" --rom "C:\roms\smash.z64" --out E:\

HD textures
  On the Games tab each game with a texture pack has an "HD textures" box. Tick it before you convert, and the game's own textures are replaced by
  the pack's wherever the pack has one. No pack is part of this program: they belong to the people who drew them, and what is made of them is for
  your own use. "Pack..." says where the pictures come from:
    - Download it when I convert: the tool fetches the pack from GitHub, Star Fox 64's from n64textures.com. The download is removed once it has been used.
    - I have it, a .zip file: the pack as you downloaded it ("Code > Download ZIP" on its GitHub page, or Star Fox 64's from
      https://www.n64textures.com/downloads/ : UnaidedCoder_STARFOX64.zip).
    - I have it, a ready ...hd.dat file: one that this tool made before, or one from a console test package. Quickest: nothing is made again.
    - I have it, an unpacked folder.

    Game                 Pack (author)                   Download   File next to the game
    Super Mario 64       SM64 Reloaded (GhostlyDark)     1.3 GB     sm64hd.dat     81 MB
    Super Smash Bros.    SSB Reloaded (GhostlyDark)      230 MB     ssbhd.dat      99 MB
    Smash Remix          SSB Reloaded (GhostlyDark)      230 MB     remixhd.dat    86 MB
    Banjo-Kazooie        BK Reloaded (GhostlyDark)       550 MB     bkhd.dat       54 MB   letters, icons, menus, collectables
    Mario Kart 64        MK64 Reloaded (GhostlyDark)     3.4 GB     mk64hd.dat    159 MB
    Ocarina of Time      OoT Reloaded (GhostlyDark)     11.7 GB     oothd.dat     564 MB
    Majora's Mask        MM Reloaded (GhostlyDark)       5.7 GB     mmhd.dat      291 MB
    Star Fox 64          by Razius                       143 MB     sf64hd.dat     52 MB   ships, portraits, letters, displays
    GoldenEye 007        GoldenEye 007 HD (intermissionfb)  2.3 GB  ge007hd.dat    95 MB
    (none for Diddy Kong Racing and Doom 64)

  If the file is in the game's folder on the SD card already (from a console test package, say), it is used as it is and nothing is downloaded.
  The first time takes from a few minutes to half an hour for a game (Ocarina of Time the longest). The result stays in the tool's "hd-textures"
  folder, so converting the game again only copies it; delete that folder to have the room back.
  Without the tick a game is made with its own textures; an ...hd.dat file that is already in its folder stays there, switched off. You can switch them
  on and off in the game's .ini too: hdtextures=1 or 0 (Smash: hdtextures 1 or 0).
  If the HD textures fail (no connection, not enough room), the game itself is finished and works; the log says what was wrong.
  Command line: --hd for all the games that have a pack to download; --hd-pack GAME=PATH for one that you have, e.g. --hd-pack sf64="C:\packs\sf64.zip".
  (GAME: sm64, ssb, remix, bk, mk64, oot, mm, sf64, ge.)

What the games draw at (each game's .ini and README.txt say more)
  1280x720          Super Mario 64, Diddy Kong Racing, Mario Kart 64, Star Fox 64, Super Smash Bros., Doom 64,
                    Ocarina of Time, Majora's Mask, GoldenEye 007
  240 to 720 lines  Smash Remix (240 as it comes; renderheight in remix.ini)
  480x360           Banjo-Kazooie

Super Mario 64 options
  Camera: chosen in the game. Pause and press R (or Z on the console's own pad) for the PUPPYCAM OPTIONS; the first one,
          "Camera", switches between "Free (Puppycam)" (default) and "Stock (original)" and is remembered.
  Resolution: the game draws at the full 1280x720. For a lower one, edit renderheight and renderwidth in sm64.ini next to the
          game (480 and 640 are the fastest). An sm64.ini that is there already is kept as it is.

Mario Kart 64 options
  mk64.ini next to the game: widescreen=0 for the game's own 4:3 picture, fps60=0 for the original's 30 pictures a second
          with one player (split screen is always 30), renderheight=480 if you want it easier on the console.

Doom 64 options
  In the game: Options (sound, movement, display, the Gamepad page's own layout).  doom64.ini next to the game:
          renderheight=480 if you want it easier on the console.  Saves of the version before this one go on.

Ocarina of Time and Majora's Mask options
  oot.ini or mm.ini next to the game: fps=30 for a steady 30 pictures a second instead of 60 wherever they fit, renderheight=480 if you
          want it easier on the console, widescreen=0 for the original's picture.  Saves of the version before this one go on.

GoldenEye 007 options
  ge007.ini next to the game: fps=30 for a steady 30 pictures a second instead of 60 wherever they fit, renderheight=480 if you want it
          easier on the console, widescreen=0 for the game's own 4:3 picture.
  Two to four players on one console, or two to four consoles on one network (Multiplayer -> LAN): make the game with the same version
          of this tool for every one of them. The game's README.txt says how.

Banjo-Kazooie options
  Camera: chosen in the game. While playing, tap Select for the camera menu: "Stock camera" (how it starts) or "Free camera"
          (right stick). The game remembers it, and converting the game again leaves it alone. bk.ini also has
          freelook_invert_x / freelook_invert_y  (1 = the other way round)
          and renderwidth / renderheight (480 x 360 by default, stretched
          to the whole screen; 640 x 480 is sharper but dips below 30 fps in busy places; dynres=1 lets the picture grow
          to that size when the game has time and shrink when it does not).
          The first run also writes shaders.txt next to the game: the graphics programs the game needed that were not on
          its built-in list, so the next start builds them up front instead of stuttering when they first appear.

What gets written
  Games\Native\Doom 64\  Doom 64.arm  doom64.ini  README.txt  data\ (175 files, ~67 MB)
  Games\Native\Legend of Zelda Ocarina of Time\  Legend of Zelda Ocarina of Time.arm  oot.o2r  soh.o2r  oot.ini  README.txt
  Games\Native\Legend of Zelda Majora's Mask\  Legend of Zelda Majora's Mask.arm  mm.o2r  2ship.o2r  mm.ini  README.txt
  Games\Native\Banjo-Kazooie\    Banjo-Kazooie.arm  bk.o2r  lighthouse.o2r  bk.ini  README.txt
  Games\Native\Super Mario 64\    Super Mario 64.arm  sm64.ini  README.txt
  Games\Native\Super Smash Bros\  Super Smash Bros.arm  ssbx.ini  joymap.txt  README.txt  data\ (91 files, ~49 MB)
  Games\Native\Smash Remix\  Smash Remix.arm  remix.z64 (62.5 MB)  remix.ini  README.txt  saves\ (your progress; never touched)
  Games\Native\Mario Kart 64\  Mario Kart 64.arm  mk64.ini  README.txt  dc_data\ (66 files, ~6 MB)
  Games\Native\Diddy Kong Racing\  Diddy Kong Racing.arm  dkr.ini  README.txt  data\ (2 files, ~11 MB)
  Games\Native\GoldenEye 007\  GoldenEye 007.arm  ge007.dat (12 MB)  ge007.ini  README.txt
  Games\Native\README.txt
A buttons.txt appears next to a game only when you remapped it. Existing .ini files (and Smash's joymap.txt) are kept if you already edited them.
An old joymap.txt left by an earlier build of Mario 64, Banjo-Kazooie, Mario Kart 64 or Diddy Kong Racing is removed: those games read buttons.txt now.

How it works
  Diddy Kong Racing: slices the game's data out of the ROM (a second) and picks the build for your ROM version.
  Smash: runs the port's own exporter scripts (Python + numpy + pygfxd) on your ROM -> data\ folder.
  Mario: the game program is shipped with every ROM-derived byte range blanked out (textures, demo
         inputs, sound banks and samples, music sequences). Those ranges are rebuilt from your ROM and
         the result is checked against a known SHA-1 before it is written.
         The program itself (code, level geometry and scripts compiled from the sm64 decompilation) is
         part of the shipped template, as in any decomp-based port.
  GoldenEye 007: the same idea. What the program's tables share with the ROM is left out of the shipped program and put back from yours.
  HD textures: the pack's pictures carry a sum of the texture they replace. They are made as large as is of use on the console, and put in a form
         its graphics chip reads as it is (ETC1, or 16 bits a texel); the game looks the sums up while it runs.
  A portable Python 3.12 runtime (with numpy, pygfxd, Pillow and etcpak) is bundled in the "python" folder; nothing is installed on your PC.

Troubleshooting
  - "not the US release": your dump is another region/revision or modified.
  - Antivirus quarantining python\*.exe: add an exception for this folder.
  - Send the text from the log window if a step fails.

Controls.txt (next to this file) lists every game's built-in layout for each kind of pad.

The window
  Games    your ROMs, the output folder, and for each game whether it gets HD textures.
  Controls full button remapping for every game.  Pick the game and the pad (the console's own pad, a PlayStation 4/5
           pad, an Xbox pad, a Switch Pro pad; the console's own stock joystick has A, B, Menu (left bumper),
           Trigger (right bumper), Start, Select and the stick, and Home leaves the game), click a game button in the list (for the N64 games A, B, Z, L, R, Start, the C buttons,
           the D-pad, Select where the game uses it; Doom 64 is written for an Xbox pad, so its buttons are
           A, B, X, Y, White, Black, Back, Start, the triggers, the stick clicks and the D-pad), then click the pad button that should press it, on the
           controller picture or on the icon row under it.  Click a pad button again to take it off; several pad
           buttons can press the same game button (L2 and R2 both Z, say) but one pad button presses one game button.
           "The N64 stick comes from" chooses the left stick, the right stick, none, or (console pad) the D-pad.
           Every game starts with its own layout shown, so you only change what you want.  Mappings are kept per
           game and per kind of pad.  The Xbox and Switch pictures cover any pad the console knows as a standard
           controller; the PlayStation picture is for PS4 / PS5 pads.
           A few buttons on other pads (the PlayStation stick clicks) have no known number: the first time you click one
           it asks for the number the console reports.
           Reset this pad / Reset game go back to the built-in layouts.  "Save buttons.txt..." writes the file for one
           game so you can drop it into that game's folder on the SD card at any time.  "Show as text..." shows the
           game's layout for all three kinds of pad as plain words (with a Copy button), the same as Controls.txt.
           The Home / PS / Xbox button always leaves the game (hold ~1 s) and cannot be mapped.
           Doom 64: left stick walks and strafes, right stick turns, right trigger fires, A uses, X / White = previous
           weapon, Y / Black = next weapon, Back = automap, left trigger = run.  It is meant for a gamepad: the stock
           console joystick has no second stick to turn with.
           Smash: a custom mapping replaces its built-in extras (jump on the bottom button, the smash flick).
  Convert  the Convert button and the log.  "Use my custom button mapping" writes buttons.txt for the games you
           changed (command line: --custom-buttons).  Games you did not change get no buttons.txt.
  Dark mode (top right) switches the window between light and dark; the choice is remembered.
  Settings are kept in  .agsp_game_tool.json  in your user folder (settings from the tool's old name are picked up).
  Window icon: to use your own, replace  app\data\icon.ico  (and icon.png).

buttons.txt (for editing by hand)
  Three sections: [console] (the console's own pad: j0..j63 and the hat hu hd hl hr), [ps4] (a PlayStation 4/5 pad:
  j-numbers, plus lt rt and the stick words) and [pad] (Xbox, Switch Pro and other standard pads: a b x y back start
  ls rs lb rb lt rt du dd dl dr and the stick words lsu lsd lsl lsr rsu rsd rsl rsr).  A line  name = source source
  puts those buttons on the game button (N64 games: a b z l r start cu cd cl cr du dd dl dr sel; Doom 64: a b x y white black back start lt rt ls rs du dd dl dr); "j7+hu" means both held;
  none = nothing.  stick = left | right | none  (console: hat | none).  Doom 64 also has stick2 (its turning stick) = right | left | none.  Delete the file for the built-in layout.
