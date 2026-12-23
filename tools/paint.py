"""Levels are paintings: a height field with stuffs on it, seen straight from the side, lit by coloured lamps that throw shadows.
Every piece of a level is as wide as the console's map (256 pixels) and closes on itself, so any piece can follow any other."""
import math
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt as edt
SS = 3; PADX, PADY = 44, 24


def pnoise(h, w, scale, seed=0, octaves=4, fall=.5, sx=1.):
    """soft noise 0..1 that repeats after w points in x"""
    r = np.random.default_rng(seed); out = np.zeros((h, w)); a = 1.; tot = 0
    for o in range(octaves):
        s = max(scale/2**o, 1.); gw = max(2, round(w/(s*sx))); gh = int(h/s)+4; g = r.random((gh, gw)); y = np.arange(h)/s+1; x = np.arange(w)*gw/w
        g = np.pad(g, ((0, 0), (3, 3)), mode='wrap'); out += a*map_coordinates(g, np.meshgrid(y, x+3, indexing='ij'), order=2, mode='nearest'); tot += a; a *= fall
    return np.clip(out/tot, 0, 1)
def pcells(h, w, scale, seed=0, sq=1.):
    """scattered points: distance to the nearest and to the next, and which one; repeats in x. sq: how flat the cells are"""
    r = np.random.default_rng(seed); gw = max(2, round(w/scale)); sx = w/gw; sy = scale/sq; gh = int(h/sy)+3; P = r.random((gh, gw, 2)); y, x = np.mgrid[0:h, 0:w]; y = y/sy; x = x/sx; iy, ix = y.astype(int), x.astype(int); d1 = np.full((h, w), 9.); d2 = d1.copy(); who = np.zeros((h, w), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cy, cx = (iy+dy) % gh, (ix+dx) % gw; q = P[cy, cx]; d = np.hypot((y-(iy+dy+q[..., 0]))/sq, x-(ix+dx+q[..., 1])); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); who = np.where(n, cy*gw+cx, who); d1 = np.where(n, d, d1)
    return d1*scale, d2*scale, who


@njit(cache=True, fastmath=True)
def _bil(H, y, x):
    a, b = H.shape; y = min(max(y, 0.), a-1.001); x = min(max(x, 0.), b-1.001); i, j = int(y), int(x); u, v = y-i, x-j
    return (H[i, j]*(1-v)+H[i, j+1]*v)*(1-u)+(H[i+1, j]*(1-v)+H[i+1, j+1]*v)*u
@njit(cache=True, fastmath=True)
def _light(H, NX, NY, NZ, y0, x0, h, w, ss, Ls, spec, soft):
    """Ls rows: x, y, z, r, g, b, reach, 1 = from far away. -> diffuse and shine"""
    out = np.zeros((h, w, 3)); shine = np.zeros((h, w, 3))
    for j in range(h):
        for i in range(w):
            y, x = float(j+y0), float(i+x0); z = H[j+y0, i+x0]+.4; nx, ny, nz = NX[j+y0, i+x0], NY[j+y0, i+x0], NZ[j+y0, i+x0]; sp = spec[j+y0, i+x0]
            for l in range(Ls.shape[0]):
                if Ls[l, 7] > 0: dx, dy, dz = Ls[l, 0], Ls[l, 1], Ls[l, 2]; dist = 46.; att = 1.
                else:
                    dx, dy, dz = Ls[l, 0]*ss-x, Ls[l, 1]*ss-y, Ls[l, 2]-z; dx /= ss; dy /= ss; dist = math.sqrt(dx*dx+dy*dy+dz*dz)
                    if dist > Ls[l, 6]: continue
                    q = dist/Ls[l, 6]; att = (1-q*q)**2; dx /= dist; dy /= dist; dz /= dist
                nl = nx*dx+ny*dy+nz*dz
                if nl <= 0: continue
                s = 1.; t = 1.2; n = 0
                while t < dist and n < 46:
                    hz = z+dz*t
                    if hz > 44: break
                    g = hz-_bil(H, y+dy*t*ss, x+dx*t*ss); s = min(s, .5+g*soft/t)
                    if s <= 0: break
                    t += max(.8, t*.11); n += 1
                if s <= 0: continue
                s = min(s, 1.); f = nl*att*s
                for c in range(3): out[j, i, c] += f*Ls[l, 3+c]
                if sp > 0:
                    hx, hy, hv = dx, dy, dz+1.; q = math.sqrt(hx*hx+hy*hy+hv*hv); v = max((nx*hx+ny*hy+nz*hv)/q, 0.)**22*att*s*sp
                    for c in range(3): shine[j, i, c] += v*Ls[l, 3+c]
    return out, shine


