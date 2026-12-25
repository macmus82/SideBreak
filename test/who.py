"""Choose your soldier: every way into a game with each of the two, back with B, and once more after a game. The one who was chosen must be the one who
comes in, also after the power was off. who.py [folder for pictures]"""
import sys
from multiprocessing import Pool
from gb import *
MODES = dict(new=0, run=1, rush=2, pick=3)
def go(g, n, k=''): g.run(n, set(k))
def key(g, k, n=26): go(g, 3, k); go(g, n)
def to_menu(g, mode):
    """from the title to the picture with the two"""
    key(g, 's', 20)
    for _ in range(MODES[mode]): key(g, 'r', 12)
    key(g, 'a', 40)
    if mode == 'pick': key(g, 'a', 30)
    key(g, 'a', 110)
def one(a):
    mode, who, out = a; g = GB(boot=0); g.watch(); go(g, 330); g.set('rec', 7, 4); to_menu(g, mode); bad = []; P = [g.shot()]
    key(g, 'b', 90); P.append(g.shot())                         # back to the menu, and in again
    key(g, 'a', 40)
    if mode == 'pick': key(g, 'a', 30)
    key(g, 'a', 110)
    for k in 'rlr' if who else 'rl': key(g, k, 30); P.append(g.shot())
    key(g, 'a', 60); n = 0
    while g.get('wy') != 128 and n < 200: key(g, 's', 21); n += 1
    go(g, 60); P.append(g.shot())
    if g.get('cur') != who: bad.append(('comes in', g.get('cur')))
    if g.get('lead') != who: bad.append(('leads', g.get('lead')))
    if mode == 'new':
        c = C.c_int(); p = L.m_dir(g.m, 2, C.byref(c)); mem = bytes(p[:c.value]); h = GB(boot=0); q = L.m_dir(h.m, 2, C.byref(c)); C.memmove(q, mem, c.value); go(h, 330); key(h, 's', 20); key(h, 'a', 200); n = 0
        while not (h.get('wy') == 128 and h.get('gst') == 0) and n < 200: key(h, 's', 21); n += 1
        go(h, 40)
        if h.get('cur') != who: bad.append(('after the power was off', h.get('cur')))
    s = g.seen(); bad += [(k, v) for k, v in s.items() if v and k in ('tiles', 'palettes', 'sprites', 'wild', 'over', 'torn')]
    if out: sheet(P, 4, f'{out}/who_{mode}{who}.png', 2)
    return mode, 'Vey' if who else 'Rusk', bad
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else ''; out and os.makedirs(out, exist_ok=True)
    with Pool(8) as p: R = p.map(one, [(m, w, out) for m in MODES for w in (0, 1)], 1)
    for m, w, b in R: print('ok  ' if not b else 'BAD ', m, w, *b)
    sys.exit(any(b for _, _, b in R))
