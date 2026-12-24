"""THE CHOIR, the giant of stage 6: three great faces grown into a wall of organ pipes of bone. They have no thoughts of their own: they sing back what they have
heard. The one that sings opens its mouth wide, and that is where it can be hurt."""
import numpy as np
from scipy.ndimage import gaussian_filter
from giant import *
import themes, plans
from paint import Paint, tone
NAME = 'THE CHOIR'; W, H = 16, 10; ROAM = False; AT = (2, 1); BG = (10, 6, 18)
BONE, SKIN, FLESH, DEEP, BLK, GLOW, CORE, THREAD, PIPE, DEAD, DFLESH, EAR, REDG = range(1, 14)
MAT = {BONE: M((236, 214, 184), .3, dirt=.8, bump=.6, scale=6, rim=.12, vein=(110, 40, 70), crack=.02), SKIN: M((214, 164, 150), .35, dirt=.8, bump=.6, scale=5, rim=.12), FLESH: M((176, 34, 72), .6, .05, dirt=.9, bump=.9, scale=4, gloss=16, rim=.12), DEEP: M((92, 18, 58), .4, .05, dirt=.8, bump=.8, scale=4, rim=.2), BLK: M((16, 6, 20), .1, dirt=.2, bump=0),
    GLOW: M((40, 240, 200), 0, 1.), CORE: M((190, 255, 236), 0, 1.), THREAD: M((248, 226, 196), .4, .1, dirt=.2, bump=0), PIPE: M((190, 160, 158), .5, dirt=.8, bump=.4, scale=5, rim=.12), DEAD: M((84, 74, 94), .1, dirt=1.1, bump=1., scale=4, vein=(14, 8, 20), crack=.05), DFLESH: M((62, 26, 52), .2, dirt=1., bump=1., scale=4), EAR: M((206, 104, 116), .5, dirt=.6, bump=.4, scale=5, rim=.12), REDG: M((255, 60, 50), 0, 1.)}
AX, AY = 64, 80
PLACE = [(-42.5, 37.5, .97), (0., 42., 1.16), (42.5, 37.5, .97)]                    # x, z and size of the left, middle and right face


def ear(m, p, s, r, dead):
    """it listens"""
    a, b = (DFLESH, BLK) if dead else (EAR, DEEP); m.push(p, roll=s*14, sc=r); m.k = 1.2; m.ell(a, (0, 0, 1), (5.4, 3, 9)); m.k = 0; m.ell(b, (-s*.8, 2.2, 1.4), (3.4, 2.4, 6.4)); m.limb(a, [(s*3.6, 3, -5), (s*4, 3.6, 3), (s*1.4, 3.8, 8), (-s*2.6, 3.4, 6)], 1.5, 1.1); m.limb(a, [(s*1, 4, -4), (s*1.2, 4.6, 2), (-s*1.4, 4.4, 4)], 1.1, .8); m.ell(a, (0, 3, -7), (3, 2, 2.6)); m.pop()