class Paint:
    """coordinates are screen pixels. H height towards the eye, RGB what it is made of, G its own light, S shine"""
    def __init__(s, w=256, h=128, seed=0):
        s.w, s.h, s.seed = w, h, seed; q = (h*SS, w*SS); s.H = np.zeros(q); s.RGB = np.zeros(q+(3,)); s.G = np.zeros(q+(3,)); s.S = np.zeros(q); y, x = np.mgrid[0:q[0], 0:q[1]]; s.y = (y+.5)/SS; s.x = (x+.5)/SS
        s.lamps = []; s.amb = np.array((.2, .22, .3)); s.r = np.random.default_rng(seed*7+3); s.n = 0; s.fog = None; s.wrap = True
    def noise(s, scale, octaves=4, fall=.5, sx=1., seed=None): s.n += 1; return pnoise(*s.H.shape, scale*SS, (s.seed*131+s.n) if seed is None else seed, octaves, fall, sx)
    def cells(s, scale, sq=1., seed=None): s.n += 1; a, b, c = pcells(*s.H.shape, scale*SS, (s.seed*131+s.n) if seed is None else seed, sq); return a/SS, b/SS, c
    def paint(s, mask, rgb=None, h=None, add=None, spec=None, glow=None, top=False):
        m = np.clip(mask*1., 0, 1)
        if h is not None:
            if top: m = m*(h > s.H-1e-6)
            s.H = np.where(m > .5, h, s.H)
        if add is not None: s.H = s.H+add*m
        if rgb is not None: s.RGB += (np.asarray(rgb, float)/(255 if np.max(rgb) > 1.5 else 1)-s.RGB)*m[..., None]
        if spec is not None: s.S += (spec-s.S)*m
        if glow is not None: s.G += (np.asarray(glow, float)/255-s.G)*m[..., None]
        elif rgb is not None: s.G *= (1-m)[..., None]
    def dx(s, x): d = s.x-x; return (d+s.w/2) % s.w-s.w/2 if s.wrap else d
    def rect(s, x0, y0, x1, y1, soft=.35): c = (x0+x1)/2; d = s.dx(c); w = (x1-x0)/2; return np.clip(np.minimum(np.minimum(d+w, w-d), np.minimum(s.y-y0, y1-s.y))/soft+.5, 0, 1)
    def disc(s, x, y, r, soft=.35, sq=1.): return np.clip((r-np.hypot(s.dx(x), (s.y-y)*sq))/soft+.5, 0, 1)
    def seg(s, ax, ay, bx, by): px = s.dx(ax); dx, dy = bx-ax, by-ay; t = np.clip((px*dx+(s.y-ay)*dy)/(dx*dx+dy*dy+1e-9), 0, 1); return np.hypot(px-t*dx, s.y-ay-t*dy), t
    def lamp(s, x, y, z, rgb, reach, power=1.): s.lamps.append((x, y, z, *(np.array(rgb)/255*power), reach, 0.))
    def sun(s, d, rgb, power=1.): d = np.array(d, float); d /= np.linalg.norm(d); s.lamps.append((*d, *(np.array(rgb)/255*power), 0., 1.))
    # ------------------------------------------------------------ pieces many levels use
    def tube(s, x0, y0, x1, y1, rad, col, base=0, bands=0, spec=.5, r1=None, rough=0.):
        d, t = s.seg(x0, y0, x1, y1); L = math.hypot(x1-x0, y1-y0); R = rad if r1 is None else rad+(r1-rad)*t
        if rough: d = d+(s.noise(5, 3)-.5)*rough
        m = d < R; h = base+np.sqrt(np.clip(R*R-d*d, 0, None)); m &= h > s.H-1e-6; s.H = np.where(m, h, s.H); s.paint(m, col, spec=spec)
        if bands: s.paint(m & (np.abs((t*L+3) % bands-bands/2) < 1.1), np.array(col)*.6, add=.8)
        return m, t, d
    def cable(s, pts, col=(26, 26, 32), rad=1.1, z=8):
        for (a, b), (c, d) in zip(pts, pts[1:]): q, t = s.seg(a, b, c, d); m = (q < rad) & (z > s.H); s.paint(m, col, h=z, spec=.35)
    def hang(s, x0, y0, x1, y1, sag, col=(26, 26, 32), rad=1.1, z=8, n=10): s.cable([(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n+sag*4*(i/n)*(1-i/n)) for i in range(n+1)], col, rad, z)
    def slab(s, x0, y0, x1, y1, h, col, rim=1.2, top=None, spec=.3, sink=.8):
        m = (s.rect(x0, y0, x1, y1) > .5) & (h > s.H-1e-6); s.H = np.where(m, h, s.H); s.G[m] = 0; s.paint(m, col, spec=spec)
        if top is not None: s.paint(m & (s.rect(x0+rim, y0+rim, x1-rim, y1-rim) > .5), top, add=-sink)
        return m
    def blob(s, x, y, r, h, col, spec=.4, sq=1., base=0, glow=None): d = np.hypot(s.dx(x), (s.y-y)*sq)/r; hh = base+h*np.sqrt(np.clip(1-d*d, 0, 1)); m = (d < 1) & (hh > s.H-1e-6); s.H = np.where(m, hh, s.H); s.paint(m, col, spec=spec, glow=glow); return m, d
    def stripes(s, m, a=(222, 172, 40), b=(36, 34, 42), w=6): s.paint(m, b); s.paint(m & (((s.x+s.y) % w) < w/2), a)
    # ------------------------------------------------------------ light
    def render(s, soft=9., ao=1.):
        P, Q = PADX*SS, PADY*SS; md = 'wrap' if s.wrap else 'edge'; pad = lambda A: np.pad(np.pad(A, ((0, 0), (P, P)), mode=md), ((Q, Q), (0, 0)), mode='edge'); H = pad(s.H); gy, gx = np.gradient(H, 1/SS); gx = gx.clip(-5, 5); gy = gy.clip(-5, 5); n = np.sqrt(gx*gx+gy*gy+1); L = []
        for l in s.lamps:
            if l[7] > 0: L.append(l); continue
            for k in ((-s.w, 0, s.w) if s.wrap else (0,)):
                if -PADX-l[6] < l[0]+k < s.w+PADX+l[6]: L.append((l[0]+k+PADX, l[1]+PADY, *l[2:]))
        occ = np.zeros_like(H)
        for r in (2, 5, 11): occ += np.clip((gaussian_filter(H, r*SS/2)-H)/(r*1.1), 0, 1)
        o = np.clip(1-ao*occ*.8, .1, 1)[Q:-Q, P:-P]; d, sh = _light(H, -gx/n, -gy/n, 1/n, Q, P, s.h*SS, s.w*SS, SS, np.array(L or [(0,)*8], float), pad(s.S), soft)
        nz = (1/n)[Q:-Q, P:-P]; a = s.RGB*(d+s.amb*((.6+.4*nz)*o)[..., None])*(.45+.55*o)[..., None]+sh*o[..., None]+s.G
        if s.fog is not None: a = s.fog(a)
        return a.reshape(s.h, SS, s.w, SS, 3).mean((1, 3))


def tone(img, gain=1., sat=1.18, sharp=.6):
    """film curve, a little more colour, crisp edges -> 0..1"""
    v = np.clip(img*gain, 0, None); v = v*(1+v*.18)/(1+v*.62); g = v.mean(-1, keepdims=True); v = np.clip(g+(v-g)*sat, 0, 1)**(1/1.5)
    if sharp: v = v+sharp*(v-np.stack([gaussian_filter(v[..., c], .9) for c in range(3)], -1))
    return np.clip(v, 0, 1)
