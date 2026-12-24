"""2: SITE THIRTEEN, the company's station on Verge, half overrun. From the gate through halls, labs and the bridge down to the head of the shaft;
the further in, the less of it belongs to the company. No sky bands: it is indoors, and the dusk stands in the windows."""
import math
import numpy as np
from plans import stage
from paint import SS
from themes import A, hashy, solid, inside, tops, plates, screen, fan, acid
from skies import ridge

S = stage('SITE THIRTEEN', 's2', gain=1.5, pals=('steel', 'ember', 'violet'), song='station')
# the gate: outside still, dusk behind the fence; two sentries and what flies over them
S.seg('''G 0 31 13; B 11 13 11 12; P 16 21 10; P 23 29 7
E mite 17 12; E guard 22 12; E guard 26 6; E drone 28 4; E mite 30 12''', out=146, fence=[(-4, 140)], gate=184, flood=[(30, 26), (112, 26)], red=[(224, 12)], locker=[(226, 2)])
# the hall behind it: lockers, a window, the first gun that turns by itself
S.seg('''G 0 31 13; B 5 6 11 12; P 9 16 9; B 20 24 11 12; P 26 31 9
E guard 11 12; E mite 13 8; E drone 16 4; E capsule 18 4 arc; E turret 22 10; E shielder 28 12; E mite 29 8''', window=[(66, 20, 140, 62)], locker=[(12, 5), (212, 4)], screen=[(170, 34, 26, 20, 0, 1)], red=[(232, 12)])
# air and coolant: fans as high as a man, two basins
S.seg('''G 0 31 13; W 6 11; P 7 10 10; P 13 17 8; W 18 25; P 19 21 10; P 23 25 8
E drone 9 4; E guard 15 7; E mite 14 12; E eyebud 15 10; E drone 20 5; E guard 24 7; E turret 28 12''', fan=[(68, 44, 24), (176, 40, 20)], pipe=[(16, 5), (28, 3)], bud=[(124, 72)], red=[(240, 12)], screen=[(228, 60, 18, 16, 1, 5)])
# the great hall: here they hold out for the first time
S.seg('''G 0 31 13; P 2 6 10; P 7 12 7; P 13 17 10
E HOLD 0 0 0; E CHECK 30 12''', window=[(14, 12, 146, 50)], sign=[(172, 26)], red=[(6, 12), (160, 12)], locker=[(196, 6)], grow=(.16, 250))
# the laboratory: somebody kept things in glass, and some of the glass is broken
S.seg('''G 0 31 13; G 9 19 11; P 11 17 7; B 24 25 11 12; P 26 31 8
E husk 8 12; E husk 11 10; E eyebud 14 9; E capsule 13 3 saw; E shielder 17 10; E sapper 22 12; E guard 29 7; E hound 28 12''', tank=[(26, 1, 0), (50, 2, 1), (188, 3, 0), (232, 1, 1)], bud=[(116, 64)], screen=[(98, 26, 28, 20, 1, 7)], red=[(168, 12)], grow=(.30, 120))
# the generator: the core still turns; high on the cable duct lies what somebody hid
S.seg('''G 0 31 13; X 7 11; P 12 15 9; P 17 19 5; B 22 28 4 5; B 23 24 11 12
E turret 14 8; E drone 10 5; E guard 17 12; E drone 21 6; E sapper 20 12; E shielder 26 12; E sapper 29 12; E mite 31 12; E LOG 26 3''', core=[(116, 54)], pipe=[(14, 4)], red=[(20, 12)], screen=[(222, 62, 20, 14, 1, 3)], grow=(.30, 236))
# where the crew slept
S.seg('''G 0 31 13; P 3 8 10; P 3 8 7; B 12 13 11 12; P 15 21 9; P 24 29 7
E husk 5 9; E husk 7 12; E hound 10 12 L; E eyebud 18 11; E hound 16 12; E sapper 22 12; E guard 27 6; E mite 26 12; E mite 30 12''', bunk=[(24, 72)], locker=[(100, 3)], window=[(186, 14, 240, 46)], bud=[(148, 80)], red=[(150, 12)], grow=(.48, 150))
# the bridge: somebody still gives orders here
S.seg('''G 0 31 13; P 3 8 10; P 11 16 8
E CAPT 0 0 guard; E CHECK 30 12''', window=[(20, 10, 140, 44)], desk=[(56, 1), (104, 2)], sign=[(176, 22)], red=[(6, 12), (152, 12)], locker=[(210, 4)], grow=(.38, 216))
# the floor has given way, and what comes up burns
S.seg('''G 0 31 13; W 6 10; G 11 14 11; W 15 22; P 16 18 10; P 20 22 8; G 26 31 11
E drone 8 5; E shielder 13 10; E eyebud 17 12; E capsule 16 4 cores; E drone 19 4; E guard 21 7; E eyebud 21 10; E turret 28 10; E hound 30 10''', fan=[(40, 40, 18)], bud=[(140, 88), (172, 72)], pipe=[(18, 4)], tank=[(236, 2, 1)], red=[(100, 12)], grow=(.62, 176))
# the head of the shaft: the door stands open, and it is warm down there
S.seg('''G 0 31 13; B 7 8 11 12; P 11 16 9; P 18 23 6; B 20 21 11 12
E shielder 9 12; E guard 14 8; E eyebud 13 11; E husk 16 12; E hound 22 10 L; E guard 21 5; E sapper 23 12; E hound 26 12; E shielder 28 12; E HEART 20 4''', lift=214, sign=[(20, 26)], bud=[(108, 80)], red=[(90, 12), (150, 12)], grow=(.70, 170, 214))

