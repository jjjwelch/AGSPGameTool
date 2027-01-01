# AGSP Game Tool

A Windows program that turns **your own game ROMs** into native game folders for the AGSP, an RK3036 retro console (two Cortex-A7 cores at 1.2 GHz, Mali-400 graphics, 32-bit ARM Linux). The games run as programs of their own from the console's Native Launcher, not in an emulator.

You need your own ROM of every game. The tool checks it, reads what it needs from it on your PC, and writes the finished folder to your SD card.

## The games

| Game | ROM it needs | On the console | Source |
| --- | --- | --- | --- |
| Super Mario 64 | US | 1280x720 in 16:9, free or stock camera | [sm64-port-agsp](https://github.com/jjjwelch/sm64-port-agsp) |
| Banjo-Kazooie | US Rev 1 | 480x360, free or stock camera, moves on L1 and R1 | [Banjo-Kazooie-X-AGSP](https://github.com/jjjwelch/Banjo-Kazooie-X-AGSP) |
| Diddy Kong Racing | US v1.0 or v1.1 | 1280x720, widescreen, up to four players | [Diddy-Kong-Racing-X-AGSP](https://github.com/jjjwelch/Diddy-Kong-Racing-X-AGSP) |
| Star Fox 64 | US v1.1 | 1280x720, widescreen, 60 fps mode | [Star-Fox-64-X-AGSP](https://github.com/jjjwelch/Star-Fox-64-X-AGSP) |
| Super Smash Bros. | US v1.0 | 1280x720, close to 60 fps | [SSB-X-AGSP](https://github.com/jjjwelch/SSB-X-AGSP) |
| Smash Remix (the mod) | Super Smash Bros. US v1.0 | 240 to 720 lines, always at full game speed | [smashremix-agsp](https://github.com/jjjwelch/smashremix-agsp) |
| Mario Kart 64 | US v1.0 | 1280x720 in 16:9, 60 fps with one player, up to four players | [Mario-Kart-64-X-AGSP](https://github.com/jjjwelch/Mario-Kart-64-X-AGSP) |
| Zelda: Ocarina of Time | US Rev 2 (1.2) | 1280x720 in 16:9, 60 or 30 fps | [Ocarina-Of-Time-X-AGSP](https://github.com/jjjwelch/Ocarina-Of-Time-X-AGSP) |
| Zelda: Majora's Mask | US 1.0 | 1280x720 in 16:9, 60 or 30 fps | [Majoras-X-AGSP](https://github.com/jjjwelch/Majoras-X-AGSP) |
| GoldenEye 007 | US | 1280x720 in 16:9, 60 or 30 fps, two-stick controls, split screen, LAN matches | [007GE-AGSP](https://github.com/jjjwelch/007GE-AGSP) |
| Doom 64 | US v1.0 or v1.1 | 1280x720 in 16:9, 60 fps, with the extra Knee-Deep in the Dead episode; needs a gamepad | [Doom-64-DC-X-AGSP](https://github.com/jjjwelch/Doom-64-DC-X-AGSP) |

The checksums of the ROMs are in [README.txt](README.txt).

## Using it

1. Unzip the release somewhere with a short path, and start `Convert.bat` (Windows 10 or 11, 64-bit).
2. **Games**: pick your ROMs and the SD card, and tick **HD textures** for the games you want them in.
3. **Controls** (optional): move any button of any game, for PlayStation, Xbox, Switch Pro and the console's own pads. The layout goes into a `buttons.txt` next to the game.
4. **Convert**: press the button and wait. Most games take seconds to a few minutes.
5. In the console, start the game from `Games/Native/`. Hold **Home** for about a second to leave it.

There is a command line too: `Convert-CLI.bat --rom GAME.z64 --out E:\`. [README.txt](README.txt) is the full manual, and [Controls.txt](Controls.txt) lists every game's buttons.

## HD textures

Nine of the games can have their textures replaced by those of a texture pack made for emulators. No pack is included: the tool downloads it from its author's page when you convert, or uses a zip or folder you already have, and makes a file of it that the console's graphics chip reads directly. The packs belong to the people who drew them; the result is for your own use.

| Game | Pack |
| --- | --- |
| Super Mario 64 | [SM64 Reloaded](https://github.com/GhostlyDark/SM64-Reloaded) |
| Super Smash Bros., Smash Remix | [SSB Reloaded](https://github.com/GhostlyDark/SSB-Reloaded) |
| Banjo-Kazooie | [BK Reloaded](https://github.com/GhostlyDark/BK-Reloaded) (letters, icons, menus, collectables) |
| Mario Kart 64 | [MK64 Reloaded](https://github.com/GhostlyDark/MK64-Reloaded) |
| Ocarina of Time | [OoT Reloaded](https://github.com/GhostlyDark/OoT-Reloaded) (an 11.7 GB download) |
| Majora's Mask | [MM Reloaded](https://github.com/GhostlyDark/MM-Reloaded) (5.7 GB) |
| Star Fox 64 | [the pack by Razius](https://www.n64textures.com/downloads/) (ships, portraits, letters, displays) |
| GoldenEye 007 | [GoldenEye 007 HD](https://github.com/GhostlyDark/GoldenEye-007-HD) by intermissionfb (2.3 GB) |

## This repository

* `app`: the tool (Python), and in `app/data` each game's console program, settings and README
* `build-tools`: what the console programs, the extractors and the release zip are made with
* [NOTES.md](NOTES.md): notes for working on it

A clone doesn't run by itself: the Python runtime and some of Doom 64's files are only in the release zip.
