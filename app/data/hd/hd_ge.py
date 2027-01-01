#!/usr/bin/env python3
"""hd_ge.py PACK OUT [--max 512] -- a texture pack for emulators (https://github.com/GhostlyDark/GoldenEye-007-HD: its folder, or a zip file)
made into ge007hd.dat, what the console's program reads (arm/src/tex_hd.c). Needs Pillow, numpy and etcpak (pip install pillow numpy etcpak).

The pack's pictures are named by what an emulator adds a texture's texels up to. They are made as large as is of use on the console: a quarter of
the pack's (that is 4 to 8 times what the game has) and at most --max texels; a power of two, with all the smaller copies. One without transparency becomes ETC1, half a byte a texel, which the
graphics chip reads as it is; others 16 bits a texel.

ge007hd.dat: "GEHD", version 1, the number of pictures, 0; then for each, sorted by the first two, 20 bytes: u32 sum, u8 format, u8 size (the N64's), u8 kind,
u8 levels, u16 width, u16 height, u32 where, u32 bytes; then the pictures, each at a multiple of 16."""
import argparse, os, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hdpack import ETC1, RGBA4444, RGBA5551, LA88, ROW8, etc1_of, fetch, listing, pot

# The explosion's and the smoke's frames. An emulator adds up some of what lies behind them in the memory too, so the pack has each many times over, once for
# every level; here they go by the frames themselves (the explosion's 14 columns of 16): sum here -> the pack's picture of the same frame.
FRAMES = {
    (0, 2): "C3E832A3 AA15A5FF 4933A7ED 1319F0FF 8D8DAC96 BC1DAB07 C06ABC96 756F0176 D57C21EC E9307A51 4962C3AE F79B2335 09E7DBEA 5FC633C5 "
            "D037AF84 51E438EA F07D0A3C 6B20B772 6FC9F8C3 59900E3E 67726467 0B3D08EE 5F45901D 3D40E44E 1CF628AA 4D0E3613 19A1794D AC3B9B14",
    (3, 1): "8115F80E F7E2FFD6 BBFD7C78 96C5D317 BEDBB52B EC00FFC7 47C31C6E B95998B8 D7936647 0D0F8B19 C076C5D7 004FE91B 8AD441C6 A601ACB0 "
            "542DAA6A 84A555A6 32BDCDF8 98ED66E0 CCAFFCF1 A08ABD03 BAFAD940 4834A0DA 53B21C91 73F3C575 A13C9387 3EF0268E C6E77DE6 46BABA4A",
}

