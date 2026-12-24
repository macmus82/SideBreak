"""GATEKEEPER, the giant of stage 1: the gate of Site Thirteen, a round blast door in the jungle. What came up from below has grown into it and made a
face of it: one great eye behind the armoured shutters, a gun above, a gun below, roots and flesh round the frame. It looks to the left."""
import numpy as np
from giant import *
import themes, plans, skies
from paint import Paint, tone
NAME = 'GATEKEEPER'; W, H = 11, 13; ROAM = False; AT = (9, 0); BG = (8, 10, 22)
CONC, STEEL, PLATE, DARK, YEL, BLK, FLESH, LID, EYE, IRIS, PUP, TOOTH, ROOT, MOSS, HOT, FLASH, RED, VOID, SOOT = range(1, 20)
MAT = {CONC: M((112, 104, 108), .1, dirt=1., bump=.8, scale=9), STEEL: M((92, 106, 136), .7, dirt=.7, bump=.3, scale=8, gloss=24, rim=.3), PLATE: M((158, 170, 196), .9, dirt=.6, bump=.25, scale=8, gloss=28, rim=.3), DARK: M((44, 48, 68), .5, dirt=.6, bump=.3, rim=.3), YEL: M((250, 170, 26), .3, .15, dirt=.5, bump=.2), BLK: M((28, 24, 34), .2, dirt=.4, bump=.2),
    FLESH: M((184, 36, 58), .5, .06, dirt=1., bump=1., scale=6, gloss=16, rim=.1, crack=.045, vein=(50, 0, 18)), LID: M((222, 78, 82), .5, .08, dirt=.8, bump=.7, scale=5, gloss=16, rim=.1), EYE: M((255, 190, 24), 0, 1.), IRIS: M((236, 84, 30), .4, .9, dirt=.4), PUP: M((36, 4, 18), .5, dirt=.1, bump=0), TOOTH: M((252, 226, 168), .4, .2, dirt=.3, bump=.1),
    ROOT: M((112, 72, 56), .2, dirt=1.2, bump=1.1, scale=4), MOSS: M((84, 190, 56), .1, .15, dirt=1., bump=1., scale=3), HOT: M((244, 96, 40), 0, 1.), FLASH: M((255, 220, 90), 0, 1.), RED: M((250, 50, 40), .6, .8), VOID: M((1, 1, 3), 0, 1.), SOOT: M((48, 40, 48), .1, dirt=1.1, bump=1., scale=6)}
CX, CZ = 7, 52                                              # the middle of the eye; x = 0 is the middle of the picture, z = 0 the ground


def at(m, p): return m.T+m.R@(V(*p)*m.sc)                   # where a point of the piece in work is in the world
def fire(m, p, s, ph=0.):
    p = V(*p); m.ell(HOT, p, (s, s*.7, s*.8)); m.ell(FLASH, p+V(0, s*.5, -s*.15), (s*.6, s*.5, s*.55))
    for i in range(5): x = (i-2)*s*.42; h = s*(1.9-.42*abs(i-2)+.5*S(ph*2+i*2.3)); m.limb(HOT, [p+V(x, 0, 0), p+V(x*1.15+s*.16*S(ph+i), 0, h*.6), p+V(x*.9+s*.45*S(ph+i*1.7+1), 0, h)], s*.4, s*.06); (i == 2) and m.cap(FLASH, p+V(0, s*.45, 0), p+V(s*.1*S(ph), s*.2, h*.62), s*.34, s*.06)
def gun(m, p, r, aim, hot, back, torn):
    """a turret: a ball in a socket and a barrel that looks to the left"""
    m.push(p); m.cyl(STEEL, (0, 0, 0), r+4, 5, tilt=90, rnd=2); m.tor(YEL if not torn else SOOT, (0, 5.4, 0), r+2, 1.3, tilt=90); m.ell(PLATE if not torn else DARK, (0, 6, 0), (r, r*.9, r)); m.push((0, 9, 0), yaw=-14, roll=aim); m.box(STEEL, (-r*.5, 0, 0), (r*.7, 4.4, 4.4), 1.4)
    m.cap(PLATE, (-r, 0, 0), (-r-11+back*4, 0, 0), 3.6, 3.4); m.cyl(DARK, (-r-3+back*4, 0, 0), 4.6, 1.2, roll=90, rnd=.4); m.cyl(STEEL, (-r-10+back*4, 0, 0), 4.9, 2, roll=90, rnd=.6); z = -r-12.4+back*4; m.cyl(FLASH if hot else BLK, (z, 0, 0), 3.3, .8, roll=90, rnd=.3); q = at(m, (z, 0, 0))
    if hot > .5: m.ell(FLASH, (z-2, 0, 0), (3.6, 4.4, 4.4))
    m.pop(); m.ell(RED, (r*.3, 6+r*.72, r*.45), 1.9); m.pop(); return q
