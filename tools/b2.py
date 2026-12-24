"""BULWARK, the giant of stage 2: a two-legged guard machine of the company, heavy as a house. Something has moved into its cockpit
and outgrown it. One arm is a rotary cannon, the other a claw. It looks to the left."""
import numpy as np
from giant import *
import themes
from paint import Paint, tone
NAME = 'BULWARK'; W, H = 14, 11; ROAM = True; AT = (5, 2); BG = (8, 10, 22)
STEEL, PLATE, DARK, YEL, BLK, FLESH, SKIN, EYE, PUP, TOOTH, HOT, FLASH, GUN, MAW, DEAD, LEGM = range(1, 17)
MAT = {STEEL: M((84, 102, 142), .6, dirt=.8, bump=.25, scale=7, gloss=26, rim=.5), PLATE: M((164, 182, 212), .9, dirt=.6, bump=.2, scale=8, gloss=30, rim=.5), DARK: M((40, 48, 76), .5, dirt=.6, bump=.3, rim=.6), GUN: M((122, 138, 172), 1., dirt=.4, bump=.1, gloss=30, rim=.4),
    YEL: M((255, 170, 20), .3, .2, dirt=.3, bump=.1), BLK: M((30, 26, 40), .2, dirt=.3, bump=.1), FLESH: M((196, 32, 56), .3, .1, dirt=.9, bump=1., scale=5, gloss=12, rim=.1, crack=.05, vein=(60, 0, 20)), SKIN: M((226, 70, 74), .3, .12, dirt=.8, bump=.6, scale=4, gloss=14, rim=.1), MAW: M((52, 6, 24), .2, .2, dirt=.3, bump=.2),
    EYE: M((255, 186, 16), 0, 1.), PUP: M((50, 6, 22), .3, dirt=.1, bump=0), TOOTH: M((255, 226, 150), .3, .25, dirt=.2, bump=.1), HOT: M((236, 84, 60), 0, 1.), FLASH: M((255, 206, 70), 0, 1.), DEAD: M((96, 70, 40), .6, dirt=.4, bump=.1), LEGM: M((112, 130, 176), .8, dirt=.6, bump=.2, scale=7, gloss=26, rim=.5)}
AX, AY = 67, 86                                              # x = z = 0 in the picture: on the floor under its hull


def ik(a, b, l1, l2, s):
    """the joint between a and b for bones as long as l1 and l2; s: to which side it bends"""
    a, b = V(*a), V(*b); d = b-a; L = min(max(np.hypot(d[0], d[2]), 1e-3), (l1+l2)*.999); q = max(-1., min(1., (l1*l1+L*L-l2*l2)/(2*l1*L))); t = math.atan2(d[2], d[0])+s*math.acos(q); return V(a[0]+l1*C(t), (a[1]+b[1])/2, a[2]+l1*S(t))


def at(m, p): return m.T+m.R@(V(*p)*m.sc)                   # where a point of the piece in work is in the world
def leg(m, hip, foot, near, toe=0.):
    an = foot+V(3, 0, 8); kn = ik(hip, an, 19, 21, 1); y = 1 if near else -1; a, b = (LEGM, PLATE) if near else (DARK, STEEL)
    m.ell(DARK, hip, (9.5, 6, 9.5)); m.cap(a, hip, kn, 8.4, 7); m.cap(DARK, kn, an, 5, 5.4); r = math.degrees(math.atan2(an[0]-kn[0], kn[2]-an[2])); m.box(b, pt(kn, an, .52)+V(-3, y, 0), (6.4, 8.4, 9.6), 2, roll=-r)
    m.cyl(b, kn+V(0, y*2, 0), 7.4, 7, tilt=90, rnd=1.5); m.cyl(DARK, kn+V(0, 9, 0), 3.8, 1, tilt=90); m.cyl(b, kn+V(0, 10, 0), 1.4, .6, tilt=90)
    m.push(foot, roll=toe); m.box(a, (2, 0, 6), (11, 9, 4), 1.8); m.box(b, (-1, 0, 2.6), (15, 10.6, 2.8), 1.2); m.box(DARK, (-1, 0, .8), (15.6, 11, .9), .3)
    for k in (-6, 0, 6): m.cap(b, (-13, k, 3), (-19, k, 1.9), 3, 1.8)
    m.cap(DARK, (13, 0, 4), (18, 0, 2), 3.4, 2); m.pop()
