"""Super Mario 64 (US) -> native console package.
The shipped template is the console program with every byte that comes from the ROM (textures, skyboxes,
animations, demos, the sound banks and sequences) zeroed; this puts them back from the user's own ROM,
following the recipe made by tools/arm/make_recipe.py in the sm64-port-agsp source."""
import json, os, struct, hashlib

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

def _unswap(d):
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d                    # z64 (big endian)
    if m == b'\x37\x80\x40\x12':                              # v64 byte swapped
        b = bytearray(d); b[0::2], b[1::2] = d[1::2], d[0::2]; return bytes(b)
    if m == b'\x40\x12\x37\x80':                              # n64 little endian
        b = bytearray(d)
        for k in range(4): b[k::4] = d[3-k::4]
        return bytes(b)
    raise ValueError("not an N64 ROM")

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != 8*1024*1024: raise ValueError("ROM must be 8 MB (found %d bytes)" % len(d))
    return _unswap(d)

def rom_sha1(d): return hashlib.sha1(d).hexdigest()

def _xform(b, x):
    """x: 0 as is, 1 the bytes of every 32 bit word reversed, 2 the two 16 bit halves of every word reversed"""
    if x == 0: return b
    b = bytearray(b[:len(b) & ~3])
    if x == 1:
        b0, b1, b2, b3 = b[0::4], b[1::4], b[2::4], b[3::4]
        b[0::4], b[1::4], b[2::4], b[3::4] = b3, b2, b1, b0
    else:
        b0, b1, b2, b3 = b[0::4], b[1::4], b[2::4], b[3::4]
        b[0::4], b[1::4], b[2::4], b[3::4] = b1, b0, b3, b2
    return bytes(b)

def build(rom_path, data_dir, out_binary, log=print):
    rom = load_rom(rom_path)
    rec = json.load(open(os.path.join(data_dir, 'sm64_recipe.json')))
    if rom_sha1(rom) != rec['rom_sha1']:
        raise ValueError("This is not the US (NTSC-U) release of Super Mario 64 (expected SHA-1 %s, got %s)" % (rec['rom_sha1'], rom_sha1(rom)))
    buf = bytearray(open(os.path.join(data_dir, 'sm64.template'), 'rb').read())
    images = {-1: rom}
    for m in sorted({p[1] for p in rec['pieces']}):
        if m >= 0: images[m] = mio0(rom, m)
    log("  %d ROM data blocks unpacked" % (len(images) - 1))
    views = {}
    for off, m, p, n, x in rec['pieces']:
        v = views.get((m, x))
        if v is None: v = views[(m, x)] = _xform(images[m], x)
        buf[off:off+n] = v[p:p+n]
    log("  %d pieces put back (%.1f MB)" % (len(rec['pieces']), sum(p[3] for p in rec['pieces']) / 1048576.0))
    got = hashlib.sha1(buf).hexdigest()
    if got != rec['ref_sha1']:
        raise RuntimeError("internal check failed: rebuilt game does not match the reference (%s)" % got)
    os.makedirs(os.path.dirname(out_binary), exist_ok=True)
    with open(out_binary, 'wb') as f: f.write(buf)
    return got