NIGHT, AMBER, RED, CYAN, GREEN, MEAT = (34, 42, 62), (246, 172, 40), (255, 40, 30), (80, 226, 214), (120, 240, 110), (112, 34, 62)
CO = (CYAN, GREEN)
def dusk(p, y0, y1):
    """what is seen outside: the last light over the jungle, the hills, the tops of the trees"""
    t = np.clip((p.y-y0)/(y1-y0), 0, 1); c = [np.interp(t, (0, .35, .62, .8, 1), v) for v in ((52, 132, 238, 255, 150), (22, 44, 104, 168, 70), (78, 92, 78, 96, 86))]; I = np.stack(c, -1)/255; n = p.noise(14, 4, sx=4.)
    I += np.clip((n-.55)*5, 0, 1)[..., None]*np.clip(.7-t, 0, 1)[..., None]*A((.5, .2, .12)); H = y1-y0; d = np.hypot(p.dx(92), p.y-y0-H*.5); I += np.exp(-(d/20)**2)[..., None]*A((.4, .2, .06)); I[d < 9] = A((255, 232, 176))/255
    for sd, amp, b, c in ((31, .34, .86, (118, 52, 96)), (32, .24, .96, (62, 32, 70)), (33, .16, 1.02, (22, 24, 44))):
        m = y0+H*(ridge(p.x, sd, amp, b)); m += (np.abs((p.x*.21) % 1-.5)*4 if sd == 33 else 0); q = np.clip((p.y-m)*1.5, 0, 1)[..., None]; I += (A(c)/255-I)*q
    return I
def outside(p, m, y0, y1, k=.8): I = dusk(p, y0, y1); p.H = np.where(m, 0., p.H); p.RGB[m] = 0; p.S[m] = 0; p.G[m] = I[m]*k
def window(p, x0, y0, x1, y1):
    p.slab(x0-5, y0-5, x1+5, y1+5, 9, (84, 96, 124), rim=1.6, top=(60, 70, 96), spec=.5); m = p.rect(x0, y0, x1, y1) > .5; outside(p, m, y0, y1+4); n = max(1, round((x1-x0)/34)); r = (p.dx(x0)+p.y*.6) % 58
    p.G[m & (r < 7)] += .10; p.G[m & (r > 10) & (r < 12)] += .10
    for i in range(1, n): x = x0+(x1-x0)*i/n; p.slab(x-1.6, y0, x+1.6, y1, 8, (54, 62, 86), spec=.4)
    p.slab(x0-7, y1+3, x1+7, y1+7, 12, (116, 128, 156), spec=.6)
    for i in range(n): p.lamp(x0+(x1-x0)*(i+.5)/n, y1-4, 22, (255, 140, 84), 62, .8)
