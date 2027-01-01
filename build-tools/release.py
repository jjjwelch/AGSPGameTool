"""release.py PREVIOUS.zip NEW.zip [WHEEL...] -- the previous release with this repo's files in place of its own (python/ and app/data/doom64/static are only in the zip).
WHEEL: packages for its Python (cp312, win_amd64) that it doesn't have yet: pip download --no-deps --only-binary=:all: --platform win_amd64 --python-version 3.12 pillow etcpak"""
import os, subprocess, sys, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def git(*a): return [f for f in subprocess.run(['git', '-C', root] + list(a), capture_output=True, text=True, check=True).stdout.split('\0') if f]
def ours(f): return not (f.startswith('build-tools/') or f in ('NOTES.md', 'README.md') or f.startswith('.git') or f.endswith('.whl'))
new = {f for f in git('ls-files', '-z') if ours(f)}
ever = {f for f in git('log', '--all', '--pretty=format:', '--name-only', '-z') if f}
ever = {f.strip('\n') for f in ever}
ever.add('app/data/mk64/Mario Kart 64.arm')       # taken out, of the history too: never carried over from an older zip
def dropped(f): return f.startswith('app/data/doom64/static/') and (f.endswith('/bump.wad') or f.endswith('_nrm.cmp'))      # the old Doom 64's
put = gone = 0
with zipfile.ZipFile(sys.argv[1]) as a, zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as b:
    names = [n for n in a.namelist() if not n.endswith('/')]
    top = a.namelist()[0].split('/')[0]
    done = set()
    for i in a.infolist():
        f = i.filename[len(top) + 1:]
        if f.endswith('/') and f.startswith('app/data/') and not any(n.startswith(f) for n in new) and not any(g.startswith(top + '/' + f) and g[len(top) + 1:] not in ever for g in names): continue     # a folder with nothing left in it
        if f in new:
            p = os.path.join(root, f); d = open(p, 'rb').read(); done.add(f)
            if d != a.read(i): i = zipfile.ZipInfo.from_file(p, i.filename); i.compress_type = zipfile.ZIP_DEFLATED; put += 1; print('new   ', f)
            b.writestr(i, d)
        elif (f in ever and f and ours(f)) or dropped(f): gone += 1; print('gone  ', f)
        else: b.writestr(i, a.read(i))
    had = {n[len(top) + 1:] for n in names}
    for w in sys.argv[3:]:
        for i in zipfile.ZipFile(w).infolist():
            f = 'python/Lib/site-packages/' + i.filename
            # (etcpak: the plain variant alone, which hdpack.py loads itself; the others need one more package to choose between them)
            if f in had or i.filename.endswith(('/', '.iobj', '.ipdb')) or ('_etcpak_' in i.filename and '_etcpak_none' not in i.filename): continue
            b.writestr(top + '/' + f, zipfile.ZipFile(w).read(i), zipfile.ZIP_DEFLATED); print('package', f)
    for f in sorted(new - done):
        i = zipfile.ZipInfo.from_file(os.path.join(root, f), top + '/' + f); i.compress_type = zipfile.ZIP_DEFLATED; b.writestr(i, open(os.path.join(root, f), 'rb').read()); print('added ', f)
print(put, 'replaced,', gone, 'removed,', os.path.getsize(sys.argv[2]), 'bytes')
