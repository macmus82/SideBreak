"""PALE BRUTE, the giant of stage 5: something like an ape, big as a house, that the company kept on ice. White hide, plates of ice grown into its back, blue
veins, tiny red eyes, fists like boulders; its chains are broken and the tag of the specimen still hangs from its neck. It looks to the left."""
import numpy as np
from giant import *
import themes
from paint import Paint, tone
NAME = 'PALE BRUTE'; W, H = 14, 11; ROAM = True; AT = (5, 2); BG = (6, 10, 26)
HIDE, HID2, FAR, SKIN, ICE, ICE2, EYE, MAW, TOOTH, CLAW, IRON, TAG, BLK, VEIN, SHARD, GLOW = range(1, 17)
MAT = {HIDE: M((192, 212, 232), .15, dirt=.9, bump=.9, scale=5, rim=.35, vein=(40, 90, 200), crack=.014), HID2: M((164, 180, 208), .2, dirt=.9, bump=1., scale=4, rim=.35), FAR: M((84, 104, 152), .2, dirt=.8, bump=.8, scale=5, rim=.5), SKIN: M((128, 104, 140), .3, dirt=.8, bump=.7, scale=4, rim=.2),
    ICE: M((70, 190, 240), 1.2, .28, .5, 34, dirt=.5, bump=.15, scale=6), ICE2: M((170, 236, 255), 1.4, .3, .5, 34, dirt=.3, bump=.1), EYE: M((255, 44, 34), 0, 1.), MAW: M((220, 30, 36), .3, .5, dirt=.5, bump=.4), TOOTH: M((250, 240, 206), .5, .15, dirt=.2, bump=.1), CLAW: M((60, 66, 96), .6, dirt=.4, bump=.2, rim=.5),
    IRON: M((112, 100, 112), .8, dirt=.8, bump=.3, rim=.4), TAG: M((250, 48, 36), .4, .5, dirt=.2, bump=0), BLK: M((22, 20, 36), .2, dirt=.2), VEIN: M((60, 130, 240), .3, .4, dirt=.2), SHARD: M((120, 220, 255), 1.2, .5, .5, 34, dirt=.2, bump=.05), GLOW: M((190, 240, 255), 0, 1.)}
AX, AY = 60, 87


def ik(a, b, l1, l2, s):
    """the joint between a and b for bones as long as l1 and l2; s: to which side it bends"""
    a, b = V(*a), V(*b); d = b-a; L = min(max(np.hypot(d[0], d[2]), 1e-3), (l1+l2)*.999); q = max(-1., min(1., (l1*l1+L*L-l2*l2)/(2*l1*L))); t = math.atan2(d[2], d[0])+s*math.acos(q); return V(a[0]+l1*C(t), (a[1]+b[1])/2, a[2]+l1*S(t))
def at(m, p): return m.T+m.R@(V(*p)*m.sc)                   # where a point of the piece in work is in the world


def fist(m, p, near, open_=0., yaw=0., tilt=0.):
    a = HIDE if near else FAR; m.push(p, yaw=yaw, roll=tilt); m.k = 2; m.ell(a, (0, 0, 9), (12, 10.5, 9.5)); m.k = 1.
    for k in range(4): y = -7.4+k*5; m.ell(a, (-9-open_*5, y, 7+open_*5), (5.2, 3.2, 5.4)); m.ell(SKIN if near else FAR, (-8.4-open_*9, y, 2.6+open_*4), (4.4, 2.9, 2.8))
    m.ell(a, (-1, 10, 6), (6, 3.6, 4.6)); m.k = 0
    for k in range(4): y = -7.4+k*5; m.ell(CLAW, (-12.6-open_*9, y, 9.4+open_*3), (1.6, 2, 2.2))
    m.pop()
def arm(m, sh, w, near, open_=0., bend=1, tilt=0.):
    a, b = (HIDE, HID2) if near else (FAR, FAR); w = V(*w); wr = w+V(4, 0, 15); el = ik(sh, wr, 25, 25, bend); m.k = 3; m.ell(a, sh, (14, 11, 14)); m.cap(a, sh, el, 10.5, 8.6); m.cap(b, el, wr, 9.6, 8.4); m.k = 0
    if near: m.limb(VEIN, [pt(sh, el, .3)+V(-2, 9.4, 0), pt(sh, el, .7)+V(1, 9.2, 0), pt(el, wr, .2)+V(-2, 9.6, 0), pt(el, wr, .8)+V(-1, 8.6, 0)], 1., .7)
    for k in range(3): q = V(*pt(el, wr, .05+k*.28)); d = V(9, 0, 5); spike(m, ICE if near else FAR, q+V(4, 2, 0), q+V(4, 2, 0)+d*(1.2-k*.2), 4-k*.5)          # ice along the forearm
    r = math.degrees(math.atan2(wr[0]-el[0], el[2]-wr[2])); m.tor(IRON, pt(el, wr, .78), 9.2, 2, roll=-r); fist(m, w, near, open_, tilt=tilt); return el
