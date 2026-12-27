"""Super Smash Bros. (US v1.0) -> native console package, from the user's own ROM.
Runs the same exporter scripts the port was developed with (pure Python + numpy + pygfxd)."""
import os, sys, shlex, shutil, subprocess, tarfile, hashlib, threading, hashlib
from concurrent.futures import ThreadPoolExecutor

SSB64_US_SHA1 = "e2929e10fccc0aa84e5776227e798abc07cedabf"

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != 16*1024*1024: raise ValueError("ROM must be 16 MB (found %d bytes)" % len(d))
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

def build(rom_path, data_dir, out_dir, work_dir, jobs=None, log=print, cancel=None):
    rom = load_rom(rom_path)
    sha = hashlib.sha1(rom).hexdigest()
    if sha != SSB64_US_SHA1:
        raise ValueError("This is not the US (NTSC-U) v1.0 release of Super Smash Bros. (expected SHA-1 %s, got %s)" % (SSB64_US_SHA1, sha))
    tree = os.path.join(work_dir, 'ssbx_tree')
    if os.path.isdir(tree): shutil.rmtree(tree)
    os.makedirs(tree)
    log("  unpacking exporter tools ...")
    with tarfile.open(os.path.join(data_dir, 'exporters.tgz')) as t:
        try: t.extractall(tree, filter='data')
        except TypeError: t.extractall(tree)
    for d in ('romdisk', 'disc'): os.makedirs(os.path.join(tree, 'src', 'game', 'ssb64', d), exist_ok=True)
    with open(os.path.join(tree, 'baserom.z64'), 'wb') as f: f.write(rom)
    env = dict(os.environ, SSB_DECOMP_DIR=os.path.join(tree, 'extern', 'ssb-decomp-re'),
               PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    env.pop('PYTHONPATH', None)
    cmds = [shlex.split(l) for l in open(os.path.join(data_dir, 'recipe.txt'), encoding='utf-8') if l.strip()]
    bundle = [c for c in cmds if 'ssb_bundle' in c[0]]
    rest = [c for c in cmds if 'ssb_bundle' not in c[0]]
    total = len(cmds); done = [0]; lock = threading.Lock(); errors = []
    py = sys.executable
    if py.lower().endswith('pythonw.exe'): py = py[:-11] + 'python.exe'
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    def run(c):
        if cancel and cancel(): return 1
        r = subprocess.run([py, '-I', '-X', 'utf8'] + c, creationflags=flags, cwd=tree, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
        with lock:
            done[0] += 1
            if r.returncode:
                errors.append((c, (r.stdout or '')[-800:] + (r.stderr or '')[-1500:]))
            if done[0] % 25 == 0 or done[0] == total:
                log("  exported %d / %d" % (done[0], total))
        return r.returncode
    jobs = jobs or max(1, min(8, os.cpu_count() or 2))
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(run, rest))
    if not errors:
        for c in bundle: run(c)
    if errors:
        c, msg = errors[0]
        raise RuntimeError("%d export step(s) failed. First failure:\n%s\n%s" % (len(errors), ' '.join(c[:3]), msg))
    # stage: romdisk + disc minus what models.bnd carries, plus disc.id (same as the port's stage_data.py)
    log("  staging data folder ...")
    r = subprocess.run([py, '-I', '-X', 'utf8', os.path.join('tools', 'export', 'ssb_bundle.py'), '--names'], creationflags=flags, cwd=tree, env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode: raise RuntimeError("ssb_bundle --names failed:\n" + r.stderr)
    bundled = set(r.stdout.split())
    game = os.path.join(tree, 'src', 'game', 'ssb64')
    dst = os.path.join(out_dir, 'data')
    if os.path.isdir(dst): shutil.rmtree(dst)
    os.makedirs(dst)
    for srcd in (os.path.join(game, 'romdisk'), os.path.join(game, 'disc')):
        for n in os.listdir(srcd):
            p = os.path.join(srcd, n)
            if os.path.isfile(p): shutil.copy2(p, os.path.join(dst, n))
    for n in bundled:
        p = os.path.join(dst, n)
        if os.path.isfile(p): os.remove(p)
    h = hashlib.sha1(); newest = 0.0
    for n in sorted(os.listdir(dst)):
        p = os.path.join(dst, n); st = os.stat(p); newest = max(newest, st.st_mtime)
        h.update(n.encode() + b"\0" + str(st.st_size).encode() + b"\0")
        h.update(hashlib.sha1(open(p, 'rb').read()).digest())
    with open(os.path.join(dst, 'disc.id'), 'w', encoding='ascii', newline='\n') as f:
        f.write("SSB-X %s\n" % h.hexdigest()[:16])
    for n in ('Super Smash Bros.arm', 'ssbx.ini', 'README.txt'):
        p = os.path.join(out_dir, n)
        if n == 'ssbx.ini' and os.path.exists(p) and 'renderheight' in open(p, encoding='utf-8', errors='replace').read(): continue   # keep the user's own edits
        shutil.copy2(os.path.join(data_dir, n), p)
    shutil.rmtree(tree, ignore_errors=True)
    nf = len(os.listdir(dst)); mb = sum(os.path.getsize(os.path.join(dst, n)) for n in os.listdir(dst)) / 1048576.0
    log("  %d data files, %.1f MB" % (nf, mb))
