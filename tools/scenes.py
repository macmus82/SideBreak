"""Title and story pictures: skies, jungle, fire and fog painted in layers, with models photographed into them, and the two soldiers in
full detail. Everything is in screen pixels, 0..1 colour; done() makes the final picture."""
import math, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation as dil, maximum_filter as mx, distance_transform_edt as edt
from rt import Model, shoot
from giant import M
from paint import Paint, tone
S, C, PI = math.sin, math.cos, math.pi
SS = 3
c255 = lambda c: np.array(c, float)/255
TXT0 = np.array([1, 2, 3])/31                                    # the ground of the screens with words (txt_pal in src/ui.c)
TX = tuple(TXT0*255)


def snap(P, w, h, ax, ay, yaw, pitch, L, far, persp=0.):
    """shoot(), but only looks where the model can be"""
    a = math.radians(yaw); p = math.radians(pitch); big = np.where(P[:, 0] == 1, np.maximum(P[:, 3], P[:, 4]), np.abs(P[:, 8:11]).max(1)*1.75+P[:, 3]); Q = np.vstack([P[:, 5:8], np.where(P[:, :1] == 1, P[:, 8:11], P[:, 5:8])]); r = np.tile(big, 2)+1; X = ax+Q[:, 0]*C(a)-Q[:, 1]*S(a); Y = ay+(Q[:, 0]*S(a)+Q[:, 1]*C(a))*S(p)-Q[:, 2]*C(p)
    e = 0 if not persp else 1e3; x0, x1 = (int(np.clip(v, 0, w)) for v in ((X-r).min()-1-e, (X+r).max()+2+e)); y0, y1 = (int(np.clip(v, 0, h)) for v in ((Y-r).min()-1-e, (Y+r).max()+2+e)); pr = np.full((h*SS, w*SS), -1, np.int32); o = np.zeros((h*SS, w*SS, 10))
    if x1 > x0 and y1 > y0: pr[y0*SS:y1*SS, x0*SS:x1*SS], o[y0*SS:y1*SS, x0*SS:x1*SS] = shoot(P, x1-x0, y1-y0, ax-x0, ay-y0, yaw=yaw, ss=SS, pitch=p, light=L, far=far, persp=persp)
    return pr, o


def near_(mid):
    """where a face has its eyes and lips: no lines round those"""
    return mx(np.isin(mid, (LIPS, EYE, LASH, STUB, IRIS)).astype(np.uint8), 5) > 0
