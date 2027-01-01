#!/usr/bin/env python3
"""AGSP Game Tool.
Turns your own Super Mario 64 (US) and Super Smash Bros. (US) ROMs into the game folders the
console's Native launcher runs.  No ROM or game asset is included with this program.

  GUI:  double-click  Convert.bat            (or: python convert.py)
  CLI:  python convert.py --rom sm64.z64 --rom smash.z64 --out D:\\
"""
import os, sys, shutil, argparse, traceback, threading, time, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, 'data')
import webbrowser
import sm64_conv, ssbx_conv, dkr_conv, bk_conv, mk64_conv, oot_conv, doom64_conv, mm_conv, sf64_conv, remix_conv, ge_conv, hdpacks

LINKS = {
    'sm64': 'https://github.com/sm64-port/sm64-port',
    'ssb':  'https://github.com/Team-Resurgent/SSB-X',
    'remix': 'https://github.com/JSsixtyfour/smashremix',
    'dkr':  'https://github.com/Team-Resurgent/Diddy-Kong-Racing-X',
    'bk':   'https://github.com/Team-Resurgent/Banjo-Kazooie-X',
    'mk64': 'https://github.com/Team-Resurgent/Mario-Kart-64-X',
    'oot':  'https://github.com/Team-Resurgent/Ocarina-Of-Time-X',
    'doom64': 'https://github.com/Team-Resurgent/Doom-64-DC-X',
    'mm':   'https://github.com/Team-Resurgent/Majoras-X',
    'sf64': 'https://github.com/Team-Resurgent/Star-Fox-64-X',
    'ge':   'https://github.com/Darkone83/007xb',
}

GAMES = {
    'sm64': ('Super Mario 64', 8*1024*1024),
    'ssb':  ('Super Smash Bros', 16*1024*1024),
    'remix': ('Smash Remix', remix_conv.REMIX_SIZE),          # (made from the Super Smash Bros. ROM, or that ROM itself)
    'dkr':  ('Diddy Kong Racing', 12*1024*1024),
    'bk':   ('Banjo-Kazooie', 16*1024*1024),
    'mk64': ('Mario Kart 64', 12*1024*1024),
    'oot':  ('Legend of Zelda Ocarina of Time', 32*1024*1024),
    'doom64': ('Doom 64', 8*1024*1024),
    'mm':   ("Legend of Zelda Majora's Mask", 32*1024*1024),
    'sf64': ('Star Fox 64', 12*1024*1024),
    'ge':   ('GoldenEye 007', 12*1024*1024),
}
# the games the Controls tab can remap (Star Fox 64 has its own fixed layout so far)
CONTROLS_GAMES = list(GAMES)

def identify(path):
    n = os.path.getsize(path)
    if n == GAMES['bk'][1]:                      # Smash and Banjo-Kazooie are both 16 MB: the header's title tells them apart
        t = bk_conv.title(path).upper()
        return 'bk' if 'BANJO' in t else 'ssb'
    if n == GAMES['dkr'][1]:                     # Diddy Kong Racing, Mario Kart 64, Star Fox 64 and GoldenEye 007 are all 12 MB: same trick
        t = mk64_conv.title(path).upper().replace(' ', '')
        return 'mk64' if 'MARIOKART' in t else 'sf64' if 'STARFOX' in t else 'ge' if 'GOLDENEYE' in t else 'dkr'
    if n == GAMES['sm64'][1]:                    # Super Mario 64 and Doom 64 are both 8 MB: the header's title again
        return 'doom64' if doom64_conv.title(path).upper().startswith('DOOM') else 'sm64'
    if n == GAMES['oot'][1]:                     # Ocarina of Time and Majora's Mask are both 32 MB: the header's title again
        return 'mm' if 'MAJORA' in mm_conv.title(path).upper() else 'oot'
    for k, (_, size) in GAMES.items():
        if n == size: return k
    return None

def set_config_key(path, key, value):
    lines = open(path).read().splitlines() if os.path.exists(path) else []
    out = []; done = False
    for l in lines:
        if l.split(None, 1)[:1] == [key]:
            if not done: out.append("%s %s" % (key, value)); done = True
        else: out.append(l)
    if not done: out.append("%s %s" % (key, value))
    open(path, 'w', newline='\n').write("\n".join(out) + "\n")

