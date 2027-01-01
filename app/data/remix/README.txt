Smash Remix (native port of the Super Smash Bros. mod) - runs from Games/Native/Smash Remix. Hold Home ~1 s to quit.
"LOADING" shows for a moment while the game starts.

Controls (by position; DualSense names): Square = Attack, Circle = Special, Cross = Jump in a match / A (confirm) in menus,
Triangle or right stick = Smash Attack, L2/R2 = Shield (Z), R1 = Grab (R), L1 = L, D-pad = Taunt in a match, Options = Start.
In menus the right stick is the C buttons (costumes) and the D-pad picks character variants.
Push the stick to its edge to run, part of the way to walk.
Console pad: A = Attack, B = Special, Menu = Shield, Trigger = Grab, Select = L; jump with the stick up.
To change any of this use the Controls tab of the AGSP Game Tool (it writes buttons.txt next to the game).

Files: Smash Remix.arm, remix.z64 (the mod's ROM, made on your PC from your own ROM), remix.ini, saves (your progress: keep it).

remixhd.dat holds finer textures, made from GhostlyDark's SSB Reloaded pack (https://github.com/GhostlyDark/SSB-Reloaded), which has Remix's own stages and portraits too.
It is for your own use; without the file, or with hdtextures=0, the game has its own textures.

remix.ini, one per line:
  renderheight=240 lines the picture is drawn with: 240, 480 or 720. More is sharper, and more work for the console
  renderwidth=320  how wide it is drawn (320 with 240, 640 with 480); 0: as wide as it is shown, the sharpest
  stretch=0        1: the picture fills the whole television, 0: the N64's shape, with black at the sides
  border=1         0: without the black edge the game leaves around its picture
  hdtextures=1     the finer textures, if remixhd.dat is there; 0: the game's own
  perf=1           the processor stays at full speed while the game runs
  frameskip=2      pictures are left out when the console can't keep up, so the game keeps its speed; 0: it slows down instead
  runhelp=1        0: the game's own, stricter timing for starting a run
  audiolat=60      sound card buffer in ms; more if the sound crackles
  holdscreen=1     0: do not keep the screen on between quitting and RetroArch
The log is remix.log (the previous run's is remix.prev.log); send it with any bug report.