def root(m, P, r0, r1, moss=()):
    m.limb(ROOT, P, r0, r1, 1.2)
    for i in moss:
        for k in range(5): q = V(*pt(P[i], P[min(i+1, len(P)-1)], k*.16)); m.ell(MOSS, q+V(1.6*S(k*2.7+i), r0*.6, r0*.45+S(k*4.1+i)), (2.9+S(k*3+i)*.8, 2.4, 2.1+.6*S(k*5+i)))
def gate(op=0., look=0., breath=0., fire_=0., torn=0, aim=0., hot=0., back=0., flick=0., die=0):
    """op: 0 shut, 1 wide; look: where the eye looks (up, down); fire_: how far the pupil has become a mouth; torn: the shutters are gone; die: 1 it cracks, 2 it bursts, 3 a hole is left"""
    m = Model(); m.k = 0
    # the wall and the frame round the door
    if die < 3: m.box(CONC, (12, -16, 52), (36, 5, 60), 1)
    else:
        m.box(CONC, (12, -12, 88), (36, 6, 22), 2); m.box(CONC, (42, -12, 40), (9, 6, 44), 2); m.box(CONC, (-22, -12, 40), (6, 6, 44), 2); m.box(VOID, (9, -18, 34), (30, 1, 34))
        for k in range(3): m.tor(DARK, (9+k*1.5, -15, 26-k*3), 27-k*7, 1.5-k*.3, tilt=90); m.ell(RED, (9+k*1.5, -13, 49-k*10), (3.4-k*.9, 1, 1.3-k*.2))
    for i in range(12):
        a = i*PI/6+PI/12; bad = (die == 3 and i in (4, 5, 6, 7, 8)) or (torn and i in (1, 7)) or (die == 2 and i in (0, 3, 7, 10))
        if die == 3 and i in (5, 6, 7) or die == 2 and i in (3, 10): continue
        c = V(CX+35.5*S(a), 0, CZ+35.5*C(a)); m.box(SOOT if bad else STEEL, c+V(0, -3+2*(i % 2), 0), (9.4, 8, 6.2), 1.6, roll=math.degrees(a)); m.ell(DARK if bad else PLATE, V(CX+37*S(a), 6.6, CZ+37*C(a)), 1.8)
        if i % 3 == 0 and not bad: m.box(YEL, V(CX+31.2*S(a), 4, CZ+31.2*C(a)), (7, 4, 1.2), .4, roll=math.degrees(a))
    m.box(STEEL, (8, -4, 97), (38, 9, 5), 2)
    for k in range(4): m.box(YEL, (24+k*6, 5.4, 97), (1.8, 1, 4), .3, roll=30)
    m.box(BLK, (6, 5.6, 97), (12, .8, 5), .6); m.box(PLATE, (1, 6.6, 97), (1.3, .8, 3.8), .2); [m.box(PLATE, (9.4, 6.6, 97+dz), (3, .8, .95), .2) for dz in (-3, 0, 3)]; m.box(PLATE, (11.6, 6.6, 97), (1, .8, 3.8), .2)          # thirteen
    if die < 3:
        m.box(STEEL, (10, -4, 6), (36, 10, 7), 2)
        for k in range(6): m.box(YEL, (-4+k*7, 6.4, 6), (2, 1, 5), .3, roll=30)
    else: m.box(SOOT, (40, -2, 6), (8, 9, 8), 2); m.box(SOOT, (-26, -2, 5), (8, 9, 7), 2)
    # the thing in the door
    o = op; b = breath
    if die < 2:
        m.k = 3; m.cyl(BLK, (CX, -6, CZ), 30, 4, tilt=90)
        for i in range(9): a = i*2*PI/9+.3; r = 23.5+b*.8; m.ell(FLESH if i % 3 else LID, (CX+r*S(a), 0+2*S(i*2.4), CZ+r*C(a)), (9.6+1.4*S(i*4), 8, 7.4), roll=math.degrees(a))
        m.k = 0; er = 17.5+b*.5; m.ell(EYE, (CX, 2, CZ), (er, 11, er)); px, pz = CX-6.4+fire_*4, CZ+look*5; ir = 9+fire_*3; m.ell(IRIS, (px, 9.6-fire_, pz), (ir, 4.4, ir)); m.ell(PUP, (px-.8, 13.4-fire_*.6, pz), (2.2+fire_*7.4, 2.4, 8.4+fire_*1.4))
        for i in range(10):                                # veins that run in from the rim
            a = i*2*PI/10+.2; m.cap(HOT, (CX+16.6*S(a), 6.2, CZ+16.6*C(a)), (CX+(11.5+2*S(i*3))*S(a+.15), 10.2, CZ+(11.5+2*S(i*3))*C(a+.15)), 1., .4)
        if fire_:
            for i in range(9): a = i*2*PI/9; q = V(px-.8+9.6*S(a), 15, pz+9.6*C(a)); spike(m, TOOTH, q, V(px-.8+(5.6-fire_)*S(a), 18, pz+(5.6-fire_)*C(a)), 1.7)
            m.ell(FLASH, (px-1-fire_*2, 17, pz), 3+fire_*3.4)
            if fire_ > .8: [m.ell(FLASH, (px-10-k*7, 22, pz-k*k*.9+S(k*3)), 5-k*1.1) for k in range(1, 4)]
        w = lambda z, R=29.: math.sqrt(max(R*R-(z-CZ)**2, 16))
        for s in (1, -1):
            if not torn:                                   # three shutters above, three below: they slide over each other
                for k in range(3):
                    z = CZ+s*(mix(7.6+7.8*k, 21+4.*k, o)+b*.6); m.box(PLATE if k == 0 else STEEL, (CX, 17-k*2.6, z), (w(z+s*2)-.5, 2.6, 5), 1.4, tilt=-s*(10+k*6))
                    for x in (-.72, .72): m.ell(DARK, (CX+x*w(z+s*2), 20-k*2.6, z), 1.5)
                z = CZ+s*(mix(7.6, 21, o)+b*.6)
                for k in range(7): m.box(YEL, (CX-18+k*6, 19.9, z+s*1.6), (1.6, .8, 2.9), .2, roll=30)
                for k in range(6): x = (k-2.5)*7.6+(1.9 if s > 0 else -1.9); q = V(CX+x, 17.6, z-s*4); spike(m, PLATE, q, q+V(0, 1, -s*(6.6+.7*(k % 2))), 3.1)
            else:                                          # nothing but its own lids
                z = CZ+s*mix(8.5, 22, o); m.k = 2.5
                for k in range(-2, 3): m.ell(LID if k % 2 else FLESH, (CX+k*8.4, 12-abs(k)*2.2, z+s*(b-abs(k)*mix(1.2, 3.4, o))), (7.4, 6, mix(9.4, 6.4, o)))
                m.k = 0
                for k in range(6): x = (k-2.5)*7.2+(1.8 if s > 0 else -1.8); zz = CZ+s*(mix(1.8, 16.4, o)-abs(k-2.5)*mix(0, 2.5, o)); q = V(CX+x, 16.4-abs(k-2.5)*1.7, zz+s*1.5); spike(m, TOOTH, q, q+V(0, 1.6, -s*(7+1.6*(k*5 % 3))), 2.3)
        if torn:
            m.push((CX+19, 12, CZ+20), roll=34, tilt=-18); m.box(STEEL, (0, 0, 0), (11, 2, 5), 1); m.pop(); m.push((CX-20, 12, CZ-22), roll=38, tilt=10); m.box(PLATE, (0, 0, 0), (10, 2, 4.4), 1); m.pop()
            for q, r in (((CX+27, 8, CZ+24), 7), ((CX-24, 8, CZ-16), 5.4), ((CX+22, 10, CZ-28), 6)): fire(m, q, r, flick*2.2+q[0])
        m.muz = V(px-6, 20, pz)
    # flesh and roots that hold it all
    g = 1.+b*.05
    if die < 3:
        for P, r in (([(CX-26, 3, 66), (-30, 6, 62), (-31, 7, 54), (-36, 5, 46)], 5.4), ([(CX-22, 4, 34), (-27, 7, 38), (-37, 5, 30)], 4.4), ([(CX+24, 3, 30), (33, 7, 24), (34, 8, 14), (41, 6, 6)], 6.2), ([(CX+22, 3, 72), (32, 7, 78), (41, 6, 76)], 5.6), ([(CX+6, 4, 80), (12, 7, 88), (22, 6, 92)], 4)):
            m.k = 1.6; m.limb(FLESH, P, r*g, r*.5); [m.ell(LID, pt(P[j], P[j+1], .5)+V(0, r*.5, r*.3), (r*.62*g, r*.5, r*.5)) for j in range(len(P)-1)]; m.k = 0
    root(m, [(-39, 0, 0), (-35, 4, 16), (-38, 2, 34), (-31, 4, 50), (-34, 2, 70), (-24, 4, 84), (-6, 4, 90), (12, 3, 87)], 6, 2.4, (1, 3, 5)); root(m, [(44, 2, 0), (40, 6, 20), (43, 4, 44), (39, 6, 62), (43, 3, 90), (34, 4, 104)], 5.6, 3.4, (1, 3))
    root(m, [(-30, 2, 104), (-35, 4, 90), (-28, 5, 76)], 4, 2, (1,)); root(m, [(-40, 5, 34), (-30, 9, 30), (-20, 8, 33)], 3, 1.2); root(m, [(43, 5, 60), (34, 9, 66), (26, 9, 74)], 3, 1.2)
    for i in range(15):                                    # leaves over the edge of the lintel and down the side
        x = -38+i*2.6 if i < 7 else 18+(i-7)*3.6; z = 101-3*S(i*2.1)-(6 if i < 3 else 0); m.ell(MOSS, (x, 7+S(i*3), z), (2.6+S(i*5)*.8, 2, 4.4+1.6*S(i*1.7)), roll=30*S(i*4))
    for i in range(9): m.ell(MOSS, (-41+3*S(i*2.3), 5+S(i*3), 4+i*7.6), (3+S(i*5)*.8, 2, 3.6+1.2*S(i*1.7)), roll=40*S(i*4))
    if die < 3:
        m.g1 = gun(m, (-19, 8, 88), 8.4, aim, hot, back, torn); m.g2 = gun(m, (-20, 8, 17), 9.4, -aim*.5, hot, back, torn)
    if die == 2:
        r_ = np.random.default_rng(5)
        for i in range(17):
            a, d = i*2.4, (i/17)**.5*35; r = r_.uniform(.8, 1.2)*(17-d*.27); q = V(CX+d*S(a), 12, CZ+d*C(a)); m.ell(SOOT if i in (9, 12, 14) else HOT, q, r)
            if i not in (9, 12, 14): m.ell(FLASH, q+V(-r*.12, r*.5, r*.1), r*.74)
        for i in range(9): a = i*.7+.2; m.cap(HOT, (CX+22*S(a), 10, CZ+22*C(a)), (CX+(40+6*S(i*3))*S(a), 14, CZ+(42+6*S(i*3))*C(a)), 6, .8)
        for i in range(9): a = i*2.4+.4; r = 24+i*7 % 17; m.box(DARK if i % 2 else PLATE, (CX+r*S(a), 38, CZ+r*C(a)), (4-i % 3, 1.6, 3), .5, roll=i*37)
    if die == 3:
        m.k = 2; Q = [(-20, -2, 2), (-19, 0, 20), (-21, -1, 38), (-13, 1, 53), (1, 0, 61), (17, 1, 60), (30, -1, 50), (36, 0, 32), (34, 0, 14), (36, 0, 2)]; m.limb(FLESH, Q, 6.4, 5.6)
        for i in range(9): m.ell(LID if i % 2 else FLESH, pt(Q[i], Q[i+1], .5), (6.4+S(i*3), 7, 6.8+S(i*5)))
        m.k = 0
        for i, x in enumerate((-11, -4, 4, 13, 22, 28)): z = 56-abs(x-6)**2*.022; spike(m, TOOTH, (x, 3, z), (x+(6-x)*.22, 6, z-9-3*(i % 2)), 2.3)
        for q, r in (((-24, 6, 74), 7), ((40, 6, 60), 7), ((-25, 8, 8), 6), ((24, 6, 90), 6)): fire(m, q, r, q[0])
        m.box(SOOT, (-27, 6, 88), (7, 5, 5), 2, roll=24); m.g1 = m.g2 = V(0, 0, 0); m.muz = V(CX, 0, CZ)
    return m