def walls(p, deco):
    t, e = plates(p, NIGHT, 32, 28, .22, 3, off=16, spec=.22); n = p.noise(18, 4, seed=4); p.RGB *= (.66+.6*n)[..., None]
    m = (p.y > 80) & (p.y < 105); p.paint(m, A(NIGHT)*.74, add=2.6); u = p.x % 8; p.paint(m & (u < 1), A(NIGHT)*.4, add=-1.5); p.paint((p.y > 78) & (p.y < 81), (92, 104, 136), h=5, spec=.5)
    p.paint((p.y > 82.5) & (p.y < 84), (150, 104, 48))
    d = p.y < 9; p.paint(d, (30, 36, 56), h=12); p.paint((p.y > 7) & (p.y < 9.5), (76, 88, 118), h=14, spec=.5); p.paint(d & (((p.x+4) % 16) < 2), (56, 66, 92), add=1.5)
    for x in deco.get('beam', [0, 128]):
        p.slab(x-6, 9, x+6, 104, 8, (66, 76, 104), rim=2, top=(44, 52, 76), spec=.4)
        for y in range(16, 100, 14): p.paint(p.disc(x, y, 1.2), (130, 142, 170), add=.8)
def locker(p, x, n):
    for i in range(n): a = x+i*11; o = hashy(i, x) < .25; p.slab(a, 62, a+10, 104, 10, (70, 92, 112), rim=.9, top=(18, 20, 30) if o else (56, 76, 98), spec=.4, sink=5 if o else .8); [p.paint(p.rect(a+2.4, y, a+7.6, y+1), (22, 28, 42), add=-.6) for y in (67, 70, 73) if not o]; p.paint(p.rect(a+7, 82, a+8.4, 86), (236, 196, 110))
def tank(p, x, s, broken):
    """something floats in it. Or did"""
    c = A(GREEN); y0, y1, w = 22, 90, 11; m = p.rect(x-w, y0, x+w, y1) > .5; u = p.dx(x)/w; n = p.noise(6, 3); v = np.sqrt(np.clip(1-u*u, 0, 1)); p.H = np.where(m, 4+8*v, p.H); p.RGB[m] = A((20, 50, 44))/255; p.S[m] = .8
    if not broken:
        p.G = np.where(m[..., None], c/255*(.10+.30*v*(.5+n))[..., None], p.G); d = np.hypot(p.dx(x)*1.5, p.y-50-s)*1.; a = np.arctan2(p.y-50, p.dx(x)); q = m & (d < 12+3*np.sin(a*3+s)+2*np.sin(a*7)); p.G[q] = A((6, 26, 26))/255; q = m & (np.hypot(p.dx(x-3), p.y-45-s) < 1.6); p.G[q] = A((255, 240, 150))/255
        for i in range(5): p.blob(x-7+hashy(i, s)*14, 28+hashy(s, i)*56, 1, 1, (200, 255, 200), base=13, glow=(110, 220, 120))
        p.lamp(x, 60, 26, c, 58, 1.3)
    else:
        k = m & (p.y > y0+8+np.abs(p.dx(x)*1.3 % 9-4.5)*3) & (p.y < 74+np.abs((p.dx(x)*.9+3) % 11-5.5)*2.6); p.H[k] = 1; p.RGB[k] = A((22, 26, 40))/255; p.G[k] = 0; p.S[k] = 0; p.lamp(x, 88, 22, c, 34, .9); q = p.rect(x-w+1, 80, x+w-1, 90) > .5; p.G[q] = c/255*.35
    for y, h in ((y0-7, 8), (y1-1, 15)): p.slab(x-w-2, y, x+w+2, y+h, 15, (92, 104, 128), rim=1.4, top=(70, 80, 104), spec=.6)
    p.paint(p.rect(x-6, y1+4, x+6, y1+6), AMBER if broken else GREEN, h=15.4, glow=A(AMBER if broken else GREEN)*.8)