def convert_one(kind, rom, out_root, log, cancel=None, opts=None):
    opts = opts or {}
    name = GAMES[kind][0]
    dest = os.path.join(out_root, 'Games', 'Native', name)
    os.makedirs(dest, exist_ok=True)
    log("== %s ==" % name)
    t0 = time.time()
    if kind == 'sm64':
        d = os.path.join(DATA, 'sm64')
        # the earlier builds' files: the game writes no logs any more
        for stale in ('sm64.arm', 'joymap.txt', 'sm64.log', 'sm64.prev.log', 'exit.log', 'nshaders.txt', 'shaders.txt'):
            if os.path.exists(os.path.join(dest, stale)): os.remove(os.path.join(dest, stale))
        sm64_conv.build(rom, d, os.path.join(dest, 'Super Mario 64.arm'), log)
        for f in ('sm64.ini', 'README.txt'):
            if f == 'README.txt' or not os.path.exists(os.path.join(dest, f)):     # keep the user's own edits to the ini
                shutil.copy2(os.path.join(d, f), os.path.join(dest, f))
    elif kind == 'remix':
        remix_conv.build(rom, os.path.join(DATA, 'remix'), dest, log)
    elif kind == 'dkr':
        dkr_conv.build(rom, os.path.join(DATA, 'dkr'), dest, log)
    elif kind == 'mk64':
        mk64_conv.build(rom, os.path.join(DATA, 'mk64'), dest, log, cancel=cancel)
    elif kind == 'doom64':
        doom64_conv.build(rom, os.path.join(DATA, 'doom64'), dest, log, cancel=cancel)
    elif kind == 'mm':
        mm_conv.build(rom, os.path.join(DATA, 'mm'), dest, log, cancel=cancel)
    elif kind == 'sf64':
        sf64_conv.build(rom, os.path.join(DATA, 'sf64'), dest, log, cancel=cancel)
    elif kind == 'ge':
        ge_conv.build(rom, os.path.join(DATA, 'ge'), dest, log, cancel=cancel)
    elif kind == 'oot':
        oot_conv.build(rom, os.path.join(DATA, 'oot'), dest, log, cancel=cancel)
    elif kind == 'bk':
        bk_conv.build(rom, os.path.join(DATA, 'bk'), dest, log)
    else:
        work = os.path.join(out_root, '_work')
        os.makedirs(work, exist_ok=True)
        try:
            ssbx_conv.build(rom, os.path.join(DATA, 'ssbx'), dest, work, log=log, cancel=cancel)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        jm = os.path.join(dest, 'joymap.txt')                     # the earlier builds' pad file: buttons.txt replaces it
        if os.path.exists(jm): os.remove(jm)
    shutil.copy2(os.path.join(DATA, 'common', 'Native_README.txt'), os.path.join(out_root, 'Games', 'Native', 'README.txt'))
    log("  done in %.0f s -> %s" % (time.time()-t0, dest))


# ---- settings (theme, folders, custom pad mappings) and joymap.txt ---------------------------------------------------
SETTINGS = os.path.join(os.path.expanduser('~'), '.agsp_game_tool.json')
_OLD_SETTINGS = os.path.join(os.path.expanduser('~'), '.console_native_converter.json')       # the tool's old name
BUTTONS_DIR = {'sm64': 'sm64', 'ssb': 'ssbx', 'remix': 'remix', 'dkr': 'dkr', 'bk': 'bk', 'mk64': 'mk64', 'oot': 'oot', 'doom64': 'doom64', 'mm': 'mm', 'ge': 'ge'}

def load_settings():
    for path in (SETTINGS, _OLD_SETTINGS):
        try:
            with open(path, encoding='utf-8') as f: return json.load(f)
        except Exception: pass
    return {}

def save_settings(d):
    try:
        with open(SETTINGS, 'w', encoding='utf-8') as f: json.dump(d, f, indent=1)
    except Exception: pass

def write_buttons(path, kind, sections):
    """buttons.txt for a game (sections: controls.effective(...))"""
    import controls
    with open(path, 'w', newline='\n') as f: f.write(controls.buttons_text(kind, sections))

def run_jobs(jobs, out_root, log, cancel=None, opts=None):
    ok = True
    for kind, rom in jobs:
        try:
            convert_one(kind, rom, out_root, log, cancel, opts)
            import controls
            saved = (opts or {}).get('pads', {}).get(kind)
            bpath = os.path.join(out_root, 'Games', 'Native', GAMES[kind][0], 'buttons.txt')
            if saved and controls.is_custom(kind, saved):
                write_buttons(bpath, kind, controls.effective(kind, saved))
                log("  custom button mapping written: buttons.txt")
            elif (opts or {}).get('pads') is not None and os.path.exists(bpath):
                os.remove(bpath)                      # (our own earlier output) back to the built-in layout
            hd = (opts or {}).get('hd')               # {game: '' (the pack's own page) or where the user has it}; None: not asked
            if hd is not None and kind in hdpacks.PACKS:
                dest = os.path.join(out_root, 'Games', 'Native', GAMES[kind][0])
                if kind in hd:
                    try: hdpacks.install(kind, hd[kind], rom, dest, log, cancel)
                    except Exception as e:
                        hdpacks.leave_out(kind, dest, lambda m: None)
                        raise RuntimeError("the HD textures (the game itself is done, and works with its own textures): %s" % e)
                else: hdpacks.leave_out(kind, dest, log)
        except Exception as e:
            ok = False
            log("  FAILED: %s" % e)
            if os.environ.get('CONVERTER_DEBUG'): log(traceback.format_exc())
    if ok and (opts or {}).get('hd'): hdpacks.tidy(log)
    log("All finished." if ok else "Finished with errors.")
    return ok

