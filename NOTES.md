# AGSP Game Tool - project notes

Windows tool that converts the user's own ROMs into data for native ARM ports on the RK3036 console.
Not in git (rebuild/restore as needed): `python/` (embedded Python 3.12 + numpy), `app/data/doom64/static`
(game data), any ROM or ROM-derived files.

Ports and sources (forks under github.com/jjjwelch): Star-Fox-64-X-AGSP (branch agsp-arm-port; ARM backend in
Platform/arm, build via tools/arm/build.py), plus BK, OoT, DKR, Majora's, Doom 64, MK64, SSB, sm64-port forks.

build-tools/sf64-torch: scripts and patched Torch source used to build the Windows torch.exe with zig.
Star Fox 64 console build needs SDL built with KMSDRM (static) and linking libmali.so.1 (see tools/arm/build.py).

Smash Remix: app/remix_conv.py; the build comes from jjjwelch/smashremix-agsp (branch agsp-arm-port), whose recompiled code only fits the
ROM with SHA-1 aceb63b18ebcd0ad36bf0470768d897e81f2d6f8. If the mod is rebuilt, remake app/data/remix/remix.patch with build-tools/remix-patch/make.py.
Release zip: this repo without .git, build-tools, NOTES.md and the .whl, plus python/ and app/data/doom64/static from the previous zip.
