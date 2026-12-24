"""Pictures of real play to choose from. shots.py folder what(s3 or g5) [every n frames] [how many] [weapon,weapon] [first piece] -> folder/what_00.png ... and a sheet (VEY=1: with her)"""
import sys
from bot import *
a = sys.argv; out, what = a[1], a[2]; every = int(a[3]) if len(a) > 3 else 100; many = int(a[4]) if len(a) > 4 else 48; w = [int(q) for q in a[5].split(',')] if len(a) > 5 and a[5] != '-' else None; seg = int(a[6]) if len(a) > 6 else 0
os.makedirs(out, exist_ok=True); n = int(what[1:]); g = start(n if what[0] == 's' else 0, n if what[0] == 'g' else 0, seg, 0)
while g.get('wy') != 128: g.run(1)
[g.set('pl', 8, i, f) for i in (0, 1) for f in ('hpmax', 'hp')]
if w: [(g.set('pl', w[i], i, 'wpn'), g.set('pl', 1, i, 'mk')) for i in (0, 1)]; g.set('hud_new', 1)
if os.environ.get('VEY'): g.run(30); g.tap('e'); g.run(20)
b = Bot(g, 1); ims = []
while len(ims) < many:
    for _ in range(every): [g.set('pl', max(3, g.get('pl', i, 'hp')), i, 'hp') for i in (0, 1)]; g.hold(b.think()); g.run(1)
    if g.get('wy') != 128 or g.get('gst') in (4, 7): break
    ims.append(g.shot()); ims[-1].save(f'{out}/{what}_{len(ims)-1:02d}.png')
sheet(ims, 8, f'{out}/{what}.png', 1); print(what, len(ims))
