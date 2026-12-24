"""4: NIGHT FREIGHT, along the roofs of a train that carries ore, weapons and worse through the mountains. The world flies past in three
bands; what lies under them is so near that it is only streaks. The screen moves by itself."""
import math
import numpy as np
from plans import stage
from paint import SS, pnoise
from themes import A, hashy, tops
from skies import cv, ramp, lay, small, glow

S = stage('NIGHT FREIGHT', 's4', bands=((2, 5, 2), (2, 4, 15), (2, 3, 62)), gain=1.5, pals=('steel', 'ember', 'pink'), song='freight', weather=3, auto=1)
# the last wagon: they come down from the bridge
S.seg('''G 0 31 13; P 9 14 10; X 20 23
E guard 13 9; E hound 17 12; E wasp 22 7; E guard 28 12; E hound 31 12''', wagon='bb', cabin=[(6, 62)], rail=[(188, 250)], lamp=[156, 204], vent=[(136, 1)])
# boxes on boxes
S.seg('''G 0 31 13; X 8 11; G 14 22 11; P 16 20 8; X 26 29
E wasp 10 7; E guard 13 12; E leaper 20 10; E guard 18 7; E capsule 16 5 rail; E shielder 24 12; E wasp 28 7''', wagon='srb', lamp=[24, 192], vent=[(52, 0)])
# ore: it glows a little, nobody has said why
S.seg('''G 0 31 13; X 5 9; P 6 8 10; G 12 20 12; G 14 18 11; X 23 27; P 24 26 10
E wasp 7 7; E hound 13 11; E ram 17 10; E drone 20 5; E hound 22 12; E wasp 25 7; E leaper 30 12''', wagon='sos', ore=[(130, 44, 22)], lamp=[20, 236])
# a long flat one: here they are caught
S.seg('''G 0 31 13; P 3 8 9; P 11 16 10
E HOLD 0 0 0; E CHECK 30 12''', wagon='f', rail=[(4, 80), (204, 252)], lamp=[28, 204], drill=[92], vent=[(236, 1)])
# containers, and a gun on the highest
S.seg('''G 0 31 13; X 8 11; G 14 25 11; G 18 22 9; P 28 31 10
E drone 11 5; E guard 15 10; E leaper 17 10; E turret 20 8; E hound 24 10; E shielder 27 12; E wasp 30 6''', wagon='sb', lamp=[40, 212], vent=[(20, 0)])
# the crane: its arm reaches over the gap; somebody has hidden something at the very top
S.seg('''G 0 31 13; X 7 10; P 13 22 9; X 15 19; P 25 29 6
E drone 8 5; E hound 12 12; E wasp 17 11; E guard 20 8; E wasp 18 5; E shielder 24 12; E leaper 28 12; E LOG 28 5''', wagon='rfs', crane=[(108, 212)], lamp=[30, 180], rail=[(168, 250)])
# tank wagons: what comes from behind has to jump as well
S.seg('''G 0 31 13; X 5 8; G 10 17 12; X 20 24; P 21 23 9; G 27 31 12
E hound 5 12 L; E wasp 7 6; E leaper 12 11; E hound 14 12 L; E capsule 17 5 swarm; E guard 22 8; E wasp 24 6; E leaper 28 11; E wasp 30 6''', wagon='sts', lamp=[24, 156, 240], crate=[(196, 1)])
# the cattle wagon. It isn't cattle
S.seg('''G 0 31 13; P 4 8 9; P 12 16 9
E CAPT 0 0 ram; E CHECK 30 12''', wagon='c', cage=[(22, 146)], lamp=[164, 236], vent=[(196, 1)])
# the armoured wagon
S.seg('''G 0 31 13; X 7 11; B 14 15 11 12; P 17 20 9; X 22 26; P 23 25 10; G 28 31 11
E drone 9 5; E shielder 13 12; E turret 15 10; E guard 19 8; E capsule 18 4 cores; E drone 20 5; E wasp 24 7; E turret 29 10; E guard 31 10''', wagon='saa', shield=[(100, 172)], lamp=[40, 180], rail=[(100, 170)])
# behind the engine: heat, smoke, and something on the rails that catches up
S.seg('''G 0 31 13; X 5 8; G 11 22 11; P 14 19 8
E hound 21 10 L; E drone 13 5; E guard 15 7; E ram 18 10; E leaper 21 10; E shielder 25 12; E wasp 26 6; E guard 28 12; E hound 31 12; E HEART 17 7''', wagon='ae', stack=[196, 222], fire=[(208, 100)], lamp=[24])

