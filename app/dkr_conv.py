"""Diddy Kong Racing (Diddy-Kong-Racing-X console port): slice the game's data out of the
user's own ROM and pair it with the build for that ROM version."""
import hashlib, os, shutil

ROMS = {   # sha1 -> (label, build, lut slice, data slice)
    '0cb115d8716dbbc2922fda38e533b9fe63bb9670': ('USA v1.0', 'dkr_v77.arm', (0xECB60, 0xECC30), (0xECC30, 0xAC9630)),
    '6d96743d46f8c0cd0edb0ec5600b003c89b93755': ('USA v1.1', 'dkr_v80.arm', (0xED0E0, 0xED1B0), (0xED1B0, 0xB8CFD0)),
}
SIZE = 12 * 1024 * 1024
OLD_INI = ('af1aa64803bd139b792e1ae7a94fbe21', '017e220be73885025109fbe8788ba8c9')

def load_rom(path):
    d = open(path, 'rb').read()
    if len(d) != SIZE: raise ValueError("ROM must be 12 MB (found %d bytes)" % len(d))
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

def build(rom_path, data_dir, dest, log):
    rom = load_rom(rom_path)
    sha = hashlib.sha1(rom).hexdigest()
    if sha not in ROMS:
        raise ValueError("this is not a Diddy Kong Racing (USA) v1.0 or v1.1 ROM (SHA-1 %s)" % sha)
    label, arm, (l0, l1), (d0, d1) = ROMS[sha]
    log("  ROM: Diddy Kong Racing %s" % label)
    os.makedirs(os.path.join(dest, 'data'), exist_ok=True)
    with open(os.path.join(dest, 'data', 'assets.lut.bin'), 'wb') as f: f.write(rom[l0:l1])
    with open(os.path.join(dest, 'data', 'assets.bin'), 'wb') as f: f.write(rom[d0:d1])
    shutil.copy2(os.path.join(data_dir, arm), os.path.join(dest, 'Diddy Kong Racing.arm'))
    shutil.copy2(os.path.join(data_dir, 'README.txt'), os.path.join(dest, 'README.txt'))
    old = os.path.join(dest, 'joymap.txt')                  # the earlier build's pad file: the game reads buttons.txt now
    if os.path.exists(old): os.remove(old)
    # keep the user's own edits; the settings files of the versions before, if nobody changed them, are replaced (the first asks for 480 lines)
    t = os.path.join(dest, 'dkr.ini')
    if not os.path.exists(t) or hashlib.md5(open(t, 'rb').read().replace(b'\r', b'')).hexdigest() in OLD_INI:
        shutil.copy2(os.path.join(data_dir, 'dkr.ini'), t)
