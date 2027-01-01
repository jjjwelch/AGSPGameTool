# AGSP Game Tool - project notes

Windows tool that converts the user's own ROMs into data for native ARM ports on the RK3036 console.
Not in git (rebuild/restore as needed): `python/` (embedded Python 3.12 + numpy), `app/data/doom64/static`
(game data), any ROM or ROM-derived files.

Ports and sources (forks under github.com/jjjwelch, console code on branch agsp-arm-port): sm64-port-agsp, Banjo-Kazooie-X-AGSP,
Diddy-Kong-Racing-X-AGSP, Star-Fox-64-X-AGSP, SSB-X-AGSP, smashremix-agsp, Mario-Kart-64-X-AGSP,
Doom-64-DC-X-AGSP. Ocarina-Of-Time-X-AGSP (tools/arm/build_arm.py; oot.ini and README.txt are its arm/package).
Majoras-X-AGSP: the same way (MM_SDL=... tools/arm/build_arm.py).
README.md is for the repository's page, README.txt goes into the release zip.

build-tools/sf64-torch: scripts and patched Torch source used to build the Windows torch.exe with zig.
Star Fox 64 console build needs SDL built with KMSDRM (static) and linking libmali.so.1 (see tools/arm/build.py).

Smash Remix: app/remix_conv.py; the build comes from jjjwelch/smashremix-agsp (branch agsp-arm-port), whose recompiled code only fits the
ROM with SHA-1 aceb63b18ebcd0ad36bf0470768d897e81f2d6f8. If the mod is rebuilt, remake app/data/remix/remix.patch with build-tools/remix-patch/make.py.
Release zip: this repo without .git, build-tools, NOTES.md and the .whl, plus python/ and app/data/doom64/static from the previous zip.

build-tools/loading: the console's own "LOADING..." picture (logo.bmp, taken from the firmware's resource block) and
make_picture.py, which turns it into loading_picture.h for the ports' own start-up code. In the tool so far: Super Mario 64,
Banjo-Kazooie, Smash Remix.

Diddy Kong Racing: app/data/dkr/dkr_v77.arm (US 1.0) and dkr_v80.arm (US 1.1) are build/arm of jjjwelch/Diddy-Kong-Racing-X-AGSP, branch agsp-arm-port
(tools/arm/build.py); dkr.ini and README.txt are its tools/arm/package. That repo's tools/arm/build_sdl.sh builds the static SDL2 all the ports are linked with.

Release zip from the previous one: build-tools/release.py PREVIOUS.zip NEW.zip (its head says how to add packages to the zip's Python)

Mario Kart 64: app/data/mk64/mk64.template is the console program and its data files without anything of the ROM's, mk64.recipe says where in the ROM
that is, app/mk64_conv.py puts it back (checked by SHA-1). All three come from Mario-Kart-64-X-AGSP: tools/arm/make_recipe.py ROM OUT, tools/arm/mk64_conv.py.
The program that was here before had data of the ROM compiled in; it was taken out on 2026-12-29, of the history too (every commit after it has a new
number: make a fresh clone, don't push from an old one). Before any program goes into app/data, look for the ROM's bytes in it (make_recipe.py does).

Doom 64: app/data/doom64/Doom 64.arm is build/arm/doom64.arm of Doom-64-DC-X-AGSP (tools/arm/build.py), doom64.ini and README.txt are its
tools/arm/package. It uses the same data folder as the port before it, less the bump maps (doom64_conv.py and release.py leave them out).

GoldenEye 007: app/data/ge/ge007.template is the console program without what its tables share with the ROM (122 KB), ge007.recipe says where in the ROM that is, app/ge_conv.py
puts it back (checked by SHA-1) and packs the ROM into ge007.dat. From 007GE-AGSP: tools/arm/make_recipe.py ROM build-arm/ge007.arm (stripped) OUT, tools/arm/ge_conv.py;
ge007.ini and README.txt are its arm/package. The console reads only the ROM in ge007.dat, so the Xbox port's other archive entries are left out. LAN: consoles only see each
other with the same ge007.dat. Its HD file is version 1 (hd_ge.py, its own tools/arm/hd_ge.py; reads through hdpack.py).

HD textures: app/hdpacks.py (where each pack comes from, the download, what is kept in hd-textures/) and app/data/hd. hdpack.py there is the same file as tools/arm/hdpack.py in the
ports' repositories, hd_ssb.py and hd_hook.py are SSB-X-AGSP's, hd_rooms.txt is Ocarina-Of-Time-X-AGSP's. What the programs read them with is tex_hd.c, the same in all the
ports. When hdpack.py or a game's options (PACKS) change what is made, count RULES in hdpacks.py up. Never commit a pack or a *hd.dat.
Testing on Linux: the release's own python.exe runs under Wine 9 (64-bit) with numpy 1.26 in the place of 2.x and shutil's CopyFile2 off; tcc.exe (Star Fox 64) needs 32-bit Wine.