def fire(m, p, s, ph=0.):
    p = V(*p); m.ell(HOT, p, (s, s*.7, s*.8)); m.ell(FLASH, p+V(0, s*.5, -s*.15), (s*.6, s*.5, s*.55))
    for i in range(5): x = (i-2)*s*.42; h = s*(1.9-.42*abs(i-2)+.5*S(ph*2+i*2.3)); m.limb(HOT, [p+V(x, 0, 0), p+V(x*1.15+s*.16*S(ph+i), 0, h*.6), p+V(x*.9+s*.45*S(ph+i*1.7+1), 0, h)], s*.4, s*.06); (i == 2) and m.cap(FLASH, p+V(0, s*.45, 0), p+V(s*.1*S(ph), s*.2, h*.62), s*.34, s*.06)


def bulwark(ph=None, b=0., lean=0., aim=0., recoil=0., spin=0., claw=0., reach=0., swell=0., open_=0., flash=0., tuck=0., spread=0., jet=0., wreck=0., glow=1.):
    """ph: where in its step; b: how far the hull sinks; lean: degrees forward; aim: how high the cannon points, degrees; claw: how far it is lifted; reach: how far
    it is put forward; swell: the thing inside breathes; open_: the cockpit; tuck: legs drawn in; wreck: 0..1"""
    m = Model(); hz = 47-b; hx = 2.; p = 0 if ph is None else ph*2*PI
    if ph is not None: hz += 2.2*C(2*p)-1.4; lean += 2*S(2*p)
    hip = [V(hx+4, s*11, hz-13) for s in (-1, 1)]; ft = []
    for s, q in ((-1, 0. if ph is None else (ph+.5) % 1), (1, ph or 0.)):
        if ph is None: f = V(1-s*(9+spread)+tuck*6, s*12, tuck*16)
        else: f = V(-15+60*q if q < .5 else 15-60*(q-.5), s*12, 0 if q < .5 else 9*S((q-.5)*2*PI)); f[0] += 1
        f[2] += (s-1)*1.5; ft.append(f)                       # the far foot stands on the same line of the screen
    leg(m, hip[0], ft[0], 0, tuck*18)
    m.push((hx, 0, hz), yaw=-20, roll=-lean, sc=1.1)
    # the far arm: a claw held over its head
    sh = V(0, -22, 6); el = V(-12-reach*8, -26, 22+claw*6-reach*8); wr = V(-36-reach*8, -20, 24+claw*12-reach*18); m.cap(DARK, sh, el, 6.4, 5.4); m.ell(STEEL, el, 7); m.cap(STEEL, el, wr, 5.4, 4.8); m.box(PLATE, pt(el, wr, .5)+V(0, 0, 3), (9, 5, 3.4), 1.4, roll=math.degrees(math.atan2(-(wr-el)[2], -(wr-el)[0]))*-1); m.cyl(PLATE, wr, 6.6, 3, roll=70)
    for k, (dx, dz, e) in enumerate(((-10, 6, -8), (-12, -4, -11), (-3, -10, -12))): q = wr+V(dx, k*2-2, dz); m.cap(PLATE, wr, q, 3.8, 3.2); spike(m, PLATE, q, q+V(-5+k*2, 0, e), 3.4)
    # hull
    m.box(STEEL, (4, 0, -1), (21, 17, 14), 5); m.box(DARK, (2, 0, -13), (14, 13, 5), 2); m.box(PLATE, (9, 0, 13.4), (17, 17.6, 2.6), 1.4, roll=4); m.box(DARK, (27, 0, 1), (7, 14, 11), 2)
    for y in (-7, 6): m.cap(DARK, (24, y, 10), (30, y, 25), 4.6, 4); m.tor(PLATE, (30, y, 25), 4, 1.4, roll=20); m.ell(HOT, (30.2, y, 25.6), (3, 3, 1.4)) if glow > .3 else None
    if jet: [m.ell(FLASH if k else HOT, (27, y, -12-k*3), (4.6-k*1.4, 4.6-k*1.4, 9-k*2.4)) for y in (-7, 7) for k in (0, 1)]
    # what sits in the cockpit: one great eye under the visor, a mouth below it
    w = 1+swell*.08; o = open_; f = o*7; m.tor(BLK, (-14, 0, 5), 13.4, 2.4, roll=-60); m.k = 2.5; m.ell(FLESH, (-17-f, 0, 6), (13*w, 14*w, 13*w)); m.ell(FLESH, (-8-f*.6, 5, 16+o*3), (11*w, 10*w, 8*w)); m.ell(SKIN, (3, 3, 17), (8*w, 9*w, 5.6*w)); m.ell(SKIN, (-23-f, 7, -7-o*4), (9*w, 9, 5.4)); m.k = 0
    m.ell(MAW, (-27-f, 9, -1-o*2), (7, 7, 2.8+swell*.7+o*4)); ex = V(-23-f, 12+o, 9+o*4); er = 6.4*w+o*1.6; m.ell(DEAD if wreck > .9 else EYE, ex, er); m.ell(PUP, ex+V(-4.6, 3.6, 0), (1.5+o*.6, 2, 4.4-o*1.4), yaw=-20); m.ell(EYE, (-12-f*.6, 15, 14+o*3), 2.7); m.ell(EYE, (-28-f, 3, 17+o*5), 2.4)
    for i in range(5): t = V(-34+i*4.4-f, 10+i*1.5, 1.5+o*2); spike(m, TOOTH, t, t+V(-.6, .6, -4.4-o*1.5), 1.6); t = V(-32+i*4.4-f, 11+i*1.2, -4.5-o*7); spike(m, TOOTH, t, t+V(-.4, .4, 3.8+o), 1.5)
    m.face = at(m, (-24-f, 9, 4+o)); m.push((-4, 0, 18), roll=-24+o*66); m.box(PLATE, (-12, 0, 1), (12.5, 14.6, 2.2), 1.2); m.box(YEL, (-23, 0, 1.4), (1.8, 13, 2.4), .6); m.pop()
    m.push((-8, 0, -10), roll=8-o*52); m.box(PLATE, (-12, 0, -2), (12, 15, 4), 2); m.pop()
    m.limb(FLESH, [(-10, 16, 10), (-2, 23, 17), (6, 28, 16), (11, 30, 7), (10, 30, 0)], 3., 1.4);
    m.pop(); leg(m, hip[1], ft[1], 1, tuck*18)
    # the near arm: a rotary cannon
    m.push((hx, 0, hz), yaw=-20, roll=-lean, sc=1.1); m.box(PLATE, (5, 22, 7), (13, 6, 10), 2.4)
    for k in range(4): m.box(YEL if k % 2 == 0 else BLK, (-5+k*6, 27.6, 7), (2.7, 1, 9), .3, roll=24)
    m.cap(DARK, (5, 25, 0), (5, 26, -9), 6, 6); m.push((5+recoil*6, 27, -11), roll=aim); m.box(STEEL, (0, 0, 0), (15, 7, 8), 2); m.box(PLATE, (1, 0, 7.6), (13, 6, 1.6), .6); m.box(DARK, (3, 7, 0), (8, .8, 3.4), .3); [m.box(GUN, (-2+k*3.4, 7.7, 0), (.9, .6, 2.6), .2) for k in range(4)]; m.ell(HOT, (-9, 7, 3), 1.7); m.cyl(DARK, (10, 0, -10), 8, 6, tilt=90, rnd=1.4); m.cyl(PLATE, (-17, 0, 0), 9, 3.4, roll=90, rnd=1); m.cyl(YEL, (-21.4, 0, 0), 8.2, 1.1, roll=90, rnd=.4)
    for k in range(6): a = k*PI/3+spin; m.cap(GUN, (-20, 5*S(a), 5*C(a)), (-54, 5*S(a), 5*C(a)), 2.5, 2.3)
    m.cyl(BLK, (-37, 0, 0), 4, 16, roll=90)
    for x in (-34, -50): m.cyl(DARK, (x, 0, 0), 8.2, 1.7, roll=90, rnd=.5)
    m.gun = at(m, (-40, 0, 0)); m.muz = at(m, (-57, 0, 0))
    if flash: m.ell(FLASH, (-57, 1, 0), (2+flash*3, 5*flash+2, 5*flash+2)); [m.cap(HOT, (-55, 1, 0), (-56-5*flash*C(a), 1, 13*flash*S(a)), 3, .6) for a in np.arange(-2, 3)*.62]
    m.limb(FLESH, [(-6, 6, 8), (-10, 8, 2), (-8, 7, -5), (-13, 5, -9)], 2, 1.2)
    m.pop()
    if wreck: k = wreck*9; [fire(m, q, r, k) for q, r in (((22, 12, 14), 9), ((-4, 20, 20), 6), ((12, 32, -4), 6), ((-14, 16, 22), 7))[:1+int(wreck*3.2)]]
    m.pop(); m.open = open_; return m


