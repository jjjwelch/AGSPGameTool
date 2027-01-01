"""Majora's Mask (USA 1.0, N64) -> native console package, from the user's own ROM.
ZAPD (2Ship2Harkinian's extractor with the OTR exporter, built for Windows and shipped here as ZAPD.exe) turns the ROM into
mm.o2r; 2ship.o2r (the port's own extras, not from the ROM), the build for the console and the settings files come with
the converter."""
import hashlib, os, shutil, subprocess, sys, tempfile

MM_SHA1 = "d6133ace5afaa0882cf214cf88daba39e266c078"       # USA 1.0 (N64), the one the port is tested with
SIZE = 32 * 1024 * 1024
VERSION = "5.1.0"
XML_VER = "N64_US"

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
    if sha != MM_SHA1:
        raise ValueError("This is not the US (NTSC-U) 1.0 N64 release of The Legend of Zelda: Majora's Mask (expected SHA-1 %s, got %s). "
                         "Other versions are not supported." % (MM_SHA1, sha))
    zapd = os.path.join(data_dir, 'ZAPD.exe')
    if os.environ.get('MM_ZAPD'): zapd = os.environ['MM_ZAPD']          # a test hook: another ZAPD
    elif sys.platform != 'win32': raise RuntimeError("Majora's Mask's data is extracted by ZAPD.exe, which needs Windows")
    work = tempfile.mkdtemp(prefix='mm_work_')
    try:
        shutil.copytree(os.path.join(data_dir, 'assets'), os.path.join(work, 'assets'))
        os.makedirs(os.path.join(work, 'placeholder')); os.makedirs(os.path.join(work, 'nocustom'))
        z64 = os.path.join(work, 'baserom.z64')
        with open(z64, 'wb') as f: f.write(rom)
        log("  extracting the game from the ROM (about a minute) ...")
        flags = 0x08000000 if sys.platform == 'win32' else 0       # CREATE_NO_WINDOW
        cmd = [os.path.abspath(zapd), 'ed', '-i', 'assets/xml/' + XML_VER, '-b', z64, '-fl', 'assets/extractor/filelists',
               '-o', 'placeholder', '-osf', 'placeholder', '-rconf', 'assets/extractor/Config_%s.xml' % XML_VER,
               '-gsf', '0', '-se', 'OTR', '--customAssetsPath', os.path.join(work, 'nocustom'),
               '--customOtrFile', 'unused.o2r', '--otrfile', 'mm.o2r', '--portVer', VERSION]
        p = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=flags)
        tail = []
        for line in iter(p.stdout.readline, b''):
            s = line.decode('utf-8', 'replace').rstrip()
            if s:
                tail = (tail + [s])[-12:]
                if 'error' in s.lower() or 'fail' in s.lower(): log("    " + s[:200])
            if cancel and cancel(): p.kill(); raise RuntimeError("cancelled")
        rc = p.wait()
        o2r = os.path.join(work, 'mm.o2r')
        if rc != 0 or not os.path.isfile(o2r) or os.path.getsize(o2r) < 20 * 1024 * 1024:
            raise RuntimeError("the extractor failed (exit %s). Last lines:\n    %s" % (rc, "\n    ".join(tail)))
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(o2r, os.path.join(dest, 'mm.o2r'))
        log("  mm.o2r: %.1f MB" % (os.path.getsize(o2r) / 1048576.0))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for n in ("Legend of Zelda Majora's Mask.arm", '2ship.o2r', 'README.txt'):
        shutil.copy2(os.path.join(data_dir, n), os.path.join(dest, n))
    t = os.path.join(dest, 'mm.ini')                           # keep the user's own edits; the old build's settings mean nothing to this one
    if not os.path.exists(t) or 'renderwidth' not in open(t, errors='replace').read(): shutil.copy2(os.path.join(data_dir, 'mm.ini'), t)
    old = os.path.join(dest, 'joymap.txt')                     # the old build's pads: buttons.txt has taken its place
    if os.path.exists(old): os.remove(old)
