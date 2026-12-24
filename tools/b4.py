"""RAILWORM: an armoured worm as thick as a locomotive that rises beside the speeding train. It has eaten the line: rings of steel round its body,
bent rails in its back like spines, a headlamp grown into its brow, a furnace of a throat. Seen from the side, looking left; its neck is cut by the
picture's lower edge (its last row stands on the edge of the wagon). Weak: the throat, and the raw glowing seam in its neck."""
import numpy as np
from giant import *
from paint import Paint, tone
NAME = 'RAILWORM'; W, H = 13, 12; ROAM = True; CEIL = 16; AT = (6, 1); BG = (6, 8, 26)
PLAN = 'G 0 31 13; P 3 6 9; P 13 16 9'
STEEL, IRON, CHIT, CHI2, RUST, TOOTH, FLESH, FIRE, LAMP, GLASS, WOOD, THRO = range(1, 13)
MAT = {STEEL: M((150, 170, 206), 1., dirt=.7, bump=.15, scale=5, gloss=20, rim=.3), IRON: M((56, 70, 112), .8, dirt=.7, bump=.2, scale=4, rim=.4, gloss=20), CHIT: M((206, 54, 34), .7, dirt=.8, bump=.45, scale=4, rim=.05, gloss=16), CHI2: M((92, 14, 24), .4, dirt=.8, bump=.5, scale=3.5, rim=.05),
    RUST: M((226, 142, 60), .8, .1, dirt=.7, bump=.2, scale=3, rim=.05), TOOTH: M((255, 240, 208), .8, .1, dirt=.3, bump=.05, gloss=24), FLESH: M((214, 50, 36), .7, .15, dirt=.6, bump=.4, scale=3), FIRE: M((255, 158, 44), 0, 1.), THRO: M((40, 6, 16), .3, dirt=.5, bump=.3), LAMP: M((255, 226, 130), 0, 1.), GLASS: M((236, 150, 60), .5, .8, dirt=0, bump=0), WOOD: M((56, 60, 92), .2, dirt=.9, bump=.4)}
