"""Super Mario 64 (US) -> native console package.
The shipped template binary has every ROM-derived byte range zeroed; this rebuilds them
from the user's own ROM using the recipe (textures, demos, sound banks, sequences)."""
import json, os, struct, hashlib, shutil, zlib

SM64_US_SHA1 = "9bef1128717f958171a4afac3ed78ee2bb4e86ce"

def mio0(d, o):
    if d[o:o+4] != b'MIO0': raise ValueError("bad MIO0 block")
    n, co, uo = struct.unpack('>III', d[o+4:o+16])
    out = bytearray(); flag = 0; fb = 0; fp = o+16; cp = o+co; up = o+uo
    while len(out) < n:
        if fb == 0:
            flag = struct.unpack('>I', d[fp:fp+4])[0]; fp += 4; fb = 32
        if flag & 0x80000000:
            out.append(d[up]); up += 1
        else:
            v = (d[cp] << 8) | d[cp+1]; cp += 2
            l = (v >> 12) + 3; dist = (v & 0xfff) + 1
            s = len(out) - dist
            if dist >= l: out += out[s:s+l]
            else:
                for _ in range(l): out.append(out[-dist])
        flag = (flag << 1) & 0xffffffff; fb -= 1
    return bytes(out[:n])

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != 8*1024*1024: raise ValueError("ROM must be 8 MB (found %d bytes)" % len(d))
    m = d[:4]
    if m == b'\x80\x37\x12\x40': pass                       # z64 (big endian)
    elif m == b'\x37\x80\x40\x12':                           # v64 byte swapped
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; d = bytes(b)
    elif m == b'\x40\x12\x37\x80':                           # n64 little endian
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        d = bytes(b)
    else: raise ValueError("not an N64 ROM")
    return d

def rom_sha1(d): return hashlib.sha1(d).hexdigest()

def apply_ops(rom, rom_off, size, ops):
    r = rom[rom_off:rom_off+size]; out = bytearray(size); i = 0
    for op, cnt in ops:
        n = cnt*4
        if op == 0: out[i:i+n] = r[i:i+n]
        elif op == 1:
            for k in range(4): out[i+k:i+n:4] = r[i+3-k:i+n:4]
        else:
            for k, s in ((0, 1), (1, 0), (2, 3), (3, 2)): out[i+k:i+n:4] = r[i+s:i+n:4]
        i += n
    return bytes(out)

def build(rom_path, data_dir, out_binary, log=print):
    rom = load_rom(rom_path)
    rec = json.load(open(os.path.join(data_dir, 'sm64_recipe.json')))
    if rom_sha1(rom) != rec['rom_sha1']:
        raise ValueError("This is not the US (NTSC-U) release of Super Mario 64 (expected SHA-1 %s, got %s)" % (rec['rom_sha1'], rom_sha1(rom)))
    buf = bytearray(open(os.path.join(data_dir, 'sm64.template'), 'rb').read())
    cache = {}
    def image(m):
        if m < 0: return rom
        if m not in cache: cache[m] = mio0(rom, m)
        return cache[m]
    for n, (off, m, p, size) in enumerate(rec['blobs']):
        buf[off:off+size] = image(m)[p:p+size]
    log("  textures/demos: %d pieces" % len(rec['blobs']))
    for r in rec['masked']:
        buf[r['bin_off']:r['bin_off']+r['size']] = apply_ops(rom, r['rom_off'], r['size'], r['ops'])
        log("  %s: %d bytes" % (r['name'], r['size']))
    got = hashlib.sha1(buf).hexdigest()
    if got != rec['ref_sha1']:
        raise RuntimeError("internal check failed: rebuilt game does not match the reference (%s)" % got)
    os.makedirs(os.path.dirname(out_binary), exist_ok=True)
    with open(out_binary, 'wb') as f: f.write(buf)
    return got