FILM = [('idle', dict()), ('idle', dict(b=1.6, swell=1., claw=.12, aim=-2))]+[('walk', dict(ph=i/6, spin=i*.35, aim=2*S(i*PI/3), claw=.15*S(i*PI/3), swell=.5+.5*S(i*2*PI/3))) for i in range(6)]
FILM += [('aim', dict(b=2, lean=-3, aim=2, swell=1., claw=-.2)), ('fire', dict(b=3.5, lean=-6, recoil=1., aim=5, flash=1., spin=.3, claw=-.4)), ('fire', dict(b=3, lean=-5, recoil=.6, aim=4, flash=.55, spin=.8, claw=-.3)), ('crouch', dict(b=14, lean=7, claw=-.6, reach=-.6, aim=-2, spread=5)), ('jump', dict(b=1, lean=6, tuck=1., aim=-14, claw=-.1, reach=-.4, jet=1)), ('land', dict(b=17, lean=2, claw=.9, aim=8, spread=9, swell=1.)),
    ('stun', dict(b=8, lean=5, open_=.9, aim=-11, reach=-.8, claw=-.7, glow=0.)), ('stun', dict(b=9.5, lean=6, open_=1., swell=1.4, aim=-11, reach=-.9, claw=-.9, glow=0.)), ('die', dict(b=11, lean=-7, wreck=.3, open_=.6, aim=-3, claw=-.8, reach=-.8)), ('die', dict(b=20, lean=9, wreck=.7, open_=.8, aim=4, claw=-.6, reach=-.4)), ('die', dict(b=27, lean=13, wreck=1., open_=.7, aim=13, claw=-1.7, reach=.2, glow=0.))]
