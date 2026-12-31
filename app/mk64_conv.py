"""Mario Kart 64 (US v1.0) -> native console package, from the user's own ROM.

mk64.template is everything the console's folder holds (the program and its data files, one after the other) with every byte that comes from the
ROM taken out; mk64.recipe says where in the ROM each of them is: as it is, in one of the ROM's packed (MIO0) blocks, or in a course's packed drawing
list, with the bytes of a word in the ARM's order. This puts them back, on this PC, and checks each file made.
Both are made by tools/arm/make_recipe.py in the Mario-Kart-64-X-AGSP source, which this file comes from too."""
import base64, hashlib, json, os, shutil, struct, zlib

MK64_US_MD5 = "3a67d9986f54eb282924fca4cd5f6dff"          # US v1.0, z64 byte order
SIZE = 12 * 1024 * 1024

def _order(d):
    """any of the three byte orders ROM files come in -> the N64's own; None: not an N64 ROM"""
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d
    if m == b'\x37\x80\x40\x12':
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; return bytes(b)
    if m == b'\x40\x12\x37\x80':
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        return bytes(b)
    return None

def load_rom(path):
    with open(path, 'rb') as f: d = f.read()
    if len(d) != SIZE: raise ValueError("ROM must be 12 MB (found %d bytes)" % len(d))
    d = _order(d)
    if d is None: raise ValueError("not an N64 ROM")
    return d

def title(path):
    """the name in the ROM's header (convert.py tells the 12 MB games apart by it)"""
    with open(path, 'rb') as f: h = _order(f.read(0x40))
    return h[0x20:0x34].decode('ascii', 'replace').strip() if h else ''

# ---- the N64's packed blocks -----------------------------------------------------------------------------------------
def mio0(d, o):
    if d[o:o+4] != b'MIO0': raise ValueError("bad MIO0 block")
    n, cp, up = struct.unpack_from('>III', d, o+4); cp += o; up += o; fp = o + 16
    out = bytearray(); add = out.append
    while len(out) < n:
        fl = int.from_bytes(d[fp:fp+4], 'big'); fp += 4
        if fl == 0xFFFFFFFF: out += d[up:up+32]; up += 32; continue
        bit = 0x80000000
        while bit and len(out) < n:
            if fl & bit: add(d[up]); up += 1
            else:
                v = d[cp] << 8 | d[cp+1]; cp += 2
                l = (v >> 12) + 3; s = len(out) - (v & 0xFFF) - 1
                if s + l <= len(out): out += out[s:s+l]
                else:
                    for k in range(l): add(out[s+k])
            bit >>= 1
    return bytes(out[:n])

def refill(d, o, plain):
    """d[o:] is a MIO0 block without its plain bytes (they are 0): put them back, knowing what it unpacks to"""
    n, cp, up = struct.unpack_from('>III', d, o+4); cp += o; up += o; fp = o + 16; g = 0
    while g < n:
        fl = int.from_bytes(d[fp:fp+4], 'big'); fp += 4; bit = 0x80000000
        while bit and g < n:
            if fl & bit: d[up] = plain[g]; up += 1; g += 1
            else: g += (d[cp] >> 4) + 3; cp += 2
            bit >>= 1

def vertices(b):
    """a course's vertices, 14 bytes each: five 16 bit numbers in the ARM's order, four bytes as they are"""
    n = len(b) // 14 * 14; r = bytearray(b[:n])
    for k in (0, 2, 4, 6, 8): r[k::14], r[k+1::14] = b[k+1:n:14], b[k:n:14]
    return bytes(r)

