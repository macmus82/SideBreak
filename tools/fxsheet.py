"""The sprites that are always in memory: shots, flashes, sparks, pickups. Each piece is 8x16."""
import math, sys
import numpy as np
import spr
SS = 6


def cv(w=8, h=16): y, x = np.mgrid[0:h*SS, 0:w*SS]; return (x+.5)/SS, (y+.5)/SS, np.full((h*SS, w*SS), -9.)
def down(v, lv, w, h):
    """value field -> colours by levels"""
    a = np.where(v < -8, -9, v).reshape(h, SS, w, SS).mean((1, 3)); o = np.zeros((h, w), np.uint8)
    for i, t in enumerate(lv): o[a > t] = i+1
    return o
def seg(x, y, ax, ay, bx, by): dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); return np.hypot(x-ax-t*dx, y-ay-t*dy), t
def px(rows, w=8, h=16, y0=0):
    o = np.zeros((h, w), np.uint8)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in '123': o[y0+j, i] = int(c)
    return o


def streak(ang, ln, r):
    """a shot flying along ang (0 south, clockwise), bright in front"""
    x, y, v = cv(); dx, dy = -math.sin(ang), math.cos(ang); d, t = seg(x, y, 4-dx*ln/2, 8-dy*ln/2, 4+dx*ln/2, 8+dy*ln/2); q = (r*(.55+.45*t)-d)/r; return down(q*1.0+t*.9*(q > 0), (0.02, .55, 1.0), 8, 16)
def ball(r, cx=4, cy=8, w=8, h=16, lv=(0, .30, .62), sq=1.): x, y, v = cv(w, h); return down(1-np.hypot(x-cx, (y-cy)*sq)/r, lv, w, h)
def puff(r, seed, w=8, h=16, lv=(.0, .28, .6), cx=None, cy=None, rough=.45):
    x, y, v = cv(w, h); cx = w/2 if cx is None else cx; cy = h/2 if cy is None else cy; a = np.arctan2(y-cy, x-cx); g = np.random.default_rng(seed); q = sum(np.cos(a*k+g.uniform(0, 6.3))/k for k in (2, 3, 5))*rough*.6
    return down(1-np.hypot(x-cx, y-cy)/(r*(1+q*.5)), lv, w, h)
def star(r, n, seed, w=16, h=16, lv=(.0, .25, .55), thin=.75):
    x, y, v = cv(w, h); a = np.arctan2(y-h/2, x-w/2); g = np.random.default_rng(seed); d = np.hypot(x-w/2, y-h/2); sp = np.abs(np.cos(a*n/2+(0 if n == 8 else g.uniform(0, 3))))**6; return down(1-d/(r*(1-thin+thin*sp)+.01), lv, w, h)
def ringp(r, th, w=16, h=16, lv=(0, .45, .8)): x, y, v = cv(w, h); return down(1-np.abs(np.hypot(x-w/2, y-h/2)-r)/th, lv, w, h)
def dots(pts, w=16, h=16):
    o = np.zeros((h, w), np.uint8)
    for x, y, c, s in pts:
        for b in range(s):
            for a in range(s):
                if 0 <= int(y)+b < h and 0 <= int(x)+a < w: o[int(y)+b, int(x)+a] = c
    return o
def burst(k, n, seed, c=(3, 2, 1), r0=2., r1=7.):
    g = np.random.default_rng(seed); a = g.uniform(0, 6.283, n); q = r0+(r1-r0)*k*g.uniform(.5, 1, n); return dots([(8+math.cos(t)*z, 8+math.sin(t)*z, c[min(int(k*3), 2)] if i % 3 else c[min(int(k*3)+1, 2)], 2 if (k < .5 and i % 2) else 1) for i, (t, z) in enumerate(zip(a, q))])


SHEET = []
MIRROR = {'MUZ', 'RING', 'GATE'}     # the right half is the left one turned over
def add(name, img, pal):
    """pieces left to right"""
    n = 1 if name in MIRROR else img.shape[1]//8; SHEET.append((name, [img[:, i*8:i*8+8] for i in range(n)], pal))