def make(job):
    path, most, folder = job
    import numpy as np
    from PIL import Image
    im = Image.open(fetch(path)).convert("RGBA"); w, h = im.size
    if folder.startswith("UI/Gunbarrel"):
        return ROW8, 1, 1024, 4, np.asarray(im.resize((1024, 4), Image.LANCZOS))[..., 0].tobytes()
    if folder.startswith("UI/Letters"): top = 64                       # a letter is 8 x 12 or so, and shown three times as large
    elif folder.startswith("UI") or folder.startswith("Effects"): top = 256
    else: top = min(most, max(256, max(w, h) // 4))
    k = min(1.0, top / max(w, h)); W, H = max(4, min(most, pot(w * k))), max(4, min(most, pot(h * k)))
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3]
    clear = al.min() < 250
    if clear:   # what is seen through has a colour too, which the edge's texels are mixed with: that of its surroundings
        pre = np.dstack([a[..., :3] * al[..., None] / 255.0, al])
        small = np.dstack([np.asarray(Image.fromarray(pre[..., c]).resize((W, H), Image.BOX if w % W == 0 and h % H == 0 else Image.LANCZOS)) for c in range(4)])
        low = np.dstack([np.asarray(Image.fromarray(small[..., c]).resize((max(1, W // 16), max(1, H // 16)), Image.BOX).resize((W, H), Image.BILINEAR)) for c in range(4)])
        mean = pre.reshape(-1, 4).mean(0)
        col = np.where(small[..., 3:] > 8, small[..., :3] * 255.0 / np.maximum(small[..., 3:], 1), np.where(low[..., 3:] > 1, low[..., :3] * 255.0 / np.maximum(low[..., 3:], 1), mean[:3] * 255.0 / max(mean[3], 1)))
        cur = np.clip(np.dstack([col, small[..., 3]]), 0, 255)
        grey = np.abs(cur[..., 0] - cur[..., 1]).max() < 6 and np.abs(cur[..., 1] - cur[..., 2]).max() < 6
        hard = ((cur[..., 3] > 40) & (cur[..., 3] < 215)).mean() < 0.03
        kind = LA88 if grey else RGBA5551 if hard else RGBA4444
    else:
        cur = np.dstack([np.asarray(Image.fromarray(a[..., c]).resize((W, H), Image.LANCZOS)) for c in range(3)] + [np.full((H, W), 255, np.float32)]).clip(0, 255)
        kind = ETC1
    out, levels = b"", 0
    while True:
        ch, cw = cur.shape[:2]; u = np.rint(cur).astype(np.uint8)
        if kind == ETC1:
            pad = np.pad(u, ((0, max(0, 4 - ch)), (0, max(0, 4 - cw)), (0, 0)), "edge") if ch < 4 or cw < 4 else u
            pad = np.ascontiguousarray(pad); out += etc1_of()(pad.tobytes(), pad.shape[1], pad.shape[0])
        elif kind == LA88: out += np.ascontiguousarray(u[..., [1, 3]]).tobytes()
        else:
            v = cur.astype(np.float32)
            if kind == RGBA4444: q = np.rint(v / 17).astype(np.uint16); p = q[..., 0] << 12 | q[..., 1] << 8 | q[..., 2] << 4 | q[..., 3]
            else: q = np.rint(v[..., :3] * 31 / 255).astype(np.uint16); p = q[..., 0] << 11 | q[..., 1] << 6 | q[..., 2] << 1 | (v[..., 3] >= 128)
            out += p.astype("<u2").tobytes()
        levels += 1
        if cw == 1 and ch == 1: break
        if cw > 1: cur = (cur[:, 0::2] + cur[:, 1::2]) / 2
        if ch > 1: cur = (cur[0::2] + cur[1::2]) / 2
    return kind, levels, W, H, out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("pack"); ap.add_argument("out"); ap.add_argument("--max", type=int, default=512); ap.add_argument("--jobs", type=int, default=0)
    o = ap.parse_args(); files = {}; pack = listing(o.pack)
    for f in sorted(pack, key=lambda n: n.split("/")):
        if not f.lower().endswith(".png"): continue
        d = os.path.dirname(f)
        if d.startswith("Hacks") or "Fan Translations" in d or "Crosshair/" in d: continue       # other games made of this one, and things to choose from
        m = re.search(r"#([0-9A-F]{8})#(\d)#(\d)(?:#[0-9A-F$]+)?_", os.path.basename(f))
        if m: files.setdefault((int(m[1], 16), int(m[2]), int(m[3])), (pack[f], d))
    if not files: sys.exit("hd_ge: no pictures of the kind that this game's pack has (NAME#sum#format#size...) in %s" % o.pack)
    for (fmt, siz), t in FRAMES.items():
        t = t.split(); pic = {k: v for k, v in files.items()}
        for k in [k for k, v in files.items() if k[1:] == (fmt, siz) and v[1].startswith(("Effects/Explosion", "Effects/Smoke"))]: del files[k]
        for a, b in zip(t[0::2], t[1::2]):
            p = pic.get((int(b, 16), fmt, siz))
            if p: files[(int(a, 16), fmt, siz)] = p
    keys = sorted(files); jobs = [(files[k][0], o.max, files[k][1]) for k in keys]
    made = []
    with ProcessPoolExecutor(o.jobs or min(os.cpu_count() or 2, 61)) as ex:
        for v in ex.map(make, jobs, chunksize=4):
            made.append(v)
            if len(made) % 50 == 0 or len(made) == len(jobs): print("progress %d %d" % (len(made), len(jobs)), flush=True)
    head, body, at = b"", [], 16 + 20 * len(keys); at = at + 15 & ~15; first = at
    for k, (kind, levels, w, h, data) in zip(keys, made):
        head += struct.pack("<IBBBBHHII", k[0], k[1], k[2], kind, levels, w, h, at, len(data)); data += bytes(-len(data) & 15); body.append(data); at += len(data)
    with open(o.out, "wb") as f:
        f.write(struct.pack("<4sIII", b"GEHD", 1, len(keys), 0) + head); f.write(bytes(first - f.tell())); [f.write(b) for b in body]
    n = {}
    for m in made: n[m[0]] = n.get(m[0], 0) + 1
    print("%d pictures, %.1f MB; ETC1 %d, 4444 %d, 5551 %d, grey %d, rows %d" % (len(keys), at / 1e6, *(n.get(i, 0) for i in range(5))))

if __name__ == "__main__": main()