def face(m, who, sing=0., eyes=0., roll=0., up=0., grim=0., dead=0., turn=0., pull=0.):
    """sing: how wide the mouth is; eyes: how far open; grim: a mouth drawn with pain; dead: 1 dark and broken"""
    x, z, sc = PLACE[who]; d = dead > .5; bone, skin, fl = (DEAD, DEAD, DFLESH) if d else (BONE, SKIN, FLESH); wd, hg = ((.92, 1.14), (1.06, 1.), (1.12, .88))[who]; o = sing
    m.push((x, up*2+sing*2, z+up), roll=roll, yaw=turn, sc=sc*(1+.03*sing))
    # pipes that grow out of the skull
    L = ([(-13, 14), (-7, 23), (0, 17), (7, 26), (13, 12)], [(-15, 9), (-9.4, 16), (-3.4, 21), (3.4, 21), (9.4, 16), (15, 9)], [(-13, 12), (-7, 26), (0, 17), (7, 23), (13, 14)])[who]
    for i, (px, ln) in enumerate(L):
        if d and i % 2: ln *= .35
        t = V(px*1.12, -5, 20*hg-abs(px)*.5+ln); m.cap(DEAD if d else PIPE, (px*.86, -5, 10), t, 3.1, 2.9); m.tor(bone, t+V(0, 0, .6), 2.7, 1.1); m.ell(BLK, t+V(0, 1, 1), (2.3, 2, 1.2)); m.ell(BLK, (px*1.06, -1.8, 20*hg-abs(px)*.5+ln*.42), (1.5, 1.6, 2.2)) if ln > 11 else None
    for s in (1, -1): ear(m, (s*17.6*wd, -3, 1), s, 1.05, d)
    # skull
    m.k = 3; m.ell(bone, (0, -3, 9*hg), (16*wd, 13, 16*hg)); m.ell(skin, (0, 0, -9*hg), ((11.4, 12.6, 14.4)[who], 11, 13)); m.k = 1.6
    for s in (1, -1): m.cap(bone, (s*2.2, 10.4, 9.6+grim*-1.6+eyes*1.4), (s*12.6, 6, 6.6+grim*2+eyes*1.8), 2.7, 2.2); m.ell(bone, (s*10*wd, 7.4, -3.6-o), (4.4, 4, 3.4))
    m.k = 0; m.k = 1.; m.cap(bone, (0, 10.6, 8), (0, 14.4, -3), 1.7, 2.7); m.k = 0
    for s in (1, -1):
        e = V(s*7.2*wd, 9, 3.6); m.ell(BLK, e, (4.9, 3.7, 3.7+eyes*.8)); m.ell(BLK, (s*1.4, 15.6, -4.6), (.9, 1.4, .9))
        if eyes < .3 and not d: m.k = .6; m.ell(skin, e+V(0, .7, .9), (4.4, 3.8, 2.7)); m.ell(skin, e+V(0, .6, -1.8), (4.4, 3.6, 1.7)); m.k = 0; m.cap(BLK, e+V(-3.6, 4., -.8), e+V(3.6, 4., -.8), .5)
        elif not d: m.ell(REDG if grim else GLOW, e+V(0, 2.2, 0), (2.4*eyes+.4, 2.4, 2.3*eyes+.4)); m.ell(CORE, e+V(0, 4.4, .3), (1.1*eyes, .9, 1.1*eyes)) if not grim else None
        if not d: m.cap(fl, e+V(s*-1, 3.4, -4), e+V(s*.6, 0, -13), .9, .5)                                  # it has wept
    # mouth
    mz = -14.5-o*4.4; jaw = V(0, 2.4, -23.4-o*8.4)
    if not (d and who != 1): m.k = 2.4; m.ell(skin, jaw, (8.6*wd, 7.6, 5.6)); m.limb(skin, [(-10*wd, 1, -12), (-8*wd, 3, -20-o*6), jaw, (8*wd, 3, -20-o*6), (10*wd, 1, -12)], 3.6, 3.6); m.k = 0
    mw = 6.4+o*2.4+grim*2; mh = 2.2+o*8.8+grim*1.6; m.push((0, 0, mz), roll=grim*9); m.ell(fl, (0, 9.2, 0), (mw+1.4, 4.8, mh+1.2)); m.ell(BLK, (0, 10.4, 0), (mw, 4.4, max(.6, mh-1.4)))
    if o > .2 and not d: m.ell(GLOW, (0, 11.3, -o*.3), (mw-.9, 4.3, mh-1.7)); m.ell(CORE, (0, 12.4, -o*.8), ((mw-1)*.62, 3.6, (mh-2)*.66))
    for i in range(5):                                      # what it was sewn shut with
        q = (i-2)*2.9*(mw/6.4); h = mh*math.sqrt(max(0, 1-(q/(mw+1.4))**2))+1.2
        if o < .25 and not d: m.cap(THREAD, (q-.8, 14.2-abs(q)*.2, h+.8), (q+.8, 14.2-abs(q)*.2, -h-.8), .75, .75)
        elif i in (1, 3) and not d: m.cap(THREAD, (q*1.15, 15.6, h), (q*.9+.8*S(i*5+roll), 15.8, -h), .62, .62)             # two still hold, like strings
        else: k = THREAD if not d else DEAD; m.cap(k, (q, 14-abs(q)*.2, h), (q+1.2*S(i*4), 14.8-abs(q)*.2, h-mh*(.6 if i != 2 else .44)), .9, .4); m.cap(k, (q+1, 14-abs(q)*.2, -h), (q, 14.8, -h+mh*.42), .9, .4)
    m.pop(); m.mouth.append((at(m, (0, 12, mz)), mw, mh))
    if d:                                                  # a hole in the skull; pieces of it come down
        m.ell(BLK, (6*(1 if who != 2 else -1), 7, 15), (6.4, 6, 6)); [m.box(DEAD, (6*S(i*2.4)*2.1, 12+i, -22-dead*3*i+4*S(i*3)), (2.8-i*.3, 2, 2.2), .8, roll=i*40) for i in range(5)]
        for i in range(4): a = i*1.57+.5; s = 1 if who != 2 else -1; spike(m, DEAD, (6*s+6.4*S(a), 10, 15+6*C(a)), (6*s+2.6*S(a+.5), 11.4, 15+2.6*C(a+.5)), 1.8)
    m.pop()