def core(p, x, y):
    """the generator: rings round a light"""
    for r, h, c in ((42, 5, (62, 72, 100)), (34, 9, (92, 104, 132)), (27, 5, (40, 48, 70)), (22, 11, (104, 116, 144))): p.paint(p.disc(x, y, r), c, h=h, spec=.5)
    a = np.arctan2(p.y-y, p.dx(x)); d = np.hypot(p.dx(x), p.y-y); p.paint((d < 41) & (d > 34) & (np.abs((a*8/math.pi) % 1-.5) < .16), (28, 34, 52), add=-3); q = d < 17; n = p.noise(5, 3); p.H = np.where(q, 1, p.H); p.RGB[q] = 0; k = np.clip(1.25-d/17, 0, 1)*(.7+.6*n)+.12*np.sin(d*1.6-a*2); p.G[q] = (A(CYAN)/255*np.clip(k, 0, 1)[..., None]*1.5+np.clip(k-.62, 0, 1)[..., None]*1.6)[q]
    for i in range(6): b = i*math.pi/3+.3; p.tube(x+math.cos(b)*18, y+math.sin(b)*18, x+math.cos(b)*44, y+math.sin(b)*44, 2.6, (112, 122, 148), base=9)
    p.lamp(x, y, 30, CYAN, 104, 2.)
def bunk(p, x0, x1):
    for x in (x0, x1): p.slab(x-1.5, 48, x+1.5, 104, 12, (104, 116, 142), spec=.5)
    for y in (56, 80):
        p.slab(x0, y-7, x1, y, 11, (120, 58, 56), spec=.1); p.blob(x0+7, y-7, 6, 3, (186, 178, 176), .1, sq=1.6, base=9); m = p.rect(x0+18, y-7, x1-2, y) > .5; p.paint(m, (104, 48, 52), add=1)
def desk(p, x, s): p.slab(x-17, 82, x+17, 104, 11, (72, 82, 108), rim=1.2, top=(50, 58, 82), spec=.4); screen(p, x-14, 62, 28, 16, CO[s % 2], s, 11); p.paint(p.rect(x-14, 84, x+14, 87), (30, 36, 52), h=12.); [p.paint(p.rect(x-13+i*4, 84.7, x-11+i*4, 86.2), (AMBER, RED, CYAN)[(i*s) % 3], glow=A((AMBER, RED, CYAN)[(i*s) % 3])*.9) for i in range(7)]
def sign(p, x, y):
    """13"""
    p.slab(x-3, y-3, x+31, y+27, 10, (66, 76, 102), spec=.4); p.paint(p.rect(x, y, x+28, y+24), (150, 26, 30), add=-.5, glow=(40, 2, 4)); G = ('.X..XXX.', 'XX....X.', '.X...XX.', '.X....X.', 'XXX.XXX.')
    for j, r in enumerate(G):
        for i, c in enumerate(r):
            if c == 'X': p.paint(p.rect(x+2+i*3, y+4+j*3.2, x+5+i*3, y+7.2+j*3.2), (255, 226, 206), glow=(130, 104, 96))