RUST, SLATE, AMBER, EDGE = (138, 54, 44), (60, 74, 108), (246, 172, 40), (204, 222, 255)
PEAKS = ((14, 9, 17), (40, 13, 24), (66, 8, 14), (96, 14.5, 27), (122, 9, 16), (150, 11, 20), (190, 13.5, 25), (218, 8, 15), (240, 11, 19))
def sky(h):
    """moon and stars | mountains | firs and signals going by"""
    x, y = cv(h); I = ramp(y, [(0, (10, 12, 44)), (12, (30, 36, 92)), (24, (78, 88, 160)), (31, (52, 66, 122)), (40, (50, 70, 128)), (48, (50, 70, 128))]); n = pnoise(h*SS, 256*SS, 7*SS, 3, 4, sx=6.); f = pnoise(h*SS, 256*SS, 3*SS, 5, 3); r = np.random.default_rng(6)
    for _ in range(46): sx, sy = r.integers(0, 256), r.integers(0, 13); I = lay(I, (np.abs(x-sx-.5) < .5) & (np.abs(y-sy-.5) < .5), ((214, 224, 255), (120, 134, 200))[r.integers(0, 2)])
    I = lay(I, np.where(y < 16, np.clip((n-.55)*8, 0, 1)*np.clip((y-4)/5, 0, 1)*.8, 0), (78, 88, 160)); I = np.where((y < 16)[..., None], glow(I, x, y, 176, 8, 15, (110, 130, 220), .45), I); I = lay(I, (6.6-np.hypot(x-176, y-7.6))*2, (246, 244, 222))
    for a, b, c in ((174, 6, 1.8), (179, 9.4, 1.4), (174, 10.6, 1.1)): I = lay(I, (c-np.hypot(x-a, y-b))*2, (190, 194, 206))
    b = (y >= 16) & (y < 32); top = np.full_like(x, 99.); who = np.zeros(x.shape, int); D = np.zeros_like(x)
    for i, (px, H, w) in enumerate(PEAKS): d = (x-px+128) % 256-128; q = 32-H+np.abs(d)*H/w+(f-.5)*2.4; who = np.where(q < top, i, who); D = np.where(q < top, d, D); top = np.minimum(top, q)
    H = np.array([q[1] for q in PEAKS])[who]; rock = ramp(y, [(16, (30, 36, 88)), (27, (36, 46, 100)), (31, (52, 66, 122))]); I = np.where((b & (y > top))[..., None], rock, I); s = b & (y > top) & (y < 32-H*.52+np.abs((D*.42) % 2-1)*3); I = lay(I, s & (D > (y-32+H)*.25), (214, 224, 252)); I = lay(I, s & (D <= (y-32+H)*.25), (112, 126, 196))
    b = y >= 32
    for px, c in ((40, (255, 84, 50)), (168, (255, 196, 90))):       # signals
        I = lay(I, np.where(b & (y > 33), (1.1-np.abs(x-px))*2, 0), (8, 14, 32)); I = lay(I, np.where(b, (3.4-np.maximum(np.abs(x-px-4), np.abs(y-36.5)))*2, 0), (8, 14, 32)); I = lay(I, np.where(b, (2.-np.hypot(x-px-4, y-36.5))*2, 0), c)
    for lo, sp, H0, H1, col in ((45, 8, 6, 10, (22, 34, 70)), (50, 12, 10, 16, (8, 14, 32))):
        N = int(256/sp)
        for i in range(N):
            if r.random() < .16: continue
            tx = i*256/N+r.uniform(-3, 3); H = r.uniform(H0, H1); d = np.abs((x-tx+128) % 256-128); t = (y-(lo-H))/H; I = lay(I, np.where(b & (t > 0), (np.clip(t, 0, 1)*H*.27*(.75+.8*((t*H/3.6) % 1))-d)*2, 0), col)
        I = lay(I, np.where(b, (y-lo+2)*2, 0), col)
    return small(I, h)