def leg(m, hip, ft, near):
    a, b = (HIDE, HID2) if near else (FAR, FAR); ft = V(*ft); an = ft+V(5, 0, 6); kn = ik(hip, an, 17, 16, -1); m.k = 3; m.cap(a, hip, kn, 12, 9); m.cap(b, kn, an, 7.6, 6.4); m.k = 1; m.ell(b, ft+V(-1, 0, 4), (11, 8, 4.6)); m.k = 0
    for k in (-4.6, 0, 4.6): m.ell(CLAW, ft+V(-11.4, k, 2.4), (3, 2, 2.2))


def brute(ph=None, b=0., lean=0., head=0., jaw=0., nod=0., L=None, R=None, open_=0., tuck=0., block=None, spread=0., dead=0., puff=0., bl=1, br=1, tl=0., tr=0., chips=0., dx=0.):
    """b: how far it sinks; lean: degrees forward; L, R: where the far and the near fist are (None: on the ground in front of it); block: the ice it lifts; dx: pushed back in its picture, to make room for its reach; ph: where in its step"""
    m = Model(); m.push((dx, 0, 0), sc=1.1); p = 0 if ph is None else ph*2*PI; z = 44-b
    if ph is not None: z += 2.4*C(2*p)-1.4; lean += 3*S(2*p); nod += 5*S(2*p+.8)
    F = [V(20-spread, -11, tuck*12-2.6), V(26+spread, 11, tuck*15)]; A = [V(-26-spread, -17, tuck*8-4), V(-13+spread*.6, 17, tuck*4)]
    if ph is not None:                                      # knuckles and feet: the far fist goes with the near foot
        def st(q, x0, r, up): q %= 1; return (x0-r+2*r*q/.5, 0.) if q < .5 else (x0+r-2*r*(q-.5)/.5, up*S((q-.5)*2*PI))
        for P, i, q, x0, r, up in ((A, 1, ph, -18, 12, 11), (A, 0, ph+.5, -20, 12, 11), (F, 0, ph+.08, 21, 10, 7), (F, 1, ph+.58, 23, 10, 7)): x, u = st(q, x0, r, up); P[i][0] = x; P[i][2] += u
    A = [A[0] if L is None else V(*L), A[1] if R is None else V(*R)]
    la = math.radians(lean); up = lambda x, y, zz: V(20+(x-20)*C(la)-(zz-22)*S(la), y, z-23+(zz-22)*C(la)+(x-20)*S(la))      # its back turns about the hips
    pel = up(20, 0, 22); chest = up(-6, 0, 48); hd = up(-29, 0, 46)+V(-head*6, 0, head*6-nod*.3)
    leg(m, up(19, -10, 20), F[0], 0); s0 = up(-8, -17, 50); arm(m, s0, A[0], 0, open_, bl, tl)
    # trunk
    m.k = 5; m.ell(HIDE, pel, (17, 15, 15)); m.ell(HIDE, up(8, 0, 38), (21, 17+puff, 17+puff)); m.ell(HIDE, chest, (22+puff, 19+puff, 20+puff)); m.ell(HID2, up(-10, 3, 34), (14, 14, 11)); m.k = 0
    for i, (x, zz, r, ln) in enumerate(((-6, 66, 6.4, 13), (5, 64, 7.4, 17), (16, 56, 6.6, 15), (25, 46, 5.6, 12), (31, 35, 4.6, 9))):                                   # the ice on its back
        q = up(x, 2, zz-6); t = up(x+ln*.72, 1, zz-6+ln*1.05); spike(m, ICE, q, t, r); q2 = up(x+3, 10, zz-10); spike(m, ICE2 if i % 2 else ICE, q2, up(x+3+ln*.7, 15, zz-9+ln*.6), r*.7)
    for a, c in (((-2, 17, 56), (8, 18, 46)), ((8, 17.6, 46), (6, 17, 34)), ((8, 17.6, 46), (18, 15.6, 40))): m.cap(VEIN, up(*a), up(*c), 1.1, .8)
    # head: low between the shoulders
    m.push(hd, yaw=-24, roll=-(lean*.4+nod-head*14), sc=1.12); m.k = 2.5; m.ell(HIDE, (0, 0, 4), (12, 11, 10.5)); m.ell(HID2, (-9, 0, -2), (8, 8.4, 6)); m.k = 0; m.k = 1; m.ell(HIDE, (-9.4, 0, 6.4), (5, 9.6, 3)); m.k = 0          # skull, muzzle, brow
    for y in (-4.4, 4.8): m.ell(BLK, (-11.6, y, 2.8), (2.6, 3, 2.4)); m.ell(EYE if not dead else BLK, (-13.4, y+.2, 2.8), (1.7, 2.2, 1.6))
    m.push((-3, 0, -5), roll=-jaw*34); m.k = 1.5; m.ell(HID2, (-6, 0, -3), (9.4, 8, 3.8)); m.k = 0; m.ell(MAW, (-7, 0, -.4), (7.4, 6.8, 2)); [spike(m, TOOTH, (-14+abs(y)*.5, y, -1), (-15+abs(y)*.5, y, 5.4 if abs(y) > 4 else 3), 1.6 if abs(y) > 4 else 1.1) for y in (-5.6, -2, 2, 5.6)]; m.pop()
    m.ell(MAW, (-8, 0, -5), (6.4, 6.6, 1.4+jaw*2.4)); [spike(m, TOOTH, (-15+abs(y)*.4, y, -4.4), (-15.4+abs(y)*.4, y, -9 if abs(y) > 3 else -7), 1.5) for y in (-4, 0, 4)]
    for y in (-9.6, 9.8): m.ell(SKIN, (3, y, 4), (2.6, 1.6, 3.4))
    for k in range(3): spike(m, ICE, (2+k*3, 2, 12-k), (6+k*4, 2, 20-k*3), 3.2-k*.5)
    m.head = at(m, (-5, 4, 2)); m.mouth = at(m, (-17, 3, -5)); m.pop()
    # collar, chain, tag
    m.tor(IRON, pt(hd, chest, .42)+V(0, 0, -3), 14.5, 2.2, roll=72-lean); q = pt(hd, chest, .3)+V(2, 13, -10); m.cap(IRON, q+V(1, -1, 4), q, 1.2, 1.2); m.box(TAG, q+V(0, 1, -5), (3.6, .8, 4.6), .6, roll=8); m.box(BLK, q+V(0, 2, -4.4), (2.2, .4, .7), .1, roll=8); m.box(BLK, q+V(0, 2, -7), (2.2, .4, .7), .1, roll=8)
    leg(m, up(20, 11, 20), F[1], 1); s1 = up(-4, 18, 50); e1 = arm(m, s1, A[1], 1, open_, br, tr)
    m.k = 0
    for k in range(3): spike(m, ICE if k != 1 else ICE2, s1+V(2+k*4, 4, 8-k), s1+V(8+k*7, 7, 21-k*5), 5.4-k*.8)                                 # a shoulder of ice
    w = A[1]+V(2, 9, 12)                                     # the broken chain on its wrist
    for k in range(3): m.tor(IRON, w+V(6+k*2.6+2*S(p+k), 2, -2-k*4.4), 2.4, .9, tilt=90*(k % 2)+10, roll=30*k)
    if chips:                                                # splinters where the fist comes down
        x = min(A[0][0], A[1][0])-14
        for k in range(6): h = chips*(4+(k*7 % 6)*4.4); q = V(x-(k*5 % 4)*1.6+3*(k > 3), 20, h); spike(m, SHARD if k % 2 else ICE2, q, q+V(-3-k % 2, 0, 5.4), 2.3-.2*(k % 3))
        for k in range(3): q = V(x+3+k*2, 20, 0); spike(m, SHARD, q, q+V(-6+k*4, 0, 11+3*(k % 2)), 3.4)
    if block is not None: q = V(*block); m.box(SHARD, q, (19, 12, 8.4), 2.4, roll=6, yaw=14); m.box(ICE2, q+V(-4, 6, 2), (11, 8, 5.6), 2, roll=-14); [spike(m, ICE, q+V(x, 6, z_), q+V(x*1.8, 8, z_*1.9), 4.6) for x, z_ in ((-10, 3), (11, 3), (11, -4), (-11, -3))]
    m.fist = at(m, A[1]+V(-2, 0, 8)); m.body = at(m, up(4, 6, 40)); return m


