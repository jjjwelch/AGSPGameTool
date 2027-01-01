"""HD textures: a texture pack for emulators, made into the file that a game's program reads (app/data/hd/hdpack.py does the work).

No pack is included with this program: they belong to the people who drew them. It is downloaded from its author's page, or taken from where the user has it
(a zip file or a folder; also a *hd.dat file that is ready). What was made is kept in the tool's hd-textures folder, so the next time it is only copied."""
import hashlib, os, re, shutil, struct, subprocess, sys, tarfile, tempfile, time, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
KEEP = os.path.join(os.path.dirname(HERE), 'hd-textures')

# mb: the download, about.  out: about what the game's file comes to.  url: the download itself, where the page isn't a GitHub repository.
GH = 'https://github.com/GhostlyDark/'
PACKS = {
    'sm64':  dict(name='SM64 Reloaded', by='GhostlyDark', page=GH + 'SM64-Reloaded', mb=1300, file='sm64hd.dat', out=81, args=['--not', 'Hacks|Ports|rt64']),
    'ssb':   dict(name='SSB Reloaded', by='GhostlyDark', page=GH + 'SSB-Reloaded', mb=230, file='ssbhd.dat', out=100, args=None),
    'remix': dict(name='SSB Reloaded', by='GhostlyDark', page=GH + 'SSB-Reloaded', mb=230, file='remixhd.dat', out=86, args=['--max', '128', '--times', '4', '--not', '^Ports|^rt64']),
    'bk':    dict(name='BK Reloaded', by='GhostlyDark', page=GH + 'BK-Reloaded', mb=550, file='bkhd.dat', out=54, args=['--not', 'Hacks|Ports|rt64']),
    'mk64':  dict(name='MK64 Reloaded', by='GhostlyDark', page=GH + 'MK64-Reloaded', mb=3400, file='mk64hd.dat', out=159,
                  args=['--not', 'Hacks|Ports|iQue|rt64|Widescreen', '--sprites', 'Sprites/|Player Select']),
    'oot':   dict(name='OoT Reloaded', by='GhostlyDark', page=GH + 'OoT-Reloaded', mb=11700, file='oothd.dat', out=564,
                  args=['--max', '256', '--also', os.path.join(DATA, 'hd', 'hd_rooms.txt'), '--not', '^Hacks|^Ports|^rt64|JPEG|Non-Wildcarded|MULTi|iQue']),
    'mm':    dict(name='MM Reloaded', by='GhostlyDark', page=GH + 'MM-Reloaded', mb=5700, file='mmhd.dat', out=291,
                  args=['--max', '256', '--not', r'Hacks|^Ports|^rt64|MULTi|iQue|Japan|MLE/Link|Rando|Debug|Practice|Redux|Combo|Kiosk|Adjusted|\(WS\)']),
    'ge':    dict(name='GoldenEye 007 HD', by='intermissionfb', page=GH + 'GoldenEye-007-HD', mb=2300, file='ge007hd.dat', out=95, args=None),
    'sf64':  dict(name='the Star Fox 64 pack', by='Razius', page='https://www.n64textures.com/downloads/', url='https://www.n64textures.com/download/UnaidedCoder_STARFOX64.zip', mb=143, file='sf64hd.dat', out=52, args=['--light', '0:2,0:3,3:1,3:2,2:1']),
}
RULES = 1            # goes up when what hdpack.py makes changes: then the kept files are made again

def size_text(mb): return "%.1f GB" % (mb / 1000.0) if mb >= 1000 else "%d MB" % mb

def is_ready(path):
    """a file that hdpack.py made"""
    try:
        with open(path, 'rb') as f: h = f.read(16)
        return h[:4] == b'GEHD' and struct.unpack('<I', h[4:8])[0] in (1, 2)        # (1: GoldenEye's)
    except (OSError, struct.error): return False

def describe(kind, src):
    """where its pictures come from, for the window. src: '' the author's page, else a path"""
    p = PACKS[kind]
    if src: return "HD textures from %s" % src
    name = p["name"][:1].upper() + p["name"][1:]
    if kept(kind, ""): return "%s by %s: made before, ready to use" % (name, p["by"])
    if p['page']: return "%s by %s: downloaded when you convert (about %s)" % (name, p['by'], size_text(p['mb']))
    return "Choose the pack's file: %s has no page to download it from" % p['name']

def _kept_names(kind, src):
    p = PACKS[kind]; dat = os.path.join(KEEP, p['file']); return dat, dat + '.txt'

def _mark(kind, src):
    """what a kept file was made of"""
    s = "page"
    if src:
        src = os.path.abspath(src); s = src
        if os.path.isfile(src): st = os.stat(src); s += " %d %d" % (st.st_size, int(st.st_mtime))
    return "rules %d\n%s\n" % (RULES, s)

