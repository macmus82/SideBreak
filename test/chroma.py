"""One stage or giant on the Chromatic's own core (about 5 pictures a second): a bot plays, writes the console would drop are counted, pictures are kept.
usage: chroma.py stage stage|giant frames out.png [first piece]; GORE=0, 1, 2: how much blood"""
import os, sys, time
os.environ['CORE'] = 'chroma'
from bot import *
t0 = time.time(); n, what, N, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]; seg = int(sys.argv[5]) if len(sys.argv) > 5 else 0
os.environ['CHROMA_SEED'] = str(n); g = GB(boot=0); k = 0
while g.get('wy') != 128 or g.get('gst') > 3 or k < 60:        # the start clears the variables: say it again and again
    g.set('dbg_stage', n if what == 'stage' else 0); g.set('dbg_boss', n if what == 'giant' else 0); g.set('dbg_seg', seg); g.set('dbg_god', 1); g.run(1); k += 1
    if k == 40: g.watch()                                       # the console's own start-up program writes colours while it draws; not ours
    if k > 700: raise SystemExit(f'{what} {n}: BAD, never began')
if os.environ.get('GORE'): i = int(os.environ['GORE']); g.set('opt', (39, 7, 23)[i]); g.set('gore', i)
b = Bot(g, 3); ims = [g.shot()]; e = max(1, N//7); s0 = g.get('skipped'); cam = lambda: g.get('cam')+256*g.get('cam', 1)
for f in range(N):
    if g.get('wy') == 128: g.hold(b.think())
    g.run(1)
    if f % e == e-1: ims.append(g.shot())
s = g.seen(); bad = s['tiles']+s['palettes']+s['sprites']+s['wild']+s['copies']
print(f'{what} {n}: {"BAD" if bad else "clean"}, {k}+{N} pictures, camera {cam()}, kills {g.get("kills")}, bar {g.get("boss_bar")}, skipped {(g.get("skipped")-s0) & 255}', s, round(time.time()-t0), 's'); sheet(ims, 8, out, 1); sys.exit(bad > 0)