def streaks(p):
    """what is nearest flies past so fast that nothing is left of it but lines: the same all along, so it may stand still"""
    n = p.noise(3., 2, seed=3)[:, :1]; m = p.noise(8, 2, seed=4)[:, :1]; t = p.y; c = np.stack([np.interp(t, (48, 64, 84, 97, 104, 114, 128), v) for v in ((8, 10, 13, 17, 10, 10, 20), (16, 24, 31, 34, 18, 14, 24), (34, 46, 56, 58, 32, 28, 40))], -1)/255
    c = c*(.55+.9*n)[..., None]; q = np.clip((m-.56)*8, 0, 1)*np.clip((t-56)/8, 0, 1)*np.clip((102-t)/6, 0, 1); c = c+q[..., None]*A((.035, .075, .10)); p.G = c; p.RGB[:] = 0; p.H[:] = 0
    r = (t > 124) & (t < 125.4); p.G[r] = A((96, 112, 150))/255
def wheel(p, x): p.paint(p.disc(x, 126, 6.5), (42, 48, 68), h=17, spec=.5); p.paint(p.disc(x, 126, 4.4), (22, 24, 38), add=-1); p.paint(p.disc(x, 126, 1.6), (120, 132, 160), add=1)
def runs(g):
    o = []; c = 0
    while c < 32:
        if g[13, c] == 1:
            k = c
            while k < 31 and g[13, k+1] == 1: k += 1
            o.append((c, k)); c = k+1
        else: c += 1
    return o
def side(p, m, x0, x1, y0, y1, col, z=20, step=6):
    """corrugated steel with a frame round it"""
    u = np.mod(p.x-x0, step); n = p.noise(9, 3, seed=31); p.H = np.where(m, z+1.1*np.clip(np.sin(u/step*2*math.pi)*1.6, -1, 1), p.H); p.G[m] = 0; p.S = np.where(m, .25, p.S); p.RGB = np.where(m[..., None], A(col)/255*(.66+.5*n)[..., None], p.RGB)
    e = m & ((p.x < x0+2.5) | (p.x > x1-2.5) | (p.y > y1-2.5)); p.paint(e, A(col)*1.25, h=z+1.8, spec=.4)
def train(p, g, kinds):
    R = runs(g)
    for (a, b), (c, d) in zip(R, R[1:]):                           # couplings
        x0, x1 = b*8+8, c*8; p.tube(x0-2, 118, x1+2, 118, 2.4, (92, 104, 134), base=10); p.hang(x0, 111, x1, 111, 3, (44, 50, 72), 1., 9); [p.paint(p.disc(x, 118, 4), (120, 132, 160), h=15, spec=.6) for x in (x0+2, x1-2)]
    for (a, b), k in zip(R, kinds):
        x0, x1 = a*8, b*8+8; m = (p.x >= x0) & (p.x < x1) & (p.y >= 104) & (p.y < 121); col = dict(b=RUST, s=SLATE, r=RUST, f=(52, 60, 84), o=(74, 66, 92), t=(96, 106, 130), c=(96, 66, 48), a=(74, 84, 96), e=(70, 60, 74))[k]; side(p, m, x0, x1, 104, 121, col, 20, 8 if k in 'bsrc' else 32)
        f = (p.x >= x0+1) & (p.x < x1-1) & (p.y >= 121) & (p.y < 124); p.paint(f, (36, 42, 62), h=18)
        if k == 't':                                                # a round belly
            q = m & (p.y > 107); u = (p.y-107)/14; e = np.minimum(p.x-x0, x1-p.x) < 3; p.H = np.where(q, 18+7*np.sin(np.clip(u, 0, 1)*math.pi), p.H); p.paint(q, (104, 116, 146), spec=.7); p.paint(q & (np.mod(p.x-x0, 24) < 1.6), (52, 60, 86), add=1)
            for x in range(x0+20, x1-8, 48): p.paint(np.abs(p.dx(x))+np.abs(p.y-114) < 5, (236, 120, 40), add=.6)
        for x in range(x0+10, x1-6, 40): wheel(p, x); wheel(p, x+14) if x+14 < x1-4 else 0
        if k in 'aef': z = m & (p.y > 109) & (p.y < 114); p.stripes(z, AMBER, (34, 34, 46), 10) if k != 'f' else p.paint(z & ((p.x % 24) < 14), (150, 108, 48))
        if k == 'e': z = m & (p.y > 114) & (p.y < 119) & ((p.x % 12) < 7); p.paint(z, (120, 40, 20), glow=(196, 70, 24), add=-1)