def beacon(p, x, y): p.slab(x-5, y-4, x+5, y, 15, (70, 78, 98)); p.blob(x, y+1, 4, 4, RED, .6, base=14, glow=A(RED)*1.1); d = np.hypot(p.dx(x), p.y-y-2); p.RGB *= (1-.6*np.exp(-(d/34)**2))[..., None]; p.G += np.exp(-(d/21)**2)[..., None]*A((.36, .015, .03))*(p.H < 14)[..., None]; p.lamp(x, y+8, 26, RED, 60, .9)
def gate(p, x):
    """the way in: two leaves as high as the wall, one of them pushed open from inside"""
    p.slab(x-32, 9, x+28, 104, 9, (76, 88, 116), spec=.4); p.slab(x-27, 16, x+23, 104, 10, (12, 12, 22)); p.H[p.rect(x-27, 16, x+23, 104) > .5] = 2
    for i in range(6): y = 18+i*14.4; p.slab(x-27, y, x-6, y+13, 8, (96, 108, 134), rim=1.2, top=(74, 86, 112), spec=.5); p.slab(x+7+i % 2, y, x+23, y+13, 8, (96, 108, 134), rim=1.2, top=(74, 86, 112), spec=.5)
    m = (p.rect(x-27, 88, x-6, 104) > .5) | (p.rect(x+8, 88, x+23, 104) > .5); p.stripes(m, (224, 160, 48), (40, 38, 50), 8); m = (p.rect(x-29, 9, x+25, 15) > .5); p.stripes(m, (224, 160, 48), (40, 38, 50), 8); p.lamp(x, 92, 14, RED, 60, 1.6)
def fence(p, x0, x1):
    q = (p.x > x0) & (p.x < x1) & (p.y > 58) & (p.y < 104); m = q & ((np.abs((p.x+p.y) % 8-4) < .5) | (np.abs((p.x-p.y) % 8-4) < .5)); p.paint(m, (70, 60, 88), h=6)
    for x in range(x0+8, x1, 32): p.slab(x-1.5, 50, x+1.5, 104, 9, (58, 50, 78), spec=.2); p.cable([(x, 51), (x-5, 45)], (58, 50, 78), 1., 9)
    for y in (47, 52, 58): p.cable([(x0, y), (x1, y)], (58, 50, 78), .6, 10)
def lift(p, x):
    """the head of the shaft: a round mouth in the wall, warm light from below"""
    p.slab(x-40, 9, x+40, 104, 9, (66, 74, 100), spec=.4); p.paint(p.disc(x, 66, 38), (104, 114, 140), h=13, spec=.6); d = np.hypot(p.dx(x), p.y-66); a = np.arctan2(p.y-66, p.dx(x)); p.paint((d < 38) & (d > 31) & (np.abs((a*7/math.pi) % 1-.5) < .2), (212, 150, 46), add=.3); q = (d < 31) & (p.y < 104); n = p.noise(8, 3); p.H = np.where(q, 0, p.H); p.RGB[q] = A((40, 18, 26))/255; t = np.clip((p.y-48)/56, 0, 1); p.G[q] = (A((255, 74, 46))/255*(t**1.5*(.5+.7*n))[..., None])[q]
    for i in range(5): xx = x-24+i*12; p.cable([(xx, 34+abs(i-2)*5), (xx, 104)], (16, 12, 22), 1.1, 4)
    p.lamp(x, 98, 16, (255, 84, 50), 90, 2.2)
