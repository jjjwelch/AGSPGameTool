"""make.py VANILLA.z64 REMIX.z64 OUT  -- writes app/data/remix/remix.patch (see app/remix_conv.py). Needs gcc."""
import lzma, os, struct, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
with tempfile.TemporaryDirectory() as t:
    p = lambda n: os.path.join(t, n)
    subprocess.check_call(['gcc', '-O3', '-w', '-o', p('mk'), os.path.join(here, 'mkpatch.c')])
    subprocess.check_call([p('mk'), sys.argv[1], sys.argv[2], p('ops'), p('lit')])
    ops = open(p('ops'), 'rb').read(); lit = open(p('lit'), 'rb').read()
f = [{'id': lzma.FILTER_LZMA2, 'preset': 9, 'dict_size': 1 << 26}]
o = lzma.compress(ops); l = lzma.compress(lit, lzma.FORMAT_XZ, filters=f)
open(sys.argv[3], 'wb').write(b'RMXP' + struct.pack('<II', len(ops) // 12, len(o)) + o + l)