AX, AY = 62, 96
def aim(m, at, d, up=(0, 0, 1)):
    """a frame whose z looks along d and whose y is as much up as it can be"""
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross(up, z); x /= np.linalg.norm(x)+1e-9; m.push(at); m.R = m.R@np.stack([x, np.cross(z, x), z], 1); return m
def bez(P, t): a, b, c, d = [np.array(p, float) for p in P]; u = 1-t; return a*u**3+3*b*u*u*t+3*c*u*t*t+d*t**3, 3*(b-a)*u*u+6*(c-b)*u*t+3*(d-c)*t*t
def worm(head=(-20, 14, 62), look=(-.70, .70, -.12), arch=(6, -2, 74), belly=(20, -6, 34), maw=.35, spin=0., hot=1., lamp=1., bulge=None, gap=0., slack=0., sink=0.):
    """head: where its head is, look: where it looks; arch, belly: how the neck bends; maw: how wide; spin: the grinding; bulge: something comes up its throat (0..1); gap: how far its rings stand apart; slack: how the soft inside hangs out"""
    m = Model(); o = V(0, 0, -sink); f = np.array(look, float); f /= np.linalg.norm(f); hd = V(*head)+o; P = [V(15, -8, -14), V(*belly)+o*.5, V(*arch)+o, hd-f*8]; N = 8; m.neck = None
    for i in range(N):                                                                                    # the neck, from below up
        t = i/N; p, d = bez(P, t+.03); L = np.linalg.norm(d)/N*.62; R = 23-3*t
        if bulge is not None: R += 4*math.exp(-((t-bulge)/.16)**2)
        aim(m, p, d, (.35, .1, 1) if abs(d[2]) < 40 else (1, 0, .2)); raw = i == 4; m.ell(FLESH if raw else CHI2 if i % 2 else CHIT, (0, 0, 0), (R*(.94 if raw else 1), R*(.94 if raw else 1), L+1.5))
        if raw:
            m.neck = p.copy()
            for k in range(9): a = k*2*PI/9+.2; m.ell(FIRE if hot > .3 else FLESH, (R*.86*S(a), R*.86*C(a), 0), (3.6, 3.6, 2.8+gap*2))
        m.tor(CHI2 if i in (3, 4) else STEEL if i % 2 == 0 else IRON, (0, 0, L*(.9+gap*.4)), R-.6, 2.7)
        if not raw:
            for k in range(5): a = k*2*PI/5+i*.4+.3; m.ell(CHIT if i % 2 else CHI2, (R*.84*S(a), R*.84*C(a), -L*.1), (5.6, 5.6, L*.8))
        m.pop()
    lim = W*8-AX-3.
    for t, ln, a, b, wd in ((.07, 21, .9, .3, 0), (.25, 27, 1.1, -.5, 1), (.45, 25, .7, .6, 0), (.60, 27, .1, -.3, 1), (.76, 22, -.5, .5, 0), (.90, 17, -.7, -.5, 0)):       # rails it has eaten
        p, d = bez(P, t); d = d/np.linalg.norm(d); n = np.cross(d, V(0, 1, 0)); n /= np.linalg.norm(n); n = n if n[0]*1.+n[2]*.6 > 0 else -n; q = p+n*14+V(0, 6*b, 0); e = q+(n+d*.5*a)*ln*.55; g = e+(n*.4+d*a)*ln*.5; e[0] = min(e[0], lim-1); g[0] = min(g[0], lim)
        for off, mt, r in ((V(0, 1.6, .9), STEEL, 1.6), (V(0, -1., -1.3), IRON, 1.8)): m.limb(mt, [q+off, e+off, g+off], r, r)
        if wd: m.box(WOOD, pt(q, e, .8), (1.8, 5, 2.4), .4, roll=30)
    R = 22.5+maw*2; aim(m, hd, f)                                                                      # the head, z out of its mouth, y up
    m.k = 2; m.ell(CHIT, (0, 0, -7), (R-1, R-1, 13)); m.cyl(CHI2, (0, 0, 1), R-1, 6, rnd=3); m.k = 0
    for k in range(6):                                                                                    # plates of its helmet
        a = k*PI/3+PI/6; m.push((0, 0, 0)); m.R = m.R@rot('z', -math.degrees(a)); m.ell(CHIT, (0, R*.86, -1-maw), (7.6, 4.8, 10), tilt=-8-maw*16); m.cap(CHI2, (9.4, R*.80, -9), (9.4, R*.86, 4), 2.2, 2.2); m.pop()
    m.tor(CHIT, (0, 0, 6), R-1.6, 2.6); m.cyl(CHI2, (0, 0, 6.8), R-2.6, 1.2)
    ro = R*(.62+.2*maw); m.cyl(THRO, (0, 0, 7.6), R-3.4, 1.)
    ri = ro*(.40+.30*maw); m.ell(FIRE if hot > .3 else CHI2, (0, 0, 7.8), (ri+1.4, ri+1.4, 2.4))
    for k in range(6): a = k*PI/3-spin*1.4; q = V((ri+2.4)*S(a), (ri+2.4)*C(a), 9); spike(m, THRO, q, q+V(-(ri*.66)*S(a), -(ri*.66)*C(a), 2.6), 2.6)                       # the inner ring of teeth, black before the fire
    for k in range(9): a = k*2*PI/9+spin; q = V((R-3)*S(a), (R-3)*C(a), 8.4); l = 7-maw*2.8; spike(m, TOOTH, q, q+V(-l*S(a), -l*C(a), 4+maw*3.5), 3.3)                   # the outer ring
    if slack:
        for k, (x, y) in enumerate(((-4, -3), (3, -5), (0, -1))): m.limb(FLESH, [(x, y, 7), (x*1.2, y-3, 13+slack*3), (x*1.5, y-9-slack*(8+k*3), 14+slack*2)], 3.2, 2.)
    m.push((0, R*.98, -1), tilt=-6, sc=1.12); m.cyl(CHIT, (0, 1.5, 0), 7.4, 7, rnd=2.5); m.tor(RUST, (0, 1.5, 6.6), 7., 1.5); m.ell(LAMP if lamp > .5 else GLASS if lamp > .1 else IRON, (0, 1.5, 6.6), (6.4, 6.4, 3)); m.cap(CHI2, (-7, -3, -6), (-5, 2, 5), 2.6, 1.8); m.cap(CHI2, (7, -3, -6), (5, 2, 5), 2.6, 1.8); m.pop()
    m.pop(); m.head = hd; m.mouth = hd+f*12; return m
s4 = lambda i: S(i*PI/2)
FILM = [('idle', dict(head=(-19+2.4*s4(i), 14, 53+1.8*s4(i+1)), arch=(8+2*s4(i-1), -2, 69+1.5*s4(i+1)), belly=(17-2*s4(i), -6, 34), maw=.3+.12*s4(i+1), spin=i*PI/20)) for i in range(4)]
FILM += [('wind', dict(head=(4, 12, 57), look=(-.86, .48, .22), arch=(23, -4, 69), belly=(14, -8, 38), maw=.05, spin=.3, lamp=1.))]
FILM += [('bite', dict(head=(-27, 15, 48), look=(-.84, .52, -.22), arch=(4, -2, 73), belly=(20, -6, 30), maw=1., spin=.5, gap=.6, hot=1.2)), ('bite', dict(head=(-34, 15, 36), look=(-.82, .50, -.34), arch=(-4, -2, 72), belly=(20, -6, 34), maw=.75, spin=.9, gap=1., hot=1.2))]
FILM += [('spit', dict(head=(-9, 14, 54), look=(-.80, .56, .1), arch=(14, -2, 69), belly=(18, -6, 36), maw=.2, bulge=.72, gap=.5)), ('spit', dict(head=(-25, 15, 52), look=(-.80, .60, -.04), arch=(4, -2, 70), belly=(18, -6, 34), maw=1., spin=.3, bulge=.95, hot=1.3))]
FILM += [('stun', dict(head=(-23+3*i, 17, 31-i), look=(-.66, .62, -.52+.05*i), arch=(-6+2*i, -2, 70), belly=(20, -6, 44), maw=.95, spin=.2*i, gap=.9, slack=.7+.3*i, lamp=.3)) for i in range(2)]
FILM += [('die', dict(head=(-20, 16, 40), look=(-.74, .56, .3), arch=(6, -2, 70), belly=(18, -6, 34), maw=1., spin=.4, gap=1.4, slack=.4, lamp=.3, hot=1.4)), ('die', dict(head=(-22, 17, 22), look=(-.70, .58, -.4), arch=(0, -2, 58), belly=(20, -6, 34), maw=.9, spin=.5, gap=1., slack=.8, lamp=0., hot=.6)), ('die', dict(head=(-24, 18, 6), look=(-.60, .60, -.5), arch=(2, -2, 36), belly=(20, -6, 24), maw=.7, spin=.55, gap=.3, slack=.9, lamp=0., hot=.1))]
def frame(i):
    k = FILM[i][1]; m = worm(**k); img, mask = photo(m, MAT, W*8, H*8, AX, AY, gain=1.25, key=(-.5, .4, .8), amb=(.26, .26, .38), back=(.30, .42, .80)); w = lambda p: where(m, p, AX, AY)
    return img, mask, [(*w(m.head), 17, 18), (*w(m.neck), 16, 11)]