def grow(p, g, much, at, hole=0):
    """the hive: it comes out of the corners, along the floor and the ceiling, thickest round column `at`"""
    n = p.noise(26, 4, seed=71); d1, d2, w = p.cells(17, sq=.75, seed=72); t = np.random.default_rng(3).random(w.max()+1)[w]; fib = np.clip(1-np.abs(p.noise(20, 2, seed=73, sx=.5)-.5)*9, 0, 1); far = np.abs((p.x-at+128) % 256-128)/128; edge = np.maximum(np.clip(1-p.y/52, 0, 1), np.clip((p.y-62)/42, 0, 1)); f = n*.9+edge*.42-far*.62+much*1.05-.94
    if hole: f = f-np.clip((41-np.hypot(p.dx(hole), p.y-66))/6, 0, 1)*2
    m = (f > 0) & ~solid(p, g); k = np.sqrt(np.clip(1-(d1/13)**2, 0, 1)); q = np.clip(f*6, 0, 1); p.H = np.where(m, np.minimum(p.H, 13)*.5+3+q*(2+k*6+fib*2), p.H); p.RGB = np.where(m[..., None], A(MEAT)/255*(.26+.34*k+.22*t+.42*fib)[..., None], p.RGB); p.S = np.where(m, .22, p.S); p.G[m] = 0; r = np.random.default_rng(int(at)+7)
    for i in range(int(3+much*12)):                                # cords from the ceiling, and what hangs on them
        x = at+r.normal(0, 26+60*much); y = 8.; x_ = x; L = r.uniform(16, 24+44*much); pts = [(x, y)]
        while y < 8+L: x_ += r.uniform(-2.4, 2.4); y += 4; pts.append((x_, y))
        p.cable(pts, (96, 28, 56), r.uniform(.8, 1.7), 13)
        if r.random() < .5: p.blob(x_, y+2, r.uniform(2.4, 4), 4, (190, 70, 84), .7, sq=.8, base=12, glow=(60, 12, 20))
    for i in range(int(much*7)):                                 # sacs on the floor that give a little light
        x = at+r.normal(0, 60); c = int(x//8) % 32; z = 13*8
        if g[13, c] != 1 or g[12, c] == 1: continue
        s = r.uniform(3.5, 6); p.blob(x, z-s*.8, s, s, (196, 76, 84), .8, sq=.85, base=9, glow=(76, 18, 26)); p.lamp(x, z-8, 22, (255, 80, 90), 30, .6)
def floor(p, g):
    m = solid(p, g); d = inside(p, m); n = p.noise(12, 3, seed=8); i = np.floor(p.x/16).astype(int) % 16; j = np.floor(p.y/8).astype(int); t = hashy(i, j//2, 9); p.H = np.where(m, 20, p.H); p.G[m] = 0; p.S[m] = .3; p.RGB = np.where(m[..., None], A((70, 80, 106))/255*(.62+.3*t+.4*n)[..., None], p.RGB)
    u, v = p.x % 16, p.y % 16; p.paint(m & ((u < .9) | (v < .9)), (30, 34, 50), add=-1.4); q = m & (p.y > 113) & (p.y < 120) & (u > 4) & (u < 12.5); p.paint(q, (34, 40, 58), add=-2); p.paint(q & ((p.y % 2) < .8), (84, 94, 120), add=1); p.paint(m & (np.hypot(u-2.8, v-2.8) < .8), (150, 160, 184), add=.6)
    for a, b, r, k in tops(g):
        x0, x1, y = a*8, b*8+8, r*8; q = (p.x >= x0) & (p.x < x1)
        if k == 2:                                                 # a catwalk
            p.paint(q & (p.y >= y) & (p.y < y+6), (72, 82, 108), h=20, spec=.5); z = q & (p.y > y+2.2) & (p.y < y+5.2); p.paint(z, (18, 20, 32), add=-4); w = (p.x-x0) % 8; p.paint(z & ((np.abs(w-(p.y-y-1.4)) < .8) | (np.abs(8-w-(p.y-y-1.4)) < .8)), (108, 118, 142), h=19); p.paint(q & (p.y >= y) & (p.y < y+1), (255, 236, 190), h=22, spec=.4); p.paint(q & (p.y >= y+1) & (p.y < y+2.4), AMBER, h=22)
            for x in (x0+2, x1-2): p.slab(x-1.4, y+6, x+1.4, y+9, 15, (84, 94, 120))
            continue
        if r < 13 and b-a < 8:                                     # something to hide behind
            e = np.where(g[r:, a] != 1)[0]; y1 = (r+(e[0] if len(e) else 16-r))*8; y1 = min(y1, 104); c = (92, 104, 130)
            for x in range(x0, x1, 16 if (x1-x0) % 16 == 0 else x1-x0): X = x+(16 if (x1-x0) % 16 == 0 else x1-x0); p.slab(x, y, X, y1, 22, c, rim=2, top=A(c)*.66, spec=.25); f = (p.x-x)/(X-x); h = (p.y-y)/(y1-y); p.paint((p.rect(x+2, y+2, X-2, y1-2) > .5) & ((np.abs(f-h) < .09) | (np.abs(1-f-h) < .09)), (214, 146, 36), h=21.6)
        p.paint(q & (p.y >= y) & (p.y < y+1.8), (214, 226, 244), h=23, spec=.5); p.paint(q & (p.y >= y+1.8) & (p.y < y+3), (26, 28, 42), add=-1); z = q & (p.y >= y+3) & (p.y < y+5); p.paint(z & ((p.x % 16) > 2) & ((p.x % 16) < 14), (210, 142, 34), add=.3)
        for s, c in ((x0, a-1), (x1, b+1)):                         # where it ends, it says so
            if 0 <= c < 32 and g[13, c] in (0, 3) and r == 13: z = (np.abs(p.x-s) < 14) & q & (p.y >= y+3) & (p.y < y+7); p.stripes(z, AMBER, (38, 36, 48), 8)
def pit(p, g):
    """behind a hole in the floor: more station, far below"""
    m = np.kron((g[13] == 0)*1., np.ones(8*SS))[None] > .5; m = m & (p.y > 104); p.paint(m, (14, 16, 28), h=0); p.paint(m & ((p.y % 7) < 1.2), (44, 52, 76), add=1); p.paint(m & ((p.x % 12) < 1.4), (34, 42, 64), add=2)
def paint(p, g, deco):
    walls(p, deco)
    if 'out' in deco:                                              # left of this column one is outside still
        X = deco['out']; o = p.x < X; outside(p, o, 0, 112, .8); leaf = p.noise(5, 3); q = o & (p.y > 80+p.noise(16, 3)*14-6); p.paint(q, (20, 32, 40), h=2+3*leaf); p.RGB[q] *= (.5+.9*leaf[q])[:, None]; p.slab(X-7, 0, X+7, 104, 14, (92, 104, 132), rim=2, top=(62, 72, 98), spec=.5)
    pit(p, g)
    for y, r in deco.get('pipe', []): p.tube(-20, y, 276, y, r, (108, 92, 92), base=6, bands=32, spec=.7)
    for x, y, r in deco.get('fan', []): p.lamp(x, y+8, 6, (90, 170, 255), r*2.4, 1.2); fan(p, x, y, r, (96, 108, 136)); p.lamp(x-r*.6, y-r, 30, (170, 206, 255), 60, 1.)
    for f, n in ((window, 'window'), (locker, 'locker'), (core, 'core'), (bunk, 'bunk'), (tank, 'tank'), (desk, 'desk'), (sign, 'sign'), (fence, 'fence')): [f(p, *a) for a in deco.get(n, [])]
    for f, n in ((gate, 'gate'), (lift, 'lift')): f(p, deco[n]) if n in deco else 0
    for x, y, w, h, c, s in deco.get('screen', []): screen(p, x, y, w, h, CO[c], s)
    for x, y in deco.get('flood', []): p.slab(x-1.4, y, x+1.4, 104, 8, (92, 98, 122)); p.slab(x-7, y-4, x+7, y+2, 14, (104, 112, 136)); p.paint(p.rect(x-6, y, x+6, y+2.4), (255, 240, 200), h=15, glow=(255, 236, 190)); p.lamp(x+8, y+12, 34, (255, 226, 180), 100, 1.7)
    if 'grow' in deco: grow(p, g, *deco['grow'])
    floor(p, g); acid(p, g)
    for x, y in deco.get('bud', []): [p.blob(x+i*4, y-1+abs(i)*.4, 4.4-abs(i), 4, (176, 66, 104), .7, base=16) for i in (-2, -1, 0, 1, 2)]
    for x, y in deco.get('red', []): beacon(p, x, y)
    if 'out' not in deco:
        for x in deco.get('lamp', [40, 88, 168, 216]):
            p.slab(x-10, 8, x+10, 12, 16, (84, 92, 112), spec=.5); p.paint(p.rect(x-8, 10.5, x+8, 12.6), (206, 228, 255), h=17, glow=(216, 234, 255)); p.lamp(x, 20, 30, (168, 200, 250), 84, 1.05)
    p.sun((-.3, -.85, .5), (160, 176, 224), .34); p.amb = A((.20, .23, .33))
