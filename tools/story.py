"""The pictures of the story. Each function paints one."""
from scenes import *
import hive
from giant import photo


# ---------------------------------------------------------------- the title
LET = dict(S=([(10, 0), (1.6, 0), (0, 1.6), (0, 7.1), (1.5, 8.7), (6.3, 8.7), (6.3, 10.7), (.8, 10.7), (-1.2, 14), (8.4, 14), (10, 12.4), (10, 6.9), (8.5, 5.3), (3.7, 5.3), (3.7, 3.3), (8.9, 3.3)], []), I=([(0, 0), (3.9, 0), (3.9, 14), (0, 14)], []), D=([(0, 0), (7.4, 0), (10, 2.6), (10, 11.4), (7.4, 14), (0, 14)], [[(3.8, 3.3), (5.6, 3.3), (6.2, 3.9), (6.2, 10.1), (5.6, 10.7), (3.8, 10.7)]]),
    E=([(0, 0), (9.8, 0), (8.7, 3.3), (3.8, 3.3), (3.8, 5.3), (8.3, 5.3), (7.5, 8.6), (3.8, 8.6), (3.8, 10.7), (8.7, 10.7), (9.8, 14), (0, 14)], []), B=([(0, 0), (7.6, 0), (9.7, 2.1), (9.7, 5.3), (8.3, 6.8), (10.1, 8.5), (10.1, 11.9), (8, 14), (0, 14)], [[(3.8, 3.2), (6, 3.2), (6, 5.4), (3.8, 5.4)], [(3.8, 8.3), (6.3, 8.3), (6.3, 10.8), (3.8, 10.8)]]),
    R=([(0, 0), (7.6, 0), (10, 2.4), (10, 6.5), (8.3, 8.4), (10.6, 14), (6.5, 14), (4.7, 9), (3.8, 9), (3.8, 14), (0, 14)], [[(3.8, 3.2), (6.2, 3.2), (6.2, 5.9), (3.8, 5.9)]]), A=([(3., 0), (7., 0), (10.4, 14), (6.5, 14), (5.9, 11.3), (4.1, 11.3), (3.5, 14), (-.4, 14)], [[(5, 3.8), (5.6, 8.1), (4.4, 8.1)]]), K=([(0, 0), (3.8, 0), (3.8, 5), (6.3, 0), (10.6, 0), (7., 6.5), (11., 14), (6.6, 14), (3.8, 8.6), (3.8, 14), (0, 14)], []))
WIDE = dict(S=10, I=3.9, D=10, E=9.4, B=10, R=10.2, A=10, K=10.6)
def inside(p, pts):
    m = np.zeros_like(p.x, bool); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i+1) % n]
        if y0 != y1: m ^= ((p.y >= min(y0, y1)) & (p.y < max(y0, y1))) & (p.x < x0+(p.y-y0)*(x1-x0)/(y1-y0))
    return m
def letters(p, text, x, y, u, v, gap, bend):
    """a mask of the word; bend(x, y) -> where a point of it really is"""
    m = np.zeros_like(p.x, bool)
    for ch in text:
        o, holes = LET[ch]; f = lambda q: [bend(x+a*u, y+b*v) for a, b in q]; k = inside(p, f(o))
        for h in holes: k &= ~inside(p, f(h))
        m |= k; x += (WIDE[ch]+gap)*u
    return m, x-gap*u