FILM = [('idle', dict()), ('idle', dict(b=1.4, puff=1.2, nod=3))]+[('walk', dict(ph=i/6, jaw=.15)) for i in range(6)]
FILM += [('wind', dict(lean=-10, b=3, R=(18, 22, 44), br=-1, jaw=.4, head=.5, tr=30, dx=-2)), ('punch', dict(lean=11, b=6, R=(-38, 18, 9), jaw=1., nod=-12, head=.5, dx=7)), ('punch', dict(lean=14, b=9, R=(-40, 18, 0), jaw=.8, nod=-10, head=.6, chips=1., dx=10)), ('crouch', dict(b=11, lean=10, nod=2, spread=2, dx=3)), ('jump', dict(b=-1, lean=3, tuck=1.35, jaw=.7, R=(-23, 18, 13), L=(-32, -18, 20), nod=-8)), ('land', dict(b=13, lean=15, nod=-4, head=.4, jaw=.9, spread=5, chips=1.2, dx=4)),
    ('throw', dict(lean=-8, b=11, R=(-2, 17, 43), L=(-27, -13, 43), br=-1, open_=.3, block=(-13, 4, 67), jaw=.5, nod=4)), ('throw', dict(lean=13, b=5, R=(-37, 17, 4), L=(-41, -14, 17), open_=.5, jaw=1., nod=-14, head=.7, dx=9)), ('stun', dict(b=10, lean=5, nod=18, jaw=.7, spread=3, dx=2)), ('stun', dict(b=11.4, lean=6, nod=23, jaw=1., spread=4, puff=1., dx=2)), ('die', dict(b=5, lean=-10, jaw=1., head=1., nod=-14, L=(-34, -16, 34), R=(-20, 20, 16), open_=.8, dx=5)), ('die', dict(b=18, lean=10, nod=16, jaw=.8, dead=1, spread=3, dx=4)), ('die', dict(b=27, lean=12, nod=22, jaw=.6, dead=1, spread=4, R=(21, 23, -1), dx=1))]