def cli(argv):
    ap = argparse.ArgumentParser(description="Convert your own ROMs into console Native-launcher game folders (AGSP Game Tool).")
    ap.add_argument('--rom', action='append', default=[], help="a ROM file (SM64 US or Doom 64 8 MB, DKR, Mario Kart 64, Star Fox 64 or GoldenEye 007 US 12 MB, SSB64 or Banjo-Kazooie US 16 MB; game is detected automatically); repeat for each game")
    ap.add_argument('--sm64'); ap.add_argument('--ssb'); ap.add_argument('--dkr'); ap.add_argument('--bk'); ap.add_argument('--mk64'); ap.add_argument('--oot'); ap.add_argument('--doom64'); ap.add_argument('--mm'); ap.add_argument('--sf64'); ap.add_argument('--ge')
    ap.add_argument('--remix', help="Smash Remix: your Super Smash Bros. (US) ROM, or the Smash Remix ROM")
    ap.add_argument('--custom-buttons', '--custom-joymap', dest='custom_buttons', action='store_true', help="write the button mappings saved by the Controls tab (buttons.txt) into the converted games")
    ap.add_argument('--camera', choices=['free', 'stock'], help="ignored (Super Mario 64's camera is chosen in its pause menu)")
    ap.add_argument('--bk-camera', dest='bk_camera', choices=['free', 'stock'], help="ignored (Banjo-Kazooie's camera is chosen in the game: tap Select)")
    ap.add_argument('--hd', action='store_true', help="HD textures in the games that there is a texture pack for: it is downloaded from its author's page (see --hd-pack)")
    ap.add_argument('--hd-pack', action='append', default=[], metavar='GAME=PATH', help="HD textures in this game, from a pack that you have (a zip file, a folder, or a *hd.dat file that is ready); GAME: " + ", ".join(hdpacks.PACKS))
    ap.add_argument('--out', required=True, help="output folder, e.g. the SD card root (creates Games/Native/...)")
    a = ap.parse_args(argv)
    jobs = []
    if a.sm64: jobs.append(('sm64', a.sm64))
    if a.ssb: jobs.append(('ssb', a.ssb))
    if a.dkr: jobs.append(('dkr', a.dkr))
    if a.bk: jobs.append(('bk', a.bk))
    if a.mk64: jobs.append(('mk64', a.mk64))
    if a.oot: jobs.append(('oot', a.oot))
    if a.doom64: jobs.append(('doom64', a.doom64))
    if a.mm: jobs.append(('mm', a.mm))
    if a.sf64: jobs.append(('sf64', a.sf64))
    if a.ge: jobs.append(('ge', a.ge))
    if a.remix: jobs.append(('remix', a.remix))
    for r in a.rom:
        k = identify(r)
        if not k: ap.error("%s: not an 8 MB (Super Mario 64 or Doom 64), 12 MB (Diddy Kong Racing, Mario Kart 64, Star Fox 64 or GoldenEye 007), 16 MB (Super Smash Bros. or Banjo-Kazooie) 32 MB (Ocarina of Time or Majora's Mask) or 62.5 MB (Smash Remix) ROM" % r)
        jobs.append((k, r))
    if not jobs: ap.error("give at least one ROM")
    opts = {}
    if a.custom_buttons: opts['pads'] = {k: v for k, v in load_settings().get('pads', {}).items() if k in GAMES}
    opts['hd'] = {k: '' for k, _ in jobs if k in hdpacks.PACKS and (hdpacks.PACKS[k]['page'] or hdpacks.kept(k, ''))} if a.hd else {}
    for x in a.hd_pack:
        k, _, path = x.partition('=')
        if k not in hdpacks.PACKS or not path: ap.error("--hd-pack %s: GAME=PATH, with GAME one of %s" % (x, ", ".join(hdpacks.PACKS)))
        opts['hd'][k] = path
    return 0 if run_jobs(jobs, a.out, print, opts=opts) else 1

def gui():
    import gui as _gui
    _gui.run(sys.modules[__name__])

if __name__ == '__main__':
    if len(sys.argv) > 1: sys.exit(cli(sys.argv[1:]))
    gui()