def at(m, p): return m.T+m.R@(V(*p)*m.sc)
def choir(f, t=0.):
    m = Model(); m.mouth = []; dead = [q.get('dead', 0) > .5 for q in f]
    for (x0, z0), (x1, z1), i in (((-30, 60), (-12, 66), 0), ((-26, 18), (-14, 24), 0), ((30, 60), (12, 66), 2), ((26, 18), (14, 24), 2), ((-58, 58), (-64, 70), 0), ((58, 58), (64, 70), 2)): m.k = 1.5; m.limb(DFLESH if dead[i] else FLESH, [(x0, -6, z0), ((x0+x1)/2, -4, (z0+z1)/2-4+S(t+x0)), (x1, -6, z1)], 3.6, 2.6); m.k = 0
    for i in (0, 2, 1):
        x, z, sc = PLACE[i]; m.k = 2; m.limb(DFLESH if dead[i] else DEEP, [(x-15*sc, -9, z-4), (x-10, -6, z-22), (x, -4, z-27), (x+10, -6, z-22), (x+15*sc, -9, z-4)], 5, 5); m.k = 0
        face(m, i, **f[i])
    m.mouth = [m.mouth[0], m.mouth[2], m.mouth[1]]; return m


def idle(t): return [dict(roll=2.6*S(t+i*2.1), up=1.3*S(t*1+i*2.1+1)) for i in range(3)]
def solo(w):
    f = [dict(roll=(6 if i < w else -6)*(1 if abs(i-w) == 1 else .6), up=-1) for i in range(3)]; f[w] = dict(sing=1., eyes=1., up=2.2, roll=0); return f
CRY = dict(sing=.8, eyes=1., up=1)
FILM = [('idle', dict(f=idle(k*2*PI/3), t=k*2.1)) for k in range(3)]+[('left', dict(f=solo(0))), ('mid', dict(f=solo(1))), ('right', dict(f=solo(2)))]
FILM += [('all', dict(f=[dict(sing=.72, eyes=.8, up=0, roll=r) for r in (4, 0, -4)])), ('all', dict(f=[dict(sing=1., eyes=1., up=2, roll=r) for r in (-3, 0, 3)])), ('hurt', dict(f=[dict(grim=1., eyes=1., up=-1.5, roll=r) for r in (-9, 5, 9)]))]
FILM += [('die', dict(f=[dict(dead=1., roll=-7, up=-2), dict(CRY, roll=-4), dict(CRY, roll=5)])), ('die', dict(f=[dict(dead=1.6, roll=-10, up=-4), dict(sing=1., eyes=1., up=2, roll=3), dict(dead=1., roll=8, up=-2)])), ('die', dict(f=[dict(dead=2., roll=-12, up=-6), dict(dead=1., roll=5, up=-3), dict(dead=2., roll=12, up=-6)]))]
def frame(i):
    m = choir(**FILM[i][1]); img, mask = photo(m, MAT, W*8, H*8, AX, AY, pitch=4, gain=1.25, key=(-.35, .55, .75), amb=(.26, .20, .36), sun=(1.1, .98, .92), back=(.42, .08, .22)); w = lambda p: where(Model(), p, AX, AY, pitch=4)
    g = np.clip(img[..., 1]-img[..., 0]-.1, 0, 1)*mask; b = gaussian_filter(g, 5)*2.2; img = np.clip(img+(b*(1-g*2).clip(0, 1))[..., None]*np.array((.02, .62, .50))*(.35+img.mean(-1, keepdims=True)), 0, 1)          # the song lights the face that sings it
    return img, mask, [(*w(p), 13, 14) if not FILM[i][1]['f'][k].get('dead') else (0, 0, 0, 0) for k, (p, a, c) in enumerate(m.mouth)]


