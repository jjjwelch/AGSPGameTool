"""Smash Remix (console port): the mod's ROM is made here from the user's own Super Smash Bros. (US v1.0) ROM and the mod's patch
(remix.patch, made with build-tools/remix-patch), or taken as it is when the user already has that exact Smash Remix ROM."""
import hashlib, lzma, os, shutil, struct
import ssbx_conv

REMIX_SIZE = 65536000
REMIX_SHA1 = "aceb63b18ebcd0ad36bf0470768d897e81f2d6f8"

def _remix_rom(d):
    m = d[:4]
    if m == b'\x80\x37\x12\x40': return d
    b = bytearray(d)
    if m == b'\x37\x80\x40\x12': b[0::2], b[1::2] = d[1::2], d[0::2]
    elif m == b'\x40\x12\x37\x80':
        for k in range(4): b[k::4] = d[3 - k::4]
    else: raise ValueError("not an N64 ROM")
    return bytes(b)

def patch(rom, path):
    """remix.patch: 'RMXP', u32 count, u32 size of the packed operations, the operations (xz), the new bytes (xz).
    An operation: so many new bytes, then so many from the ROM (or, past its end, from what has been made already)."""
    with open(path, 'rb') as f:
        if f.read(4) != b'RMXP': raise ValueError("remix.patch is damaged: unzip the tool again")
        n, no = struct.unpack('<II', f.read(8))
        ops = struct.unpack('<%dI' % (n * 3), lzma.decompress(f.read(no)))
        new = lzma.decompress(f.read())
    base = len(rom); out = bytearray(); at = 0
    for i in range(0, n * 3, 3):
        lit, size, src = ops[i:i + 3]
        if lit: out += new[at:at + lit]; at += lit
        if not size: continue
        if src < base: out += rom[src:src + size]
        else:
            src -= base
            while size:                                  # it may reach into what it is making
                part = out[src:src + size]; out += part; size -= len(part); src += len(part)
    return bytes(out)

def add_options(p):
    """remix.ini from before the renderheight/renderwidth options: they are added, with the size it had; the rest stays"""
    with open(p, encoding='utf-8', errors='replace') as f: lines = f.read().split('\n')
    if any(l.strip().startswith('renderheight') for l in lines): return
    k = 1; keep = []
    for l in lines:
        if l.strip().startswith('renderscale'):
            try: k = max(1, int(l.replace('=', ' ').split()[1]))
            except (IndexError, ValueError): pass
        elif l.strip(): keep.append(l.rstrip())
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(['renderheight=%d' % (240 * k), 'renderwidth=%d' % (320 * k), 'stretch=0', 'border=1'] + keep) + '\n')

def build(rom_path, data_dir, dest, log):
    size = os.path.getsize(rom_path)
    if size == REMIX_SIZE:
        with open(rom_path, 'rb') as f: rom = _remix_rom(f.read())
        if hashlib.sha1(rom).hexdigest() != REMIX_SHA1:
            raise ValueError("this is another version of Smash Remix than the console build is made for. Pick your unmodified Super Smash Bros. (US) ROM instead: "
                             "the right version is made from it")
        log("  ROM: Smash Remix, the right version")
    elif size == 16 * 1024 * 1024:
        van = ssbx_conv.load_rom(rom_path); sha = hashlib.sha1(van).hexdigest()
        if sha != ssbx_conv.SSB64_US_SHA1:
            raise ValueError("this is not the US (NTSC-U) v1.0 release of Super Smash Bros. (expected SHA-1 %s, got %s)" % (ssbx_conv.SSB64_US_SHA1, sha))
        log("  ROM: Super Smash Bros. (US v1.0); adding Smash Remix to it ...")
        rom = patch(van, os.path.join(data_dir, 'remix.patch'))
        if hashlib.sha1(rom).hexdigest() != REMIX_SHA1: raise RuntimeError("the Smash Remix ROM did not come out right: unzip the tool again")
    else:
        raise ValueError("pick a Super Smash Bros. (US) ROM (16 MB) or the Smash Remix ROM (62.5 MB); this file has %d bytes" % size)
    os.makedirs(os.path.join(dest, 'saves'), exist_ok=True)
    t = os.path.join(dest, 'remix.z64')
    same = False
    if os.path.exists(t) and os.path.getsize(t) == REMIX_SIZE:
        with open(t, 'rb') as f: same = hashlib.sha1(f.read()).hexdigest() == REMIX_SHA1
    if same: log("  remix.z64 is there already")
    else:
        with open(t + '.tmp', 'wb') as f: f.write(rom)
        os.replace(t + '.tmp', t)
        log("  remix.z64 written (62.5 MB)")
    for n in ('Smash Remix.arm', 'remix.ini', 'README.txt'):
        p = os.path.join(dest, n)
        if n == 'remix.ini' and os.path.exists(p): add_options(p)    # keep the user's own edits
        else: shutil.copy2(os.path.join(data_dir, n), p)