FILM = [('shut', dict(b=0)), ('shut', dict(b=1)), ('open', dict(op=.45)), ('open', dict(op=1.)), ('fire', dict(op=1., f=.45)), ('fire', dict(op=.92, f=1.)), ('shutb', dict(b=0, torn=1)), ('shutb', dict(b=1, torn=1)), ('openb', dict(op=.45, torn=1)), ('openb', dict(op=1., torn=1)), ('fireb', dict(op=1., f=.45, torn=1)), ('fireb', dict(op=.92, f=1., torn=1)), ('die', dict(die=1, op=1., torn=1)), ('die', dict(die=2, torn=1)), ('die', dict(die=3, torn=1))]
AX, AY = 44, 104
def frame(i):
    k = dict(FILM[i][1]); b = k.pop('b', 0); f = k.pop('f', 0); m = gate(breath=b, fire_=f, flick=i, back=.6*(f > .8), hot=1.*(f > .8), aim=3*b, **k); mats = dict(MAT)
    if k.get('die') == 1:
        for n in (CONC, STEEL, PLATE, FLESH, LID, DARK, IRIS): x = MAT[n]; mats[n] = M(x.rgb*255, x.spec, x.glow, x.rim, x.gloss, x.dirt, x.bump, x.scale, (255, 214, 90), .07)
    img, mask = photo(m, mats, W*8, H*8, AX, AY, pitch=4, sun=(1.25, .92, .72), amb=(.22, .25, .42), back=(.10, .22, .34)); w = lambda p: where(Model(), p, AX, AY, pitch=4)
    if k.get('die') == 3: return img, mask, [(0, 0, 0, 0)]*3
    return img, mask, [(*w((CX, 8, CZ)), 20, 9+round(9*k.get('op', 0))), (*w(m.g1+V(7, 0, 0)), 13, 9), (*w(m.g2+V(7, 0, 0)), 13, 9)]


