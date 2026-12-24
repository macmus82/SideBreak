"""BROODMOTHER: she hangs in the top of the shaft on her own threads, a sack of glowing eggs above, a small cruel face below, eight blades around her.
Seen from the front. Weak: the face and the sack (wide open when she lays)."""
import numpy as np
from giant import *
from paint import Paint, tone
NAME = 'BROODMOTHER'; W, H = 14, 11; ROAM = True; AT = (3, 2); BG = (3, 14, 20)
PLAN = 'G 0 31 13; P 2 5 10; P 14 17 10; P 8 11 7'
CHIT, CHI2, BLAD, JOIN, SAC, EGG, YOLK, EYE, MAW, SILK, FANG, FACE, FAC2 = range(1, 14)
MAT = {CHIT: M((74, 38, 124), .75, dirt=1.1, bump=.7, scale=4, rim=.5, gloss=20), CHI2: M((38, 20, 78), .5, dirt=.8, bump=.35, scale=3.5, rim=.5), BLAD: M((240, 226, 206), .8, dirt=.6, bump=.15, gloss=24, rim=.2), JOIN: M((190, 52, 84), .7, dirt=.7, bump=.5, scale=3),
    SAC: M((168, 52, 34), .3, .22, dirt=1.1, bump=.4, scale=4, gloss=24, vein=(120, 20, 30), crack=.03), EGG: M((255, 206, 84), .5, 1.), YOLK: M((190, 70, 30), .6, .3, dirt=.2, bump=0), EYE: M((255, 232, 110), 0, 1.), MAW: M((150, 20, 40), .8, .2, dirt=.4), SILK: M((190, 214, 220), .4, .25, dirt=.2, bump=0), FANG: M((255, 232, 180), .7, .1, dirt=.2, bump=.1), FACE: M((168, 32, 44), .8, dirt=.9, bump=.6, scale=3, rim=.2), FAC2: M((62, 10, 26), .4, dirt=.6, bump=.4)}