def frame(i):
    m = bulwark(**FILM[i][1]); img, mask = photo(m, MAT, W*8, H*8, AX, AY, amb=(.20, .22, .36), sun=(1.12, 1.05, 1.0), back=(.14, .26, .62));     f, g = (where(Model(), q, AX, AY) for q in (m.face, m.gun)); return img, mask, [(*f, 14+round(3*m.open), 13+round(3*m.open)), (*g, 17, 9)]


def arena():
    """the hall where the walkers were kept: a crane rail with lamps above, a worn deck below, and what grows out of the cracks in it"""
    p = Paint(160, 128, seed=2); p.wrap = False; themes.plates(p, (66, 82, 116), 32, 16, .2, 3); n = p.noise(12, 4, seed=4); y0 = 104
    # above: a girder, a striped rail, lamps, cables
    p.slab(-4, 0, 164, 5, 10, (74, 90, 124), rim=1, top=(54, 66, 98), spec=.5); p.slab(-4, 9.4, 164, 15.6, 15, (150, 166, 200), spec=.6); p.stripes(p.rect(-4, 11, 164, 14.4) > .5, (244, 176, 36), (30, 28, 40), 10)
    for x in range(8, 160, 24): p.slab(x-2.4, 3, x+2.4, 10, 13, (96, 112, 148), spec=.5); p.paint(p.disc(x, 7, 1), (190, 204, 226), add=.8)
    p.hang(20, 2, 58, 2, 6, (28, 32, 50), 1.2, 13.5); p.hang(98, 2, 134, 3, 5, (30, 34, 52), 1.2, 13.5)
    for x, c in ((40, (170, 220, 255)), (120, (170, 220, 255))): p.slab(x-10, 5, x+10, 13, 20, (88, 100, 132), rim=1.2, spec=.5); p.paint(p.rect(x-8, 8, x+8, 13.4), c, h=21, glow=np.array(c)*1.05); p.lamp(x, 24, 30, c, 90, 1.5)
    p.blob(80, 8, 5, 5, (210, 40, 36), .6, base=17, glow=(120, 10, 12)); p.lamp(80, 14, 24, (255, 60, 40), 40, 1.1)
    # below: the deck
    m = p.y >= y0; p.G[m] = 0; p.S[m] = .4; p.H = np.where(m, 20, p.H); t = themes.hashy(np.floor(p.x/20), np.floor((p.y-y0-8)/8), 5); p.RGB = np.where(m[..., None], np.array((92, 106, 142))/255*(.7+.35*t+.25*n)[..., None], p.RGB)
    p.paint(m & (p.y > y0+8) & (((p.x % 20) < .9) | (np.abs(p.y-y0-16) < .5)), (30, 34, 54), add=-1.4); p.paint(m & (p.y > y0+8) & (np.hypot((p.x % 20)-2.6, ((p.y-y0-8) % 8)-2.4) < .8), (180, 194, 224), add=.8)
    for x in (30, 90, 130): q = p.rect(x-9, y0+10, x+9, y0+21) > .5; p.paint(q, (24, 20, 34), add=-4); p.paint(q & (((p.x-x) % 4.5) < 1.7), (112, 126, 160), add=3.4); p.lamp(x, y0+16, 22.5, (255, 90, 50), 22, 1.3); p.G += (q & (((p.x-x) % 4.5) >= 1.7))[..., None]*np.array((.62, .14, .08))*np.clip((p.y-y0-8)/12, 0, 1)[..., None]
    p.paint(m & (p.y < y0+2.2), (206, 222, 250), h=23.5, spec=.5); q = m & (p.y >= y0+2.2) & (p.y < y0+7.4); p.stripes(q, (244, 176, 36), (32, 28, 42), 12); p.G += (q & (((p.x+p.y) % 12) < 6))[..., None]*np.array((.42, .26, .03)); p.paint(m & (np.abs(p.y-y0-7.8) < .5), (28, 30, 46), add=-1)
    for P, r in (([(0, 121), (12, 112), (22, 114), (30, 107), (40, 109)], 3.4), ([(4, 127), (18, 122), (34, 124)], 2.6), ([(160, 114), (148, 109), (140, 113), (128, 108)], 3.2), ([(160, 125), (146, 119), (128, 123)], 2.8)):      # it has taken root here
        for i, (a, b) in enumerate(zip(P, P[1:])): p.tube(*a, *b, r*(1-i/len(P)), (186, 40, 60), base=20, spec=.7, r1=r*(1-(i+1)/len(P)), rough=1.2)
    for x, y, r in ((6, 107, 4.4), (12, 105.4, 2.8), (154, 106, 4), (147, 105.4, 2.4)): p.blob(x, y+1.5, r, r, (214, 60, 70), .8, base=20); p.blob(x-.6, y+.6, r*.42, 1.6, (255, 200, 40), .3, base=20+r, glow=(240, 170, 20))
    for r, c0, c1 in ((9, 1, 4), (9, 15, 18)):               # two ledges
        a, b = c0*8, c1*8+8; y = r*8; p.slab(a, y, b, y+6, 20, (110, 124, 160), rim=1, top=(70, 82, 116), spec=.5); p.paint(p.rect(a, y, b, y+1.8), (240, 190, 70), h=22, spec=.4)
    p.sun((-.3, -.8, .55), (150, 170, 230), .55); p.amb = np.array((.24, .27, .42)); return tone(p.render(), 1.6, 1.25)
PLAN = 'G 0 31 13; P 1 4 9; P 15 18 9'
