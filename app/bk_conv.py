"""Banjo-Kazooie (USA Rev1) -> native console package, from the user's own ROM.
Torch (the asset extractor Banjo-Kazooie-X / Lighthouse uses, built for Windows and shipped here) turns the ROM into
bk.o2r; the build for the console, Lighthouse's own archive and the settings files come with the converter."""
import hashlib, os, shutil, subprocess, sys, tempfile

BK_US_REV1_SHA1 = "ded6ee166e740ad1bc810fd678a84b48e245ab80"
SIZE = 16 * 1024 * 1024

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != SIZE: raise ValueError("ROM must be 16 MB (found %d bytes)" % len(d))
    m = d[:4]
    if m == b'\x80\x37\x12\x40': pass
    elif m == b'\x37\x80\x40\x12':
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; d = bytes(b)
    elif m == b'\x40\x12\x37\x80':
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        d = bytes(b)
    else: raise ValueError("not an N64 ROM")
    return d

def title(path):
    """the ROM header's game title (z64 order), or '' when the file is no N64 ROM"""
    with open(path, 'rb') as f: h = f.read(0x40)
    m = h[:4]
    if m == b'\x37\x80\x40\x12':
        b = bytearray(h); b[0::2], b[1::2] = h[1::2], h[0::2]; h = bytes(b)
    elif m == b'\x40\x12\x37\x80':
        b = bytearray(h)
        for k in range(4): b[k::4] = h[3-k::4]
        h = bytes(b)
    elif m != b'\x80\x37\x12\x40': return ''
    return h[0x20:0x34].decode('ascii', 'replace').strip()

def build(rom_path, data_dir, dest, log, freelook=False):
    rom = load_rom(rom_path)
    sha = hashlib.sha1(rom).hexdigest()
    if sha != BK_US_REV1_SHA1:
        raise ValueError("This is not the US (NTSC-U) Rev 1 release of Banjo-Kazooie (expected SHA-1 %s, got %s). "
                         "The Rev 0 and other regional versions are not supported." % (BK_US_REV1_SHA1, sha))
    torch = os.path.join(data_dir, 'torch.exe')
    if sys.platform != 'win32' and not os.environ.get('BK_TORCH'):
        raise RuntimeError("Banjo-Kazooie's data is extracted by torch.exe, which needs Windows")
    if os.environ.get('BK_TORCH'): torch = os.environ['BK_TORCH']      # a test hook: another Torch
    work = tempfile.mkdtemp(prefix='bk_work_')
    try:
        lh = os.path.join(work, 'LH'); out = os.path.join(work, 'out'); os.makedirs(out)
        shutil.copytree(os.path.join(data_dir, 'LH'), lh)          # Torch writes beside its definitions
        z64 = os.path.join(work, 'baserom.z64')
        with open(z64, 'wb') as f: f.write(rom)
        log("  extracting the game from the ROM (a few minutes; nothing seems to happen for a while) ...")
        flags = 0x08000000 if sys.platform == 'win32' else 0       # CREATE_NO_WINDOW
        p = subprocess.Popen([torch, 'o2r', z64, '-s', lh, '-d', out, '-u', '1.2.2'], cwd=lh, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, creationflags=flags)
        tail = []
        for line in iter(p.stdout.readline, b''):
            s = line.decode('utf-8', 'replace').rstrip()
            if s:
                tail = (tail + [s])[-12:]
                if 'error' in s.lower() or 'fail' in s.lower(): log("    " + s)
        rc = p.wait()
        o2r = os.path.join(out, 'bk.o2r')
        if rc != 0 or not os.path.isfile(o2r) or os.path.getsize(o2r) < 10 * 1024 * 1024:
            raise RuntimeError("the extractor failed (exit %s). Last lines:\n    %s" % (rc, "\n    ".join(tail)))
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(o2r, os.path.join(dest, 'bk.o2r'))
        log("  bk.o2r: %.1f MB" % (os.path.getsize(o2r) / 1048576.0))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    shutil.copy2(os.path.join(data_dir, 'Banjo-Kazooie.arm'), os.path.join(dest, 'Banjo-Kazooie.arm'))
    shutil.copy2(os.path.join(data_dir, 'lighthouse.o2r'), os.path.join(dest, 'lighthouse.o2r'))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    t = os.path.join(dest, 'bk.ini')
    if not os.path.exists(t): shutil.copy2(os.path.join(data_dir, 'bk.ini'), t)         # keep the user's own edits
    t = os.path.join(dest, 'mapassets.txt')                                             # the assets each map loads, to build ahead
    if not os.path.exists(t) and os.path.exists(os.path.join(data_dir, 'mapassets.txt')):   # (the game adds the maps it sees)
        shutil.copy2(os.path.join(data_dir, 'mapassets.txt'), t)
    stale = os.path.join(dest, 'joymap.txt')                                            # the earlier builds' pad file: the game
    if os.path.exists(stale): os.remove(stale)                                          # reads buttons.txt now, not this
    if freelook is not None:
        set_ini_key(os.path.join(dest, 'bk.ini'), 'freelook', 1 if freelook else 0)
        log("  camera: %s" % ("free (Select + D-pad swings it around Banjo)" if freelook else "original"))

def set_ini_key(path, key, value):
    lines = open(path).read().splitlines() if os.path.exists(path) else []
    out = []; done = False
    for l in lines:
        if l.split('=', 1)[0].strip() == key:
            if not done: out.append("%s=%s" % (key, value)); done = True
        else: out.append(l)
    if not done: out.append("%s=%s" % (key, value))
    open(path, 'w', newline='\n').write("\n".join(out) + "\n")