def arena():
    """the end of the jungle at dusk: a gap in the leaves, something of our ship that still burns, and the company's wall, half eaten by the roots"""
    g, _ = plans.grid(PLAN); p = Paint(seed=4); themes.jungle(p, g, dict(trunk=[(13, 7, 1), (61, 6, 3)], vine=[(30, 38, 78, 1), (74, 6, 50, 4)], stone=[(66, 101, 7)], fire=[(20, 104)]))
    n = p.noise(9, 3, seed=8); y = p.y; w = (p.x > 73+n*7) & (p.x < 176) & (y < 104); p.H[w] = 13; p.G[w] = 0; themes.plates(p, (112, 106, 112), 24, 21, .22, 7, depth=1.8, spec=.08, m=w, off=12); p.RGB[w] *= (.6+.6*p.noise(14, 4, seed=9))[w][:, None]
    themes.leaves(p, w & (p.x < 82+n*10) & (n > .42), [(52, 104, 52), (74, 128, 54), (40, 84, 52)], 5, 4, 14)
    p.lamp(38, 66, 44, (90, 230, 190), 58, 1.5); p.lamp(20, 40, 40, (120, 220, 150), 40, .8)                                             # the moss glows a little: it gives the wood its depth
    p.lamp(82, 60, 40, (255, 150, 90), 60, .7); img = tone(p.render(), 1.5)[:, :160]
    tr = np.minimum(p.seg(13-0, -10, 13, 140)[0]-7.5, p.seg(61-6, -10, 61, 140)[0]-6.5); sky = (y < 43-9*n) & (y > 15*n-3+np.clip(9-p.x, 0, 9)) & (p.x < 72+n*7) & (tr > n*2-1); q = sky.reshape(128, 3, 256, 3).mean((1, 3))[:, :160, None]; s = np.zeros((128, 160, 3)); s[:48] = np.roll(skies.jungle(48), -110, 1)[:, :160]; e = np.clip(img[..., 1]-np.maximum(img[..., 0], img[..., 2])*.94, 0, 1)[..., None]; img = np.clip(img+e*np.array((-.5, 1.7, -.5)), 0, 1); return img*(1-q)+s*q          # the green has to survive among so much red
PLAN = 'G 0 31 13; P 1 5 10; P 4 8 7'
