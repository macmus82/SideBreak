"""SECOND QUEEN: the last one. She floats: a crown of bone spires, ears like fans on both sides (she listens), a calm face that is almost human, a
burning heart in an open rib cage, two great claws, two small hands that pray, and roots where legs would be. Seen from the front, turned a
little to the left. Weak: the heart most of all, then the face; the claw is her left one (on the left of the picture)."""
import numpy as np
from giant import *
from paint import Paint, tone
NAME = 'SECOND QUEEN'; W, H = 14, 12; ROAM = True; AT = (3, 1); BG = (14, 4, 10)
PLAN = 'G 0 31 13; P 1 4 10; P 15 18 10; P 7 12 8'
BONE, BON2, BLACK, BLA2, WEB, WEB2, GOLD, HEART, CORE, TEAL, DARK, CLAW, ROOT = range(1, 14)
MAT = {BONE: M((246, 226, 200), .6, dirt=.4, bump=.1, gloss=22, rim=.05), BON2: M((176, 128, 106), .4, dirt=.6, bump=.25, scale=4, rim=.05), BLACK: M((58, 16, 30), .42, dirt=.7, bump=.3, scale=4, gloss=10, rim=.1), BLA2: M((44, 12, 24), .25, dirt=.4, bump=.12, scale=3.5, rim=.2),
    WEB: M((214, 48, 32), .4, .14, dirt=.6, bump=.35, scale=3, rim=.05), WEB2: M((122, 18, 28), .3, .1, dirt=.6, bump=.35, scale=3, rim=.05), GOLD: M((250, 178, 70), .9, .2, dirt=.4, bump=.1, gloss=20, rim=.05), HEART: M((255, 104, 44), 0, 1.), CORE: M((255, 226, 140), 0, 1.), TEAL: M((50, 300, 420), 0, 1.), DARK: M((24, 6, 14), .1, dirt=.3, bump=0), CLAW: M((252, 230, 198), .8, dirt=.35, bump=.1, gloss=22, rim=.05), ROOT: M((128, 26, 38), .7, dirt=.8, bump=.45, scale=3.5, gloss=16, rim=.15)}