def frame(i):
    m = brute(**FILM[i][1]); img, mask = photo(m, MAT, W*8, H*8, AX, AY, gain=1.2, amb=(.20, .26, .44), sun=(1.05, 1.03, 1.05), back=(.10, .30, .62)); w = lambda p: where(Model(), p, AX, AY)
    x, y = w(m.head); return img, mask, [(x, min(y, 76), 13, 12), (*w(m.body), 22, 16), (*w(m.fist), 13, 11)]


def arena():
    """the cold store: icicles on the pipes and lamps of the ceiling; a deck under snow, and in the middle of it ice as clear as glass, with somebody in it"""
    p = Paint(160, 128, seed=5); p.wrap = False; themes.plates(p, (58, 78, 116), 24, 16, .2, 3); n = p.noise(12, 4, seed=4); r = np.random.default_rng(8); y0 = 104; X, Y = p.x, p.y
    # above
    p.tube(-20, 3.4, 180, 3.4, 3, (108, 124, 156), base=8, bands=28, spec=.7); p.tube(-20, 9.4, 180, 9.4, 2.2, (150, 96, 70), base=6, bands=40, spec=.6)
    for x in (34, 122): p.slab(x-11, 2, x+11, 10.6, 18, (92, 108, 142), rim=1.2, spec=.5); p.paint(p.rect(x-9, 6, x+9, 11), (160, 236, 255), h=19, glow=(150, 226, 250)); p.lamp(x, 22, 30, (150, 220, 255), 86, 1.5)
    p.slab(66, 1, 92, 9.6, 16, (226, 170, 40), rim=1.2, top=(40, 38, 54)); [p.paint(p.rect(a, 3.2, a+w, 7.6), (255, 190, 60), h=17, glow=(240, 160, 30)) for a, w in ((69, 1.6), (72.6, 4), (78.6, 1.6), (82.2, 6))]          # a sign, half dead
    f = 1.5+2.4*p.noise(8, 2, seed=11)+1.6*np.sin(X*.9); p.paint((Y < f+1.4) & (Y >= 0), (226, 244, 255), h=20, spec=.4); x = 1.; ice = Y < 12.4
    while x < 160:                                           # icicles
        w = r.uniform(1.5, 3.1); L = r.uniform(5, 15.6); q = np.abs(X-x) < w*np.clip(1-Y/L, 0, 1)**.7; p.paint(q, (120, 206, 244), h=19+2*np.clip(1-np.abs(X-x)/w, 0, 1), spec=1.2); p.paint(q & (X < x-w*.12), (224, 250, 255), glow=(60, 90, 100)); ice |= q; x += w+r.uniform(2.6, 9)
    # below: the deck, left and right
    m = Y >= y0; p.G[m] = 0; p.S[m] = .4; p.H = np.where(m, 20, p.H); t = themes.hashy(np.floor(X/16), np.floor((Y-y0-8)/8), 5); p.RGB = np.where(m[..., None], np.array((84, 104, 146))/255*(.7+.35*t+.25*n)[..., None], p.RGB); p.paint(m & (((X % 16) < .9) | (np.abs(Y-y0-14) < .5)), (26, 34, 62), add=-1.4); p.paint(m & (Y > y0+6) & (np.hypot((X % 16)-3, ((Y-y0) % 10)-7) < .8), (180, 204, 236), add=.8)
    # the ice: something with six legs sleeps in it
    e = m & (X > 46+3*np.sin(Y*.7)) & (X < 114-3*np.sin(Y*.6)); dp = np.clip((Y-y0)/24, 0, 1); p.RGB = np.where(e[..., None], np.array((90, 196, 236))/255*(1-dp*.62)[..., None], p.RGB); p.H = np.where(e, 21, p.H); p.S = np.where(e, 1.1, p.S); p.G = np.where(e[..., None], np.array((.06, .26, .38))*(1-dp*.6)[..., None], p.G); dark = np.zeros_like(X)
    for cx, cy, a, b in ((80, 117, 11, 4.6), (67, 115.6, 6.4, 4.2), (93, 118, 8, 3.8)): dark = np.maximum(dark, np.clip(1.4*(1-np.hypot((X-cx)/a, (Y-cy)/b))+.35, 0, 1))
    for x0, x1, yy in ((74, 66, 126), (80, 77, 127), (87, 92, 127), (76, 70, 109), (84, 90, 109.6), (97, 106, 113)): dark = np.maximum(dark, np.clip(2-p.seg(x0, 117, x1, yy)[0]*1.1, 0, 1))
    dark = np.clip(dark, 0, 1)*e; p.RGB *= (1-.84*dark)[..., None]; p.G *= (1-.94*dark)[..., None]; [p.paint(p.disc(x, yy, 1.3), (255, 60, 40), glow=(250, 50, 36)) for x, yy in ((62.6, 114.4), (66, 113.6))]
    for P in ([(52, 106), (58, 113), (56, 120)], [(58, 113), (64, 109)], [(108, 106), (101, 112), (104, 121)], [(101, 112), (95, 109)]):
        for a, b in zip(P, P[1:]): p.paint(e & (p.seg(*a, *b)[0] < .55), (226, 250, 255), glow=(120, 170, 190))
    p.paint(e & (Y < y0+2), (236, 252, 255), h=23, glow=(90, 120, 130))
    sn = m & ~e & (Y < y0+3+3.4*p.noise(7, 3, seed=21)+1.4*np.sin(X*.5)); p.paint(sn, (232, 244, 255), h=23+2*n, spec=.2); p.paint(m & ~e & ~sn & (Y < y0+8), (52, 66, 108), add=-.6)
    for r_, c0, c1 in ((9, 1, 5), (9, 14, 18)): a, b, y = c0*8, c1*8+8, r_*8; p.slab(a, y, b, y+6, 20, (110, 130, 170), rim=1, top=(66, 84, 126), spec=.5); p.paint(p.rect(a, y, b, y+2.2), (232, 246, 255), h=22)
    p.sun((-.3, -.8, .55), (140, 180, 240), .5); p.amb = np.array((.2, .27, .44)); I = tone(p.render(), 1.5, 1.25); q = (ice | m).reshape(128, 3, 160, 3).mean((1, 3))[..., None]; I = I*q+np.array(BG)/255*(1-q); return np.where(I.mean(-1, keepdims=True) < .22, np.array(BG)/255, I)          # the icicles hang into the dark
PLAN = 'G 0 31 13; I 6 13 13; P 1 5 9; P 14 18 9'