def boxes(p, g):
    """what stands on the wagons and can be stood on"""
    for a, b, r, k in tops(g):
        x0, x1, y = a*8, b*8+8, r*8; q = (p.x >= x0) & (p.x < x1)
        if k == 2: continue
        if r < 13:
            y1 = min(104, 8*(r+int(np.argmax(np.append(g[r:, a] != 1, True))))); m = q & (p.y >= y) & (p.y < y1); c = (RUST, (52, 92, 104), SLATE)[int(hashy(a, r)*3)]
            if r == 12 or b-a < 2: c = (88, 98, 126)
            side(p, m, x0, x1, y, y1, c, 21, 6)
    for a, b, r, k in tops(g):
        x0, x1, y = a*8, b*8+8, r*8; q = (p.x >= x0) & (p.x < x1)
        if k == 2:
            p.paint(q & (p.y >= y) & (p.y < y+6), (76, 88, 118), h=20, spec=.5); z = q & (p.y > y+2.4) & (p.y < y+5.2); w = np.mod(p.x-x0, 8); p.paint(z, (12, 16, 32), add=-4); p.paint(z & ((np.abs(w-(p.y-y-1.4)) < .8) | (np.abs(8-w-(p.y-y-1.4)) < .8)), (108, 120, 148), h=19); p.paint(q & (p.y >= y) & (p.y < y+1), (255, 236, 190), h=22, spec=.4); p.paint(q & (p.y >= y+1) & (p.y < y+2.4), AMBER, h=22); continue
        p.paint(q & (p.y >= y) & (p.y < y+2), EDGE, h=23.4, spec=.5); p.paint(q & (p.y >= y+2) & (p.y < y+3.2), (20, 24, 40), add=-1.5)
        for s_, c in ((x0, a-1), (x1, b+1)):
            if 0 <= c < 32 and r == 13 and g[13, c] == 0: z = q & (np.abs(p.x-s_) < 12) & (p.y >= y+3.2) & (p.y < y+7.4); p.stripes(z, AMBER, (34, 34, 46), 8)
def posts(p, g):
    """ledges need something to rest on"""
    for a, b, r, k in tops(g):
        if k != 2: continue
        for c in (a, b):
            x = c*8+4; f = np.where(g[r+1:, c] == 1)[0]
            if len(f): p.slab(x-1.3, r*8+5, x+1.3, (r+1+f[0])*8, 11, (56, 66, 94), spec=.4)
