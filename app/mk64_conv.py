"""Mario Kart 64 (US v1.0) -> native console package, from the user's own ROM.

Mario Kart 64 X's own setup tooling does the extraction (pure Python plus a handful of small helper programs); the
helpers, the ROM extractor (torch) and a tiny C compiler (TinyCC, used only to turn the generated data tables into
objects the packer reads) come with the converter, built for Windows.  The game's data is rebuilt from the ROM on this
PC; nothing is downloaded or uploaded."""
import hashlib, os, re, shutil, subprocess, sys, tarfile, tempfile, glob, json
from concurrent.futures import ThreadPoolExecutor

MK64_US_MD5 = "3a67d9986f54eb282924fca4cd5f6dff"          # US v1.0, z64 byte order
SIZE = 12 * 1024 * 1024
EXE = '.exe' if os.name == 'nt' else ''
HELPERS = ('mio0', 'n64graphics', 'displaylist_packer', 'n64cksum', 'tkmk00', 'extract_data_for_mio')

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

class Runner:
    def __init__(self, log, cancel):
        self.log, self.cancel = log, cancel
        py = sys.executable
        if py.lower().endswith('pythonw.exe'): py = py[:-11] + 'python.exe'
        self.py = py
        self.flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

    def run(self, cmd, cwd, env, on_line=None, what=''):
        if self.cancel and self.cancel(): raise RuntimeError("cancelled")
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=self.flags)
        tail = []
        for raw in iter(p.stdout.readline, b''):
            s = raw.decode('utf-8', 'replace').rstrip()
            if not s: continue
            tail = (tail + [s])[-25:]
            if on_line: on_line(s)
            if self.cancel and self.cancel(): p.kill(); raise RuntimeError("cancelled")
        rc = p.wait()
        if rc != 0:
            raise RuntimeError("%s failed (exit %s). Last lines:\n    %s" % (what or cmd[1], rc, "\n    ".join(tail)))

def compile_objects(tree, tcc_dir, log, jobs=None):
    """The data tables (generated C) -> objects, with TinyCC: the packer tools read their .data sections."""
    proj = json.load(open(os.path.join(tree, 'rxdk.project.json'), encoding='utf-8'))['configurations']['Release']
    inc = sum([['-I', p] for p in proj['includePaths']], [])
    defs = ['-D' + d for d in proj['defines']]
    tcc = os.path.join(tcc_dir, 'tcc' + EXE)
    sysinc = [os.path.join(tcc_dir, 'include'), os.path.join(tcc_dir, 'sysinc')]
    out = os.path.join(tree, proj.get('outputDir', 'out/Release')); os.makedirs(out, exist_ok=True)
    srcs = [s for s in proj['sources'] if s.startswith(('Platform/xbox/gen', 'assets/code', 'courses/', 'src/data')) and s.endswith('.c')]
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    def one(s):
        o = os.path.join(out, s.replace('/', '_').rsplit('.c', 1)[0] + '.obj')
        r = subprocess.run([tcc, '-nostdinc', '-B', tcc_dir] + sum([['-I', d] for d in sysinc], []) + ['-c', '-w'] + inc + defs + [s, '-o', o],
                           cwd=tree, capture_output=True, text=True, creationflags=flags)
        return s, r.returncode, (r.stderr or r.stdout)[-300:]
    with ThreadPoolExecutor(jobs or max(1, min(8, os.cpu_count() or 2))) as ex: res = list(ex.map(one, srcs))
    # the .incbin wrappers (kart frames, segment blobs) are for the game's own link, not for the data pack: TinyCC cannot
    # assemble them and nothing here reads them
    bad = [(s, e) for s, rc, e in res if rc and 'gen_asm/' not in s and '_blob.c' not in s]
    if bad: raise RuntimeError("%d data table(s) failed to compile, e.g. %s: %s" % (len(bad), bad[0][0], bad[0][1]))
    log("  compiled %d data tables" % (len(res) - sum(1 for s, rc, e in res if rc)))
    return out