class Pic:
    def __init__(s, w=160, h=96, seed=1):
        s.w, s.h = w, h; s.r = np.random.default_rng(seed); s.I = np.zeros((h*SS, w*SS, 3)); s.hit = np.zeros((h*SS, w*SS)); y, x = np.mgrid[0:h*SS, 0:w*SS]; s.x = (x+.5)/SS; s.y = (y+.5)/SS
    def lay(s, a, c):
        c = np.asarray(c, float); c = c/255 if c.max() > 1.5 else c; a = np.clip(a, 0, 1)[..., None]; s.I = s.I*(1-a)+c*a; return s
    def add(s, a, c): c = np.asarray(c, float); c = c/255 if c.max() > 1.5 else c; s.I = s.I+a[..., None]*c; return s
    def sky(s, stops):
        ys = [q[0] for q in stops]; cs = np.array([q[1] for q in stops], float)/255; s.I = np.stack([np.interp(s.y, ys, cs[:, i]) for i in range(3)], -1); return s
    def noise(s, sx, sy, seed=0, oct=4, dx=0.):
        """soft clouds, 0..1"""
        o = np.zeros_like(s.x); a = 1.; t = 0
        for k in range(oct):
            g = np.random.default_rng(seed*7+k).random((32, 32)); o += a*map_coordinates(g, [(s.y/sy*2**k+3) % 32, ((s.x+dx*s.y)/sx*2**k+5) % 32], order=1, mode='grid-wrap'); t += a; a *= .5
        return o/t
    def clouds(s, c, sx=60, sy=14, lo=.45, hi=.75, y0=-999, y1=999, k=1., seed=1, soft=14, dx=0.):
        n = np.clip((s.noise(sx, sy, seed, dx=dx)-lo)/(hi-lo), 0, 1); m = np.clip((s.y-y0)/soft, 0, 1)*np.clip((y1-s.y)/soft, 0, 1); return s.lay(n*m*k, c)
    def stars(s, n, y1, c=(255, 255, 255)):
        for _ in range(n): x, y, b = s.r.random()*s.w, s.r.random()*y1, s.r.random()**2; s.add(((abs(s.x-int(x)-.5) < .5) & (abs(s.y-int(y)-.5) < .5))*(.25+.75*b), c)
        return s
    def glow(s, x, y, r, c, k=1., sq=1.): d = np.hypot(s.x-x, (s.y-y)/sq); return s.add(k*np.exp(-(d/r)**2*2.2), c)
    def disc(s, x, y, r, c, a=1.): return s.lay(np.clip((r-np.hypot(s.x-x, s.y-y))*2+.5, 0, 1)*a, c)
    def poly(s, pts, c, a=1.):
        m = np.zeros_like(s.x, bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i+1) % n]
            if y0 == y1: continue
            m ^= ((s.y >= min(y0, y1)) & (s.y < max(y0, y1))) & (s.x < x0+(s.y-y0)*(x1-x0)/(y1-y0))
        return s.lay(m*a, c)
    def rect(s, x0, y0, x1, y1, c, a=1.): return s.lay(((s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1))*a, c)
    def line(s, x0, y0, x1, y1, w, c, a=1., add=False, w1=None):
        dx, dy = x1-x0, y1-y0; L = dx*dx+dy*dy+1e-9; t = np.clip(((s.x-x0)*dx+(s.y-y0)*dy)/L, 0, 1); d = np.hypot(s.x-x0-t*dx, s.y-y0-t*dy); ww = w if w1 is None else w+(w1-w)*t; m = np.clip((ww/2-d)*2+.5, 0, 1)*a
        return s.add(m, c) if add else s.lay(m, c)
    def smoke(s, x, y, w, h, c, k=.9, seed=1, lean=0., grow=2.2):
        t = np.clip((y-s.y)/h, 0, 1); cx = x+lean*(y-s.y)+S(1)*0; ww = w*(1+grow*t); n = s.noise(13, 13, seed, 4); d = np.abs(s.x-cx-(n-.5)*26*t)/ww; m = np.clip(1.25-d-(n-.35)*.9, 0, 1)*np.clip((y-s.y)/4+1, 0, 1)*(1-t**2.2); sh = np.clip(.45+(n-.4)*1.5+(cx-s.x)/ww*.35, 0, 1)
        c = np.asarray(c, float)/255; a = (m*k)[..., None]; s.I = s.I*(1-a)+(c*(.35+.95*sh[..., None]))*a; return s
    def fire(s, x, y, r, k=1., seed=1, core=(255, 246, 190), mid=(255, 150, 40), out=(190, 44, 18), sq=1., halo=.45):
        """a burst: ragged, white in the middle"""
        n = s.noise(r*.55, r*.55, seed, 4); d = np.hypot(s.x-x, (s.y-y)/sq)/r+(n-.5)*1.25
        for q, c in ((1., out), (.72, mid), (.42, core)): s.lay(np.clip((q-d)*7, 0, 1)*k, c)
        return s.glow(x, y, r*2.1, (255, 120, 40), halo*k)
    def embers(s, n, c=(255, 170, 70), y0=0, y1=None, x0=0, x1=None):
        for _ in range(n): x, y = int(x0+s.r.random()*((x1 or s.w)-x0)), int(y0+s.r.random()*((y1 or s.h)-y0)); s.rect(x, y, x+1, y+1, c, .5+.5*s.r.random())
        return s
    def fog(s, y0, y1, c, k=1., seed=5):
        n = s.noise(50, 9, seed, 3); m = np.clip((s.y-y0)/(y1-y0), 0, 1)*(.55+.9*(n-.2)); return s.lay(np.clip(m, 0, 1)*k, c)
    def cel(s, m, tones, ax, ay, yaw=0, pitch=4, key=(-.6, .5, .6), t=(.34, .66), line=TX, rim=None, rimdir=(1, -.2, .3), rimk=.62, wd=1.1, inner=1.6, keep=1.2, fade=None, own={}):
        """the same, but each stuff has just three flat tones and there is a dark line round everything: for pictures where colours are scarce.
        own: stuffs with limits t of their own; rim: colour of the light from behind; fade: (y0, y1), between them the figure sinks into the dark"""
        P = m.arr(); L = np.array(key, float); L /= np.linalg.norm(L); pr, o = snap(P, s.w, s.h, ax, ay, yaw, pitch, L, 300.); hit = pr >= 0; mid = P[:, 2].astype(int)[np.maximum(pr, 0)]
        v = np.clip(o[..., 0], 0, 1)*(.25+.75*o[..., 2])*.8+.2*o[..., 1]; pic = np.zeros_like(s.I)
        if wd: n = int(round(wd*SS)); disk = np.hypot(*np.mgrid[-n:n+1, -n:n+1]) <= n; s.lay(dil(hit, disk)*1., line)
        for i, (a, b, c) in tones.items(): q = hit & (mid == i); u = own.get(i, t); pic[q] = np.where((v[q] < u[0])[:, None], np.array(a)/255, np.where((v[q] < u[1])[:, None], np.array(b)/255, np.array(c)/255))
        if rim is not None: R = np.array(rimdir, float); R /= np.linalg.norm(R); pic[hit & (o[..., 4:7]@R > rimk) & (o[..., 1] > .55)] = np.array(rim)/255
        z = np.where(hit, o[..., 3], 1e3); e = hit & (mx(-z, 3) > -z+inner); e |= hit & (mx(mid, 3) != mid) & np.isin(mid, (VISOR, SKIN, HAIR)) & ~near_(mid); pic[e] = np.array(line)/255
        s.hit = np.maximum(s.hit, hit*keep); s.I = np.where(hit[..., None], pic, s.I)
        if fade: k = np.clip((s.y-fade[0])/(fade[1]-fade[0]), 0, 1)[..., None]*(hit[..., None]); s.I = s.I*(1-k)+np.array(line)/255*k
        return s
    def bloom(s, k=.35, r=5, t=.75): b = np.clip(s.I-t, 0, 4); s.I = s.I+k*np.stack([gaussian_filter(b[..., i], r*SS) for i in range(3)], -1)*3; return s
    def done(s, gain=1., sat=1.12, con=.18, sink=None, mask=1., dit=.9):
        """the finished picture, how much each tile's colours matter, and how freely each point may be mixed of two colours. sink: (y0, y1), between them it ends in the ground of the words"""
        a = s.I.reshape(s.h, SS, s.w, SS, 3).mean((1, 3))*gain; a = np.clip(a, 0, 4); a = np.where(a > .8, .8+.2*np.tanh((a-.8)/.35), a); g = a.mean(-1, keepdims=True); a = g+(a-g)*sat; a = np.clip(a, 0, 1); a = np.clip(a+con*(a*a*(3-2*a)-a), 0, 1)
        if sink: y = np.arange(s.h)[:, None]+.5; k = np.clip((y-sink[0])/(sink[1]-sink[0]), 0, 1); k = (k*k*(3-2*k))[..., None]; a = a*(1-k)+TXT0*k
        k = s.hit.reshape(s.h, SS, s.w, SS).mean((1, 3)); return a, 1+3.5*mask*k.reshape(s.h//8, 8, s.w//8, 8).mean((1, 3)).ravel(), np.clip(dit*(1-k), .12, 1)
    # ------------------------------------------------------------ what grows on Verge
    def frond(s, x, y, a, L, w, c, bend=.9, n=9, a_=1., side=None):
        """a feathered leaf: from x, y in the direction a (radians, 0 = right, up is negative), hanging over"""
        px, py = x, y; d = 1 if C(a) >= 0 else -1; m = np.zeros_like(s.x)
        for i in range(n):
            t = (i+1)/n; b = a+d*bend*t**1.4; nx, ny = px+C(b)*L/n, py+S(b)*L/n; m = np.maximum(m, s._seg(px, py, nx, ny, 1.2*(1-t)+.5)); q = w*(S(PI*min(1, .12+t*.9))**.7)
            for e in (1, -1): f = b+e*1.05; m = np.maximum(m, s._seg(nx, ny, nx+C(f)*q, ny+S(f)*q+q*.25, 1.5, .4))
            px, py = nx, ny
        return s.lay(m*a_, c)
    def _seg(s, x0, y0, x1, y1, w, w1=None): dx, dy = x1-x0, y1-y0; t = np.clip(((s.x-x0)*dx+(s.y-y0)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); return np.clip(((w if w1 is None else w+(w1-w)*t)/2-np.hypot(s.x-x0-t*dx, s.y-y0-t*dy))*2.4+.5, 0, 1)
    def palm(s, x, y, h, c, lean=0., n=7, L=None, w=5., seed=1, tw=2.6):
        """a tall tree with a crown of fronds"""
        r = np.random.default_rng(seed); L = L or h*.45; px, py = x, y
        for i in range(8): t = (i+1)/8; nx, ny = x+lean*t*t, y-h*t; s.line(px, py, nx, ny, tw*(1.15-t*.5), c); px, py = nx, ny
        for i in range(n): a = -PI*(i+.5)/n+r.uniform(-.12, .12); s.frond(px, py, a, L*r.uniform(.8, 1.1), w, c, 1.25)
        return s
    def bush(s, y, amp, c, seed=1, step=9, x0=-8, x1=None, L=16, w=4.5):
        """a hedge of ferns along y"""
        r = np.random.default_rng(seed); x1 = x1 or s.w+8; xs = np.arange(x0, x1, step)
        for x in xs:
            q = x+r.uniform(-3, 3); h = y-r.random()*amp
            for a in (-2.7, -2.1, -1.57, -1., -.45): s.frond(q, h+6, a+r.uniform(-.2, .2), L*r.uniform(.7, 1.15), w, c, .7, 7)
        return s
    def den(s, x, y, r, c=TX, seed=1):
        """a dark thicket"""
        q = np.random.default_rng(seed)
        for i in range(13): s.frond(x, y, i*2*PI/13+q.uniform(-.2, .2), r*q.uniform(.9, 1.35), r*.3, c, .35, 7)
        return s.disc(x, y, r*.62, c)
    def paste(s, img, mask, x=0, y=0, keep=.8):
        """a finished little picture (screen pixels) with its mask"""
        h, w = mask.shape; I = np.zeros((s.h, s.w, 3)); K = np.zeros((s.h, s.w)); x0, y0, x1, y1 = max(0, x), max(0, y), min(s.w, x+w), min(s.h, y+h); I[y0:y1, x0:x1] = img[y0-y:y1-y, x0-x:x1-x]; K[y0:y1, x0:x1] = mask[y0-y:y1-y, x0-x:x1-x]; up = lambda A: np.repeat(np.repeat(A, SS, 0), SS, 1); k = up(K); s.I = np.where(k[..., None] > .5, up(I), s.I); s.hit = np.maximum(s.hit, k*keep); return s
    def eyes(s, x, y, k, c=(255, 226, 120), slant=.35, gap=2.6):
        """somebody looks at us out of the dark"""
        for e in (-1, 1): X = x+e*gap*k; s.poly([(X-e*1.5*k, y+.75*k), (X-e*1.1*k, y-.5*k+slant*k), (X+e*1.5*k, y-(.9+slant)*k), (X+e*1.1*k, y+.35*k)], c)
        return s.glow(x, y, 5.5*k, c, .22)
    def ringed(s, x, y, r, dark, mid, light, sun=(-.6, .8), ring=None, tilt=-.32, bands=1., seed=5):
        """a great planet, lit from the direction sun; ring: its colour"""
        dx, dy = (s.x-x)/r, (s.y-y)/r; d = np.hypot(dx, dy); u, v = dx*C(tilt)+dy*S(tilt), -dx*S(tilt)+dy*C(tilt); z = np.sqrt(np.clip(1-d*d, 0, 1)); L = np.array((*sun, .35)); L /= np.linalg.norm(L); nl = np.clip(dx*L[0]+dy*L[1]+z*L[2]+.12, 0, 1)
        if ring is not None: q = np.hypot(u, v*4.6); rg = ((q > 1.28) & (q < 1.95))*(.55+.45*np.sin(q*34))*np.where((q > 1.62) & (q < 1.68), 0, 1.); back = v < 0; s.lay(rg*back*.9*(d > .5), ring)
        b = .5+.5*np.sin(v*11+np.sin(u*3+seed)*.7+(s.noise(r*1.2, r*.2, seed)-.5)*4); k = np.clip(nl*(1-.35*bands*b), 0, 1)[..., None]; D, M_, L_ = (c255(c) for c in (dark, mid, light)); c = np.where(k < .5, D+(M_-D)*k*2, M_+(L_-M_)*(k*2-1)); s.I = np.where((d < 1)[..., None], c, s.I)
        if ring is not None: sh = (np.hypot(u, (v-.12)*4.6) > 1.28) & (np.hypot(u, (v-.12)*4.6) < 1.95) & (v < .4) & (v > 0) & (d < 1); s.I = np.where(sh[..., None], s.I*.72, s.I); s.lay(rg*~back*.95, ring)
        return s


# ---------------------------------------------------------------- the two soldiers
ARM, PLATE, CLOTH, DARK, STEEL, SKIN, GLOW, HAIR, VISOR, GUN, STRAP, BAND, STUB, LIPS, EYE, LASH, BRASS, IRIS = range(1, 19)
def ik(a, b, l1, l2, bend):
    """knee or elbow between two points, any direction; bend: which way it sticks out"""
    a, b, n = (np.array(q, float) for q in (a, b, bend)); d = b-a; L = np.linalg.norm(d)+1e-6; D = min(L, l1+l2-.01); u = d/L; k = (l1*l1-l2*l2+D*D)/(2*D); h = math.sqrt(max(l1*l1-k*k, 0)); n = n-u*(n@u); n /= np.linalg.norm(n)+1e-6; return a+u*k+n*h
STAND = ((3.2, 0, 0), (-3.4, 0, 0))
PROUD = dict(rusk=dict(legs=((.6, 0, 0), (-.6, 0, 0)), wide=5.6, toes=26, lean=-5, head=5, dz=.5, hold=((-8.6, 2.4, 3.2), 74, -10), hands=((7.4, .4, .6), None)),
    vey=dict(legs=((2.0, 0, 0), (-.4, 0, 0)), wide=2.5, toes=16, lean=-3, head=2, dz=.2, sway=1.0, hold=((-5.6, 1.6, .6), 80, -20), hands=((4.7, -.3, .9), None)))      # how each of them stands when somebody looks
def firearm(m, r):
    """what they carry: his is a machine gun with a drum, hers a slim rifle. Points forward, held at the grip"""
    if r:
        m.box(GUN, (0, 2.6, .3), (1.3, 4.8, 1.6), .4); m.cyl(DARK, (0, 3.6, -2.6), 2.5, 1.5, roll=90, rnd=.4); m.cap(GUN, (0, 6, .9), (0, 13, .9), 1.05); m.cyl(STEEL, (0, 13.6, .9), 1.5, 1.9, tilt=90); m.cyl(DARK, (0, 15.2, .9), .9, .5, tilt=90); m.box(STEEL, (0, 8.4, .9), (1.5, 1.6, 1.5), .4); m.box(DARK, (0, -3., -.2), (1.0, 2.2, 1.4), .4); m.box(GUN, (0, 2.6, 2.4), (.5, 2.6, .5), .2); m.box(GLOW, (-1.3, 1.2, .8), (.3, 1.0, .5), .1); m.box(DARK, (0, 8., -1.), (.9, 1.6, .8), .3)
    else:
        m.box(GUN, (0, 2.4, .2), (1.0, 4.4, 1.3), .4); m.box(DARK, (0, 2.8, -2.4), (.7, 1.0, 2.0), .3, tilt=12); m.cap(GUN, (0, 6, .5), (0, 11.5, .5), .8); m.cyl(STEEL, (0, 10.5, .5), 1.15, 2.6, tilt=90); m.cyl(DARK, (0, 13., .5), .7, .4, tilt=90); m.box(DARK, (0, -2.8, -.2), (.8, 2.4, 1.1), .4); m.cyl(DARK, (0, 1.8, 2.2), .8, 2.2, tilt=90); m.box(GLOW, (-1.1, 1.4, .5), (.3, 1.4, .4), .1)
def hero(who, legs=STAND, aim=None, lean=5., dz=.4, head=0., look=0., twist=0., hands=None, wind=0., helm=False, m=None, at=(0, 0, 0), sc=1., yaw=0., wide=2.6, gun=True, pack=True, tails=True, toes=0., sway=0., hold=None):
    """a soldier about 30 units tall. legs: (forward, up, toe) for the left and the right foot; aim: how high the gun points, None: no gun, then
    hands: where they are (seen from the hips: side, forward, up); twist: turns the chest; look: turns the head; toes: how far the feet point outwards;
    sway: the weight is on one leg; hold: (where, how high it points, to which side) a gun in the right hand alone. Faces south.
    Rusk: broad, bare arms, an open vest. Vey: slim and long-legged, in a suit that fits, long fair hair"""
    r = who == 'rusk'; m = m or Model(); m.push(at, yaw=yaw, sc=sc); hz = (13.4 if r else 14.2)-dz; hx = 2.35 if r else 1.6
    for s, (fy, fz, toe) in zip((1, -1), legs):
        hip = V(s*hx+sway, 0, hz+s*sway*.35); foot = V(s*wide*(1.08 if r else .86), fy, fz+(1.9 if r else 1.7)); kn = ik(hip, foot, *((6.4, 6.2) if r else (6.8, 6.6)), (s*(.25+toes*.012), 1, .15)); mid = (hip+kn)/2
        if r:
            m.cap(CLOTH, hip, kn, 3.0, 2.0); m.ell(CLOTH, mid+V(s*.5, .7, .6), (2.2, 2.4, 3.2), k=.6); m.cap(CLOTH, kn, foot, 2.1, 1.55); q = kn+(foot-kn)*.55; m.cap(ARM, kn+(foot-kn)*.22, q+(foot-kn)*.2, 2.2, 1.8); m.ell(PLATE, kn+V(0, 1.1, .2), (1.7, 1.3, 1.9)); m.box(ARM, mid+V(s*2.2, .1, .2), (1.0, 1.9, 2.0), .6)
            m.push(foot, tilt=toe, yaw=-s*toes); m.box(DARK, (0, 1.2, -.7), (1.8, 3.4, 1.15), .8); m.cap(DARK, (0, 0, -.4), (0, 0, 2.0), 1.85); m.box(STEEL, (0, 3.7, -.8), (1.35, .8, .7), .4); m.pop()
        else:
            m.cap(CLOTH, hip, kn, 2.1, 1.3); m.cap(CLOTH, kn, foot, 1.35, .95); m.ell(CLOTH, kn+(foot-kn)*.3+V(0, -.5, 0), (1.25, 1.35, 2.2), k=.6); m.cap(ARM, kn+(foot-kn)*.12, foot, 1.5, 1.15); m.ell(PLATE, kn+V(0, .8, .3), (1.05, .8, 1.5)); m.tor(STRAP, mid+V(0, .1, -.4), 1.8, .35)
            m.push(foot, tilt=toe, yaw=-s*toes); m.box(DARK, (0, 1.0, -.8), (1.15, 2.6, .85), .7); m.cap(DARK, (0, 0, -.4), (0, 0, 1.4), 1.2); m.pop()
    m.push((sway, 0, hz), tilt=-lean, roll=-sway*3)
    if r:
        m.ell(CLOTH, (0, 0, .4), (3.7, 2.7, 2.3)); m.box(STRAP, (0, 0, 2.0), (3.6, 2.7, .8), .4); m.box(STEEL, (0, 2.7, 2.0), (1.1, .4, .85), .2)
        for s in (1, -1): m.box(DARK, (s*3.0, 1.6, 1.2), (.9, .9, 1.4), .3)
    else:
        m.ell(CLOTH, (0, -.1, .2), (3.05, 2.35, 2.2)); m.box(STRAP, (0, 0, 1.8), (2.65, 2.0, .5), .4, roll=5); m.box(STEEL, (0, 2.0, 1.8), (.7, .35, .6), .2); m.box(DARK, (-2.9, .2, .6), (.6, 1.0, 1.3), .3)
    m.push((0, 0, 2.), yaw=twist, roll=sway*4); sh = 8. if r else 7.6; sx = 6.2 if r else 3.75
    if r:
        m.ell(SKIN, (0, 0, 1.8), (3.1, 2.3, 3.2)); m.ell(SKIN, (0, -.1, 5.9), (4.9, 2.9, 3.7), k=.8)
        for s in (1, -1):
            for z in (.5, 2.1, 3.7): m.ell(SKIN, (s*.95, 2.05+z*.1, z), (.98, .62, .8))
            m.ell(SKIN, (s*2.15, 2.2, 6.7), (2.3, 1.35, 1.75)); m.ell(SKIN, (s*3.7, -.5, 4.6), (1.6, 2.0, 3.2), k=.6); m.cap(SKIN, (s*3.8, -.3, sh+.6), (s*1.2, -.1, sh+2.6), 1.6, 1.4, k=.5)
            m.box(ARM, (s*4.0, .3, 3.6), (1.15, 2.9, 3.6), 1., roll=s*9); m.cap(PLATE, (s*3.5, 2.6, 7.6), (s*3.3, 2.7, 1.4), 1.0, .95); m.cap(ARM, (s*3.7, 1.9, 8.4), (s*3.4, -2., 8.8), 1.15)
        m.box(ARM, (0, -2.5, 5.4), (4.2, .9, 4.0), .8)
        for i in range(9): t = i/8; m.cap(BRASS, (-3.4+6.6*t, 3.0+1.0*S(PI*t), 8.2-7.2*t), (-2.8+6.6*t, 3.0+1.0*S(PI*t), 9.2-7.2*t), .52, .4)
        m.limb(STRAP, [(-3.8+6.9*t, 2.7+1.0*S(PI*t), 8.9-7.6*t) for t in np.linspace(0, 1, 7)], .75, .75); m.cap(STEEL, (.3, 3.6, 5.5), (.3, 3.7, 4.7), .5)
    else:
        m.ell(CLOTH, (0, 0, 1.6), (1.8, 1.5, 2.9)); m.ell(ARM, (0, -.1, 5.4), (2.95, 1.95, 3.0), k=.8); m.ell(PLATE, (0, .95, 5.7), (2.5, 1.5, 1.7), k=.5); m.box(ARM, (0, 1.5, 3.1), (1.2, .5, 1.1), .4)
        for s in (1, -1): m.cap(PLATE, (s*2.6, .2, 7.4), (s*1.0, .3, 8.4), .8, .6)
    if pack:
        if r: m.box(DARK, (0, -4.6, 5.6), (3.2, 1.7, 3.8), .9); m.box(GUN, (0, -6.0, 4.4), (2.2, .9, 1.7), .4)
        else: m.box(DARK, (0, -2.7, 4.6), (1.9, 1.1, 2.7), .8); m.box(GUN, (0, -3.7, 4.), (1.2, .5, 1.1), .3)
        for s in (1, -1): m.box(GLOW, (s*(1.8 if r else 1.1), -6.2 if r else -3.9, 7.4 if r else 6.2), (.6, .5, .6), .2)
    if aim is not None and gun:
        a = math.radians(aim); f = V(0, C(a), S(a)); u = V(0, -S(a), C(a)); g = V(-1.2, 2.6 if r else 2.2, sh-2.2)+f*1.6; m.push(tuple(g), tilt=aim); firearm(m, r); m.pop(); hd = [(1, g+f*7.4-u*.8), (-1, g+f*.4-u*1.7)]
    else:
        hd = [(s, None if h is None else V(*h)) for s, h in zip((1, -1), hands or ((sx+1.2, .8, -1.2), (-sx-1.2, .8, -1.2)))]
        if hold: g = V(*hold[0]); m.push(tuple(g), tilt=0, roll=hold[2]); m.push(tilt=hold[1]); firearm(m, r); m.pop(); m.pop(); hd[1] = (-1, g+V(0, .5, -.6))
    for s, h in hd:
        a = V(s*sx, 0, sh-.2); l = (5.4, 5.2) if r else (5.0, 5.0); e = ik(a, h, *l, (s*.9, -.5, -1.2)); q = e+(h-e)*.3
        if r:
            m.ell(SKIN, a+V(s*.2, 0, .5), (2.7, 2.7, 2.9)); m.cap(SKIN, a, e, 2.2, 1.7); c = (a+e)/2; n = np.cross(e-a, h-e); n = np.cross(n, e-a); n = n/(np.linalg.norm(n)+1e-6); m.ell(SKIN, c+n*.75, 2.05); m.ell(SKIN, c-n*.6, 1.95)
            m.cap(SKIN, e, h, 1.8, 1.25); m.ell(SKIN, e+(h-e)*.3, 1.95); m.cap(BAND if s < 0 else DARK, e+(h-e)*.66, e+(h-e)*.86, 1.55, 1.5); m.ell(DARK, h, 1.65); m.ell(SKIN, h+(h-e)/np.linalg.norm(h-e)*.7, 1.25)
        else: m.ell(PLATE, a+V(s*.15, 0, .3), (1.55, 1.75, 1.5)); m.cap(CLOTH, a, e, 1.2, 1.0); m.cap(CLOTH, e, h, 1.05, .8); m.cap(ARM, q, e+(h-e)*.85, 1.2, 1.0); m.ell(DARK, h, 1.05)
    m.cap(SKIN, (0, .1, sh+.6), (0, .5, sh+(3.2 if r else 3.0)), 2.3 if r else 1.05, 2.0 if r else .95); m.push((0, .6, sh+(5.0 if r else 4.9)), yaw=look, tilt=head+lean*.8, sc=1. if r else .92); w = wind
    if helm:
        m.ell(ARM, (0, -.3, .7), (3.1, 3.6, 3.4)); m.ell(PLATE, (0, -1.1, 2.3), (1.9, 2.9, 1.9)); m.ell(VISOR, (0, 1.4, .5), (2.85, 2.4, 1.35)); m.box(DARK, (0, 2.4, -2.), (1.7, 1.3, 1.1), .5); m.cap(PLATE, (-2.9, -1.2, 1.4), (-3.1, -4.2, 3.9), .75, .35); m.cyl(STEEL, (2.95, 0, .3), 1., .5, roll=90); m.cyl(STEEL, (-2.95, 0, .3), 1., .5, roll=90)
    else: skull(m, r, w, tails)
    if r and tails: m.limb(BAND, [(-.3, -2.7, 1.6), (-.5, -5.6, 1.9+w), (-.2, -8.6, .5-w), (-.6, -11.4, .8+w)], 1.1, .5); m.limb(BAND, [(-.2, -2.7, 1.2), (-.2, -5.0, -.5+w*.5), (-.5, -7.6, -2.4-w*.4)], .95, .45)
    m.pop(); m.pop(); m.pop(); m.pop(); return m
def skull(m, r, w=0., tails=True):
    """a bare head. Rusk: a jaw like a brick, a few days of beard, a red band round dark hair. Vey: fine features, full lips, and hair down her back, moved by the wind w"""
    if r:
        m.ell(SKIN, (0, .4, .2), (2.65, 2.85, 3.1), k=.4); m.box(SKIN, (0, 1.2, -1.9), (2.2, 1.75, 1.45), .9, k=.5); m.box(STUB, (0, 1.3, -2.2), (2.27, 1.78, 1.3), .9); m.ell(STUB, (0, 2.9, -2.95), (.85, .5, .6), k=.3); m.box(SKIN, (0, 2.95, .75), (1.9, .5, .5), .3, k=.4); m.cap(SKIN, (0, 3.1, .5), (0, 3.7, -.6), .42, .58, k=.4); m.ell(HAIR, (0, -1.0, 1.0), (2.85, 2.8, 2.9)); m.ell(HAIR, (0, -2.2, -1.2), (2.3, 1.5, 2.0))
        for s in (1, -1): m.ell(SKIN, (s*2.7, -.1, -.3), (.5, .8, 1.)); m.ell(EYE, (s*1.12, 2.86, .18), (.62, .42, .3)); m.ell(LASH, (s*1.0, 3.1, .18), (.26, .25, .3)); m.cap(LASH, (s*.62, 3.3, .58), (s*1.75, 3.0, .86), .2, .17); m.box(STUB, (s*2.42, .95, -.9), (.3, .7, 1.3), .25)
        m.cap(LASH, (-1.0, 2.98, -1.75), (.75, 3.02, -1.95), .15); m.tor(BAND, (0, .05, 1.75), 2.85, .78, tilt=7)
    else:
        m.ell(SKIN, (0, .5, .4), (2.3, 2.6, 2.8), k=.5); m.ell(SKIN, (0, 1.3, -1.5), (1.5, 1.6, 1.7), k=1.1); m.ell(SKIN, (0, 2.35, -2.5), (.55, .5, .5), k=.8); m.cap(SKIN, (0, 2.95, .3), (0, 3.3, -.62), .22, .34, k=.5)
        for s in (1, -1):
            m.ell(SKIN, (s*1.25, 1.95, -.55), (.8, .7, .75), k=.8); m.ell(EYE, (s*1.02, 2.62, .2), (.74, .42, .46)); m.ell(IRIS, (s*.98, 2.86, .2), (.4, .3, .42)); m.ell(LASH, (s*.98, 3.05, .2), (.2, .16, .22)); m.ell(EYE, (s*.98+.14, 3.14, .36), (.1, .1, .1))
            m.cap(LASH, (s*.36, 2.96, .52), (s*1.1, 2.98, .74), .13, .17); m.cap(LASH, (s*1.1, 2.98, .74), (s*1.95, 2.36, .62), .17, .1); m.cap(HAIR, (s*.5, 2.98, 1.3), (s*1.2, 2.86, 1.6), .13, .13); m.cap(HAIR, (s*1.2, 2.86, 1.6), (s*1.95, 2.3, 1.36), .13, .08)
        m.cap(LIPS, (0, 2.78, -1.72), (.62, 2.5, -1.6), .24, .1); m.cap(LIPS, (0, 2.78, -1.72), (-.62, 2.5, -1.6), .24, .1); m.ell(LIPS, (0, 2.62, -1.95), (.44, .42, .2)); m.cap(LASH, (-.3, 3.02, -1.8), (.3, 3.02, -1.8), .035)
        m.ell(HAIR, (0, -.8, 1.2), (2.85, 3.0, 3.0)); m.cap(HAIR, (.7, 1.9, 3.1), (-2.3, 1.5, 1.6), 1.15, .7, k=.4); m.cap(HAIR, (.8, 1.9, 3.0), (2.4, 1.1, .6), 1.0, .7, k=.4); m.limb(HAIR, [(-2.4, 1.3, 1.4), (-2.75, .9, -1.2), (-2.6, .7, -3.4), (-3.1, .9, -5.4)], .8, .45, k=.3); m.limb(HAIR, [(2.4, .9, .8), (2.75, .5, -1.6), (2.7, .3, -3.6), (3.0, .5, -5.0)], .8, .45, k=.3)
        if tails:
            for x, o, L in ((0, 0, 1.), (1.6, .5, .85), (-1.6, -.5, .9)): m.limb(HAIR, [(x*.8, -2.0, 1.4), (x, -3.8, -.8+w*.3+o), (x*1.1, -5.0*L-w*.5, -3.8+w*.8+o), (x, -6.2*L-w, -6.8*L+w*1.4), (x*.8, -8.0*L-w*1.2, -9.4*L+w*2.0)], 1.7, .5, k=.6)
        m.tor(BAND, (0, -.2, 2.0), 2.75, .36, tilt=24); m.cyl(PLATE, (-2.7, -.1, .2), .75, .5, roll=90); m.cyl(PLATE, (2.7, -.1, .2), .75, .5, roll=90); m.cap(DARK, (-2.7, .6, -.2), (-1.5, 2.6, -1.9), .18)
V = lambda *a: np.array(a, float)
def flat(who, line=TX, k=1., tint=(1, 1, 1)):
    """three flat tones for each stuff, for cel(); k, tint: how much light there is and its colour"""
    f = lambda *q: tuple(tuple(np.clip(np.array(c, float)*k*np.array(tint), 0, 255)) if c != line else line for c in q); r = who == 'rusk'
    a = ((84, 16, 40), (190, 38, 48), (255, 112, 80)) if r else ((14, 44, 84), (28, 124, 158), (120, 232, 226)); B = line
    return {ARM: f(*a), PLATE: f(a[0], a[1], a[2]), CLOTH: f(B, a[0], a[1]), DARK: f(B, B, a[0]), STEEL: f((66, 50, 110), (144, 126, 186), (240, 236, 252)), GUN: f(B, (66, 50, 110), (144, 126, 186)), STRAP: f(B, (110, 60, 50), (170, 100, 70)), BRASS: f((170, 90, 50), (240, 170, 70), (255, 236, 150)),
        SKIN: f((140, 62, 56), (222, 132, 88), (255, 204, 148)) if r else f((186, 96, 84), (246, 176, 128), (255, 226, 184)), GLOW: ((255, 190, 90),)*3, STUB: f((84, 46, 52), (150, 88, 72), (206, 134, 100)), HAIR: f(B, (62, 34, 44), (132, 78, 66)) if r else f((186, 116, 62), (248, 206, 110), (255, 246, 196)), VISOR: ((255, 150, 50), (255, 206, 90), (255, 250, 210)),
        BAND: f((120, 14, 34), (230, 40, 44), (255, 112, 80)) if r else f((20, 96, 130), (70, 196, 200), (190, 250, 236)), LIPS: f((150, 30, 50), (222, 56, 72), (255, 120, 120)), EYE: ((236, 240, 244),)*3, LASH: (B, B, B), IRIS: (B, (20, 96, 130), (40, 150, 190))}
def cast(p, who, x, y, sc=1., yaw=290, tint=(1, 1, 1), k=1., key=(.4, .6, .6), rim=None, rimdir=(.9, -.35, .15), pitch=3, wd=None, keep=1.2, fade=None, rimk=.62, **q):
    """puts a soldier into a picture; x, y: the feet"""
    big = sc > 1.7; return p.cel(hero(who, sc=sc, **q), flat(who, k=k, tint=tint), x, y, yaw=yaw, pitch=pitch, key=key, rim=rim, rimdir=rimdir, rimk=rimk, wd=(1.1 if big else .7) if wd is None else wd, inner=1.6 if big else 2.6, keep=keep, fade=fade)
def relief(p, q, gain=1.4, soft=9.):
    """a landscape made with paint.py becomes the ground of the picture"""
    p.I = np.repeat(np.repeat(tone(q.render(soft), gain), SS, 0), SS, 1); return p
def canvas(seed, amb=(.2, .22, .3)): q = Paint(160, 96, seed); q.wrap = False; q.amb = np.array(amb); return q