AX, AY = 56, 88
# where the knees and the points of her four legs on one side are: (knee x, z), (point x, z), from the top down
REST = ((27, 66, 49, 84), (39, 50, 54, 58), (44, 40, 43, 11), (27, 29, 21, 10))
def mother(sway=0., z=0., maw=.1, op=0., legs=REST, play=0., head=0., hot=1., full=1., tip=0.):
    """op: how far the sack is open; play: where the legs are in their small play; head: how far it hangs; hot: its light; full: how full the sack is"""
    m = Model(); s4 = lambda k: S(play*2*PI+k); q = V(sway, 0, z)
    a = q+V(-sway*.5, -8, 53); rx, rz = 25*(.72+.28*full), 22*(.62+.38*full)                                # the sack
    for x in (-7, -2.5, 2, 6.5): m.cap(SILK, a+V(x*.8, 0, rz-3), (x*1.5-sway, -8, 100), .8, .7)
    m.k = 2; m.ell(SAC, a, (rx, 18, rz)); m.k = 0
    for i, (x, zz, r) in enumerate(((0, 2, 5.6), (-10.5, 5, 5), (10.5, 4, 5.2), (-5.5, 12.5, 4.4), (6, 12.6, 4.2), (-6, -8, 4.8), (7, -7.5, 4.6), (-16.5, -3, 4), (17, -4, 3.8), (-15, 11.5, 3.2), (15.4, 11.4, 3.3), (0, -15, 3.8), (-12, -13, 3.2), (12.6, -13.4, 3.1))):
        x *= rx/25; zz *= rz/22; y = 18*math.sqrt(max(.05, 1-(x/rx)**2-(zz/rz)**2)); r *= (.9+.16*S(i*2.3+play*2*PI))*(.8+.2*full)*(1+.25*op); e = a+V(x*(1+op*.16), y-r*.35, zz); m.ell(EGG if hot > .35 else SAC, e, r)
        if r > 3.4: m.ell(YOLK, e+V(.6*S(i), r*.86, -.4), (r*.42, r*.3, r*.42))
    for s in (1, -1):                                                                                     # straps of shell that hold it, they open like a gate
        o = op*8
        for k, (z0, w) in enumerate(((17, .62), (7, .95), (-4, 1.), (-14, .78))):
            P = [a+V(s*(rx*w*math.sin(t)+o*.55*(1-t/1.7)), 19.5*w*math.cos(t)+.6, (z0+3*math.cos(t*2))*rz/22) for t in (.12+op*.5, .8+op*.3, 1.6)]; m.limb(CHI2, P, 1.0, 2.4)
        m.cap(CHIT, a+V(s*7, -4, rz-3), a+V(s*2, -2, rz+3), 5, 3); spike(m, CHIT, a+V(s*(rx-3), 2, 12*rz/22), a+V(s*(rx+7), 0, 20*rz/22), 3.4); spike(m, CHIT, a+V(s*(rx-1), 2, 1), a+V(s*(rx+8), 0, 4), 3.2)
    t = q+V(0, 5, 36); m.k = 2.5; m.ell(CHIT, t, (15, 12, 9)); m.ell(CHI2, t+V(0, 3, -5), (11, 10, 7)); m.k = 0       # the chest
    for s in (1, -1): m.ell(JOIN, t+V(s*10, 8, -3), (4, 4, 4))
    h = q+V(sway*.6, 16, 31-head*6); m.push(h, tilt=-head*26, roll=tip*14, sc=1.2)                       # the face
    m.k = 1.6; m.ell(FACE, (0, 0, 2.5), (11.4, 9, 8.6)); m.ell(FAC2, (0, 3, -4.6), (7.4, 7, 5)); m.k = 0
    m.ell(MAW, (0, 7.4, -5.6-maw*2), (3.6+maw*1.6, 3.4, 1.4+maw*4))
    for s in (1, -1):
        for x, zz, r, q_, ro in ((4.6, .8, 3.6, 2.2, 30), (9.3, 5.8, 2.5, 1.7, 44), (3.3, 7.6, 1.9, 1.4, 24)):
            y = 9*math.sqrt(max(.1, 1-(x/12)**2-((zz-2.5)/9.4)**2)); m.ell(FAC2, (s*x, y-1., zz), (r+1.2, 1.5, q_+1.2), roll=-s*ro); m.ell(EYE if hot > .3 else JOIN, (s*x, y+.4, zz), (r, 1.5, q_*(.55+.45*min(1, hot))), roll=-s*ro)      # slanted, the big ones in front
        spike(m, CHIT, (s*7, -1, 8), (s*12.5, -3, 17), 3.); spike(m, CHIT, (s*2.6, 1, 9), (s*4, 0, 16), 2.2)
        b = V(s*6., 7, -5); c = V(s*(7.6+maw*4), 10, -10-maw); d = V(s*(1.8+maw*4.5), 12, -16-maw*2); m.limb(FACE, [b, c], 3., 2.6); m.limb(FANG, [c, pt(c, d, .5)+V(s*1.6, .6, 0), d], 2.6, .6)
    m.pop()
    for s in (1, -1):
        for i, (kx, kz, px, pz) in enumerate(legs if isinstance(legs[0][0], (int, float)) else legs[0 if s > 0 else 1]):
            w = s4(i*1.4+(0 if s > 0 else 2.2)); hip = q+V(s*(10+(i in (1, 2))*2), 4-i*.5, 40-i*2.6); y = (-4, 0, 6, 13)[i]; kn = V(s*kx, y, kz+z*.7+w*1.6)+V(sway*.7, 0, 0); ft = V(s*(px-abs(w)*.6), y+(0, 2, 4, 6)[i], pz+w*1.8)
            m.cap(CHI2, hip, kn, 4.6, 3.6); m.cap(CHIT, pt(hip, kn, .35)+V(0, 1.6, 1.2), kn+V(0, 1, .6), 3.2, 4.1)
            d = ft-kn; n = V(d[2], 0, -d[0]); n = n/np.linalg.norm(n)*(-1 if n[0]*s < 0 else 1); P = [kn, pt(kn, ft, .3)+n*3.4, pt(kn, ft, .65)+n*2.8, ft]; m.cap(CHIT, kn, P[1], 3.8, 3.4); m.limb(BLAD, P[1:], 3.2, .5)
            spike(m, CHIT, kn, kn+n*3-d/np.linalg.norm(d)*8, 2.8); spike(m, BLAD, P[2], P[2]+n*4.4-d/np.linalg.norm(d)*3, 1.5)
    m.face = h; m.sack = a; m.mouth = h+V(0, 10, -8-maw*3); m.r = (rx, rz); return m