def lamp(p, x, g):
    y = 8*int(np.argmax(g[:, int(x//8)] == 1)); p.slab(x-1.1, y-25, x+1.1, y, 12, (70, 80, 108), spec=.4); p.slab(x-4.5, y-29, x+4.5, y-24, 14, (70, 80, 108)); p.paint(p.rect(x-3.4, y-27.4, x+3.4, y-23.6), (255, 214, 130), h=15, glow=(255, 206, 120)); p.lamp(x+5, y-20, 30, (255, 178, 84), 60, 1.4)
def paint(p, g, deco):
    streaks(p)
    for x0, x1 in deco.get('rail', []):
        for y in (88, 95): p.cable([(x0, y), (x1, y)], (58, 68, 98), .8, 7)
        for x in range(x0, x1+1, 16): p.slab(x-1, 87, x+1, 104, 8, (70, 82, 114))
    for x, r, h in deco.get('ore', []):                             # a heap behind the way over it, with something in it that shines
        d1, d2, w = p.cells(8, seed=12); t = np.random.default_rng(1).random(w.max()+1)[w]; n = p.noise(12, 3); m = (p.y > 104-h*np.sqrt(np.clip(1-(p.dx(x)/r)**2, 0, 1))-n*8-(np.abs(p.dx(x)) < r)*4) & (p.y < 104) & (np.abs(p.dx(x)) < r+8); k = np.clip(1-d1/6, 0, 1); p.H = np.where(m, 6+k*7+t*3, p.H); p.RGB = np.where(m[..., None], A((70, 60, 92))/255*(.5+.6*t+.3*k)[..., None], p.RGB); p.G[m] = 0; q = m & (t > .72) & (k > .45); p.paint(q, (255, 196, 90), glow=(250, 160, 60), spec=.8, add=2)
        for i in (-1, 1): p.lamp(x+i*r*.6, 98-h, 20, (255, 150, 60), 54, 1.3)
    for x0, x1 in deco.get('cabin', []):                            # somebody has left the light on
        p.slab(x0, 60, x1, 104, 7, (112, 50, 42), spec=.3); p.paint((p.rect(x0, 60, x1, 104) > .5) & ((p.x % 8) < 1), (60, 26, 30), add=-1); p.slab(x0-4, 55, x1+4, 61, 11, (74, 86, 116), spec=.5); p.slab(x1-17, 68, x1-5, 104, 9, (74, 34, 34), spec=.2)
        for x in range(x0+6, x1-28, 18): p.slab(x-1, 69, x+13, 83, 10, (74, 86, 116)); p.paint(p.rect(x+1, 71, x+11, 81), (255, 196, 100), glow=(255, 190, 90)); p.paint(p.rect(x+5.4, 71, x+6.6, 81), (80, 60, 60), glow=(60, 40, 30)); p.lamp(x+6, 92, 22, (255, 170, 80), 40, 1.)
    for x in deco.get('drill', []):                                 # what Deepwell digs with, lying on its side
        u = np.clip((p.x-x)/66, 0, 1); r = 1.5+17.5*u**.8; v = (p.y-86)/r; m = (p.x > x) & (p.x < x+66) & (np.abs(v) < 1); p.H = np.where(m, 5+.7*r*np.sqrt(np.clip(1-v*v, 0, 1)), p.H); p.paint(m, (96, 108, 138), spec=.7); s = np.sin((p.x-x)*.52+v*1.3); p.paint(m & (s < -.35), (34, 40, 62), add=-2.5); p.paint(m & (s > .8), (184, 196, 224), add=1)
        p.slab(x+66, 64, x+78, 104, 12, (104, 116, 146), rim=1.6, top=(78, 90, 120), spec=.5); p.slab(x+78, 72, x+94, 104, 9, (156, 104, 40), rim=2, top=(122, 78, 32), spec=.3); [p.slab(x+c, 98, x+c+8, 104, 8, (70, 80, 108)) for c in (34, 54)]
    for x0, x1 in deco.get('cage', []):                             # bars, and eyes behind them
        p.slab(x0, 52, x1, 104, 6, (108, 50, 42), spec=.3); m = p.rect(x0+3, 57, x1-3, 101) > .5; p.paint(m, (10, 10, 20), h=1.); r = np.random.default_rng(x0)
        for x in range(x0+3, x1, 12): p.slab(x-1.2, 56, x+1.2, 102, 7, (112, 62, 54), spec=.4)
        for i in range((x1-x0)//24): x, y = x0+9+24*i+12*(i % 2), (68, 88, 76, 92)[i % 4]; [p.paint(p.disc(x+s, y, 1.5), (255, 130, 60), glow=(255, 132, 50)) for s in (-2.6, 2.6)]
        p.slab(x0-2, 50, x1+2, 55, 10, (150, 74, 58), spec=.4); p.slab(x0-2, 80, x1+2, 83, 9, (128, 62, 50), spec=.4)
    for x0, x1 in deco.get('shield', []): p.slab(x0, 70, x1, 104, 6, (58, 68, 84), rim=2, top=(46, 54, 72), spec=.4); [p.paint(p.disc(x, y, 1.3), (120, 132, 156), add=1) for x in range(x0+5, x1, 12) for y in (74, 100)]; p.paint(p.rect(x0+8, 82, x1-8, 86), (255, 90, 40), glow=(150, 40, 20))
    for x0, x1 in deco.get('crane', []):                            # mast, arm and cable
        p.slab(x0-9, 84, x0+9, 104, 12, (150, 100, 40), rim=1.6, top=(120, 78, 34), spec=.3); p.slab(x0-6, 88, x0+2, 95, 13, (30, 40, 60), spec=.7)
        for a, b, c, d in ((x0-4, 84, x1-4, 50), (x0+5, 84, x1, 56)): p.tube(a, b, c, d, 1.5, (190, 128, 44), base=9)
        for i in range(12): t = i/12; u = (i+1)/12; p.tube(x0-4+(x1-x0)*t, 84-34*t, x0+5+(x1-5-x0)*u, 84-28*u, .9, (160, 108, 42), base=8)
    for x, n in deco.get('crate', []):
        for i in range(n): p.slab(x, 104-(i+1)*15, x+17, 104-i*15, 8, (72, 66, 82), rim=1.6, top=(52, 50, 68)); p.paint(p.rect(x+2, 97-i*15, x+15, 99-i*15), (150, 100, 44))
    for x in deco.get('stack', []):                                 # funnels; the smoke lies flat behind them
        n = p.noise(7, 3, sx=5.); d = (p.x-x) % 256-256; y = 58-7*(1-np.exp(d/50)); q = np.clip(1-np.abs(p.y-y+(n-.5)*8)/(3+np.sqrt(np.abs(d))*.55), 0, 1)*np.clip(1+d/150, 0, 1)*(p.y > 48); p.G += q[..., None]*A((.34, .36, .50))*(p.H < 5)[..., None]; p.tube(x, 62, x, 110, 5, (66, 70, 94), base=4, spec=.4); p.slab(x-7, 60, x+7, 65, 12, (96, 104, 132), spec=.5); [p.paint((np.abs(p.dx(x)) < 5) & (np.abs(p.y-y) < 1), (246, 172, 40), add=.5) for y in (70, 74)]; p.lamp(x, 58, 20, (255, 120, 50), 34, 1.1)
    for x, k in deco.get('vent', []): p.slab(x-8, 92, x+8, 104, 12, (66, 78, 108), rim=1, top=(50, 60, 88), spec=.4); [p.paint(p.rect(x-6, y, x+6, y+1.2), (22, 26, 44), add=-2) for y in (94, 97, 100)]; p.blob(x, 90.5, 3, 3, (255, 60, 40), base=12, glow=(255, 50, 36)) if k else 0; p.lamp(x, 86, 20, (255, 60, 44), 36, 1.) if k else 0
    posts(p, g); train(p, g, deco['wagon']); boxes(p, g)
    for x in deco.get('lamp', []): lamp(p, x, g)
    for x, y in deco.get('fire', []): p.lamp(x, y, 22, (255, 120, 44), 70, 1.2)
    p.sun((.42, -.72, .6), (150, 180, 255), .72); p.sun((-.6, -.1, .6), (70, 90, 170), .25); p.amb = A((.20, .24, .40))
