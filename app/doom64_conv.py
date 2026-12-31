"""Doom 64 (Doom-64-DC-X console port) -> native console package, from the user's own ROM.
wadtool (the Doom 64 DC port's own converter, built for Windows and shipped here as wadtool.exe) turns the ROM into the
game's level, texture and sprite files; the files that do not come from the ROM (the port's extra levels, sound effects,
music as Ogg Opus, ...) and the build for the console come with the converter."""
import hashlib, os, shutil, subprocess, sys, tempfile

ROMS = {   # sha1 of the big-endian (.z64) ROM -> label
    '799a588d73da3fcce8031026a8187da92b91c817': 'USA v1.0',
    '6fb0ce9c75bbe54b6e1ede337652b0221e5f2aad': 'USA v1.1',
}
SIZE = 8 * 1024 * 1024
MADE = ('alt.wad', 'pow2.wad', os.path.join('maps', 'map01.wad'), os.path.join('tex', 'non_enemy.tex'))   # what wadtool must have produced

def _z64(d):
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d
    if m == b'\x37\x80\x40\x12':
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; return bytes(b)
    if m == b'\x40\x12\x37\x80':
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        return bytes(b)
    raise ValueError("not an N64 ROM")

def title(path):
    with open(path, 'rb') as f: h = f.read(0x40)
    try: h = _z64(h + b'\0' * (-len(h) % 4))
    except ValueError: return ''
    return h[0x20:0x34].decode('ascii', 'replace').strip()

def _unused(folder, names):
    """the bump maps: the Dreamcast's, and an older build's for this console"""
    return [n for n in names if n == 'bump.wad' or n.endswith('_nrm.cmp')]

def build(rom_path, data_dir, dest, log, cancel=None):
    d = open(rom_path, 'rb').read()
    if len(d) != SIZE: raise ValueError("ROM must be 8 MB (found %d bytes)" % len(d))
    rom = _z64(d)
    sha = hashlib.sha1(rom).hexdigest()
    if sha not in ROMS:
        raise ValueError("this is not a Doom 64 (USA) v1.0 or v1.1 ROM (SHA-1 %s)" % sha)
    log("  ROM: Doom 64 %s" % ROMS[sha])
    tool = os.path.join(data_dir, 'wadtool.exe')
    if os.environ.get('DOOM64_WADTOOL'): tool = os.environ['DOOM64_WADTOOL']      # a test hook: another wadtool
    elif sys.platform != 'win32': raise RuntimeError("Doom 64's data is extracted by wadtool.exe, which needs Windows")
    gd = os.path.abspath(os.path.join(dest, 'data'))           # (wadtool runs in a folder of its own)
    os.makedirs(gd, exist_ok=True)
    log("  copying the port's own data (music, sound effects, extra levels) ...")
    shutil.copytree(os.path.join(data_dir, 'static'), gd, dirs_exist_ok=True, ignore=_unused)
    for d_, _, names in os.walk(gd):                           # what an earlier version of the tool left there
        for n in _unused(d_, names): os.remove(os.path.join(d_, n))
    for sub in ('maps', 'tex'): os.makedirs(os.path.join(gd, sub), exist_ok=True)
    work = tempfile.mkdtemp(prefix='doom64_work_')
    try:
        z64 = os.path.join(work, 'doom64.z64')
        with open(z64, 'wb') as f: f.write(rom)
        log("  extracting the levels, textures and sprites from the ROM ...")
        flags = 0x08000000 if sys.platform == 'win32' else 0       # CREATE_NO_WINDOW
        p = subprocess.Popen([tool, z64, gd], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=flags)
        tail = []
        for line in iter(p.stdout.readline, b''):
            s = line.decode('utf-8', 'replace').rstrip()
            if s: tail = (tail + [s])[-12:]
            if cancel and cancel(): p.kill(); raise RuntimeError("cancelled")
        rc = p.wait()
        missing = [m for m in MADE if not os.path.isfile(os.path.join(gd, m))]
        if rc != 0 or missing:
            raise RuntimeError("the extractor failed (exit %s%s). Last lines:\n    %s" %
                               (rc, ", missing " + ", ".join(missing) if missing else "", "\n    ".join(tail)))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    shutil.copy2(os.path.join(data_dir, 'Doom 64.arm'), os.path.join(dest, 'Doom 64.arm'))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    t = os.path.join(dest, 'doom64.ini')                       # keep the user's own edits; the old build's settings mean nothing to this one
    if not os.path.exists(t) or 'renderwidth' not in open(t, errors='replace').read(): shutil.copy2(os.path.join(data_dir, 'doom64.ini'), t)
    n = sum(len(f) for _, _, f in os.walk(gd))
    log("  %d data files" % n)