def forged(p, m, top, mid, low, hi, seed=3, cracks=(), hot=((120, 26, 34), (255, 120, 40), (255, 232, 130)), glow=.5, line=TX):
    """turns a mask into a slab of old bone and iron with fire behind its cracks"""
    d = edt(m)/SS; y = np.where(m.any(1))[0]; y0, y1 = y[0]/SS, y[-1]/SS; t = np.clip((p.y-y0)/(y1-y0), 0, 1); h = np.minimum(d, 1.9); h = gaussian_filter(h, .8); gy, gx = np.gradient(h, 1/SS); nz = 1/np.sqrt(gx*gx+gy*gy+1); lit = np.clip((-gx*-.45-gy*-.8+.55)*nz, 0, 1.6)
    n = p.noise(6, 4, seed); pits = np.clip((p.noise(2.6, 2.2, seed+4)-.66)*9, 0, 1); base = np.stack([np.interp(t, [0, .46, .54, 1], [top[i], mid[i], low[i], mid[i]]) for i in range(3)], -1)/255; col = base*(.55+.62*lit+.28*(n-.5))[..., None]*(1-.45*pits)[..., None]; col = np.where(((gy > .25) & (d < 1.7))[..., None], c255(hi), col)
    c = np.full_like(p.x, 9.)
    for pts, w in cracks:
        for (a, b), (e, f) in zip(pts, pts[1:]): dx, dy = e-a, f-b; q = np.clip(((p.x-a)*dx+(p.y-b)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); c = np.minimum(c, np.hypot(p.x-a-q*dx, p.y-b-q*dy)/w)
    out = edt(~m)/SS; g = np.exp(-(out/5.5)**2*1.4)*(~m); p.I += g[..., None]*c255(hot[1])*glow; p.lay((out < 1.5)*1., line); sh = np.zeros_like(m); sh[2*SS:, SS:] = m[:-2*SS, :-SS]; p.lay((edt(~sh)/SS < 1.2)*(~m)*.9, line); p.I = np.where(m[..., None], col, p.I)
    for w, q in ((1.75, hot[0]), (1.05, hot[1]), (.5, hot[2])): p.lay(np.clip((w-c)*3+.5, 0, 1)*m, q)
    p.hit = np.maximum(p.hit, (out < 1.6)*1.1); p.hit = np.maximum(p.hit, ((c < 1.4) & m)*9.); return p
def split_(r, x, y, y1, step=3., j=2.4, drift=0.):
    """a crack running down"""
    o = [(x, y)]
    while y < y1: y += step*r.uniform(.6, 1.3); x += r.uniform(-j, j)+drift; o.append((x, y))
    return o


def hulk(p, x, y, k=1., c=TX, c2=(58, 28, 74), hot=(255, 196, 100)):
    """what is left of the relief ship, against her own fire: ribs, a torn hull, the tail fin"""
    q = lambda *P: [(x+a*k, y+b*k) for a, b in P]; p.poly(q((-4, 0), (-4, -34), (4, -39), (13, -36), (15, -30), (10, -27), (14, -22), (8, -18), (12, -12), (8, 0)), c); p.poly(q((-4, -34), (4, -39), (13, -36), (12, -34), (4, -36.6), (-4, -31.6)), hot); p.poly(q((-4, -26), (6, -29), (7, -25), (-4, -21)), c2)
    for i, (a, h) in enumerate(((14, 31), (21, 27), (28, 21), (34, 14))):
        P = q(*[(a+7*(1-(1-t)**2)-2-3*t*t, -h*t) for t in np.linspace(0, 1, 9)]); [p.line(*u, *v, 2.7*k, c) for u, v in zip(P, P[1:])]; [p.line(u[0]+.9, u[1], v[0]+.9, v[1], .8*k, hot, .9) for u, v in zip(P[2:], P[3:])]
    p.line(*q((8, -13))[0], *q((36, -8))[0], 1.8*k, c); p.line(*q((10, -23))[0], *q((30, -17))[0], 1.3*k, c); p.hit = np.maximum(p.hit, (np.hypot((p.x-x-14*k)/(26*k), (p.y-y+18*k)/(22*k)) < 1)*.5)
def title():
    p = Pic(160, 144, 21); p.sky([(0, (8, 14, 27)), (44, (8, 14, 27)), (54, (34, 20, 72)), (76, (40, 22, 82)), (82, (120, 34, 96)), (90, (128, 36, 92)), (95, (236, 84, 62)), (103, (244, 104, 58)), (107, (255, 196, 100)), (124, (255, 210, 110))]); p.stars(60, 58); J = (34, 14, 48)
    hz = p.I.copy(); p.ringed(118, 98, 40, (44, 24, 92), (122, 72, 170), (255, 198, 214), sun=(.85, -.25), tilt=-.4, bands=.55); p.hit = np.maximum(p.hit, (np.hypot(p.x-118, p.y-98) < 40)*(p.y < 92)*.45); k = np.clip((p.y-88)/12, 0, 1)[..., None]; p.I = p.I*(1-k)+hz*k
    for x, h, l in ((152, 34, -5), (46, 22, -3)): p.palm(x, 114, h, J, l, 7, 13, 4.5, int(x), 2.2)
    p.bush(112, 3, J, 3, 10, L=12, w=4.5); p.bush(97, 3, J, 5, 7, 50, 122, L=13, w=5.5); p.poly([(44, 124), (56, 98), (116, 98), (128, 124)], J); p.glow(20, 98, 20, (255, 150, 60), .5); hulk(p, 0, 116)
    k = dict(pitch=3); p.cel(hero('vey', ((5.4, 0, 0), (-4.2, 0, -8)), 14, 3, .8, 4, look=-16, twist=-6, wind=1., sc=2.85), few('vey'), 101, 130, yaw=304, key=(.45, .6, .6), rim=(255, 226, 170), rimdir=(.9, -.35, .15), **k)
    p.cel(hero('rusk', ((6.4, 0, 0), (-6., 0, -4)), 12, 0, 1.6, 4, look=14, twist=6, wind=.8, wide=4.2, toes=14, sc=2.95), flat('rusk'), 58, 131, yaw=52, key=(-.45, .6, .6), rim=(255, 226, 170), rimdir=(-.9, -.35, .15), **k)
    for x, y, L in ((0, 104, 20), (14, 111, 16), (30, 114, 14), (44, 115, 12), (60, 117, 12), (80, 117, 12), (100, 116, 12), (116, 114, 13), (130, 110, 16), (145, 104, 18), (159, 98, 21)):
        for a in (-2.8, -2.3, -1.8, -1.3, -.85, -.35): p.frond(x, y+4, a, L, 5., TX, .7, 8)
        p.poly([(x-10, y+4), (x+10, y+4), (x+12, 144), (x-12, 144)], TX)
    p.rect(0, 121, 160, 144, TX)
    for x, y, q, c in ((11, 112, 1.5, (255, 220, 110)), (147, 107, 1.7, (255, 220, 110)), (131, 115, 1.1, (255, 120, 70)), (33, 117, 1.1, (255, 120, 70))): p.eyes(x, y, q, c)
    r = np.random.default_rng(11); f = lambda k: lambda x, y: (x+(y-22)*-.10+k*(-1.2), y+((x-80)/80)**2*3.4-1+k*2.2+(x-80)*.012*k)
    m1, x1 = letters(p, 'SIDE', 5.5, 6, 1.63, 2.15, 1.15, f(-1)); m2, x2 = letters(p, 'BREAK', x1+3.6, 6, 1.63, 2.15, 1.15, f(1)); m = m1 | m2
    cr = [(split_(r, x, 4, y1, 3.4, 2.4, d), w) for x, y1, w, d in ((17, 24, 1.2, .2), (46, 42, 1.3, -.3), (93, 42, 1.3, .1), (130, 42, 1.3, .3), (147, 30, 1.2, -.4))]
    cr.append((split_(r, x1+1, 4, 44, 3., 2.2, -.1), 1.6)); forged(p, m, (255, 246, 226), (206, 168, 146), (122, 82, 96), (255, 252, 236), 3, cr, hot=((58, 14, 26), (255, 112, 36), (255, 232, 150)), glow=.0, line=TX)
    p.embers(26, y0=48, y1=108, x1=60); return paint(p.bloom(.14).done(1.02, sink=(114, 120)), 'rusk_t', 'vey_t')


GOLD = ((98, 48, 58), (226, 142, 92), (255, 228, 168))
def few(who):
    """flat() with one warm set of colours for skin and hair, like the portraits: four colours are all a tile has"""
    t = flat(who); a, b, c = GOLD
    if who == 'vey': t.update({SKIN: (b, c, c), HAIR: (a, b, c), BAND: (a, b, c), LIPS: (a, a, a), STRAP: t[CLOTH], BRASS: (b, c, c), EYE: (c,)*3, IRIS: (TX,)*3})
    else: t.update({SKIN: (a, b, c), STUB: (a, b, b), HAIR: (TX, TX, a), BRASS: (b, c, c), STRAP: (TX, a, a), EYE: (c,)*3})
    return t
# four faces, point by point: at this size a camera is no use. k: the dark line, a b c: skin and hair, 1 2 3: his red
FACES = dict(
    rusk=(32, 7, """
......kkkkkkkkkk...
....kkaakaaakaakk..
...kaaaaaaaaaaaaak.
...k2333333322222k.
...k2333333332222k.
...k1222222222211k.
...kkkkkkkkkkkkkkk.
...kcccccccccbbakk.
..kbckkkkckkkkbakak
..kacckkcckkccbakbk
..kabcccccbccccbabk
...kbccccbabcccbak.
...kbbccbaaabccbak.
...kabbbbbbbbbbbak.
...kabbkkkkkkbbaak.
...kabbbbbbbbbbaak.
....kabbbabbbbaak..
.....kaabbbbaaak..."""),
    vey=(115, 2, """
.....kkkkkkkk.....
...kkbbccccbbkk...
..kbbbccbbbccbbk..
..kbbccbbbbbbccbk.
.kbbccbbbaabbbcbk.
.kbbcbbaakaabbcbk.
.kbccbakccckabcbk.
.kbcbbacccccabbck.
.kbcbacccccccabbk.
.kbcbacbbcbbcabbk.
.kbcbackkckkcabbk.
.kbcbaccacaccabbk.
.kbcbaccccccbabbk.
kbbcbacccccccabcbk
kbcbbacccbcccabcbk
kbcbbbcccccccabcbk
kbcbbaccaaaccabcbk
kbccbbaccbccabbcbk
kbbcbbaacccaakbbck
kabccbkabbbakkbcbk
.kbbcbkkabbbkkbcbk
.kabbck.abbb.kbcbk
..kabbk.abb..kabk."""),
    locks=(111, 23, """
....kabbcbk.......kbcbbk..
....kabbccbk.....kbbcbbk..
...kabbbcbbk.....kbbccbbk.
...kabbccbbk.....kabbccbk.
...kbbbcbbk.......kabbcbbk
...kbbccbbk.......kabbccbk
...kabbcbbk........kabbcbk
....kabbcbk........kbbcbk.
....kabbbk.........kabbbk.
.....kabbk..........kabk..
.....kkak............kkk..
......kk.................."""),
    rusk_t=(44, 40, """
........kkkkkkkkk.....
......kkaakaaakaakk...
.....kaaaaaaaaaaaaakk.
....k2333333322222221k
....k2333333332222221k
....k1222222222211111k
....kkkkkkkkkkkkkkkkk.
....kkkkkkkkkkkkkaabak
...kkkkkckkkkkcbacbabk
...kckkccckkkccbabcabk
...kcbcccccccccbabbak.
..kccbccccccccbbaaak..
..kbbaccccccbbbbaak...
...kaabbbbbbbbbbaak...
...kbbbbbbbbbbbbaak...
...kkkkkkbbbbbbaaak...
...kbbbbbbbbbbbaak....
....kbbabbbbbbaaak....
....kabbbbbbaaaakk....
.....kkaaaaaakkk......"""),
    vey_t=(93, 39, """
.......kkkkkkkkkkkkkkk
.....kkbbcccbbkkkkkkkk
....kbbccbbbccbbkkkkkk
...kbbccbbbbbbcbbkkkkk
..kbbccbbbaaabbbbkkkkk
..kbccbbaacccaabbkkkkk
.kbbcbbakcccccabbkkkkk
.kbccbbacccccccabkkkkk
kbbcbbacaacccaabkkkkkk
kbccbbackkkcckkkkkkkkk
kbcbbbaccbkcccbkkkkkkk
kbcbbbacccccccckkkkkkk
kbbcbbacccccbcckkkkkkk
kbbcbbbaccccccbkkkkkkk
kbcbcbbacccaaackkkkkkk
kbbcbbbaaccccckkkkkkkk
kabbcbbkaacccakkkkkkkk
.kabbcbkbaakkkkkkkkkkk
.kabbbbkbbkkkkkkkkkkkk"""))
def paint(q, *who):
    """q: a finished picture"""
    a, w, d = q; C_ = dict(k=TX, **dict(zip('abc', GOLD)), **{'1': (110, 14, 36), '2': (206, 44, 50), '3': (255, 112, 80)})
    for n in who:
        x0, y0, t = FACES[n]
        for y, l in enumerate(t.split()):
            for x, c in enumerate(l):
                if c != '.': a[y0+y, x0+x] = np.array(C_[c])/255; d[y0+y, x0+x] = .12
        for y in range(y0//8, (y0+len(t.split())-1)//8+1): w[y*20+x0//8:y*20+(x0+len(l)-1)//8+1] *= 1.6
    return a, w, d
def choose():
    """who goes first: the two of them full length, each before a sun of their own. The left half and the right half have their own palettes, so either can go dark"""
    p = Pic(160, 96, 9); p.I[:] = TXT0
    for x0, a, b, c in ((40, (92, 14, 38), (200, 44, 44), (255, 150, 70)), (120, (16, 40, 84), (28, 110, 150), (130, 226, 220))):
        half = (p.x < 80) == (x0 < 80); d = np.hypot(p.x-x0, p.y-43); t = np.clip((p.y-6)/74, 0, 1); col = np.stack([np.interp(t, [0, .5, 1], [c[i], b[i], a[i]]) for i in range(3)], -1)/255
        cut = ((p.y-40) % 7 < np.clip((p.y-38)/9, 0, 4.4)) & (p.y > 40); m = (d < 37) & ~cut; p.I = np.where((m & half)[..., None], col, p.I);
        for y, w in ((89.5, 34), (92, 26), (94.2, 15)): k = np.clip(1-np.abs(p.x-x0)/w, 0, 1)**.6*(np.abs(p.y-y) < .8)*half; p.lay(k, b)
    p.poly([(4, 88.4), (76, 88.4), (74, 91), (6, 91)], TX); p.poly([(84, 88.4), (156, 88.4), (154, 91), (86, 91)], TX)
    p.cel(hero('rusk', sc=2.62, wind=.8, **dict(PROUD['rusk'], hold=((-9., 2.4, 1.2), 72, -12))), few('rusk'), 42, 89.5, yaw=16, pitch=3, key=(-.4, .75, .5), wd=1.2, inner=1.6)
    p.cel(hero('vey', sc=2.66, wind=1.2, **PROUD['vey']), few('vey'), 119, 89.5, yaw=-18, pitch=3, key=(.4, .75, .5), wd=1.2, inner=1.6, own={HAIR: (.3, .74)})
    return paint(p.done(1.02, sink=(93, 97)), 'rusk', 'vey', 'locks')


# ---------------------------------------------------------------- how it began
def carrier(m, half, at, roll, sc=1., glow=True):
    """one half of the relief ship, seen from the side, nose to the left"""
    m.push(at, roll=roll, sc=sc)
    if half == 'nose':
        m.box(1, (-16, 0, 0), (15, 6, 5), 1.6); m.box(1, (-33, 0, -1), (5, 4.4, 3.4), 1.6); m.box(5, (-18, 0, 5.6), (10, 4, 1.6), .5); m.box(5, (-12, 0, 8.6), (4, 2.6, 2.6), .6); m.box(3, (-20, 5.8, -.6), (12, .6, 1.1), .2)
        for i in range(6): m.box(2, (-29+i*3.4, 6.2, 1.8), (.7, .4, .5), .1)
        m.cap(3, (-11, 0, 11), (-10, 0, 18), .5, .2); m.cap(3, (-26, 0, -4), (-28, 0, -9), .8, .3)
    else:
        m.box(1, (12, 0, 0), (11, 6.4, 5.6), 1.6); m.box(5, (14, 0, 6), (8, 4, 1.6), .5); m.cap(5, (15, 0, 5), (26, 0, 15), 1.9, .8); m.cap(5, (21, 0, 5), (27, 0, 15), 1.9, .8); m.cap(5, (16, 0, -5), (26, 0, -12), 1.7, .7)
        for z in (3, -3): m.cyl(3, (25, 2, z), 2.6, 3.4, roll=90); m.cyl(2 if glow else 3, (29, 2, z), 2., .6, roll=90)
        for i in range(4): m.box(2, (6+i*3.4, 6.6, 1.8), (.7, .4, .5), .1)
    for i, (y, z) in enumerate(((3, 3.6), (-2, 1), (4, -2), (0, -4.4), (2, .6))): s = 1 if half == 'nose' else -1; m.cap(3, (-3*s*1., y, z), (s*(3+i % 3*1.8), y, z+(i % 2-.5)*2), .7, .2)
    m.pop(); return m
def fleet():
    """over Verge: a light from below cuts the relief ship in two"""
    p = Pic(seed=3); p.sky([(0, (8, 14, 27)), (60, (12, 26, 52)), (96, (16, 50, 70))]); p.stars(90, 74); p.glow(40, 20, 50, (60, 40, 110), .28); d = np.hypot(p.x-70, p.y-226)
    p.add(np.exp(-(np.clip(d-154, 0, 99)/7)**1.3)*(d > 154), (40, 150, 150)); p.lay(np.clip((154-d)*2, 0, 1), (14, 62, 66)); b = np.clip((d-126)/28, 0, 1)*(d < 154); p.add(b**3*.55, (90, 220, 190)); n = p.noise(26, 5, 4, dx=.4); p.lay(np.clip((n-.5)*5, 0, 1)*(d < 153.4)*.6, (120, 214, 190)); n = p.noise(18, 6, 8); p.lay(np.clip((n-.56)*6, 0, 1)*(d < 152)*.7, (10, 40, 48))
    p.line(118, 80, 86, 36, 3.4, (60, 220, 190), .55, w1=2.4); p.line(118, 80, 86, 36, 1.3, (236, 255, 240), w1=1.); p.line(86, 34, 63, 0, 1.6, (90, 230, 200), .5, w1=.6); p.glow(118, 80, 12, (150, 255, 220), .9); p.disc(118, 80, 1.6, (244, 255, 246))
    sh = {1: ((16, 26, 48), (58, 82, 112), (150, 178, 190)), 2: ((255, 214, 130),)*3, 3: (TX, (30, 44, 70), (70, 96, 122)), 5: ((16, 26, 48), (84, 110, 136), (196, 216, 214))}
    p.fire(87, 34, 17, 1, 2, halo=.12); m = Model(); carrier(m, 'nose', (-4, 0, 3), 13, 1.35); p.cel(m, sh, 84, 38, pitch=8, key=(-.5, .5, .7), rim=(255, 176, 90), rimdir=(.95, 0, -.1), wd=.7)
    m = Model(); carrier(m, 'tail', (6, 0, -1), -17, 1.35); p.cel(m, sh, 86, 36, pitch=8, key=(-.5, .5, .7), rim=(255, 176, 90), rimdir=(-.95, 0, -.1), wd=.7); p.fire(88, 34, 8, 1, 6, halo=.1); r = np.random.default_rng(4)
    for i in range(34): a = r.uniform(0, 6.28); L = 8+r.random()*26; x, y = 87+C(a)*L*1.3, 34+S(a)*L*.7; p.line(x, y, x+C(a)*2, y+S(a)*1.4, 1., (255, 190, 100) if i % 3 else (255, 244, 200))
    for x, y, L in ((22, 58, 15), (142, 24, 14)): p.line(x, y, x+L*.8, y-L*.62, 1.6, (255, 150, 70), .8, w1=.3); p.disc(x, y, 1.3, (255, 240, 190)); p.glow(x, y, 5, (255, 160, 80), .6)
    p.line(48, 58, 66, 45, .9, (160, 230, 230), .6, w1=.3); p.disc(47, 59, 1.6, (240, 250, 250)); return p.bloom(.3).done(1.05)


def verge():
    """the pod comes down over the jungle; between the trees a light where no light should be"""
    p = Pic(seed=7); p.sky([(0, (22, 18, 60)), (26, (84, 34, 104)), (46, (206, 78, 96)), (60, (255, 160, 96)), (72, (255, 206, 140)), (96, (60, 40, 80))]); p.stars(24, 24); p.ringed(24, 19, 14, (60, 30, 100), (170, 90, 150), (255, 206, 190), sun=(.5, .8), ring=(240, 170, 170), tilt=.3)
    p.clouds((255, 140, 110), 70, 6, .5, .68, 26, 64, .7, 3)
    for i in range(26): t = i/26; x, y = 104+t*62, 40-t*46; p.disc(x+S(i*1.7)*t*3, y+C(i*2.1)*t*2, 2.2+t*7, (70, 34, 84) if i > 5 else (190, 90, 90), .5*(1-t*.5))
    for i in range(16): t = i/16; p.disc(105+t*26, 39-t*19, 3.6*(1-t)+.6, (255, 150*(1-t)+90, 60), .5)
    pod = {1: ((60, 30, 70), (150, 90, 110), (244, 200, 170)), 2: ((255, 170, 70), (255, 226, 130), (255, 250, 220)), 3: (TX,)*3, 5: ((60, 30, 70), (110, 60, 96), (190, 130, 130))}
    q = Model(); q.push((0, 0, 0), roll=50); q.cap(1, (0, 0, 0), (0, 0, 9), 4.6, 2.8); q.cyl(2, (0, 0, -2.8), 5.4, 1.5); q.box(3, (0, 4, 4), (1.6, .8, 2.4), .4); [q.box(5, (s*4.6, 0, 6), (.8, 1.6, 4), .3, roll=s*14) for s in (1, -1)]; q.pop()
    p.glow(100, 43, 18, (255, 190, 90), .8); p.cel(q, pod, 103, 41, pitch=4, key=(-.4, .5, .7), wd=.6); p.fire(97.5, 45, 4.6, 1, 3)
    A, B, C_, D = (150, 66, 104), (84, 38, 88), (34, 30, 66), TX
    p.poly([(0, 66), (20, 58), (44, 65), (66, 56), (92, 66), (120, 59), (160, 66), (160, 96), (0, 96)], A); p.fog(58, 78, (255, 170, 120), .5)
    for x in range(-4, 170, 9): p.palm(x+S(x)*3, 82, 12+4*S(x*1.7), B, S(x*2.)*2, 6, 8, 2.8, x+9, 1.4)
    p.rect(0, 78, 160, 96, B); p.fog(70, 90, (220, 96, 110), .4)
    p.glow(60, 80, 26, (120, 240, 230), .8); b = np.clip((p.y-14)/64, 0, 1)**1.6*(p.y < 86); p.lay(np.clip(1.6-np.abs(p.x-60)/2.2, 0, 1)*b*.55, (190, 255, 246)); p.lay(np.clip(1.5-np.abs(p.x-60)/7, 0, 1)*b*.28, (150, 240, 240)); p.disc(60, 82, 4, (240, 255, 250))
    for x, h in ((6, 26), (20, 18), (38, 20), (84, 17), (104, 20), (122, 16), (140, 24), (157, 28)): p.palm(x, 96, h, C_, S(x)*4, 7, 13, 4., x, 2.)
    p.bush(90, 5, C_, 5, 9, L=11, w=4); p.bush(97, 4, D, 8, 10, L=13, w=4.4); return p.bloom(.3).done(1.03, sink=(88, 97))


def s1():
    """landfall: out of the pod, and the jungle looks back"""
    p = Pic(seed=9); p.sky([(0, (16, 40, 52)), (40, (24, 68, 74)), (70, (36, 96, 86)), (96, (16, 36, 42))]); p.glow(134, 40, 40, (150, 220, 130), .4); T1, T2 = (30, 78, 80), (16, 44, 54)
    for x, w in ((14, 6), (40, 5), (66, 7), (118, 6), (146, 8)): p.line(x, 0, x+S(x)*4, 80, w, T1); p.line(x+w*.3, 0, x+S(x)*4+w*.3, 80, 1.2, (90, 160, 116), .6)
    p.fog(44, 84, (60, 130, 104), .4)
    for x in range(0, 170, 13): p.frond(x, 82, -2.2+S(x), 20, 5, T1, 1.); p.frond(x+4, 82, -.9+S(x)*.4, 20, 5, T1, 1.)
    p.poly([(0, 78), (50, 74), (100, 78), (160, 73), (160, 96), (0, 96)], T2)
    q = Model(); q.push((8, 0, 0), roll=-20, sc=2.1); q.cap(1, (0, 0, 3), (0, 0, 14), 8.6, 5.6); q.cyl(3, (0, 0, -1.6), 9.6, 1.8); q.tor(5, (0, 0, 3), 8.8, 1.); q.tor(5, (0, 0, 12), 6.6, .8); q.box(3, (-1.4, 6., 6.4), (4.6, 3., 5.8), 1.); q.box(2, (-1.4, 7.2, 6.4), (3., 2.6, 4.2), .8); q.box(5, (-8.6, 9, .6), (4., .7, 4.6), .5, roll=70); [q.box(5, (s*8.6, -1, 11), (1.2, 2.4, 6), .4, roll=s*16) for s in (1, -1)]; q.pop(); po = {1: ((26, 34, 50), (92, 80, 86), (196, 172, 146)), 2: ((255, 150, 60), (255, 206, 100), (255, 246, 190)), 3: (TX, (60, 40, 46), (150, 90, 60)), 5: ((26, 34, 50), (104, 116, 112), (220, 220, 190))}
    p.smoke(134, 34, 7, 40, (20, 40, 50), .9, 5, .3, 2.6); p.cel(q, po, 116, 76, pitch=6, key=(-.5, .5, .7), wd=.9); p.glow(108, 62, 20, (255, 170, 70), .4); p.fire(143, 76, 6, 1, 4)
    p.poly([(96, 82), (116, 66), (120, 84), (78, 92)], (255, 190, 90), .4)
    cast(p, 'rusk', 86, 88, 1.7, 66, aim=30, head=8, legs=((4.5, 0, 0), (-4, 0, -6)), key=(.7, .5, .3), rim=(255, 206, 120), rimdir=(.9, -.3, .1), wind=.6); cast(p, 'vey', 50, 92, 1.6, 74, aim=12, lean=12, dz=4.6, legs=((5, 0, 0), (-3.4, 0, -20)), key=(.7, .5, .3), rim=(255, 206, 120), rimdir=(.9, -.3, .1), wind=.4)
    for x, y, a in ((-3, 20, .3), (-4, 44, -.1), (-2, 8, .8), (4, 98, -1.1), (22, 102, -1.5), (0, 80, -.5), (162, 14, 2.7), (163, 98, -2.2), (146, 102, -1.8), (40, 104, -1.3), (120, 104, -1.6), (163, 60, 3.3)): p.frond(x, y, a, 34, 9, TX, .8, 10)
    p.rect(0, 92, 160, 96, TX)
    for x, y, k, c in ((11, 60, 1.7, (255, 236, 120)), (24, 78, 1.1, (255, 130, 80)), (6, 34, 1.1, (255, 130, 80)), (152, 34, 1.2, (255, 236, 120))): p.den(x, y, 7*k, TX, int(x)); p.eyes(x, y, k, c)
    return p.bloom(.28).done(1.03, sink=(89, 97))


LET['1'] = ([(0, 2.4), (2.4, 0), (5, 0), (5, 14), (1.4, 14), (1.4, 3.6), (0, 4.6)], []); LET['3'] = ([(.6, 0), (7, 0), (8.6, 1.6), (8.6, 5.4), (7.4, 6.8), (8.8, 8.2), (8.8, 12.2), (7, 14), (0, 14), (0, 10.8), (5.2, 10.8), (5.2, 8.6), (2, 8.6), (2, 5.4), (5, 5.4), (5, 3.2), (.6, 3.2)], []); WIDE.update({'1': 5, '3': 8.8})
def s2():
    """the gate of Site Thirteen stands open"""
    q = canvas(5, (.16, .22, .34)); n = q.noise(9); q.paint(np.ones_like(q.x), (70, 84, 104), h=6.+n*1.2, spec=.3)
    for x in range(-6, 160, 22): q.slab(x, -4, x+20, 34, 9, (78, 94, 116), top=(66, 80, 102)); q.slab(x, 36, x+20, 98, 9, (74, 90, 110), top=(60, 74, 96))
    for x in (30, 122): q.slab(x, -4, x+14, 98, 16, (92, 104, 124), 1.6, (70, 82, 104)); q.stripes(q.rect(x+3, 2, x+11, 82) > .5, (226, 168, 50), (40, 40, 52), 11)
    q.slab(28, -4, 138, 9, 18, (96, 108, 128), 1.6, (74, 86, 108)); q.slab(44, 9, 122, 98, 2, (16, 18, 28))
    for x0, x1 in ((44, 75), (91, 122)):
        q.slab(x0, 9, x1, 98, 11, (98, 114, 134), 1.6, (80, 96, 118)); q.slab(x0+3, 60, x1-3, 63, 12.4, (60, 72, 92)); q.slab(x0+3, 14, x1-3, 17, 12.4, (60, 72, 92))
        for y in (22, 54, 70, 80): q.blob(x0+4, y, 1.2, 1.4, (150, 160, 176), base=11); q.blob(x1-4, y, 1.2, 1.4, (150, 160, 176), base=11)
    m = letters(q, '1', 55, 21, 2., 1.8, 0, lambda x, y: (x, y))[0] | letters(q, '3', 98, 21, 1.9, 1.8, 0, lambda x, y: (x, y))[0]; q.paint(m & (n > .32), (240, 214, 150))
    r = np.random.default_rng(2)
    for x in (8, 18, 25, 142, 150, 157): q.cable([(x+S(i*.9+x)*2.4, -2+i*7) for i in range(int(6+r.random()*8))], (40, 96, 62), 1.3, 13)
    q.lamp(37, 13, 26, (255, 196, 110), 74, 1.7); q.lamp(129, 13, 26, (255, 196, 110), 70, 1.2); q.lamp(84, 60, 22, (255, 70, 60), 38, .8); q.lamp(150, -10, 50, (110, 160, 230), 130, .7); q.lamp(-6, 40, 40, (90, 220, 170), 60, .5)
    p = relief(Pic(seed=5), q, 1.5); p.rect(75, 9, 91, 96, TX); p.glow(83, 62, 22, (230, 40, 44), .7, 1.9); p.rect(82.4, 10, 83.6, 84, (120, 20, 34), .5); [p.disc(x, 13, 2.2, (255, 246, 210)).glow(x, 13, 12, (255, 200, 110), .7) for x in (37, 129)]; p.eyes(83, 40, 1.15, (255, 120, 90))
    p.poly([(0, 84), (160, 84), (160, 96), (0, 96)], (28, 38, 54)); p.poly([(30, 84), (64, 84), (74, 96), (10, 96)], (150, 118, 84), .55); p.poly([(76, 84), (90, 84), (98, 96), (68, 96)], (170, 40, 46), .6); p.fog(72, 100, (60, 90, 110), .35)
    for x, y, a in ((-4, 88, -.6), (2, 96, -1.2), (162, 84, -2.4), (156, 98, -1.9), (12, 100, -1.5), (146, 100, -1.6)): p.frond(x, y, a, 26, 6, (16, 50, 46), .8)
    cast(p, 'rusk', 62, 93, 1.5, 184, aim=None, lean=2, legs=((1.6, 0, 0), (-1.6, 0, 0)), wide=3.6, key=(-.7, .3, .6), rim=(255, 206, 130), rimdir=(-.8, .1, .5), hands=((5.4, 3, 1.5), (-5.6, .6, -1.))); cast(p, 'vey', 104, 93, 1.42, 196, aim=None, lean=6, look=20, legs=((3, 0, 0), (-2.4, 0, 0)), key=(-.6, .3, .6), rim=(255, 110, 90), rimdir=(-.8, .1, .3), hands=((3.4, 5.6, 3), (-4.4, 5, 2)), wind=.6)
    return p.bloom(.3).done(1.05, sink=(90, 97))


def s3():
    """the flue: a chimney as deep as a mountain, and the acid is rising"""
    p = Pic(seed=11); u = (p.x-80)/66; c = np.sqrt(np.clip(1-u*u, 0, 1)); g = np.clip((p.y-8)/84, 0, 1); base = np.array((26, 34, 58))/255; hot = np.array((120, 214, 60))/255; sh = .35+.65*c; p.I = (base*(1-g[..., None]*.6)+hot*(g[..., None]**2.2)*.9)*sh[..., None]
    for i in range(9):                                       # rings of plate, seen from a little above
        y = -14+i*13; e = p.y-(y+13*c); p.lay(np.clip(1.3-np.abs(e), 0, 1)*.85*(np.abs(u) < 1), (12, 18, 34)); p.lay(np.clip(1.-np.abs(e-1.4), 0, 1)*.6*(np.abs(u) < 1)*(.25+.75*g), (170, 230, 110))
    for i, x in enumerate((-.86, -.62, -.36, -.12, .12, .36, .62, .86)): X = 80+66*x; p.rect(X-.5, 0, X+.5, 96, (12, 18, 34), .6)
    for x, w, k in ((36, 4, 1), (45, 2.4, .8), (118, 5, 1.1), (127, 2.4, .8)):
        t = (p.x-x)/w; m = np.abs(t) < 1; v = np.sqrt(np.clip(1-t*t, 0, 1)); col = (np.array((60, 74, 104))/255*(.4+.7*v[..., None])*(1-g[..., None]*.4)+np.array((130, 220, 70))/255*(g[..., None]**2)*.9*np.clip(.2-t*.6+.4, 0, 1)[..., None]); p.I = np.where(m[..., None], col, p.I); [p.rect(x-w-1, y, x+w+1, y+3, (74, 90, 116) if y < 60 else (110, 170, 90)) or p.rect(x-w-1, y+3, x+w+1, y+4, TX) for y in range(int(6+x % 9), 90, 26)]
    d = np.abs(p.x-80); wall = d > 62; n = p.noise(9, 12, 3); p.lay(np.clip((d+n*8-66)*1.2, 0, 1), TX); p.lay(np.clip(1.4-np.abs(d+n*8-66), 0, 1)*g**1.4*.9, (150, 230, 90))
    s = p.noise(20, 14, 6); p.lay(np.clip((s-.42)*3, 0, 1)*np.clip((p.y-40)/40, 0, 1)*.5, (150, 236, 90)); w = 83+np.sin(p.x*.21)*1.1+np.sin(p.x*.5+1)*.6; p.lay((p.y > w)*(d+n*8 < 66)*1., (120, 206, 40)); p.lay((np.abs(p.y-w-.6) < .9)*(d+n*8 < 66)*1., (240, 255, 170)); p.lay(np.clip((p.noise(12, 3, 9)-.5)*6, 0, 1)*(p.y > w+2)*(d+n*8 < 66), (200, 250, 90))
    for x, y, r_ in ((56, 84, 3.4), (98, 86, 4.4), (108, 84, 2.2), (72, 88, 2.4)): p.disc(x, y, r_, (190, 246, 90)); p.disc(x-r_*.3, y-r_*.35, r_*.4, (250, 255, 210))
    p.glow(80, 92, 40, (150, 240, 60), .35); K = (14, 20, 34)
    p.rect(20, 49, 84, 52, K); p.rect(20, 51.4, 84, 52.6, (150, 220, 90)); [p.line(x, 52, x+5, 58, 1., K) or p.line(x+5, 58, x+10, 52, 1., K) for x in range(20, 80, 10)]; p.rect(20, 57.6, 80, 58.8, K); [p.line(x, 49, x, 40, .8, K) for x in range(24, 58, 8)]; p.line(18, 40, 56, 40, 1., K); p.line(84, 50, 92, 58, 1.6, K)
    k = dict(key=(-.1, .5, -.5), rim=(206, 255, 130), rimdir=(.35, 0, -.95), rimk=.55); cast(p, 'rusk', 50, 49, 1.25, 290, aim=None, lean=6, hands=((4.6, 4, 0), (-3.6, 5, 1)), legs=((2, 0, 0), (-2.4, 0, 0)), wind=1.6, **k); cast(p, 'vey', 74, 49, 1.2, 292, aim=None, lean=30, dz=2.4, legs=((3.6, 0, 0), (-3, 0, -10)), hands=((4.4, 6, -1), (-4, 1, -1)), head=-26, wind=1.4, **k)
    for x in (100, 104): p.line(x, 0, x, 96, .9, (20, 28, 46))
    for y in range(2, 84, 5): p.line(100, y, 104, y, .8, (20, 28, 46) if y < 50 else (90, 150, 70))
    return p.bloom(.3).done(1.1, sink=(92, 98))


def s4():
    """night freight: along the viaduct with a planet behind"""
    p = Pic(seed=6); p.sky([(0, (8, 14, 27)), (50, (26, 26, 78)), (76, (72, 44, 124)), (96, (30, 24, 64))]); p.stars(90, 66); p.ringed(98, 40, 37, (38, 30, 96), (170, 116, 190), (255, 232, 214), sun=(.35, -.8), ring=None, bands=.9, tilt=-.2); p.glow(98, 40, 56, (150, 90, 200), .22)
    p.clouds((104, 70, 160), 60, 4, .5, .68, 52, 82, .75, 5); D = (14, 18, 38); E_ = (30, 28, 70)
    p.poly([(0, 78), (18, 66), (34, 76), (52, 70), (74, 80), (110, 72), (134, 80), (160, 70), (160, 96), (0, 96)], E_); [p.palm(x, 90, 10+3*S(x), E_, 1, 6, 6, 2.4, x, 1.2) for x in range(4, 160, 13)]; p.fog(66, 92, (110, 80, 180), .4)
    p.rect(0, 56, 160, 60, D); p.rect(0, 55.4, 160, 56.4, (190, 150, 220))
    for x in range(-14, 170, 27): p.rect(x-3, 58, x+3, 96, D); p.rect(x+2, 60, x+3, 96, (92, 66, 140)); a = np.hypot(p.x-x-13.5, (p.y-73)*1.1); p.lay(((p.y < 73) & (p.y > 58) & (np.abs(p.x-x-13.5) < 13.5) & (a > 10.6))*1., D)
    def car(x, w, kind):
        p.rect(x, 53, x+w, 55, D); [p.disc(x+o, 54.4, 1.9, D) or p.disc(x+o, 54.4, .8, (170, 140, 200)) for o in (4, 8.5, w-8.5, w-4)]
        if kind: p.poly([(x+1, 42), (x+w-1, 42), (x+w-3, 53), (x+3, 53)], D); p.rect(x+1, 41.4, x+w-1, 42.4, (206, 170, 226)); [p.rect(x+o, 43, x+o+1, 52, (60, 46, 104)) for o in np.arange(5, w-3, 5)]; p.poly([(x+2, 41.6), (x+w*.3, 37.6), (x+w*.52, 38.8), (x+w*.72, 37), (x+w-2, 41.6)], (40, 30, 66)); p.line(x+w*.3, 37.6, x+w*.5, 38.8, .8, (240, 180, 160))
        else: p.poly([(x+1, 40), (x+w-1, 40), (x+w-1, 53), (x+1, 53)], D); p.rect(x+1, 39.2, x+w-1, 40.2, (206, 170, 226)); [p.rect(x+o, 43, x+o+3, 46, (255, 206, 120)) for o in np.arange(4, w-5, 6)]
    for x, w, k in ((-20, 31, 1), (13, 31, 1), (46, 31, 0), (79, 31, 1)): car(x, w, k); p.line(x+w-1, 53, x+w+3, 53, 1., D)
    p.poly([(112, 53), (112, 36), (124, 36), (126, 32), (134, 32), (135, 38), (146, 41), (151, 48), (150, 54), (112, 54)], D); p.line(112, 35.6, 124, 35.6, 1., (206, 170, 226)); p.line(135, 37.6, 146, 40.6, 1., (206, 170, 226)); p.poly([(136, 40), (144, 42), (146, 46), (136, 46)], (255, 214, 130)); [p.disc(x, 54.4, 2, D) for x in (118, 124, 138, 144)]; p.poly([(150, 48), (160, 44), (160, 60), (150, 52)], (255, 236, 180), .55); p.disc(150, 50, 1.8, (255, 252, 226)); p.glow(151, 50, 12, (255, 226, 160), .7)
    k = dict(key=(.3, .5, .6), rim=(255, 224, 220), rimdir=(.4, -.5, .7), k=.9); cast(p, 'rusk', 62, 39, .82, 290, aim=6, legs=((4, 0, 0), (-3.4, 0, 0)), wind=.8, **k); cast(p, 'vey', 34, 37.6, .78, 70, aim=0, lean=12, legs=((5, 0, 0), (-4, 0, -14)), dz=1.6, wind=1., **k)
    W_ = [(0, 90), (14, 80), (28, 84), (42, 92), (58, 86), (70, 76), (84, 78), (92, 86)]                                    # something swims along below
    for i, ((a, b), (c, d)) in enumerate(zip(W_, W_[1:])): p.line(a, b, c, d, 7.5, TX); p.line(a, b-3.2, c, d-3.2, .9, (190, 130, 210), .9)
    p.disc(93, 85, 5.4, TX); p.poly([(94, 80), (104, 83), (99, 86), (105, 90), (94, 91)], TX); p.eyes(94, 83, .8, (255, 120, 90), gap=1.6)
    r = np.random.default_rng(3)
    for _ in range(16): y = 28+r.random()*30; x = r.random()*130; p.line(x, y, x+8+r.random()*18, y, .6, (226, 190, 240), .35)
    return p.bloom(.3).done(1.08, sink=(90, 98))


def tones(*cs):
    """tone tables for the models of hive.py: shell, flesh, dark, bone, glow from (dark, mid, light), and the colour of the eyes"""
    a, g = cs; d, m, l = a; return {hive.SHELL: a, hive.FLESH: (d, m, m), hive.DARK: (TX, TX, d), hive.BONE: (m, l, l), hive.GLOW: (g,)*3, hive.MID: (m,)*3, hive.METAL: a, hive.SKIN: a, hive.LIMB: (TX, d, m), hive.PLATE: a, hive.TROU: (TX, d, m)}
def beast(kind, sc, act='walk', ph=.1):
    m = getattr(hive, kind)(ph, act)
    for q in m.p:
        for i in (1, 3, 4, 5, 6, 7, 8, 9, 10): q[i] *= sc
    return m
def s5():
    """cold store: what Halden kept for later"""
    p = Pic(seed=13); p.sky([(0, (14, 40, 74)), (50, (40, 96, 140)), (82, (110, 176, 206)), (84, (60, 112, 150)), (96, (20, 44, 70))]); r = np.random.default_rng(2)
    for i, (x, w, k) in enumerate(((10, 11, .55), (34, 11, .55), (58, 11, .55), (82, 11, .55), (152, 11, .55))):      # the rows behind
        c = lambda *v: tuple(q*k for q in v); p.rect(x-w, 18, x+w, 80, (60, 124, 164)); p.rect(x-w, 18, x-w+2, 80, (140, 206, 226)); p.rect(x-w, 14, x+w, 20, (26, 60, 96)); p.rect(x-w, 74, x+w, 82, (26, 60, 96)); p.cel(beast(('husk', 'spitter', 'hound', 'husk', 'husk')[i], 1.35 if i != 2 else 1.7, 'hurt', .2*i), {j: ((30, 70, 110),)*3 for j in range(11)}, x, 73, yaw=(20, 300, 300, 330, 0)[i], pitch=6, wd=0, keep=.2)
    p.fog(44, 86, (170, 220, 236), .5); p.poly([(0, 82), (160, 82), (160, 96), (0, 96)], (34, 76, 112)); [p.line(80+x*8, 82, 80+x*20, 96, .8, (90, 160, 190), .6) for x in range(-9, 10)]
    X, W_ = 116, 25; u = (p.x-X)/W_; m = (np.abs(u) < 1) & (p.y > 8) & (p.y < 86); v = np.sqrt(np.clip(1-u*u, 0, 1)); col = np.array((40, 110, 160))/255*(.35+.75*v[..., None])+np.array((90, 210, 236))/255*np.clip((p.y-20)/70, 0, 1)[..., None]*.55*v[..., None]; p.I = np.where(m[..., None], col, p.I)
    ice = {j: q for j, q in tones(((18, 52, 96), (56, 134, 180), (176, 236, 244)), (255, 206, 110)).items()}; p.cel(beast('priest', 2.75, 'hit'), ice, X+1, 82, yaw=40, pitch=8, key=(-.6, .5, .5), rim=(214, 250, 252), rimdir=(-.8, -.2, .4), wd=.8)
    n = p.noise(7, 6, 5); p.lay(np.clip((np.abs(u)-.62-(n-.5)*.9)*5, 0, 1)*m*.75, (190, 236, 246)); p.lay(np.clip((p.y-66+n*18-9)/14, 0, 1)*m*.7, (190, 236, 246)); p.lay(np.clip(1-np.abs(u+.72)/.07, 0, 1)*m*.9, (244, 255, 255))
    for x, y, a in ((X-9, 30, .8), (X-12, 40, .6)): p.line(x, y, x+14*C(-a), y+14*S(-a), 1.2, (236, 252, 255), .6)
    p.rect(X-W_-2, 2, X+W_+2, 10, (24, 48, 78)); p.rect(X-W_-2, 9, X+W_+2, 10, (120, 190, 214)); p.rect(X-W_-3, 82, X+W_+3, 92, (24, 48, 78)); p.rect(X-W_-3, 82, X+W_+3, 83.2, (150, 214, 230)); p.rect(X-6, 85, X+6, 89, (8, 20, 36)); p.rect(X-5, 86, X-1, 88, (255, 90, 70)); p.rect(X+1, 86, X+3, 88, (255, 190, 90))
    [p.poly([(x, 10), (x+3, 10), (x+1.4, 10+h)], (206, 242, 250)) for x, h in ((X-24, 9), (X-19, 5), (X+17, 7), (X+21, 12), (X-6, 4))]; [p.poly([(x, 0), (x+5, 0), (x+2.4, h)], (150, 210, 232)) for x, h in ((2, 14), (9, 8), (27, 11), (44, 7), (66, 15), (73, 7), (147, 10), (154, 16))]
    k = dict(key=(.7, .5, .4), rim=(226, 250, 252), rimdir=(.9, -.3, .1)); cast(p, 'rusk', 26, 92, 1.55, 300, aim=-8, legs=((3.6, 0, 0), (-3, 0, 0)), wind=.3, **k); cast(p, 'vey', 74, 93, 1.75, 284, aim=None, lean=7, legs=((3.6, 0, 0), (-3, 0, -8)), hands=((3.6, 8.4, 6.6), (-4.6, 1.5, -1)), wind=.2, **k)
    [p.disc(x, y, q, (236, 252, 255), .5) for x, y, q in ((86, 46, 2.2), (89, 44, 1.6), (42, 47, 1.8))]
    for _ in range(40): x, y = r.random()*160, r.random()*96; p.rect(int(x), int(y), int(x)+1, int(y)+1, (240, 252, 255), .5+.5*r.random())
    return p.bloom(.2).done(1.02, sink=(90, 98))


def s6():
    """the second hive: a nave made of ribs, and it is all ears"""
    p = Pic(seed=15); VX, VY = 88, 46; p.I[:] = c255((255, 206, 150)); p.glow(VX, VY, 20, (255, 240, 190), .6); n = p.noise(9, 9, 4); a = np.arctan2((p.y-VY)*.9, p.x-VX); L = [(244, 120, 120), (206, 62, 116), (146, 38, 112), (92, 26, 92), (48, 20, 66), (22, 18, 42)]
    for i, c in enumerate(L):
        R = 11*1.5**i; d = np.hypot((p.x-VX)/1.05, (p.y-VY-R*.12)/1.02); w = R*(1+.10*np.sin(a*6+i*1.7)+.12*(n-.5)-.16*np.clip(np.cos(a*2+PI), 0, 1)); o = d-w; m = np.clip(o*2+.5, 0, 1); p.lay(m, c); p.lay(np.clip(1-np.abs(o-.6)/(.5+.14*i), 0, 1), L[i-1] if i else (255, 226, 170)); t = np.abs(np.sin(a*(7+i)+i)); p.lay(np.clip((.13-t)*9, 0, 1)*np.clip(o/3, 0, 1)*.7, L[min(i+1, 5)]); p.lay(np.clip(1-np.abs(o-R*.22)/(.6+.2*i), 0, 1)*.5, L[min(i+1, 5)])
    def ear(x, y, r_, c0, c1, c2, sq=.62):
        q = np.hypot((p.x-x)/sq, p.y-y)/r_; p.lay(np.clip((1.12-q)*r_, 0, 1), TX)
        p.lay(np.clip((1-q)*r_, 0, 1), c0); p.lay(np.clip(1-np.abs(q-.82)*5, 0, 1), c2); p.lay(np.clip(1-np.abs(np.hypot((p.x-x-r_*.08)/sq, p.y-y+r_*.06)/r_-.5)*6, 0, 1), c1); q2 = np.hypot((p.x-x-r_*.1)/sq, p.y-y+r_*.1)/r_; p.lay(np.clip((.24-q2)*r_*1.5, 0, 1), TX)
    for x, y, r_, k in ((22, 30, 13, 1.), (10, 62, 10, .8), (145, 24, 12, 1.), (153, 58, 12, .85), (44, 12, 7, .9), (128, 7, 6, .8), (130, 50, 6, .8), (47, 48, 5.5, .8)): ear(x, y, r_, *(tuple(v*k for v in c) for c in ((112, 30, 92), (190, 60, 116), (250, 130, 130))), .6 if x < 100 else .55)
    p.poly([(0, 96), (0, 86), (30, 80), (66, 76), (VX-8, 60), (VX+8, 60), (112, 76), (140, 82), (160, 88), (160, 96)], (60, 22, 66)); p.poly([(66, 96), (VX-7, 60), (VX+7, 60), (118, 96)], (236, 110, 116), .7); p.poly([(78, 96), (VX-3, 60), (VX+3, 60), (104, 96)], (255, 200, 150), .6)
    for i in range(7): y = 63+i*i*.8+i*2.; p.line(60-i*4, y+3, 116+i*4, y+3, 1.+i*.14, (92, 26, 92), .7)
    for x, h in ((34, 26), (56, 14), (118, 12), (136, 20)): p.line(x, 0, x+S(x)*2, h, 2.2, L[4], w1=1.); p.disc(x+S(x)*2, h+1.4, 2.6, (255, 170, 120)); p.disc(x+S(x)*2-.6, h+.6, 1., (255, 244, 200)); p.glow(x, h+1, 7, (255, 130, 100), .4)
    k = dict(key=(.1, -.7, .4), rim=(255, 210, 160), rimdir=(-.55, -.6, .2), rimk=.62, k=.72, tint=(1, .85, 1)); cast(p, 'rusk', 78, 94, 1.45, 186, aim=None, lean=4, legs=((2.6, 0, 0), (-2, 0, 0)), hands=((4.6, 3, 1), (-4.4, 4, 3)), **k); k['rimdir'] = (.6, -.55, .2); cast(p, 'vey', 103, 94, 1.38, 172, aim=None, lean=6, look=-24, legs=((3, 0, 0), (-2, 0, 0)), hands=((3.6, 5, 5), (-4, 5, 3)), wind=.5, **k)
    return p.bloom(.28).done(1.03, sink=(89, 97))


def s7():
    """the heart"""
    p = Pic(seed=17); p.sky([(0, (24, 14, 36)), (50, (84, 20, 48)), (96, (30, 12, 30))]); n = p.noise(16, 12, 3); p.lay(np.clip((n-.45)*3, 0, 1)*.6, (120, 30, 54)); X, Y = 98, 42; p.glow(X, Y, 60, (255, 90, 40), .6); p.glow(X, Y, 34, (255, 170, 70), .5); r = np.random.default_rng(8)
    for i in range(20): a = i*2*PI/20+r.uniform(-.1, .1); L = 60+r.random()*50; p.poly([(X+C(a-.04)*24, Y+S(a-.04)*24), (X+C(a+.04)*24, Y+S(a+.04)*24), (X+C(a+.07)*L, Y+S(a+.07)*L), (X+C(a-.07)*L, Y+S(a-.07)*L)], (255, 120, 50), .12)
    m = Model(); m.k = 5.; m.ell(1, (-3, 0, 2), (18, 15, 19), roll=-18); m.ell(1, (9, 1, 9), (12, 11, 11)); m.ell(1, (3, 2, -12), (11, 10, 13), roll=-30); m.k = 1.5
    for pts, a, b in (([(4, 0, 16), (2, 0, 28), (-8, 0, 36), (-10, 0, 60)], 6, 5), ([(12, 0, 16), (16, 0, 28), (30, 0, 34), (44, 0, 60)], 5, 4), ([(-14, 0, 12), (-26, 0, 20), (-40, 0, 18), (-70, 0, 34)], 4.4, 3), ([(-14, 0, -6), (-28, 0, -12), (-44, 0, -8), (-80, 0, -24)], 3.6, 2.4), ([(16, 0, -2), (30, 0, -6), (44, 0, 2), (80, 0, -8)], 4., 3), ([(4, 0, -22), (0, 0, -34), (8, 0, -60)], 4.4, 3)): m.limb(1, pts, a, b)
    for pts in ([(-14, 13, 14), (-8, 16, 4), (-10, 15, -6), (-4, 13, -16)], [(10, 11, 14), (6, 16, 4), (10, 13, -6)], [(-8, 16, 4), (4, 17, 6), (14, 11, 2)]): m.limb(2, pts, 1.5, .8, k=1.)
    img, mask = photo(m, {1: M((206, 44, 60), .7, dirt=.9, bump=.7, gloss=26, vein=(255, 190, 70), crack=.045, scale=7), 2: M((255, 150, 80), .5, .5, dirt=.3, bump=.2)}, 160, 96, X, Y, yaw=0, pitch=4, gain=1.7, sun=(1.2, .9, .8), amb=(.34, .16, .26), key=(-.5, .7, .5), back=(.6, .2, .1)); p.paste(img, mask)
    p.glow(X-2, Y, 13, (255, 200, 90), .4); w = p.noise(9, 7, 8); e = np.hypot((p.x-80)/96, (p.y-46)/64)+(w-.5)*.5; p.lay(np.clip((e-.86)*5, 0, 1), TX); p.lay(np.clip(1-np.abs(e-.86)*22, 0, 1)*.5, (190, 50, 50))
    for x, y, s, a in ((34, 14, 4, .3), (52, 24, 2.4, 1.), (140, 66, 3.6, 2.), (128, 80, 2.4, .6), (60, 6, 3, .2), (148, 30, 2.6, 1.3)): q = [(x+C(a+t)*s*k_, y+S(a+t)*s*k_) for t, k_ in ((0, 1.2), (1.3, .9), (2.6, 1.2), (3.9, .8), (5., 1.1))]; p.poly(q, (44, 18, 42)); p.line(*q[0], *q[1], .9, (255, 130, 70)); p.line(x, y-s, x, y-s-7, .8, (200, 80, 60), .4)
    p.poly([(0, 78), (30, 77), (52, 80), (62, 85), (58, 96), (0, 96)], TX); p.line(0, 78, 30, 77, 1.1, (255, 150, 80)); p.line(30, 77, 52, 80, 1.1, (255, 150, 80)); p.line(52, 80, 62, 85, 1.1, (255, 150, 80))
    k = dict(key=(.8, .5, .3), rim=(255, 210, 120), rimdir=(.9, -.3, .1)); cast(p, 'rusk', 21, 77.5, 1.3, 294, aim=20, legs=((3.6, 0, 0), (-3, 0, 0)), wind=1., **k); cast(p, 'vey', 43, 79.5, 1.22, 292, aim=26, lean=10, legs=((4.4, 0, 0), (-3.6, 0, -8)), dz=1.4, wind=1.2, **k)
    p.embers(50, (255, 190, 100)); return p.bloom(.3).done(1.05, sink=(89, 97))


def charge():
    """two pairs of hands and one handle"""
    p = Pic(seed=19); p.sky([(0, (18, 14, 34)), (60, (52, 18, 52)), (96, (16, 14, 30))]); n = p.noise(15, 12, 5); v = np.clip(1-np.abs(n-.5)*26, 0, 1); p.lay(np.clip((n-.4)*3, 0, 1)*.5, (74, 22, 60)); p.lay(v*.6, (120, 34, 70)); p.glow(80, 48, 52, (255, 70, 50), .55); p.glow(80, 48, 22, (255, 150, 80), .5)
    p.poly([(0, 86), (50, 84), (110, 84), (160, 87), (160, 96), (0, 96)], (24, 16, 34)); p.poly([(40, 86), (120, 86), (134, 94), (26, 94)], (150, 44, 50), .5)
    m = Model(); m.cyl(1, (0, 0, 9), 7.4, 9, rnd=1.4); [m.tor(3, (0, 0, z), 7.3, 1.2) for z in (2, 16)]; m.box(3, (0, 6.6, 9), (4, 1.4, 4.4), .6); m.box(2, (0, 7.8, 10), (2.8, .8, 1.5), .3); m.cyl(3, (0, 0, 19), 4.6, 2.2); m.cap(5, (0, 0, 20), (0, 0, 27), 1.3); m.cap(5, (-6.4, 0, 27.4), (6.4, 0, 27.4), 1.5); m.ell(2, (0, 1, 22), (3.4, 3, 1.6)); [m.box(4, (x, 7.9, 5.6), (.8, .5, .8), .2) for x in (-2, 0, 2)]
    dv = {1: ((52, 30, 64), (120, 70, 106), (216, 140, 130)), 2: ((255, 90, 60), (255, 170, 100), (255, 240, 200)), 3: (TX, (52, 30, 64), (120, 70, 106)), 4: ((255, 214, 130),)*3, 5: ((120, 70, 106), (216, 140, 130), (255, 232, 200))}
    k = dict(lean=15, dz=6.4, legs=((4.6, 0, 0), (-7.6, .8, -62)), aim=None, wide=2.4, head=8, pitch=4, rimk=.5, rim=(255, 150, 90)); cast(p, 'rusk', 43, 93, 2.62, 282, hands=((1.2, 11.6, 6.2), (-1.8, 11., 6.8)), key=(.85, .5, .1), rimdir=(.95, 0, .05), wind=.3, **k); cast(p, 'vey', 117, 93, 2.56, 78, hands=((1.6, 11.8, 6.6), (-1.2, 11.4, 6.)), key=(-.85, .5, .1), rimdir=(-.95, 0, .05), wind=.3, **k)
    p.cel(m, dv, 80, 92, pitch=8, key=(0, .7, .7), wd=1.); p.glow(80, 34, 15, (255, 90, 60), .5)
    p.embers(16, (255, 150, 90)); return p.bloom(.25).done(1.05, sink=(90, 97))


def hold(who='rusk'):
    """one stays"""
    o = 'vey' if who == 'rusk' else 'rusk'; p = Pic(seed=23); X, Y = 62, 46; d = np.hypot((p.x-X)*.86, p.y-Y); a = np.arctan2(p.y-Y, p.x-X); st = [(0, (255, 255, 240)), (17, (255, 246, 190)), (30, (255, 200, 100)), (46, (236, 100, 60)), (66, (130, 34, 66)), (92, (34, 20, 52))]; w = d*(1+.10*np.sin(a*9)+.06*np.sin(a*17+1)); p.I = np.stack([np.interp(w, [q[0] for q in st], [q[1][i]/255 for q in st]) for i in range(3)], -1)
    for i in range(14): b = i*2*PI/14+.1; p.poly([(X, Y), (X+C(b-.05)*130, Y+S(b-.05)*130), (X+C(b+.05)*130, Y+S(b+.05)*130)], (255, 226, 150), .16)
    n = p.noise(10, 9, 3); e = np.hypot((p.x-78)/94, (p.y-48)/62)+(n-.5)*.42; p.lay(np.clip((e-.84)*7, 0, 1), TX)
    for x, y, s, q in ((22, 12, 4.4, .3), (96, 9, 3.4, 1.), (42, 6, 3, 2.), (106, 78, 3.6, .7), (112, 58, 2., .2)): p.poly([(x+C(q+t)*s*k, y+S(q+t)*s*k) for t, k in ((0, 1.2), (1.3, .9), (2.6, 1.2), (3.9, .8), (5., 1.1))], (44, 18, 42))
    p.poly([(0, 84), (40, 87), (92, 87), (130, 84), (160, 86), (160, 96), (0, 96)], TX); p.poly([(44, 87), (84, 87), (100, 96), (26, 96)], (255, 190, 100), .5)
    for x, y, sc, yw, ph, kd in ((18, 88, 1.25, 285, .1, 'hound'), (103, 89, 1.05, 75, .5, 'hound'), (6, 87, 1.1, 285, .3, 'stalker')): p.cel(beast(kd, sc, 'hit', ph), {**{j: (TX, TX, (92, 26, 52)) for j in range(11)}, hive.GLOW: ((255, 236, 150),)*3}, x, y, yaw=yw, pitch=5, key=(.6 if x < 60 else -.6, .1, .5), rim=(255, 170, 90), rimdir=(.9 if x < 60 else -.9, -.2, .3), wd=.4, keep=.8)
    K = (30, 24, 48); [p.line(x, 0, x, 14, 1.2, K) for x in (131, 146)]                      # the lift
    p.rect(121, 13, 156, 17, K); p.rect(121, 60, 156, 64, K); p.rect(123, 17, 154, 60, (60, 26, 60), .75); k = dict(rim=(255, 206, 120), rimdir=(-.9, -.2, .1), key=(-.8, .5, .2)); cast(p, o, 141, 60.5, 1.22, 74, aim=None, lean=-20, dz=3.4, legs=((5.4, .4, 14), (1.6, 0, 0)), hands=((2.6, 8.6, 9.), (-5, 4.4, 9.6)), head=4, wind=-1.4, **k)
    [p.rect(x, 17, x+1.6, 60, K) for x in (121, 155)]; [p.rect(x, 17, x+.8, 60, K, .9) for x in (129, 148)]; p.rect(121, 13, 122, 64, (255, 170, 90)); p.rect(121, 60, 156, 61, (200, 90, 70)); p.disc(138, 15, 1.4, (255, 90, 60)); [p.line(116-i*3, 34+i*7, 104-i*2, 38+i*8, .9, (255, 226, 160), .7) for i in range(4)]
    s = 1.95; cast(p, who, X, 92, s, 184, aim=None, lean=-3, legs=((2.2, 0, 0), (-2.2, 0, 0)), wide=4.2, hands=((6.6, 1.2, 16.8), (-6.4, 1., -.6)), key=(0, -.5, .8), rim=(255, 220, 140), rimdir=(-.8, -.45, .1), rimk=.5, k=.8, wind=1.)
    hx, hy = X-6.6*s*1.02, 92-(13+2+16.6)*s; p.rect(hx-2, hy-7, hx+2, hy+6, TX); p.rect(hx-1.1, hy-6, hx+1.1, hy-3, (255, 80, 60)); p.glow(hx, hy-5, 8, (255, 60, 50), .6); P = [(hx, hy+6), (hx-5, hy+18), (hx-3, hy+34), (hx-9, hy+48), (hx-4, 90)]; [p.line(*u, *v, 1.2, TX) for u, v in zip(P, P[1:])]
    p.embers(34, (255, 220, 140)); return p.bloom(.25).done(1., sink=(90, 97))
def hold2(): return hold('vey')


def pot(p, who, x, y, sc, yaw=200, **q):
    """a helmet; Rusk's has the red band tied round it"""
    m = Model(); m.push(sc=sc); m.ell(ARM, (0, -.3, .7), (3.1, 3.6, 3.4)); m.ell(PLATE, (0, -1.1, 2.3), (1.9, 2.9, 1.9)); m.ell(VISOR if who == 'vey' else DARK, (0, 1.4, .3), (2.85, 2.4, 1.35)); m.box(DARK, (0, 2.4, -2.), (1.7, 1.3, 1.1), .5)
    if who == 'rusk': m.tor(BAND, (0, -.2, 1.5), 3.3, .8, tilt=6); m.limb(BAND, [(0, -3.4, 1.4), (-1, -5, 0), (-.6, -6, -3)], .9, .5)
    m.pop(); return p.cel(m, flat(who), x, y, yaw=yaw, wd=.8, inner=3, **q)
def dawn1(who='vey'):
    """the other one walks out into the morning"""
    p = Pic(seed=29); p.sky([(0, (62, 84, 150)), (24, (130, 128, 186)), (44, (238, 170, 160)), (58, (255, 214, 150)), (70, (255, 240, 196)), (96, (120, 80, 110))]); p.ringed(26, 20, 13, (110, 112, 176), (170, 150, 200), (244, 214, 214), sun=(.9, .5), ring=(210, 180, 210), tilt=-.3, bands=.6); X, Y = 112, 58; p.glow(X, Y, 44, (255, 220, 130), .6, .8); p.disc(X, Y, 9, (255, 255, 236))
    p.clouds((255, 226, 190), 70, 5, .5, .66, 22, 60, .8, 7); p.clouds((190, 130, 170), 60, 4, .54, .7, 8, 44, .7, 3); A, B, C_ = (206, 128, 140), (140, 78, 118), (70, 42, 84)
    p.poly([(0, 66), (16, 58), (30, 48), (38, 46), (46, 50), (60, 62), (84, 66), (110, 63), (136, 67), (160, 60), (160, 96), (0, 96)], A); p.smoke(39, 47, 3, 47, (120, 84, 130), .8, 5, .34, 3.4); p.fog(56, 76, (255, 220, 170), .5)
    for x in range(-2, 166, 10): p.palm(x+S(x)*3, 84, 13+4*S(x*1.7), B, S(x)*2, 6, 8, 2.8, x+9, 1.4)
    p.rect(0, 80, 160, 96, B); p.fog(68, 92, (255, 190, 150), .45); [p.palm(x, 96, h, C_, l, 7, 14, 4.4, x, 2.2) for x, h, l in ((8, 40, 4), (150, 46, -5), (134, 26, 3), (24, 22, -2))]
    p.poly([(0, 90), (34, 83), (74, 82), (112, 86), (160, 92), (160, 96), (0, 96)], TX); [p.line(*u, *v, 1., (255, 206, 140)) for u, v in zip(((34, 83), (74, 82), (112, 86)), ((74, 82), (112, 86), (150, 91)))]
    k = dict(key=(.6, -.4, .5), rim=(255, 236, 180), rimdir=(.85, -.45, .15), rimk=.5); s = 1.85; cast(p, who, 66, 84, s, 200, aim=None, lean=3, legs=((3.2, 0, 0), (-2.6, 0, -12)), hands=((6., .6, -1.6), (-6., 1.2, -1.4)), head=-6, look=-14, wind=.7, **k)
    k['key'] = (.2, .7, .6); k['rimk'] = .7; pot(p, 'rusk', 53.5, 66, 1.8, 250, **k); pot(p, 'vey', 79, 65, 1.8, 300, **k)
    for x, y in ((84, 26), (91, 23), (98, 28), (72, 31)): p.line(x-3, y-1.3, x, y, .9, (110, 80, 140)); p.line(x, y, x+3, y-1.3, .9, (110, 80, 140))
    return p.bloom(.22).done(1., sink=(90, 97))
def dawn3(): return dawn1('rusk')


def both():
    """it has gone quiet: up and out"""
    p = Pic(seed=31); p.sky([(0, (18, 40, 62)), (50, (22, 62, 84)), (96, (12, 28, 44))]); n = p.noise(14, 12, 4); p.lay(np.clip((n-.42)*3, 0, 1)*.55, (12, 30, 48)); p.lay(np.clip(1-np.abs(n-.52)*24, 0, 1)*.35, (60, 130, 140)); X, Y = 128, 2
    m = Model(); m.k = 4.; m.ell(1, (-2, 0, 0), (13, 11, 14), roll=-16); m.ell(1, (6, 1, 6), (9, 8, 8)); m.k = 1.; [m.limb(1, q, 3.6, 2.4) for q in ([(0, 0, 12), (-3, 0, 22), (-10, 0, 50)], [(-10, 0, 8), (-20, 0, 12), (-50, 0, 24)], [(-10, 0, -6), (-20, 0, -8), (-50, 0, -2)], [(10, 0, 8), (20, 0, 16), (34, 0, 44)], [(0, 0, -12), (-2, 0, -20), (4, 0, -50)])]
    p.cel(m, {1: ((16, 38, 58), (34, 78, 98), (76, 138, 146))}, 34, 34, pitch=4, key=(.8, .3, .8), wd=.8, line=(12, 26, 42), keep=.6)                          # the heart, dark
    for w, k in ((30, .16), (20, .18), (11, .22)): p.poly([(X-w*.5, -4), (X+w*.6, -4), (62+w*.7, 100), (62-w*2.3, 100)], (255, 236, 180), k)
    p.glow(X, Y, 34, (255, 226, 160), .7); n = p.noise(8, 7, 9); d = np.hypot((p.x-X)/1.35, p.y+2)+(n-.5)*7; p.lay(np.clip(15-d, 0, 1), (255, 252, 228)); p.lay(np.clip(1.4-np.abs(d-15.6), 0, 1)*.8, (255, 206, 130))
    R = [(96, 100), (97, 82), (101, 70), (99, 58), (104, 47), (103, 40), (112, 36), (134, 34), (150, 30), (160, 30), (160, 100)]; p.poly(R, (14, 30, 46)); [p.line(*u, *v, 1.2, (255, 220, 150) if i > 3 else (120, 170, 160)) for i, (u, v) in enumerate(zip(R[1:-1], R[2:-1]))]; [p.line(x, y, x+6, y+3, .9, (40, 84, 98)) for x, y in ((106, 56), (116, 48), (104, 78), (124, 66), (140, 46), (112, 88), (138, 80), (150, 62))]
    p.poly([(0, 84), (26, 80), (60, 83), (100, 86), (100, 96), (0, 96)], (12, 26, 42)); q = {**{j: ((14, 34, 54), (36, 84, 102), (98, 164, 166)) for j in range(11)}, hive.GLOW: ((14, 34, 54),)*3, hive.DARK: ((12, 26, 42),)*3}
    for kd, x, y, s, yw in (('hound', 20, 91, 1.4, 290), ('mite', 42, 92, 1.4, 60), ('hound', 66, 93, 1.25, 80), ('mite', 6, 92, 1.3, 300), ('spitter', 86, 92, 1.1, 300)): b = beast(kd, s, 'walk', 0.); p.cel(b, q, x, y-2, yaw=yw, pitch=10, key=(.5, .2, .8), wd=.6, line=(12, 26, 42), keep=.5)                           # asleep
    k = dict(key=(.5, .4, .8), rim=(255, 240, 190), rimdir=(.55, -.3, .75), rimk=.55); cast(p, 'rusk', 90, 79, 1.5, 290, aim=None, lean=-4, dz=-.4, legs=((2.8, 3.4, -30), (-1.6, .4, -56)), hands=((3.4, 5.8, 15.6), (-3.8, 6.4, 7.4)), head=22, wind=-.6, **k)
    cast(p, 'vey', 119, 36.5, 1.45, 76, aim=None, lean=58, dz=6.4, legs=((4.4, 0, 0), (-6.4, .4, -50)), hands=((-1.2, 11.3, 6.6), (-4.6, 9.1, -.6)), head=-34, tails=False, **k)
    r = np.random.default_rng(5)
    for _ in range(34): y = r.random()*92; x = 62+(X-62)*(1-y/96)+r.normal(0, 12); p.rect(int(x), int(y), int(x)+1, int(y)+1, (255, 246, 206), .75)
    return p.bloom(.25).done(1.05, sink=(91, 98))


def morrow(m=None, sc=1., yaw=0, roll=0, tilt=0):
    """the ship that takes them home, nose to the eye"""
    m = m or Model(); m.push(sc=sc, yaw=yaw, tilt=tilt, roll=roll); m.box(1, (0, -4, 0), (6, 17, 4), 2.2); m.box(5, (0, 11, .4), (4.4, 7, 3), 1.8); m.box(6, (0, 15.4, 2.2), (3.2, 2.6, 1.1), .6); m.box(2, (0, 3, 4.2), (5, 1.4, .5), .2); m.box(2, (0, -2, 4.2), (5, 1.4, .5), .2); m.box(3, (0, 6, -4), (3, 5, .7), .3)
    for s in (1, -1):
        m.box(5, (s*9.5, -5, .8), (5, 5.6, .9), .5, roll=-s*6); m.cyl(1, (s*15, -5, .2), 4., 4.4); m.cyl(3, (s*15, -5, -4.2), 3.4, .7); m.cyl(4, (s*15, -5, -5), 2.7, .5); m.tor(2, (s*15, -5, 3.2), 4., .7); m.box(2, (s*6.1, 4, 0), (.4, 6, .6), .2); m.cap(3, (s*4, 4, -4), (s*5, 5, -9), .7); m.box(3, (s*5, 5.6, -9.4), (1.2, 2.2, .5), .2); m.box(4, (s*3.2, 17.6, -.6), (.8, .6, .7), .2); m.cap(5, (s*3, -18, 2), (s*4.4, -22, 10), 1.2, .6)
    m.pop(); return m
def dawn2():
    """room for two?"""
    p = Pic(seed=37); p.sky([(0, (30, 92, 150)), (26, (86, 162, 196)), (48, (136, 194, 202)), (62, (236, 220, 180)), (74, (255, 196, 130)), (96, (90, 70, 100))]); p.ringed(68, 15, 12, (64, 132, 176), (130, 188, 204), (232, 240, 226), sun=(.75, .6), ring=(206, 230, 226), tilt=.34, bands=.7); p.clouds((236, 244, 230), 60, 5, .52, .68, 12, 46, .6, 5); p.glow(118, 74, 34, (255, 220, 140), .3)
    A, B, C_ = (214, 150, 126), (128, 98, 122), (48, 58, 86); p.poly([(0, 72), (24, 66), (44, 71), (70, 64), (100, 71), (130, 66), (160, 70), (160, 96), (0, 96)], A); p.fog(62, 80, (255, 226, 170), .5); [p.palm(x+S(x)*3, 88, 12+4*S(x*1.7), B, S(x)*2, 6, 8, 2.8, x+9, 1.4) for x in range(-2, 166, 10)]; p.rect(0, 83, 160, 96, B)
    for x in (82, 137): b = np.clip((86-p.y)/44, 0, 1)*(p.y > 44); w = 3+(p.y-44)*.16; p.lay(np.clip(1.5-np.abs(p.x-x)/w, 0, 1)*b*.8, (255, 252, 214))
    n = p.noise(16, 8, 7); p.lay(np.clip(1.15-np.hypot((p.x-110)/46, (p.y-87)/11)+(n-.5)*1.1, 0, 1)*.85, (255, 226, 176))
    sh = {1: ((30, 48, 84), (92, 112, 146), (226, 232, 226)), 2: ((150, 60, 40), (232, 112, 50), (255, 180, 100)), 3: (TX, (40, 58, 92), (90, 106, 130)), 4: ((255, 226, 130), (255, 246, 190), (255, 255, 236)), 5: ((30, 48, 84), (118, 136, 164), (250, 250, 236)), 6: ((20, 70, 110), (60, 170, 200), (210, 250, 246))}
    p.cel(morrow(sc=1.85, yaw=-14, roll=-3), sh, 109, 36, pitch=-10, key=(-.5, .3, .8), rim=(255, 236, 180), rimdir=(.8, -.3, -.3), wd=.9); [p.glow(x, 45, 9, (255, 240, 170), .7) for x in (82, 137)]
    p.poly([(0, 78), (22, 74), (48, 75), (66, 81), (82, 90), (90, 96), (0, 96)], TX); [p.line(*u, *v, 1.1, (255, 222, 160)) for u, v in zip(((0, 78), (22, 74), (48, 75), (66, 81)), ((22, 74), (48, 75), (66, 81), (82, 90)))]; p.frond(4, 80, -1.2, 22, 6, TX); p.frond(2, 78, -.6, 18, 5, TX); p.frond(0, 80, -1.9, 20, 6, TX); p.palm(4, 96, 62, TX, 5, 7, 24, 6.5, 3, 3.4)
    k = dict(key=(.7, .2, .5), rim=(255, 246, 206), rimdir=(.85, -.3, .2), rimk=.52); cast(p, 'rusk', 34, 75.5, 1.5, 232, aim=None, lean=2, legs=((2, 0, 0), (-2, 0, 0)), hands=((5.6, 2.4, -1), (-5.6, 2, -1.6)), head=-4, wind=1., **k); cast(p, 'vey', 54, 77, 1.42, 236, aim=None, lean=2, legs=((2.6, 0, 0), (-2, 0, 0)), hands=((5.8, 1, -1), (-6.8, 3, 16)), head=-10, wind=1.1, **k)
    for x, y in ((150, 14), (143, 18), (68, 12)): p.line(x-3, y-1.3, x, y, .9, (40, 70, 110)); p.line(x, y, x+3, y-1.3, .9, (40, 70, 110))
    return p.bloom(.2).done(1., sink=(90, 97))


def over():
    """both down, and they come closer"""
    p = Pic(seed=41); p.sky([(0, (10, 14, 28)), (30, (40, 16, 44)), (58, (130, 30, 52)), (70, (190, 66, 60)), (96, (40, 16, 34))]); p.ringed(84, 40, 25, (70, 20, 48), (170, 50, 62), (250, 160, 120), sun=(.1, -.8), bands=.8); p.glow(84, 40, 46, (200, 40, 50), .3); p.clouds((40, 14, 40), 70, 5, .48, .64, 26, 66, .8, 6); J = (34, 14, 38)
    for x, h, l in ((10, 48, 5), (30, 30, -3), (138, 36, 4), (156, 52, -6)): p.palm(x, 78, h, J, l, 7, 15, 4.6, x, 2.4)
    p.bush(76, 5, J, 3, 10, L=13, w=4.); p.poly([(0, 74), (50, 72), (112, 72), (160, 75), (160, 96), (0, 96)], (44, 18, 40)); q = {**{j: (TX, TX, (70, 22, 46)) for j in range(11)}, hive.GLOW: ((255, 236, 140),)*3}
    for kd, x, y, s, yw, ac in (('husk', 84, 74, 1.5, 12, 'wind'), ('hound', 50, 74, 1.5, 300, 'walk'), ('stalker', 118, 74, 1.5, 62, 'wind'), ('mite', 68, 75, 1.2, 330, 'walk'), ('mite', 101, 75, 1.2, 30, 'walk'), ('husk', 20, 76, 1.3, 330, 'walk'), ('hound', 144, 77, 1.4, 60, 'walk')): p.cel(beast(kd, s, ac, x*.13), q, x, y, yaw=yw, pitch=6, key=(0, -.5, .7), rim=(255, 120, 90), rimdir=(.1, -.75, .5), rimk=.6, wd=.4, keep=.9)
    p.fog(66, 96, (170, 50, 60), .35); p.poly([(0, 86), (40, 82), (90, 84), (160, 80), (160, 96), (0, 96)], (28, 14, 32)); k = dict(key=(-.2, .5, .8), rim=(255, 150, 120), rimdir=(.1, -.6, .7), rimk=.6, k=.95)
    for who, x, y, s, yw, hd in (('rusk', 66, 90, 1.6, 282, ((5.4, 3, 14), (-7.6, 1.2, 9))), ('vey', 98, 92, 1.55, 78, ((5, 2, 12), (-7, 1.6, 8)))):       # on their backs, head to head
        m = Model(); m.push((0, 0, 2.6*s), tilt=90); hero(who, ((1.6, .4, 0), (3.6, 1.4, 14)), None, -2, 0, 10, 24, hands=hd, wind=.4, m=m, sc=s, pack=False); m.pop(); p.cel(m, flat(who, k=.95), x, y, yaw=yw, pitch=12, key=k['key'], rim=k['rim'], rimdir=k['rimdir'], rimk=.6, wd=.9, inner=2.4)
    p.embers(18, (255, 130, 90)); return p.bloom(.25).done(1.05, sink=(91, 97))


def log():
    """what the keeper of Site Thirteen left behind"""
    p = Pic(seed=43); p.sky([(0, (14, 20, 34)), (96, (22, 26, 42))]); n = p.noise(20, 16, 3); p.lay(np.clip((n-.45)*3, 0, 1)*.5, (34, 34, 56)); p.glow(82, 44, 70, (30, 130, 140), .5); q = lambda x, y: (82+(x-80)*C(-.07)-(y-44)*S(-.07), 44+(x-80)*S(-.07)+(y-44)*C(-.07)); R = lambda x0, y0, x1, y1, c, a=1.: p.poly([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)], c, a)
    gl = {ARM: ((60, 30, 40), (140, 66, 58), (226, 130, 92)), DARK: (TX, (40, 30, 48), (92, 66, 80)), PLATE: ((60, 30, 40), (190, 92, 66), (255, 190, 130))}
    m = Model(); m.k = .8                                         # fingers behind, their tips round the left edge
    for i, (z, L) in enumerate(((19, 7), (8.6, 9), (-2, 9), (-12.4, 7))): m.k = .8; m.cap(DARK, (-62, -4, z-1.5), (-51+L*.2, 3, z), 5.2, 4.8); m.cap(DARK, (-51+L*.2, 3, z), (-46+L*.5, 6, z+.5), 4.8, 4.); m.box(PLATE, (-55, 5.4, z), (3.6, 1.6, 3.), 1.)
    R(28, 6, 132, 82, TX); R(29, 7, 131, 81, (88, 92, 116)); R(30, 8, 131, 81, (46, 50, 72)); R(36, 13, 125, 73, TX); R(37, 14, 124, 72, (10, 52, 62)); [R(x, 76, x+7, 79, c) for x, c in ((58, (88, 92, 116)), (68, (88, 92, 116)), (78, (230, 96, 60)))]
    [R(37, y, 124, y+.6, (24, 92, 100), .8) for y in range(20, 72, 8)]; [R(x, 14, x+.6, 72, (24, 92, 100), .8) for x in range(45, 124, 9)]; r = np.random.default_rng(5); W_ = []
    for i in range(86): t = i/85; e = .16+.95*np.exp(-((t-.3)/.09)**2)+.62*np.exp(-((t-.62)/.13)**2); e *= 0.04 if t > .8 else 1; W_.append((38+i, 43+e*20*S(i*1.9)*(.5+.5*r.random())))
    for w, c in ((3.2, (24, 120, 124)), (1.3, (130, 250, 226))): [p.line(*q(*u), *q(*v), w, c, 1. if w < 2 else .5) for u, v in zip(W_, W_[1:])]
    R(40, 17, 62, 19, (96, 214, 206)); R(40, 21, 54, 22.6, (48, 150, 150)); R(108, 17, 121, 19, (255, 150, 80)); [R(40+i*4, 66, 42.6+i*4, 69-(i*7 % 3), (48, 150, 150)) for i in range(12)]
    for y in range(14, 72, 2): R(37, y, 124, y+.7, (4, 26, 38), .35)
    P = [((103, 13), (97, 26), (101, 35), (92, 46), (95, 58), (86, 73)), ((101, 35), (112, 40), (125, 37)), ((92, 46), (80, 50), (70, 60), (62, 61)), ((97, 26), (88, 22), (84, 14))]                   # broken glass
    for L in P: [p.line(*q(*u), *q(*v), 1.9, (6, 26, 36)) for u, v in zip(L, L[1:])]; [p.line(*q(u[0]+.8, u[1]), *q(v[0]+.8, v[1]), .8, (214, 250, 244)) for u, v in zip(L, L[1:])]
    p.poly([q(104, 14), q(124, 14), q(124, 36), q(112, 39), q(102, 34), q(98, 26)], (190, 240, 236), .13); p.cel(m, gl, 80, 44, pitch=4, key=(.5, .6, .6), rim=(120, 236, 220), rimdir=(.9, .1, .2), rimk=.7, wd=1.)
    m = Model(); m.k = 1.6; m.cap(DARK, (62, -6, -52), (46, 4, -36), 13, 9); m.cap(DARK, (46, 4, -36), (36, 9, -25), 7.4, 6.); m.cap(DARK, (36, 9, -25), (28, 11, -17.5), 6., 4.6); m.k = 0.; m.box(PLATE, (39, 13.4, -27), (4.6, 2., 3.6), 1.2, roll=40); m.box(ARM, (54, 9, -44), (13, 8, 5), 2.4, roll=48); p.cel(m, gl, 82, 44, pitch=4, key=(-.5, .6, .6), rim=(120, 236, 220), rimdir=(-.8, .1, .5), rimk=.72, wd=1.)
    return p.bloom(.25).done(1.05, sink=(90, 97))
PICS = dict(title=title, fleet=fleet, verge=verge, s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7, charge=charge, hold=hold, dawn1=dawn1, hold2=hold2, dawn3=dawn3, both=both, dawn2=dawn2, over=over, log=log, choose=choose)