AX, AY, YAW = 56, 95, 13.
# arms: (elbow x, y, z), (hand x, y, z), (where the talons point x, y, z), how far they are spread
REST = ((36, -4, 60), (43, 8, 36), (-.12, .3, -1.), .32)
def queen(fan=.6, L=REST, R=REST, heart=.5, jaw=0., bow=0., hover=0., sway=0., wave=0., lit=1., pray=0., crack=0., fall=0., lean=0.):
    """fan: how wide her ears stand; heart: how bright and open; jaw: 0 shut .. 1 a scream; bow: slumped; pray: the small hands part; lean: the whole of her, degrees, minus is left; crack: light in the seams; fall: how far she comes apart"""
    m = Model(); m.push((0, 0, 30), roll=lean); m.push((0, 0, -30)); o = V(sway, 0, hover); ch = o+V(0, 2+bow*3, 43-bow*5); pv = o+V(-sway*.8, -1, 23-bow*3)
    for i in range(7):                                                                                    # roots, a gown of them
        a = (i-3)/3; w = S(wave*2*PI+i*1.7)*2.6; k = i % 2; q = pv+V(5.5*a, (3, -4)[k], 2); e = V((13+3*k)*a*1.3+w*.4+o[0], (5, -4)[k], 17-abs(a)*2-bow*2+hover*.5); f = V((25+3*k)*a+w-sway, (7, -5)[k], 9+abs(a)*3-(1-k)*2); g = f+V((7*a if i != 3 else 5)+w*.7, 0, 2+abs(a)*4+S(i*2.2)*1.5)
        m.limb(BLA2 if k else ROOT, [q, e, f] if k else [q, e, f, g], 5.2, .8); (m.cap(GOLD, e+V(0, 2.8, 0), f+V(0, 1.6, .6), 1.2, .6) if not k else None)
    m.k = 2; m.limb(BLA2, [pv, (pv+ch)/2, ch], 5.6, 8); m.k = 0                                             # the long waist and its plates
    for k in range(3): q = pt(pv, ch, .06+k*.19); m.ell(BLACK, q+V(0, 4.6, 0), (7.6-k*.7, 3.4, 2.3)); m.ell(BON2, q+V(0, 7.6, .4), (2.6, 1.4, 1.5))
    hs = ch+V(0, 7.5, 1); r = 6.2+heart*2.2; m.ell(DARK, ch+V(0, 1, 1), (11, 8, 11)); m.ell(HEART if lit > .3 else ROOT, hs, (r, r*.8, r*1.12)); m.ell(CORE if lit > .3 else ROOT, hs+V(-.6, r*.42, .8), r*.68)
    for s in (1, -1):                                                                                     # ribs, open like a gate
        for k in range(4): z0 = 9-k*5.6; w = (13, 14.6, 13.4, 10.4)[k]+heart*1.8+fall*(2+k*2); b = ch+V(s*4, -5, z0+2); m.limb(BONE, [b, ch+V(s*w, 1, z0+1+fall*3), ch+V(s*(w-2.4+heart*1.5), 9, z0-1.5), ch+V(s*(6.4+heart*3.4), 12.4, z0-3)], 2.2, 1.1)
    if crack:                                                                                             # light breaks out of her
        for k in range(9): a = k*2*PI/9+.35; l = r+4+(9+5*(k*5 % 4))*crack; m.cap(CORE, hs+V(r*.6*S(a), 1, r*.6*C(a)), hs+V(l*S(a), 5, l*C(a)), 1.5, .4)
        for k in range(3): m.ell(HEART if lit > .3 else ROOT, pt(pv, ch, .1+k*.2)+V(0, 6.4, 1.4), (6.4*crack, 2.4, .7+crack))
    n = ch+V(0, -1, 9); hd = o+V(sway*.5, 7+bow*9, 65-bow*11-fall*4); m.limb(BLA2, [n, (n+hd)/2+V(0, -3, 0), hd+V(0, -4, -4)], 4.6, 4.)
    for s, A in ((-1, L), (1, R)):                                                                        # the great arms
        el, wr, d, sp = [np.array(v, float) if i < 3 else v for i, v in enumerate(A)]; el = V(s*el[0], el[1], el[2])+o; wr = V(s*wr[0], wr[1], wr[2])+o; d = V(s*d[0], d[1], d[2]); d /= np.linalg.norm(d); sh = ch+V(s*13, -3, 7-bow*2)
        m.k = 1.5; m.ell(BLACK, sh, (8, 7, 7)); m.k = 0; m.cap(BLA2, sh, el, 5., 3.4); m.cap(BLACK, pt(sh, el, .45)+V(0, 1.4, 1.4), el+V(0, 1, .8), 2.8, 5.); m.cap(BLA2, el, wr, 3.4, 4.); m.cap(BLACK, pt(el, wr, .3)+V(s*1.4, 1.6, 0), pt(el, wr, .95)+V(s*.8, 1.6, 0), 3.2, 6.); spike(m, BONE, sh+V(s*1, 1, 4), sh+V(s*7, 0, 15), 3.4); b = (el-wr)/np.linalg.norm(el-wr); spike(m, BONE, el, el+b*6+V(s*8, -2, 7), 3.4); spike(m, BONE, pt(el, wr, .5)+V(s*3, 0, 0), pt(el, wr, .3)+V(s*9, 0, 1), 2.6)
        m.ell(TEAL if lit > .3 else BLA2, wr+V(0, 6, 0), (2.8, 1.6, 2.8)); m.tor(BON2, wr+V(0, 5.4, 0), 3.2, 1.1, tilt=90); u = np.cross(d, V(0, 1, 0)); u /= np.linalg.norm(u)
        for k in range(3):                                                                                # talons, the middle one a scythe
            c = (k-1)*(.42+.5*sp); v = d*C(c)+u*S(c); q = wr+v*3+V(0, 2, 0); e = q+v*(13 if k == 1 else 9)+u*((k-1)*1.5+(k == 1)*s*2.4); g = e+(v*.7+d*.6-u*(S(c)*.8+(k == 1)*s*.45))*(12 if k == 1 else 7); m.cap(CLAW, q, e, 4. if k == 1 else 3., 3. if k == 1 else 2.2); m.cap(CLAW, e, g, 3. if k == 1 else 2.2, .4)
    for s in (1, -1):                                                                                     # the small hands
        a = ch+V(s*9, 7, -8); e = ch+V(s*(10+pray*5), 13, -16+pray*2); h = ch+V(s*(1.4+pray*8), 18, -11+pray*4); m.cap(BON2, a, e, 1.8, 1.6); m.cap(BONE, e, h, 1.7, 1.4); m.cap(BONE, h, h+V(-s*.4+s*pray*2, .6, 5.4), 1.5, .7)
    m.push(hd, tilt=-bow*22, roll=sway*2-fall*10, sc=1.12)                                                # the head
    for s in (1, -1):                                                                                     # ears: a web between ribs
        m.push((s*7, -5, 1)); P = []; nr = 6
        for i in range(nr): a = mix(.55, .26, fan)+mix(.75, 1.75, fan)*i/(nr-1); l = (20, 26, 33, 37, 34, 26)[i]*(.84+.16*fan)-fall*3; P.append(V(s*l*S(a), -2-3*(1-fan), l*C(a)))
        for i in range(nr-1): q = (P[i]+P[i+1])/2*.9; k = np.linalg.norm(P[i]-P[i+1]); ro = math.degrees(math.atan2(q[0], q[2])); m.ell(WEB2 if i % 2 else WEB, q*.56, (max(2.6, k*.56), 1.1, np.linalg.norm(q)*.46), roll=ro)
        for i, q in enumerate(P): m.cap(GOLD, (0, .4, 0), q, 1.5, 1.)
        m.pop()
    for k, (x, l) in enumerate(((0, 19), (4.6, 16), (-4.6, 16), (8.6, 10), (-8.6, 10))): spike(m, BONE, (x, -2-abs(x)*.2, 5), (x*1.5, -5, 6+l*(1-fall*.3)), 3.)      # spires
    m.k = 1.2; m.ell(BLA2, (0, -3, 2), (9.6, 7.6, 10.4)); m.k = 0
    m.k = .8; m.ell(BONE, (0, 1.4, 2), (7.6, 6.4, 9.4)); m.ell(BONE, (0, 2.8, -6.4-jaw*5), (3.7, 4.4, 4.4)); m.k = 0                                              # a mask with a soft chin
    if jaw > .15: m.ell(DARK, (0, 5.4, -4.4-jaw*2.4), (2.2+jaw*2.2, 3.4, 1+jaw*5)); m.ell(TEAL, (0, 6.2, -4.8-jaw*2.6), (.8+jaw*1., 2.8, .4+jaw*3.2))
    else: m.cap(DARK, (-1.8, 7.2, -5.2), (1.8, 7.2, -5.2), .7, .7)
    m.cap(BONE, (0, 7.4, 3), (0, 8.6, -1.6), .9, 1.2)
    for s in (1, -1): m.ell(DARK, (s*3.7, 6., 1.2), (3.1, 1.6, 2.5), roll=s*14); m.ell(TEAL if lit > .3 else BON2, (s*3.7, 7.1, .9), (2.5, 1.3, 1.2+.5*jaw), roll=s*14)
    if crack: m.limb(CORE if lit > .3 else DARK, [(-1, 6, 10.4), (2.2, 7.6, 6), (.4, 8.4, 3), (4.4, 7.2, -2.4), (2.6, 6.8, -6)], .5+.7*crack, .6); m.limb(CORE if lit > .3 else DARK, [(2.2, 7.6, 6), (6.4, 4.6, 6.6)], .5+.4*crack, .4)
    m.ell(TEAL if lit > .3 else GOLD, (0, 7, 7.6), (1., 1., 2.8)); m.pop()
    w = lambda q: m.T+m.R@q
    d = V(-L[2][0], 0, L[2][2]); m.head = w(hd); m.heart = w(hs); m.hand = w(V(-L[1][0], L[1][1], L[1][2])+o+d/np.linalg.norm(d)*8); m.hand2 = w(V(R[1][0], R[1][1], R[1][2])+o); m.mouth = w(hd+V(0, 8, -5-jaw*4)); return m