def arena():
    """above: the night, clouds torn by the speed, the wire and its hangers; below: the roof of an ore wagon"""
    a = ground(); a[:16] = np.tile(ceiling()[:16], (1, 2, 1))[:, :160]; return a
def ceiling():
    """it rushes by: 128 pixels wide, and its ends meet"""
    p = Paint(128, 128, seed=4); x, y = p.x, p.y; n = p.noise(5, 3, sx=5.); r = np.random.default_rng(6)
    p.RGB[:] = np.array((16, 22, 62))/255; p.G[:] = np.array((.02, .03, .11)); c = np.clip((n-.50)*5, 0, 1)*np.clip((17-y)/9, .25, 1); p.G += c[..., None]*np.array((.16, .22, .52))
    for k in range(13): p.paint(p.disc(r.uniform(2, 126), r.uniform(1, 11), r.choice((.5, .7))), (200, 210, 255), glow=(170, 180, 240))
    p.slab(-9, 1.6, 169, 3.4, 9, (96, 112, 160), spec=.6); p.slab(-9, 12.8, 169, 15.4, 12, (128, 150, 200), spec=.8)                    # the wires
    for k in range(4):
        X = 16+k*32; p.cable([(X-9, 3), (X, 13)], (90, 106, 150), .9, 10); p.cable([(X+9, 3), (X, 13)], (90, 106, 150), .9, 10); p.slab(X-2, 9, X+2, 15.8, 15, (150, 170, 214), spec=.7)
        for q in (4.4, 6.6, 8.6): p.blob(X, q, 2.7, 2, (214, 120, 52), .7, 1.6, 12)                          # insulators
    p.sun((-.35, -.75, .6), (180, 200, 255), .85); p.amb = np.array((.22, .26, .42)); return tone(p.render(), 1.4)
def ground():
    p = Paint(160, 128, seed=4); p.wrap = False; x, y = p.x, p.y; n2 = p.noise(9, 3)
    f = y > 103.9; p.H[f] = 6; p.G[f] = 0; p.RGB[f] = np.array((62, 72, 104))/255; u = x % 10; w = f & (y > 111) & (y < 122); p.H[w] = (9+2.6*np.cos((u-5)*.628))[w]; p.RGB[w] = (np.array((74, 86, 124))/255*(.7+.6*n2)[..., None])[w]; p.S[w] = .5        # corrugated iron
    p.slab(-9, 104, 169, 111, 15, (96, 110, 150), spec=.5); p.paint((y >= 104) & (y < 106.2), (222, 232, 255), h=17, spec=.6); [p.paint(p.disc(k*8+4, 108.8, 1.), (190, 204, 240), add=.8) for k in range(20)]
    p.slab(-9, 121.4, 169, 129, 14, (54, 62, 94), spec=.4); m = (y > 123) & (y < 127.4); p.stripes(m, (226, 150, 44), (34, 30, 44), 10)
    for X in (30, 110): p.slab(X-15, 109.6, X+15, 122, 17, (86, 98, 138), rim=1.6, top=(58, 68, 102), spec=.5); p.slab(X-7, 114, X+7, 116.4, 19, (170, 184, 220), spec=.8)      # hatches
    for X in (70, 150): p.slab(X-4, 111.6, X+4, 119, 17, (70, 60, 74), spec=.4); p.blob(X, 115.4, 2.8, 2, (255, 120, 40), .3, base=17, glow=(255, 130, 40)); p.lamp(X, 118, 24, (255, 140, 60), 16, .9)
    p.sun((-.35, -.75, .6), (180, 200, 255), .85); p.amb = np.array((.22, .26, .42)); return tone(p.render(), 1.4)
