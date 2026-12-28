"""Star Fox 64 (US v1.1) -> native console package, from the user's own ROM.

Star-Fox-64-X's own data tooling does the extraction (pure Python plus the ROM extractor, Torch); Torch, a tiny C
compiler (TinyCC, used only to turn the generated data tables into objects whose data is laid out at the game's segment
addresses) and the audio encoder come with the converter, built for Windows.  The game's data is rebuilt from the ROM on
this PC; nothing is downloaded or uploaded.  The program itself holds none of the game's data: the pictures, models,
sounds, radio messages and sample table all land in data/sf_data."""
import hashlib, os, shutil, subprocess, sys, tarfile, tempfile

SF64_US_MD5 = "741a94eee093c4c8684e66b89f8685e8"          # US v1.1 ("Rev 1"), z64 byte order
SIZE = 12 * 1024 * 1024
EXE = '.exe' if os.name == 'nt' else ''

def _unswap(d):
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d
    if m == b'\x37\x80\x40\x12':
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; return bytes(b)
    if m == b'\x40\x12\x37\x80':
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        return bytes(b)
    raise ValueError("not an N64 ROM")

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != SIZE: raise ValueError("ROM must be 12 MB (found %d bytes)" % len(d))
    return _unswap(d)

def title(path):
    with open(path, 'rb') as f: h = f.read(0x40)
    try: h = _unswap(h)
    except ValueError: return ''
    return h[0x20:0x34].decode('ascii', 'replace').strip()

class Runner:
    def __init__(self, log, cancel):
        self.log, self.cancel = log, cancel
        py = sys.executable
        if py.lower().endswith('pythonw.exe'): py = py[:-11] + 'python.exe'
        self.py = py
        self.flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

    def run(self, cmd, cwd, env, what, on_line=None):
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
            raise RuntimeError("%s failed (exit %s). Last lines:\n    %s" % (what, rc, "\n    ".join(tail)))

def build(rom_path, data_dir, dest, log, cancel=None):
    rom = load_rom(rom_path)
    md5 = hashlib.md5(rom).hexdigest()
    if md5 != SF64_US_MD5:
        raise ValueError("This is not the US (NTSC-U) v1.1 release of Star Fox 64 (expected MD5 %s, got %s). "
                         "Other versions are not supported." % (SF64_US_MD5, md5))
    torch = os.environ.get('SF64_TORCH') or os.path.join(data_dir, 'tools', 'torch' + EXE)
    tcc = os.environ.get('SF64_TCC') or os.path.join(data_dir, 'tcc', 'tcc' + EXE)
    tcc_dir = os.environ.get('SF64_TCC_DIR') or os.path.join(data_dir, 'tcc')
    ya2 = os.environ.get('SF64_YA2BEAM') or os.path.join(data_dir, 'tools', '_ya2beam.so')
    R = Runner(log, cancel)
    work = tempfile.mkdtemp(prefix='sf64_work_')
    try:
        tree = os.path.join(work, 'tree')
        log("  unpacking the extraction tools ...")
        with tarfile.open(os.path.join(data_dir, 'sf64_tree.tgz')) as t:
            try: t.extractall(tree, filter='data')
            except TypeError: t.extractall(tree)
        for d in ('src/assets', 'include/assets', 'data/sf_data', '_gen'):
            os.makedirs(os.path.join(tree, *d.split('/')), exist_ok=True)
        rompath = os.path.join(tree, 'baserom.us.rev1.z64')
        with open(rompath, 'wb') as f: f.write(rom)
        shutil.copy2(ya2, os.path.join(tree, 'tools', 'aica', '_ya2beam.so'))
        env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
        env.pop('PYTHONPATH', None)
        py = R.py
        log("  step 1/6: decompressing the ROM")
        R.run([py, os.path.join('tools', 'xbox', 'decompress_rom.py'), 'baserom.us.rev1.z64',
               'baserom.us.rev1.uncompressed.z64', 'baserom'], tree, env, "the ROM decompression")
        unc = 'baserom.us.rev1.uncompressed.z64'
        log("  step 2/6: extracting the game's data with Torch (a minute or two)")
        for verb in (['code'], ['header'], ['modding', 'export']):
            hf = os.path.join(tree, 'torch.hash.yml')
            if os.path.exists(hf): os.remove(hf)
            R.run([torch] + verb + [unc], tree, env, "torch " + " ".join(verb))
        log("  step 3/6: preparing the display lists and radio messages")
        R.run([py, os.path.join('tools', 'strip_dc_syncs.py'), '.'], tree, env, "strip_dc_syncs")
        R.run([py, os.path.join('tools', 'xbox', 'radio_messages.py')], tree, env, "radio_messages")
        log("  step 4/6: encoding the sound samples (a few minutes)")
        env4 = dict(env, PYTHONPATH=os.path.join(tree, 'tools', 'aica'))
        R.run([py, os.path.join('tools', 'aica', 'sf64_emit.py'),
               '--audiobank', os.path.join('baserom', 'audio_bank.us.rev1.bin'),
               '--audiotable', os.path.join('baserom', 'audio_table.us.rev1.bin'),
               '--tables', os.path.join('tools', 'aica', 'audio_tables.json'),
               '--outdir', os.path.join('src', 'audio'), '--incdir', os.path.join('src', 'audio'),
               '--pool', os.path.join('data', 'sf_data', 'adpcm_pool.bin')], tree, env4, "the sample encoder")
        sf = os.path.join(tree, 'data', 'sf_data')
        shutil.copyfile(os.path.join(tree, 'baserom', 'audio_bank.us.rev1.bin'), os.path.join(sf, 'audbank.bin'))
        shutil.copyfile(os.path.join(tree, 'baserom', 'audio_seq.us.rev1.bin'), os.path.join(sf, 'audseq.bin'))
        log("  step 5/6: laying out the game's data")
        env5 = dict(env, SF64_CC=tcc, SF64_TCC_DIR=tcc_dir, SF64_DATA_DIR=sf,
                    SF64_GEN_DIR=os.path.join(tree, '_gen'), SF64_OBJ_DIR=os.path.join(work, 'obj'))
        R.run([py, os.path.join('tools', 'arm', 'arm_assets.py')], tree, env5, "the data layout")
        need = ('adpcm_pool.bin', 'audbank.bin', 'audseq.bin', 'common.bin', 'extra.bin', 'logo.bin')
        for n in need:
            p = os.path.join(sf, n)
            if not os.path.isfile(p) or os.path.getsize(p) == 0: raise RuntimeError("the data is incomplete (%s missing)" % n)
        log("  step 6/6: copying to the game folder")
        os.makedirs(dest, exist_ok=True)
        dd = os.path.join(dest, 'data', 'sf_data')
        if os.path.isdir(dd): shutil.rmtree(dd)
        shutil.copytree(sf, dd)
        nf = len(os.listdir(dd)); mb = sum(os.path.getsize(os.path.join(dd, n)) for n in os.listdir(dd)) / 1048576.0
        log("  data/sf_data: %d files, %.1f MB" % (nf, mb))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    shutil.copy2(os.path.join(data_dir, 'Star Fox 64.arm'), os.path.join(dest, 'Star Fox 64.arm'))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    t = os.path.join(dest, 'sf64.ini')
    # keep the user's own edits; the settings file of the version before the re-write, if nobody changed it, is replaced (it asks for 480 lines)
    if not os.path.exists(t) or hashlib.md5(open(t, 'rb').read().replace(b'\r', b'')).hexdigest() == '2b0abf67ebf8f12d4a35c9248f3d5c41':
        shutil.copy2(os.path.join(data_dir, 'sf64.ini'), t)