s4 = lambda i: S(i*PI/2)
def arm(a, b, k): return tuple(np.array(p)*(1-k)+np.array(q)*k if isinstance(p, tuple) else mix(p, q, k) for p, q in zip(a, b))
HIGH = ((36, -4, 62), (41, 4, 64), (-.1, -.35, .8), .6)                                                     # over her head
WIDE = ((32, 0, 46), (38, 12, 52), (.35, -.35, .8), .7)                                                      # held out, open
BACK = ((36, -8, 64), (40, -2, 54), (.1, .2, -.6), .2)
REACH = ((29, 6, 56), (31, 20, 45), (.55, .5, -1.), .3)                                                    # to the left with both
CROSS = ((25, 8, 44), (9, 24, 30), (-.75, .5, -1.), .3)
SLACK = ((29, 0, 42), (35, 8, 34), (.05, .3, -1.), .1)
FILM = [('idle', dict(fan=.6+.4*s4(i), hover=1.5*s4(i+1), sway=.8*s4(i), wave=i/4, heart=.35+.2*s4(i), L=arm(REST, BACK, .12+.12*s4(i)), R=arm(REST, BACK, .12-.12*s4(i)))) for i in range(4)]
FILM += [('raise', dict(fan=.35, hover=-1, wave=.1, heart=.4, L=arm(REST, HIGH, .45), R=arm(REST, HIGH, .45))), ('raise', dict(fan=.1, hover=1, wave=.3, heart=.7, pray=.3, L=HIGH, R=HIGH))]
FILM += [('cast', dict(fan=.8, hover=1, wave=.5, heart=1.1, pray=.7, L=arm(HIGH, WIDE, .6), R=arm(HIGH, WIDE, .6))), ('cast', dict(fan=1., hover=0, wave=.7, heart=1.6, pray=1., jaw=.25, L=WIDE, R=WIDE))]
FILM += [('swoop', dict(fan=.15, hover=-2, sway=2, wave=.2, bow=-.1, heart=.3, lean=9, L=BACK, R=BACK)), ('swoop', dict(fan=0., hover=2, sway=0, wave=.6, bow=.3, heart=.3, jaw=.35, lean=-16, L=REACH, R=CROSS))]
FILM += [('scream', dict(fan=.8, hover=0, wave=.2, bow=-.12, heart=.5, jaw=.6, L=arm(REST, BACK, .6), R=arm(REST, BACK, .6))), ('scream', dict(fan=1.1, hover=-1, wave=.5, bow=-.2, heart=.5, jaw=1.15, pray=.6, L=BACK, R=BACK))]
FILM += [('stun', dict(fan=-.1+.1*i, hover=-2-i, sway=1-2*i, wave=.4*i, bow=.9+.1*i, heart=1.3+.25*i, pray=.9, jaw=.2, L=SLACK, R=SLACK)) for i in range(2)]
FILM += [('die', dict(fan=.9, hover=1, wave=.1, bow=.2, heart=1.6, jaw=1., pray=1., crack=.35, L=WIDE, R=WIDE)), ('die', dict(fan=.6, hover=0, wave=.4, bow=.5, heart=1.9, jaw=.8, pray=1., crack=.7, fall=.8, L=arm(WIDE, SLACK, .78), R=arm(WIDE, SLACK, .15)))]
FILM += [('die', dict(fan=.1, hover=0, wave=.6, bow=1., heart=1.2, jaw=.4, pray=.8, crack=1., fall=1.8, L=SLACK, R=SLACK)), ('die', dict(fan=-.2, hover=-6, wave=.8, bow=1.5, heart=.1, lit=0., pray=.5, crack=.4, fall=2.8, L=SLACK, R=SLACK))]
def frame(i):
    k = FILM[i][1]; m = queen(**k); img, mask = photo(m, MAT, W*8, H*8, AX, AY, yaw=YAW, gain=1.3, key=(-.5, .45, .8), amb=(.34, .20, .26), back=(.80, .20, .14)); w = lambda p: where(m, p, AX, AY, YAW)
    return img, mask, [(*w(m.head), 11, 13), (*w(m.heart), 11, 12), (*w(m.hand), 10, 12)]
