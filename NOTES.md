# AGSP Game Tool - project notes

Windows tool that converts the user's own ROMs into data for native ARM ports on the RK3036 console.
Not in git (rebuild/restore as needed): `python/` (embedded Python 3.12 + numpy), `app/data/doom64/static`
(game data), any ROM or ROM-derived files.

Ports and sources (forks under github.com/jjjwelch): Star-Fox-64-X-AGSP (branch agsp-arm-port; ARM backend in
Platform/arm, build via tools/arm/build.py), plus BK, OoT, DKR, Majora's, Doom 64, MK64, SSB, sm64-port forks.

build-tools/sf64-torch: scripts and patched Torch source used to build the Windows torch.exe with zig.
Star Fox 64 console build needs SDL built with KMSDRM (static) and linking libmali.so.1 (see tools/arm/build.py).