def arc(a0, a1, r0, r1, cx=2, cy=8, w=16, lv=(0, .35, .7)):
    """a blade's trail: a crescent that fades towards where it came from"""
    x, y, v = cv(w, 16); a = np.degrees(np.arctan2(cy-y, x-cx)); d = np.hypot(x-cx, y-cy); t = np.clip((a-a0)/(a1-a0), 0, 1); m = (a > min(a0, a1)) & (a < max(a0, a1)); r = r0+(r1-r0)*.5; th = (r1-r0)*.5*np.sin(np.pi*np.clip(t*.92+.06, 0, 1))**.7; return down(np.where(m, (1-np.abs(d-r)/(th+.01))*(.35+.75*t), -1), lv, w, 16)


for i in range(5): add(f'TRACE{i}', streak(i*math.pi/8, 9 if i < 3 else 7.6, 1.55), 3)       # 0 = up and down ... 4 = left and right
add('HEART', px(['.11..11.', '13311331', '13333331', '13333331', '13233231', '.132231.', '..1331..', '...11...'], y0=5), 3); add('SKULL', px(['.111111.', '13333331', '13333331', '13113113', '13113113', '13333331', '.131131.', '.131131.', '..1111..'], y0=4), 3)
add('RAIN', px(['.....3..', '.....2..', '....32..', '....2...', '...32...', '...2....', '..32....', '..2.....'], y0=4), 4); add('FLAKE', px(['..3.....', '.323....', '..3.....'], y0=6), 3)
add('PELLET', ball(2.3), 3); add('ACID0', ball(3.7, lv=(0, .20, .48)), 7)
add('FLAME0', puff(2.6, 1), 3); add('FLAME1', puff(3.9, 2, lv=(0, .3, .7)), 3); add('FLAME2', puff(7.4, 3, 16, lv=(0, .25, .62)), 3); add('FLAME3', puff(7.2, 7, 16, lv=(.05, .5, .9)), 3)
def rocket(ang):
    """nose first along ang (0 south, clockwise): a red body, a white nose, fins and fire behind"""
    x, y, v = cv(16, 16); dx, dy = -math.sin(ang), math.cos(ang); u = (x-8)*dx+(y-8)*dy; w = np.abs((x-8)*dy-(y-8)*dx); o = np.full(u.shape, -9.)
    o[(u > -4) & (u < 7) & (w < 2.7-np.clip(u-3, 0, 9)*.6)] = 0; o[(u > -5) & (u < -1) & (w < 4)] = 0; o[(u > -4) & (u < 5.6) & (w < 1.7-np.clip(u-3, 0, 9)*.5)] = 1; o[(u > 2.4) & (u < 6) & (w < 1.5-np.clip(u-3, 0, 9)*.4)] = 2; o[(u > -7.6) & (u < -4) & (w < 1.6*(1+(u+4)/4.5))] = 2; return down(o, (-.6, .5, 1.4), 16, 16)
def blade():
    """the left half of a saw blade: hooked teeth, a bright rim, a hole in the middle"""
    x, y, v = cv(16, 16); d = np.hypot(x-8, y-8); a = np.degrees(np.arctan2(y-8, x-8)) % 360; r = 5.3+2.5*(1-(a % 36)/36); o = np.full(d.shape, -9.); o[d < r] = 0; o[d < r-1.] = 1; o[(d < 5.2) & (d > 3.4)] = 2; o[(d < 5.2) & (d > 4.) & ((a % 90) < 34)] = 3; o[d < 1.9] = 0; return down(np.where(o > 0, o-.5, np.where(o == 0, .2, -9)), (0, .45, 1.3), 16, 16)[:, :8]