def arena():
    """above: the vault of the heart, bone arches over flesh with burning veins; below: a ground of bones with gold light in every crack"""
    p = Paint(160, 128, seed=7); p.wrap = False; x, y = p.x, p.y; n = p.noise(8, 3); d1, d2, w = p.cells(13, seed=5); e = d2-d1; r = np.random.default_rng(2); red = np.array((112, 22, 34))/255
    p.RGB[:] = red*(.5+.8*n)[..., None]; p.H[:] = 4+5*np.clip(e/6, 0, 1)+n*2; p.S[:] = .5; v = np.clip(1.5-e, 0, 1)*(y < 17); p.paint(v, (255, 150, 50), glow=(250, 120, 34))                       # veins
    for k in range(6):                                                                                    # arches
        X = 16+k*32-16; P = [(X+16*S(a), 17-15*C(a)) for a in np.linspace(-1.45, 1.45, 9)]
        for (a0, b0), (a1, b1) in zip(P, P[1:]): p.tube(a0, b0, a1, b1, 2.4, (226, 198, 166), base=11, spec=.5)
        p.blob(X+16, 11.6, 4.6, 4, (238, 214, 184), .5, base=13); p.blob(X+16, 11.8, 2., 2, (255, 200, 90), 0, base=17, glow=(255, 180, 70)); p.lamp(X, 12, 22, (255, 130, 60), 26, .9)
    p.paint((y > 14.4) & (y < 16), (246, 214, 176), h=16, spec=.4)
    f = y > 103.9; c1, c2, cw = p.cells(9, sq=1.5, seed=9); g = c2-c1; q = np.random.default_rng(3).random(cw.max()+1)[cw]; p.G[f] = 0; p.H[f] = (8+4*np.clip(g/4, 0, 1)+q*3)[f]; p.RGB[f] = (np.array((168, 128, 108))/255*(.45+.7*q)[..., None])[f]; p.S[f] = .3
    z = np.clip(1.7-g, 0, 1)*f*(y > 107.5); p.paint(z, (255, 170, 60), h=5, glow=(255, 150, 40))           # gold in the cracks
    for X, Y, a, l in ((12, 116, .2, 12), (43, 120, -.3, 13), (76, 115, .25, 14), (104, 120, -.15, 12), (138, 116, .3, 13)):     # long bones
        c, s = C(a), S(a); p.tube(X-l*c, Y-l*s, X+l*c, Y+l*s, 2.3, (236, 212, 184), base=14, spec=.5); [p.blob(X+u*l*c+o*s*2.2, Y+u*l*s-o*c*2.2, 2.7, 2.4, (244, 224, 198), .5, base=14) for u in (-1, 1) for o in (-1, 1)]
    for X in (27, 90, 121): p.blob(X, 119.4, 5.4, 5, (232, 206, 178), .4, 1.1, 12); [p.blob(X+o*2.1, 119.6, 1.5, .4, (40, 10, 20), 0, base=18) for o in (-1, 1)]; p.paint(p.rect(X-2, 122.6, X+2, 124.4), (60, 20, 26), add=-1)     # old skulls
    k = p.noise(4, 2, seed=8); m = f & (y < 107+k*1.4); p.paint(m, (250, 226, 190), h=17, spec=.4); p.paint(f & (y < 104.9), (255, 244, 220), h=18)
    for X in range(10, 160, 28): p.lamp(X, 112, 24, (255, 160, 70), 30, .8)
    p.sun((-.35, -.75, .6), (255, 214, 190), .8); p.amb = np.array((.34, .20, .24)); return tone(p.render(), 1.35)
