"""Ocarina of Time (USA Rev 2 / 1.2) -> native console package, from the user's own ROM.
soh-torch (Ship of Harkinian's extractor, built for Windows and shipped here) turns the ROM into oot.o2r; the build for
the console, soh.o2r (the port's own assets) and the settings files come with the converter."""
import hashlib, os, shutil, subprocess, sys, tempfile

OOT_SHA1 = "41b3bdc48d98c48529219919015a1af22f5057c2"       # USA (Rev 2) 1.2, the one the port is tested with
SIZE = 32 * 1024 * 1024
VERSION = "9.3.1"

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

def build(rom_path, data_dir, dest, log, cancel=None):
    d = open(rom_path, 'rb').read()
    if len(d) != SIZE: raise ValueError("ROM must be 32 MB (found %d bytes)" % len(d))
    rom = _z64(d)
    sha = hashlib.sha1(rom).hexdigest()
    if sha != OOT_SHA1:
        raise ValueError("This is not the US (NTSC-U) Rev 2 (1.2) N64 release of Ocarina of Time (expected SHA-1 %s, got %s). "
                         "Other versions are not supported." % (OOT_SHA1, sha))
    torch = os.path.join(data_dir, 'soh-torch.exe')
    if sys.platform != 'win32' and not os.environ.get('OOT_TORCH'):
        raise RuntimeError("Ocarina of Time's data is extracted by soh-torch.exe, which needs Windows")
    if os.environ.get('OOT_TORCH'): torch = os.environ['OOT_TORCH']       # a test hook: another soh-torch
    work = tempfile.mkdtemp(prefix='oot_work_')
    try:
        out = os.path.join(work, 'out'); os.makedirs(out)
        z64 = os.path.join(work, 'baserom.z64')
        with open(z64, 'wb') as f: f.write(rom)
        log("  extracting the game from the ROM (a few minutes; nothing seems to happen for a while) ...")
        flags = 0x08000000 if sys.platform == 'win32' else 0       # CREATE_NO_WINDOW
        p = subprocess.Popen([torch, '--src', os.path.join(data_dir, 'yml'), '--dest', out, '--version', VERSION, z64],
                             cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=flags)
        tail = []
        for line in iter(p.stdout.readline, b''):
            s = line.decode('utf-8', 'replace').rstrip()
            if s:
                tail = (tail + [s])[-12:]
                if 'error' in s.lower() or 'fail' in s.lower(): log("    " + s)
            if cancel and cancel(): p.kill(); raise RuntimeError("cancelled")
        rc = p.wait()
        o2r = os.path.join(out, 'oot.o2r')
        if rc != 0 or not os.path.isfile(o2r) or os.path.getsize(o2r) < 20 * 1024 * 1024:
            raise RuntimeError("the extractor failed (exit %s). Last lines:\n    %s" % (rc, "\n    ".join(tail)))
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(o2r, os.path.join(dest, 'oot.o2r'))
        log("  oot.o2r: %.1f MB" % (os.path.getsize(o2r) / 1048576.0))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for n in ('Legend of Zelda Ocarina of Time.arm', 'soh.o2r', 'README.txt'):
        shutil.copy2(os.path.join(data_dir, n), os.path.join(dest, n))
    t = os.path.join(dest, 'oot.ini')                          # keep the user's own edits; the old build's settings mean nothing to this one
    if not os.path.exists(t) or 'renderwidth' not in open(t, errors='replace').read(): shutil.copy2(os.path.join(data_dir, 'oot.ini'), t)
    old = os.path.join(dest, 'joymap.txt')                     # the old build's pads: buttons.txt has taken its place
    if os.path.exists(old): os.remove(old)