def arena():
    """the wall behind them: an organ of bone, ribs that hold the vault, flesh between; below, shelves of cartilage"""
    g = plans.grid(PLAN)[0][:, :20]; p = Paint(160, 128, seed=6); p.wrap = False; X, Y = p.x, p.y; n = p.noise(12, 4, seed=4); n2 = p.noise(5, 3, seed=5)
    p.RGB[:] = np.array((44, 14, 46))/255*(.4+.9*n)[..., None]; p.H = 5*n+2*n2; p.S[:] = .4
    r = np.random.default_rng(3)
    for i in range(23):                                     # the pipes
        x = 3+i*7; c = abs(x-80)/80; top = 4+18*abs(math.sin(i*.82+.5))*(.4+c); w = 3.1-.5*(i % 2); col = np.array((112, 78, 104) if i % 3 else (84, 56, 92))*(.8+.25*r.random()); p.tube(x, top, x, 98+4*S(i*2.), w, col, base=6+2*(i % 2), spec=.5, rough=.5)
        p.paint(p.disc(x, top, w*1.15, sq=1.7), col*1.7, h=12); p.paint(p.disc(x, top-.2, w*.72, sq=1.7), (14, 6, 20), h=4); my = 88-10*abs(math.sin(i*1.3)); p.paint(p.disc(x, my, 1.9, sq=.62), (14, 6, 20), h=5); p.paint(p.disc(x, my-3.4, 2.2, sq=2.4), col*1.6, add=1.2)
    for s in (-1, 1):                                        # the ribs of the vault
        for k, (x0, w) in enumerate(((6, 5.4), (-6, 4))): P = [(80+s*(80-x0+4), 108), (80+s*(80-x0+3), 60), (80+s*(80-x0-6), 22), (80+s*(80-x0-26), -4)]; [p.tube(*a, *b, w, np.array((196, 156, 146))*(1-k*.4), base=16-k*4, spec=.5, rough=1.) for a, b in zip(P, P[1:])]
    for k in range(9): x = k*20+4; a = 97+4*S(k*2.); p.tube(x-12, a, x+12, 97+4*S(k*2.+2), 4.6, (120, 24, 54), base=10, spec=.5, rough=2.)                                                                # flesh where they end
    for x, y, rr in ((38, 52, 24), (80, 48, 28), (122, 52, 24)): q = np.clip(1-np.hypot((X-x)/rr, (Y-y)/(rr*1.4))**2, 0, 1)**.6; p.RGB *= (1-.75*q)[..., None]          # the shadow of the faces
    m = themes.solid(p, g); d = themes.inside(p, m); d1, d2, w_ = p.cells(12, sq=1.5, seed=21); t = r.random(w_.max()+1)[w_]; p.G[m] = 0; p.H = np.where(m, 17+4*np.clip(d/4, 0, 1)-np.clip(2-(d2-d1), 0, 2)*2.4+n2*2, p.H); p.RGB = np.where(m[..., None], np.array((100, 32, 64))/255*(.5+.6*t+.3*n2)[..., None], p.RGB); p.S[m] = .4
    p.paint(m & ((d2-d1) < 1.1) & (d > 3), (210, 80, 40), glow=(96, 24, 14))
    themes.lip(p, g, (240, 214, 186), (120, 70, 84), 2.4, 1.2, 3., v=(1,)); p.G += (m & (Y < 105.6))[..., None]*np.array((.34, .28, .25))
    for a, b, r_, k in themes.tops(g):
        if k == 2: x0, x1, y = a*8, b*8+8, r_*8; p.tube(x0+3, y+3.6, x1-3, y+3.6, 3.6, (206, 110, 118), base=20, rough=.8, spec=.2); p.G += ((X >= x0) & (X < x1) & (Y >= y+2) & (Y < y+7.4))[..., None]*np.array((.26, .05, .09)); p.paint((X >= x0) & (X < x1) & (Y >= y-.01) & (Y < y+2), (244, 220, 192), h=25, glow=(150, 128, 112)); [p.tube(x, y+5, x+q, y+16, 1.8, (170, 60, 86), base=12, r1=.6) for x, q in ((x0+5, -3), ((x0+x1)/2, 2), (x1-5, 3))]
    for x in (18, 142): p.blob(x, 101, 4, 4, (60, 230, 200), .5, base=16, glow=(20, 120, 104)); p.lamp(x, 96, 30, (60, 240, 210), 24, .5)
    for x in (56, 104): p.lamp(x, 110, 34, (255, 60, 70), 60, .8)
    p.lamp(80, 6, 40, (230, 180, 220), 80, .8); p.sun((-.35, -.6, .7), (240, 200, 210), .42); p.amb = np.array((.24, .18, .34)); return tone(p.render(), 1.35, 1.25)
PLAN = 'G 0 31 13; P 2 5 10; P 14 17 10; P 8 11 11'