def drawing_list(d, p):
    """A course's packed drawing list at d[p:] -> its commands (big endian), as the game's displaylist_unpack makes them, without the syncs the
    N64's drawing chip needs between them (this port has none): the addresses of the lists in it are moved to match."""
    out = []; at = {}; n64 = 0                                # at: where a command is in the game's list -> where it is in this one
    def w(a, b):
        nonlocal n64
        at[n64] = len(out); n64 += 1; out.append((a, b))
    def sync():
        nonlocal n64
        at[n64] = len(out); n64 += 1
    tile = {0x1A: (32, 32, 0, 0), 0x2C: (32, 32, 0, 256), 0x1B: (64, 32, 0, 0), 0x1C: (32, 64, 0, 0), 0x1D: (32, 32, 3, 0), 0x1E: (64, 32, 3, 0), 0x1F: (32, 64, 3, 0)}
    load = {0x20: (32, 32, 0), 0x21: (64, 32, 0), 0x22: (32, 64, 0), 0x23: (32, 32, 3), 0x24: (64, 32, 3), 0x25: (32, 64, 3)}
    one = {0x15: (0xFC121824, 0xFF33FFFF), 0x16: (0xFC127E24, 0xFFFFF3F9), 0x2E: (0xFC127E24, 0xFFFFF3F9), 0x17: (0xFCFFFFFF, 0xFFFE793C), 0x53: (0xFCFFFFFF, 0xFFFCF279),
           0x18: (0xB900031D, 0x00552078), 0x19: (0xB900031D, 0x00553078), 0x2F: (0xB900031D, 0x005049D8), 0x54: (0xB900031D, 0x00552D58), 0x55: (0xB900031D, 0x00504DD8),
           0x26: (0xBB000001, 0xFFFFFFFF), 0x27: (0xBB000000, 0x00010001), 0x2A: (0xB8000000, 0), 0x2D: (0xBE000000, 0xE), 0x56: (0xB7000000, 0x2000), 0x57: (0xB6000000, 0x2000)}
    def tri(q): return (d[q] & 31) * 2 << 16 | (d[q] >> 5 | (d[q+1] & 3) * 8) * 2 << 8 | (d[q+1] >> 2 & 31) * 2
    while True:
        op = d[p]; p += 1
        if op == 0xFF: break
        if op in one: w(*one[op])
        elif op <= 0x14:
            w(0xBC000002, 0x80000040); w(0x03860010, op * 0x18 + 0x09000008); w(0x03880010, op * 0x18 + 0x09000000)
        elif op in tile:
            wd, ht, fm, tm = tile[op]; a, b = d[p], d[p+1]; p += 2; sync()
            w(0xF5000000 | fm << 21 | 2 << 19 | (wd * 2 + 7 >> 3) << 9 | tm, (b & 15) << 18 | (b >> 4) << 14 | (a & 15) << 8 | (a >> 4) << 4)
            w(0xF2000000, (wd - 1) * 4 << 12 | (ht - 1) * 4)
        elif op in load:
            wd, ht, fm = load[op]; a = d[p+2]; q = wd * 2 // 8
            w(0xFD000000 | fm << 21 | 2 << 19, 0x05000000 + (d[p] << 11)); sync()
            w(0xF5000000 | fm << 21 | 2 << 19 | a & 15, (a >> 4) << 24); sync()
            w(0xF3000000, (a >> 4) << 24 | min(wd * ht - 1, 0x7FF) << 12 | (2048 + q - 1) // q); p += 3
        elif op == 0x28:
            n = d[p+2] & 63; w(0x04000000 | (d[p+3] & 63) * 2 << 16 | (n << 10) + 16 * n - 1, 0x04000000 + (d[p+1] << 8 | d[p]) * 16); p += 4
        elif op == 0x29: w(0xBF000000, tri(p)); p += 2
        elif op == 0x58: w(0xB1000000 | tri(p), tri(p+2)); p += 4
        elif op == 0x2B: w(0x06000000, 0x07000000 + (d[p+1] << 8 | d[p]) * 8); p += 2
        elif op == 0x30:
            a, b, c = d[p:p+3]; p += 3
            w(0xB5000000, (b >> 7 | (c & 15) * 2) * 2 << 24 | (a & 31) * 2 << 16 | (a >> 5 | (b & 3) * 8) * 2 << 8 | (b >> 2 & 31) * 2)
        elif 0x33 <= op <= 0x52: n = op - 0x32; w(0x04000000 | (n << 10) + 16 * n - 1, 0x04000000 + (d[p+1] << 8 | d[p]) * 16); p += 2
    at[n64] = len(out)
    return b''.join(struct.pack('>II', a, 0x07000000 + at.get((b & 0xFFFFFF) // 8, 0) * 8 if a == 0x06000000 else b) for a, b in out)

# ---- the recipe ------------------------------------------------------------------------------------------------------
def image(rom, kind, at):
    return rom if kind == 'rom' else mio0(rom, at) if kind == 'mio0' else drawing_list(rom, at) if kind == 'list' else vertices(mio0(rom, at))

ORDER = ((0, 1, 2, 3), (3, 2, 1, 0), (1, 0, 3, 2), (2, 3, 0, 1))     # where the four bytes of a word come from
def turned(b, x):
    if x == 0: return b
    r = bytearray(len(b))
    for k, s in enumerate(ORDER[x]): r[k::4] = b[s::4]
    return r

def assemble(rom, rec, template, say=None):
    """{file name: its bytes}"""
    buf = bytearray(zlib.decompress(template)); imgs = {}
    codes = zlib.decompress(base64.b64decode(rec['codes'])); c = 0
    last = {}
    for k, p in enumerate(rec['pieces']): last[p[1]] = k
    for k, (dst, im, src, n, x) in enumerate(rec['pieces']):
        b = imgs.get(im)
        if b is None: b = imgs[im] = image(rom, *rec['images'][im])
        if x < 4: buf[dst:dst+n] = turned(b[src:src+n], x)
        else:                                                  # words of different kinds: one code each
            for i in range(n):
                o0, o1, o2, o3 = ORDER[codes[c+i]]; s = src + i * 4; t = dst + i * 4
                buf[t] = b[s+o0]; buf[t+1] = b[s+o1]; buf[t+2] = b[s+o2]; buf[t+3] = b[s+o3]
            c += n
        if last[im] == k and rec['images'][im][0] != 'rom': del imgs[im]
        if say and k % 4096 == 0: say(k / len(rec['pieces']))
    for dst, im in rec['refill']: refill(buf, dst, image(rom, *rec['images'][im]))
    out = {}
    for name, at, n, sha in rec['files']:
        out[name] = bytes(buf[at:at+n])
        if hashlib.sha1(out[name]).hexdigest() != sha: raise RuntimeError("internal check failed: %s is not as it should be" % name)
    return out

# the settings and pad files of the tool's earlier Mario Kart 64, and what else it left
OLD = ('joymap.txt',)
def build(rom_path, data_dir, dest, log, cancel=None):
    rom = load_rom(rom_path); md5 = hashlib.md5(rom).hexdigest()
    if md5 != MK64_US_MD5:
        raise ValueError("This is not the US (NTSC-U) v1.0 release of Mario Kart 64 (expected MD5 %s, got %s). "
                         "Other versions are not supported." % (MK64_US_MD5, md5))
    with open(os.path.join(data_dir, 'mk64.recipe'), 'rb') as f: rec = json.loads(zlib.decompress(f.read()))
    with open(os.path.join(data_dir, 'mk64.template'), 'rb') as f: template = f.read()
    log("  taking the game's data from the ROM ...")
    def say(share):
        if cancel and cancel(): raise RuntimeError("cancelled")
    files = assemble(rom, rec, template, say)
    dd = os.path.join(dest, 'dc_data')
    if os.path.isdir(dd): shutil.rmtree(dd)
    for name, b in files.items():
        p = os.path.join(dest, *name.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f: f.write(b)
    log("  %d files made and checked, %.1f MB" % (len(files), sum(map(len, files.values())) / 1048576.0))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    for f in OLD:
        if os.path.exists(os.path.join(dest, f)): os.remove(os.path.join(dest, f))
    t = os.path.join(dest, 'mk64.ini')                         # keep the user's own edits; the old build's settings mean nothing to this one
    if not os.path.exists(t) or 'renderwidth' not in open(t, errors='replace').read(): shutil.copy2(os.path.join(data_dir, 'mk64.ini'), t)
