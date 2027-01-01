"""GoldenEye 007 (US, N64) -> native console package, from the user's own ROM.

ge007.template is the console's program without what its tables share with the ROM; ge007.recipe says where in the ROM each of these runs is: as it is or
in one of its packed blocks, in which byte order. This puts them back, on this PC, and checks the result. ge007.dat, which the program reads everything
else from, is the ROM in the port's archive format.
Both are made by tools/arm/make_recipe.py in the 007GE-AGSP source, which this file comes from too."""
import hashlib, json, os, shutil, struct, zlib

GE_SHA1 = "abe01e4aeb033b6c0836819f549c791b26cfde83"       # US (NTSC-U), z64 byte order
SIZE = 12 * 1024 * 1024

def _order(d):
    """any of the three byte orders ROM files come in -> the N64's own; None: not an N64 ROM"""
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d
    if m == b'\x37\x80\x40\x12': return ordered(d, 2)
    if m == b'\x40\x12\x37\x80': return ordered(d, 4)
    return None

def ordered(d, w):
    """the bytes of every half word (w 2) or word (4) the other way round"""
    if w == 1: return d
    d = d[:len(d) & ~3]; b = bytearray(d)
    for k in range(w): b[k::w] = d[w - 1 - k::w]
    return bytes(b)

def load_rom(path):
    with open(path, 'rb') as f: d = f.read()
    if len(d) != SIZE: raise ValueError("ROM must be 12 MB (found %d bytes)" % len(d))
    d = _order(d)
    if d is None: raise ValueError("not an N64 ROM")
    sha = hashlib.sha1(d).hexdigest()
    if sha != GE_SHA1:
        raise ValueError("This is not the US (NTSC-U) release of GoldenEye 007 (expected SHA-1 %s, got %s). "
                         "Europe/Japan versions and modified ROMs are not supported." % (GE_SHA1, sha))
    return d

def unpack(rom, at):
    """the packed block there; -1: the ROM itself"""
    if at < 0: return rom
    o = zlib.decompressobj(-15); u = o.decompress(rom[at + 2:at + 2 + 0x80000], 0x400000)
    if not o.eof: raise ValueError("bad packed block")
    return u

def fill(template, rec, rom):
    """the program, with the ROM's runs back in their places"""
    t = bytearray(template); got = {}
    for to, n, at, w, p in rec['runs']:
        if (at, w) not in got: got[at, w] = ordered(unpack(rom, at), w)
        t[to:to + n] = got[at, w][p:p + n]
    return bytes(t)

def archive(rom):
    """ge007.dat: the port's archive (src/007xb/xb_archive.cpp) with the ROM in it"""
    entry = struct.pack("<64sIIII", b"rom/ge007.ntsc-final.z64", 4096, len(rom), zlib.crc32(rom), 0)
    head = struct.pack("<8sIIIIII", b"007XBDAT", 1, 1, 32, len(entry), 4096 + len(rom), zlib.crc32(entry)) + entry
    return head + bytes(4096 - len(head)) + rom

def _write(path, d):
    with open(path + '.tmp', 'wb') as f: f.write(d)
    os.replace(path + '.tmp', path)

def build(rom_path, data_dir, dest, log, cancel=None):
    rom = load_rom(rom_path)
    with open(os.path.join(data_dir, 'ge007.recipe'), 'rb') as f: rec = json.loads(zlib.decompress(f.read()))
    with open(os.path.join(data_dir, 'ge007.template'), 'rb') as f: d = fill(f.read(), rec, rom)
    if hashlib.sha1(d).hexdigest() != rec['sha1']: raise RuntimeError("the program did not come out right (damaged tool files?)")
    os.makedirs(dest, exist_ok=True)
    _write(os.path.join(dest, 'GoldenEye 007.arm'), d); _write(os.path.join(dest, 'ge007.dat'), archive(rom))
    log("  ge007.dat: %.1f MB" % (len(rom) / 1048576.0))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    if not os.path.exists(os.path.join(dest, 'ge007.ini')): shutil.copy2(os.path.join(data_dir, 'ge007.ini'), os.path.join(dest, 'ge007.ini'))     # keep the user's own edits