def kept(kind, src):
    dat, txt = _kept_names(kind, src)
    try:
        with open(txt, encoding='utf-8') as f: return f.read() == _mark(kind, src) and is_ready(dat)
    except OSError: return False

def _room(path, mb):
    os.makedirs(path, exist_ok=True)
    free = shutil.disk_usage(path).free / 1e6
    if free < mb: raise RuntimeError("not enough room on the disk of %s: about %s are needed, %s are free" % (path, size_text(mb), size_text(free)))

def _zip(p):
    """what its download is kept as"""
    return os.path.join(KEEP, p['url'].rsplit('/', 1)[1] if p.get('url') else p['page'].rsplit('/', 1)[1] + '.zip')

def download(kind, log, cancel=None):
    """the pack as a zip from its page -> its path; one that is there already is used"""
    p = PACKS[kind]; zp = _zip(p)
    if os.path.isfile(zp) and zipfile.is_zipfile(zp): log("  %s is downloaded already" % p['name']); return zp
    _room(KEEP, p['mb'] * 1.1); url = p.get('url') or p['page'] + '/archive/HEAD.zip'; part = zp + '.part'
    log("  downloading %s by %s, about %s: %s" % (p['name'], p['by'], size_text(p['mb']), p['page']))
    for again in range(3):
        try:
            got = 0; told = time.time()
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; AGSP-Game-Tool)', 'Accept': '*/*', 'Referer': p['page']}), timeout=60) as r, open(part, 'wb') as f:
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); got += len(b)
                    if cancel and cancel(): raise KeyboardInterrupt
                    if time.time() - told > 10: told = time.time(); log("    %s of about %s" % (size_text(got / 1e6), size_text(p['mb'])))
            if not zipfile.is_zipfile(part): raise OSError("the download broke off at %s" % size_text(got / 1e6))
            os.replace(part, zp); log("    %s downloaded" % size_text(got / 1e6)); return zp
        except KeyboardInterrupt: os.remove(part); raise RuntimeError("cancelled")
        except OSError as e:                                  # (urllib's errors are all of these)
            if again == 2:
                if os.path.exists(part): os.remove(part)
                raise RuntimeError("the pack could not be downloaded (%s). You can download it yourself from %s (%s) and choose that file with "
                                   "\"Pack...\" on the Games tab" % (e, p['page'], p['url'].rsplit('/', 1)[1] if p.get('url') else "Code > Download ZIP"))
            log("    %s; trying again" % e); time.sleep(3)

def _jobs():
    """how many pictures at once: each can need more than a gigabyte of memory for a moment"""
    n = os.cpu_count() or 2; free = None
    try:
        if os.name == 'nt':
            import ctypes
            class M(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in ('total', 'free', 'a', 'b', 'c', 'd', 'e')]
            m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); free = m.free
        else: free = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_AVPHYS_PAGES')
    except Exception: pass
    return max(1, min(n, 16, int(free / 1.2e9) if free else 2))

def _run(cmd, cwd, log, cancel):
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8'); env.pop('PYTHONPATH', None)
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    tail = []; step = 0
    for raw in iter(p.stdout.readline, b''):
        if cancel and cancel(): p.kill(); raise RuntimeError("cancelled")
        s = raw.decode('utf-8', 'replace').rstrip(); m = re.match(r'progress (\d+) (\d+)$', s)
        if m:
            pc = int(m[1]) * 100 // max(1, int(m[2]))
            if pc >= step + 10: step = pc - pc % 10; log("    %d%%" % step)
        elif s: tail = (tail + [s])[-12:]
    if p.wait() != 0: raise RuntimeError("the pictures could not be made:\n    " + "\n    ".join(tail))
    return tail

def make(kind, src, rom, log, cancel=None):
    """-> the game's file, in the tool's hd-textures folder (or the user's own, ready one)"""
    p = PACKS[kind]
    if src and not os.path.exists(src): raise RuntimeError("the pack is not there any more: %s" % src)
    if src and os.path.isfile(src) and is_ready(src): return src
    dat, txt = _kept_names(kind, src)
    if kept(kind, src): log("  HD textures: made before"); return dat
    if not src and not p['page']: raise RuntimeError("choose the pack's file with \"Pack...\" on the Games tab: %s has no page to download it from" % p['name'])
    if src and os.path.isfile(src) and not zipfile.is_zipfile(src):
        raise RuntimeError("%s is neither a zip file nor a file made by this tool. (A .7z, .rar or .hts file: unpack it and choose the folder; .hts and .htc files can't be used.)" % src)
    pack = src or download(kind, log, cancel)
    _room(KEEP, p['out'] * 2 + 200)
    py = sys.executable
    if py.lower().endswith('pythonw.exe'): py = py[:-11] + 'python.exe'
    hd = os.path.join(DATA, 'hd'); tmp = dat + '.tmp'; work = tempfile.mkdtemp(prefix='hd_work_')
    log("  making the HD textures of %s (from a few minutes to half an hour, once) ..." % p['name'])
    try:
        if kind == 'ssb':
            import ssbx_conv
            tree = os.path.join(work, 'tree'); os.makedirs(tree); sd = os.path.join(DATA, 'ssbx')
            with tarfile.open(os.path.join(sd, 'exporters.tgz')) as t:
                try: t.extractall(tree, filter='data')
                except TypeError: t.extractall(tree)
            r = os.path.join(work, 'rom.z64')
            with open(r, 'wb') as f: f.write(ssbx_conv.load_rom(rom))
            cmd = [os.path.join(hd, 'hd_ssb.py'), r, pack, tmp, '--tree', tree, '--recipe', os.path.join(sd, 'recipe.txt')]
        elif kind == 'ge': cmd = [os.path.join(hd, 'hd_ge.py'), pack, tmp]
        else: cmd = [os.path.join(hd, 'hdpack.py'), pack, tmp] + p['args']
        tail = _run([py, '-I', '-X', 'utf8'] + cmd + ['--jobs', str(_jobs())], work, log, cancel)
        if not is_ready(tmp): raise RuntimeError("the pictures could not be made:\n    " + "\n    ".join(tail))
        os.replace(tmp, dat)
        with open(txt, 'w', encoding='utf-8', newline='\n') as f: f.write(_mark(kind, src))
        log("    " + next((l for l in tail if 'pictures,' in l), 'done').split(';')[0])
    finally:
        shutil.rmtree(work, ignore_errors=True)
        if os.path.exists(tmp): os.remove(tmp)
    return dat

def set_ini(path, on):
    """hdtextures in the game's settings file (key=value, or as Smash has it, key value)"""
    if not os.path.isfile(path): return
    with open(path, encoding='utf-8', errors='replace', newline='') as f: s = f.read()
    v = '1' if on else '0'; t, n = re.subn(r'(?m)^([ \t]*hdtextures[ \t]*(?:=|[ \t])[ \t]*)\d+', lambda m: m[1] + v, s)
    if not n:
        spaced = not re.search(r'(?m)^\s*\w+\s*=', s)
        t = s + ('' if s.endswith('\n') or not s else '\n') + ('hdtextures %s\n' if spaced else 'hdtextures=%s\n') % v
    if t != s:
        with open(path, 'w', encoding='utf-8', newline='') as f: f.write(t)

INIS = {'sm64': 'sm64.ini', 'ssb': 'ssbx.ini', 'remix': 'remix.ini', 'bk': 'bk.ini', 'mk64': 'mk64.ini', 'oot': 'oot.ini', 'mm': 'mm.ini', 'sf64': 'sf64.ini', 'ge': 'ge007.ini'}

def install(kind, src, rom, dest, log, cancel=None):
    """the finer textures into the game's folder"""
    p = PACKS[kind]; to = os.path.join(dest, p['file'])
    if not src and not kept(kind, '') and is_ready(to) and abs(os.path.getsize(to) / 1e6 / p['out'] - 1) < 0.03:      # (another size: made by older rules)
        set_ini(os.path.join(dest, INIS[kind]), True); log("  HD textures: %s is in the game's folder already" % p['file']); return
    dat = make(kind, src, rom, log, cancel)
    if not (os.path.isfile(to) and os.path.samefile(dat, to)):
        _room(dest, os.path.getsize(dat) / 1e6 + 5); shutil.copyfile(dat, to + '.tmp'); os.replace(to + '.tmp', to)
    set_ini(os.path.join(dest, INIS[kind]), True)
    log("  HD textures: %s, %.0f MB" % (p['file'], os.path.getsize(to) / 1e6))

def tidy(log):
    """the downloads, once everything is made of them: they are large"""
    for p in PACKS.values():
        zp = _zip(p) if p['page'] else ''
        if zp and os.path.isfile(zp):
            mb = os.path.getsize(zp) / 1e6; os.remove(zp); log("The download of %s was removed again (%s); what was made of it is kept" % (p['name'], size_text(mb)))

def leave_out(kind, dest, log):
    """without them: a file from an earlier time stays, but is not used"""
    there = os.path.isfile(os.path.join(dest, PACKS[kind]['file'])); set_ini(os.path.join(dest, INIS[kind]), False if there else True)
    if there: log("  HD textures: off (%s stays in the folder; hdtextures=1 in %s turns it on)" % (PACKS[kind]['file'], INIS[kind]))