# poses of the legs
LAY = ((33, 72, 53, 84), (42, 54, 54, 66), (46, 38, 50, 12), (31, 27, 36, 10))                              # braced wide
COIL = ((20, 74, 37, 84), (30, 66, 45, 80), (35, 56, 47, 34), (28, 44, 36, 20))                            # drawn up, everything ready
STAB = ((25, 60, 36, 82), (34, 42, 30, 8), (25, 30, 17, 4), (17, 22, 6, 4))                                # all blades down
LIMP = (((22, 62, 38, 47), (32, 44, 37, 18), (30, 30, 31, 5), (19, 21, 22, 6)), ((25, 60, 43, 42), (34, 40, 42, 13), (32, 26, 27, 5), (20, 23, 15, 5)))
CURL = ((20, 58, 24, 40), (25, 42, 17, 25), (22, 28, 10, 18), (15, 18, 5, 12))                             # as dead spiders do
def between(a, b, k): return tuple(tuple(mix(np.array(p, float), np.array(q, float), k)) for p, q in zip(a, b))
FILM = [('idle', dict(play=i/4, sway=1.4*S(i*PI/2), z=C(i*PI/2), maw=.15+.1*S(i*PI/2))) for i in range(4)]
FILM += [('spit', dict(maw=.55, head=-.25, z=3, legs=between(REST, LAY, .5), hot=1.1)), ('spit', dict(maw=1., head=.12, z=1, legs=LAY, hot=1.2))]
FILM += [('lay', dict(op=.5, z=2, legs=between(REST, LAY, .6), maw=.4, head=.15)), ('lay', dict(op=1., z=3, legs=LAY, maw=.7, head=.25, hot=1.2, play=.3))]
FILM += [('pounce', dict(legs=COIL, z=5, head=-.2, maw=.3)), ('pounce', dict(legs=STAB, z=-4, head=.1, maw=1.))]
FILM += [('stun', dict(legs=LIMP, z=5, sway=-1.5, head=.55, tip=-.8, maw=.8, hot=.5)), ('stun', dict(legs=LIMP, z=4, sway=1.5, head=.65, tip=.8, maw=.9, hot=.5, play=.4))]
FILM += [('die', dict(legs=between(LIMP[0], CURL, .45), z=5, head=.6, tip=1.2, maw=1., op=1.2, hot=1.3)), ('die', dict(legs=between(LIMP[0], CURL, .8), z=4, head=.7, tip=1.4, maw=.8, op=1., full=.6, hot=.6)), ('die', dict(legs=CURL, z=5, head=.8, tip=1.6, maw=.5, op=.6, full=.15, hot=.2))]
def frame(i):
    k = FILM[i][1]; m = mother(**k); img, mask = photo(m, MAT, W*8, H*8, AX, AY, gain=1.2, key=(-.45, .35, .85), amb=(.22, .26, .40), back=(.25, .75, .8)); w = lambda p: where(m, p, AX, AY)
    return img, mask, [(*w(m.face), 13, 12), (*w(m.sack-V(0, 0, 5)), int(m.r[0]*.84), int(m.r[1]*.68))]
def arena():
    """the top of the shaft: an iron ring with her webs and eggs in it; below a grating over the acid"""
    p = Paint(160, 128, seed=3); p.wrap = False; n = p.noise(7, 3); r = np.random.default_rng(4); x, y = p.x, p.y; p.RGB[:] = np.array((30, 58, 66))/255; p.H[:] = 2
    p.slab(-9, -9, 169, 15.6, 9, (72, 112, 122), spec=.4); p.RGB *= (.7+.5*n)[..., None]; p.paint((y > 3) & (y < 10), (34, 62, 72), add=-3); p.paint((y > 12.6) & (y < 15.6), (176, 226, 216), h=12, spec=.6)
    for k in range(10): X = 8+k*16; p.slab(X-2.4, -4, X+2.4, 12.6, 12, (92, 136, 142), spec=.5); p.paint(p.disc(X, 9.6, 1.1), (200, 236, 226), add=.8)
    for a, b, s in ((6, 30, 6), (22, 60, 9), (48, 76, 6), (70, 118, 11), (90, 132, 7), (112, 158, 10), (136, 170, 6)): p.hang(a, 0, b, 2, s, (206, 222, 222), .8, 16)
    for X, Y, R in ((16, 7, 4.4), (24, 5, 3.2), (55, 6, 3.6), (97, 7.4, 4.6), (105, 4.6, 3.2), (89, 5, 2.8), (146, 6.6, 4.2), (138, 4.4, 2.8)): p.blob(X, Y, R, R, (236, 150, 60), .4, .85, 14, (150, 80, 16)); p.blob(X-.8, Y-.6, R*.45, 1.5, (255, 226, 130), 0, base=17, glow=(230, 180, 60))
    for X in (20, 97, 146): p.lamp(X, 10, 24, (255, 170, 70), 30, .8)
    f = y > 103.9; p.H[f] = 6; w = f & (y > 111); g = p.noise(5, 3, sx=2.4); p.RGB[w] = np.array((20, 74, 40))/255; p.G[w] = (np.array((70, 210, 60))/255*(.05+.85*np.clip(g*2.6-.9, 0, 1)*np.clip((y-109)/9, .3, 1))[..., None])[w]; p.S[w] = .5
    p.slab(-9, 104, 169, 110.6, 14, (56, 86, 104), spec=.4); p.paint((y >= 104) & (y < 106.2), (206, 246, 226), h=16, spec=.5); p.paint((y > 107.4) & (y < 109.4) & (x % 8 > 2) & (x % 8 < 6), (18, 40, 40), add=-3)
    for k in range(11): X = k*16; p.slab(X-2, 110, X+2, 130, 13, (38, 60, 78), spec=.3); p.cable([(X, 124), (X+8, 111), (X+16, 124)], (24, 42, 58), 1.2, 12)
    p.slab(-9, 122.6, 169, 126, 15, (50, 78, 94), spec=.5); [p.paint(p.disc(k*8+4, 124.3, .9), (190, 230, 220), add=.7) for k in range(20)]
    for X in (24, 72, 120, 150): p.lamp(X, 117, 26, (110, 255, 90), 36, .7)
    p.sun((-.3, -.8, .6), (190, 226, 235), .75); p.amb = np.array((.26, .36, .40)); return tone(p.render(), 1.45)