def build(rom_path, data_dir, dest, log, cancel=None):
    rom = load_rom(rom_path)
    md5 = hashlib.md5(rom).hexdigest()
    if md5 != MK64_US_MD5:
        raise ValueError("This is not the US (NTSC-U) v1.0 release of Mario Kart 64 (expected MD5 %s, got %s). "
                         "Other versions are not supported." % (MK64_US_MD5, md5))
    if not os.path.isfile(os.path.join(data_dir, 'Mario Kart 64.arm')):
        raise RuntimeError("Mario Kart 64 is not in this version of the tool: its new build is still being tested on the console, "
                           "and comes with a later version.")
    R = Runner(log, cancel)
    work = tempfile.mkdtemp(prefix='mk64_work_')
    try:
        tree = os.path.join(work, 'tree')
        log("  unpacking the extraction tools ...")
        with tarfile.open(os.path.join(data_dir, 'mk64_tree.tgz')) as t:
            try: t.extractall(tree, filter='data')
            except TypeError: t.extractall(tree)
        with open(os.path.join(tree, 'baserom.us.z64'), 'wb') as f: f.write(rom)
        tdir = os.path.join(data_dir, 'tools')
        for h in HELPERS: shutil.copy2(os.path.join(tdir, h + EXE), os.path.join(tree, 'tools', h + EXE))
        os.makedirs(os.path.join(tree, 'tools', 'torch', 'build'), exist_ok=True)
        shutil.copy2(os.path.join(tdir, 'torch' + EXE), os.path.join(tree, 'tools', 'torch', 'build', 'torch' + EXE))
        # setup.py would run the Xbox build once to get the segment objects when these wrappers are missing; there is
        # no such build here (TinyCC makes the objects below), so give it the placeholders it would have written
        gs = os.path.join(tree, 'Platform', 'xbox', 'gen_seg'); os.makedirs(gs, exist_ok=True)
        for n in ('ceremony_data', 'common_data', 'data_segment2', 'startup_logo'):
            with open(os.path.join(gs, n + '_blob.c'), 'w') as f: f.write("/* placeholder; overwritten by gen_segblobs.py */\n")
        env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
        env.pop('PYTHONPATH', None)
        total = [21]
        def on_line(s):
            m = re.match(r'\[(\d+)/(\d+)\]\s*(.*)', s)
            if m: log("  step %s/%s: %s" % (m.group(1), m.group(2), m.group(3)))
        log("  extracting from the ROM (about 10-20 minutes; long quiet stretches are normal) ...")
        R.run([R.py, 'setup.py', '--skip-build'], tree, env, on_line, "the extraction")
        log("  compiling the data tables ...")
        compile_objects(tree, os.path.join(data_dir, 'tcc'), log)
        R.run([R.py, 'setup.py', '--skip-build'], tree, env, on_line, "the data packing")
        dc = os.path.join(tree, 'dc_data')
        need = ('common_data.bin', 'sequences.bin', 'instrument_sets.bin', 'adpcm_pool.bin')
        for n in need:
            p = os.path.join(dc, n)
            if not os.path.isfile(p) or os.path.getsize(p) == 0: raise RuntimeError("the data pack is incomplete (%s missing)" % n)
        os.makedirs(dest, exist_ok=True)
        dd = os.path.join(dest, 'dc_data')
        if os.path.isdir(dd): shutil.rmtree(dd)
        shutil.copytree(dc, dd)
        nf = len(os.listdir(dd)); mb = sum(os.path.getsize(os.path.join(dd, n)) for n in os.listdir(dd)) / 1048576.0
        log("  dc_data: %d files, %.1f MB" % (nf, mb))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    shutil.copy2(os.path.join(data_dir, 'Mario Kart 64.arm'), os.path.join(dest, 'Mario Kart 64.arm'))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    for name in ('mk64.ini', 'joymap.txt'):
        t = os.path.join(dest, name)
        if not os.path.exists(t): shutil.copy2(os.path.join(data_dir, name), t)     # keep the user's own edits
