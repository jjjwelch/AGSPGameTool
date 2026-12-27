#!/usr/bin/env python3
"""make_picture.py FIRMWARE.img|logo.bmp -- the console's own LOADING... picture as C: loading_picture.h, copied into each port.

It is logo.bmp in the firmware's Rockchip resource block (RSCE), 40 x 264 and lying on its side; here it is turned upright (264 x 40) and cut
into rectangles of one grey, which is all a program needs to show it: one fill (or one scissored glClear) each. The result is checked against
the picture, pixel by pixel (but for a few levels of noise in its greys)."""
import os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
d = open(sys.argv[1], 'rb').read()
if d[:2] != b'BM':
    r = d.find(b'RSCE\0\0'); assert r >= 0, 'no resource block'
    e = d.find(b'ENTRlogo.bmp\0', r); assert e >= 0, 'no logo.bmp in it'
    off, size = struct.unpack('<II', d[e + 260:e + 268]); d = d[r + off * 512:r + off * 512 + size]
    open(os.path.join(HERE, 'logo.bmp'), 'wb').write(d)
off, w, h, bpp = struct.unpack('<I', d[10:14])[0], *struct.unpack('<ii', d[18:26]), struct.unpack('<H', d[28:30])[0]
assert bpp == 24
row = (w * 3 + 3) & ~3
p = np.frombuffer(d, np.uint8, row * abs(h), off).reshape(abs(h), row)[:, :w * 3].reshape(abs(h), w, 3)
if h > 0: p = p[::-1]
assert (p[..., 0] == p[..., 1]).all() and (p[..., 1] == p[..., 2]).all()
g = np.rot90(p[..., 0], -1)                     # a quarter turn clockwise: upright
raw = g.astype(int); vals = sorted(set(raw.ravel())); print('greys in it:', *vals)
g = g.copy()                                    # its noise (254 for 255 and the like) out: the greys that lie together become one
while vals:
    grp = [v for v in vals if v - vals[0] <= 5]; vals = vals[len(grp):]
    to = 0 if 0 in grp else 255 if 255 in grp else max(grp, key=lambda v: (raw == v).sum())
    g[np.isin(raw, grp)] = to
print('changed by at most', abs(g.astype(int) - raw).max(), 'of 255')
H, W = g.shape
used = g == 0; rects = []
for y in range(H):
    for x in range(W):
        if used[y, x]: continue
        v = g[y, x]; best = None; x1 = W        # the largest rectangle of this grey from here
        for y1 in range(y, H):
            n = x
            while n < x1 and g[y1, n] == v and not used[y1, n]: n += 1
            x1 = n
            if x1 == x: break
            a = (x1 - x) * (y1 - y + 1)
            if best is None or a > best[0]: best = (a, x1 - x, y1 - y + 1)
        rects.append((x, y, best[1], best[2], int(v))); used[y:y + best[2], x:x + best[1]] = True
t = np.zeros_like(g)
for x, y, a, b, v in rects: t[y:y + b, x:x + a] = v
assert (t == g).all()
rects.sort(key=lambda r: r[4])
s = '/* the LOADING... picture of the console\'s firmware (logo.bmp), as rectangles: x, y, width, height, grey. On black.\n * Made by AGSPGameTool build-tools/loading/make_picture.py. */\n#ifndef LOADING_PICTURE_H\n#define LOADING_PICTURE_H\n'
s += 'enum { LOADING_W = %d, LOADING_H = %d, LOADING_RECTS = %d };\nstatic const unsigned short kLoadingRects[LOADING_RECTS][5] = {\n' % (W, H, len(rects))
for i in range(0, len(rects), 8): s += '    ' + ' '.join('{ %d, %d, %d, %d, %d },' % r for r in rects[i:i + 8]) + '\n'
s += '''};

#ifdef GL_COLOR_BUFFER_BIT
/* in the middle of a W x H picture, as large as the firmware shows it (twice that on a 1080-line one): to the frame buffer that is bound */
static void loading_draw_gl(int W, int H)
{
    const int k = H >= 1000 ? 2 : 1, x0 = (W - LOADING_W * k) / 2, y0 = (H - LOADING_H * k) / 2;
    int i, grey = -1;

    glDisable(GL_SCISSOR_TEST);
    glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
    glEnable(GL_SCISSOR_TEST);
    for (i = 0; i < LOADING_RECTS; i++)
    {
        const unsigned short *r = kLoadingRects[i];
        if (r[4] != grey)
        {
            const float g = r[4] / 255.0f;
            grey = r[4];
            glClearColor(g, g, g, 1.0f);
        }
        glScissor(x0 + r[0] * k, H - y0 - (r[1] + r[3]) * k, r[2] * k, r[3] * k);
        glClear(GL_COLOR_BUFFER_BIT);
    }
    glDisable(GL_SCISSOR_TEST);
    glScissor(0, 0, W, H);
    glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
}
#endif
#endif
'''
open(os.path.join(HERE, 'loading_picture.h'), 'w').write(s); print(W, H, len(rects), 'rectangles')