add('SAW', blade(), 4); add('SHELL', px(['.11.', '1321', '1321', '1221', '.11.'], y0=6), 3)
add('GREN', px(['..1111..', '.132221.', '13322221', '12222211', '12222111', '.122111.', '..1111..'], y0=5), 3)
add('ROCKET0', rocket(0)[:, 4:12], 3); add('ROCKET1', rocket(math.pi/4), 3); add('ROCKET2', rocket(math.pi/2), 3)
add('MUZ', star(7.6, 8, 1, lv=(.0, .22, .5)), 3); add('SPARK', star(4.6, 6, 4, 8, lv=(0, .2, .45)), 3)
add('GORE0', burst(.25, 14, 3), 7); add('GORE1', burst(.6, 16, 4), 7)
add('BIT0', burst(.35, 12, 8), 3); add('BIT1', burst(1., 12, 9), 3)
RIBS = ['.11..11.', '13311331', '11133111', '13311331', '11133111', '13311331', '.113311.', '..1331..', '...11...']; GUTS = ['..11....', '.1131...', '..1311..', '...1131.', '..1131..', '.1131...', '.131....', '.1131.1.', '..11131.', '...111..']
add('RIBS', px(RIBS, y0=3), 3); add('GUTS', px(GUTS, y0=3), 3)      # right behind the pieces that make room for those of tools/gore.py: whatever flies whole has a number from T_HEAD on
add('ARC0', arc(-20, 95, 6.0, 13.6, 1, 13), 4); add('ARC1', arc(-88, 60, 6.4, 13.8, 1, 8), 4)
add('MED', px(['.111111.', '13333331', '13311331', '13111131', '13111131', '13311331', '13333331', '.111111.'], y0=8), 3)
add('CORE', px(['...11...', '..1331..', '.132231.', '13222231', '12233221', '.122221.', '..1221..', '...11...'], y0=8), 4)
add('BTN', px(['.333333.', '33113333', '32121222', '32112222', '32121222', '22112222', '.222222.', '........', '.333333.', '..3333..', '...33...'], y0=2), 3)           # B, now
add('RING', ringp(6.2, 2.0), 4); add('DUST', puff(6.6, 11, 16, lv=(.02, .45, .85), rough=.6), 2)
add('GO', px(['...1....', '...11...', '1111311.', '13333331', '13333331', '1111311.', '...11...', '...1....'], y0=4), 3)
FIRST = 16           # piece number of the first one: the marines come before it
OBPAL = [None, None, None, [(120, 24, 8), (255, 140, 24), (255, 244, 180)], [(24, 48, 140), (64, 184, 255), (232, 255, 255)]]


def build(pk):
    n = FIRST; data = b''
    for name, L, pal in SHEET: pk.define('T_'+name, n*2); pk.define('P_'+name, pal); data += b''.join(spr.tiles816(t) for t in L); n += len(L)
    assert n <= 64, n; pk.define('N_FX', n-FIRST); pk.add('FX', data); print('effects:', n-FIRST, 'pieces')


if __name__ == '__main__':
    from PIL import Image
    pal = {2: [(112, 120, 146), (244, 170, 98), (255, 246, 210)], 0: [(20, 24, 30), (62, 116, 62), (166, 214, 116)], 1: [(12, 14, 34), (52, 92, 176), (138, 196, 248)], 3: OBPAL[3], 4: OBPAL[4], 7: [(24, 70, 24), (110, 210, 40), (236, 255, 160)]}; row = []
    for name, L, p in SHEET: l = np.array([(60, 60, 84)]+pal[p], np.uint8); row += [l[np.pad(np.hstack(L), 1)]]
    W = 200; rows = []; cur = []
    for r in row:
        if sum(c.shape[1] for c in cur)+r.shape[1] > W: rows.append(np.hstack(cur)); cur = []
        cur.append(r)
    rows.append(np.hstack(cur)); a = np.vstack([np.pad(r, ((0, 0), (0, W-r.shape[1]), (0, 0))) for r in rows]); im = Image.fromarray(a); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
