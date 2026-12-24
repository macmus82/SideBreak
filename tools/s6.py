"""6: THE SECOND HIVE. It doesn't sing, it listens: walls folded like ears, skins stretched over rings, funnels, strings, and between them
the things it took to hear with: loudspeakers, screens, a dish, bones."""
import math
import numpy as np
from plans import stage
from paint import pnoise, SS
from skies import cv, ramp, lay, ridge, small, glow
from themes import solid, inside, tops, lip, plates
A = np.array; TEAL, PINK, WARM, PALE = (56, 226, 206), (240, 66, 176), (255, 190, 140), (196, 176, 160)


def mix(a, b, t): return A(a, float)/255+(A(b, float)-A(a, float))/255*np.clip(t, 0, 1)[..., None]
def own(p, scale, octaves, seed):
    """noise that is the same in every piece at the seams and its own in the middle"""
    w = np.clip(np.minimum(p.x, p.w-p.x)/46-.35, 0, 1); return p.noise(scale, octaves, seed=seed)*(1-w)+p.noise(scale, octaves, seed=seed+p.seed*17)*w
def bow(p, pts, r0, r1, col, z=6, spec=.3, knots=0):
    """a round thing along a line, thick at its beginning or its end"""
    n = len(pts)-1
    for i, ((a, b), (c, d)) in enumerate(zip(pts, pts[1:])):
        u, v = i/n, (i+1)/n; p.tube(a, b, c, d, r0+(r1-r0)*u, col, base=z, spec=spec, r1=r0+(r1-r0)*v)
        if knots and i % knots == 0 and i: p.blob(a, b, (r0+(r1-r0)*u)*1.35, 2.2, A(col)*1.12, spec, base=z+(r0+(r1-r0)*u)*.8)
def curve(x0, y0, x1, y1, bx, by, n=9): return [((1-t)**2*x0+2*t*(1-t)*bx+t*t*x1, (1-t)**2*y0+2*t*(1-t)*by+t*t*y1) for t in np.linspace(0, 1, n)]


# ---------------------------------------------------------------- what it hears with
def ear(p, x, y, r, f=1, light=TEAL, z=5, col=(176, 146, 138), rot=.6):
    """one long rim that winds into its own hole"""
    X = p.dx(x)*f/.74; Y = p.y-y; rho = np.hypot(X, Y)/r; th = (np.arctan2(Y, X)+rot+math.pi) % (2*math.pi)-math.pi; k = .165; L = np.log(np.maximum(rho, .012))+k*math.pi; q = (L-k*th)/(2*math.pi*k)
    w = r*(.045+.085*rho); d = np.abs(q-np.round(q))*2*math.pi*k*rho*r; out = (q > 0)*q*2*math.pi*k*rho*r; m = out < w; rim = np.sqrt(np.clip(1-(d/w)**2, 0, 1)); h = z+r*(.05+.20*rho)*rim+1.2*(1-rho); m &= h > p.H-3
    p.H = np.where(m, h, p.H); p.RGB = np.where(m[..., None], mix((62, 38, 60), col, .22+.42*np.clip(1-rho, 0, 1)*(.5+.5*np.sin(th*2+1))+.85*rim), p.RGB); p.S = np.where(m, .25*rim, p.S); p.G[m] = 0
    c = np.clip(1-np.hypot(X, Y)/(r*.17), 0, 1); p.G += (c**.7)[..., None]*A(light)/255*1.1; p.lamp(x, y, 15, light, r*1.3, .8 if light == TEAL else .55)
def drum(p, x, y, rx, ry, col=TEAL, z=6, bone=(150, 128, 120), k=1.):
    """a skin on a ring, light behind it"""
    dx, dy = p.dx(x), p.y-y; e = np.hypot(dx/rx, dy/ry); a = np.arctan2(dy/ry, dx/rx); n = p.noise(7, 2); r = min(rx, ry); k_ = round(r*.55); s = np.abs(((a+n*.25)*k_/math.pi+.5) % 1-.5)*math.pi/k_*e*r; m = e < 1
    line = 1-.7*(s < .6)*(e > .3); wave = 1-.5*(np.abs(e-.62)*r < .6)-.4*(np.abs(e-.3)*r < .6); e0 = np.clip(1-6.5/r, .56, .84); g = np.clip((e0-e)*r/1.2, 0, 1)*(.26+.36*np.clip(1-(e/e0)**2, 0, 1)**1.2)*np.minimum(line, wave)*(.85+.25*n)*k          # dark towards the frame: there the colours change
    p.H = np.where(m, z-2+e*2, p.H); p.RGB = np.where(m[..., None], A((8, 9, 14))/255+A(col)/255*(.10*(e < e0))[..., None], p.RGB); p.G = np.where(m[..., None], A(col)/255*g[..., None], p.G); p.S = np.where(m, .1, p.S); p.paint(m & (e >= e0) & (s < .4), (70, 60, 62))
    for i in range(10): t = i*math.pi/5+.3; p.tube(x+math.cos(t)*rx, y+math.sin(t)*ry, x+math.cos(t)*(rx+6), y+math.sin(t)*(ry+6), 1.5, A(bone)*.8, base=z-1, r1=.6)
    t = np.abs(e-1)*r; q = t < 2.9; p.H = np.where(q, z+np.sqrt(np.clip(8.4-t*t, 0, None))*1.4, p.H); p.paint(q, A(bone)*1.05, spec=.3); p.lamp(x, y, 26, col, max(rx, ry)*2.1, .7*k)
def funnel(p, x0, y0, x1, y1, r, light=TEAL, z=9, col=(168, 140, 128), bend=0.):
    """a horn on a stalk, its mouth turned to us"""
    L = math.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/L, (y1-y0)/L; pts = curve(x0, y0, x1, y1, (x0+x1)/2-uy*bend, (y0+y1)/2+ux*bend, 8); n = len(pts)-1; R = [r*(.16+.72*(i/n)**2.6) for i in range(n+1)]
    for i in range(n): (a, b), (c, d) = pts[i:i+2]; p.tube(a, b, c, d, R[i], A(col)*(.72+.16*(i % 2)), base=z, spec=.25, r1=R[i+1])
    ux, uy = pts[-1][0]-pts[-2][0], pts[-1][1]-pts[-2][1]; L = math.hypot(ux, uy); ux /= L; uy /= L; dx, dy = p.dx(x1), p.y-y1; e = np.hypot((dx*ux+dy*uy)/(r*.5), (dx*uy-dy*ux)/r); top = z+r*.95
    m = (e < 1) & (top > p.H-2); p.H = np.where(m, top-np.clip(.8-e, 0, 1)*r*.8, p.H); p.paint(m, A(col)*1.22, spec=.3); q = m & (e < .78); p.RGB = np.where(q[..., None], A((44, 22, 46))/255, p.RGB); p.G = np.where(q[..., None], A(light)/255*(np.clip(.62-e, 0, 1)*1.5)[..., None], p.G); p.lamp(x1+ux*4, y1+uy*4, top+9, light, r*3.2, .8 if light == TEAL else .5)
def string(p, x0, y0, x1, y1, light=None, z=12, n=3, seed=0):
    p.cable([(x0, y0), (x1, y1)], (150, 170, 170), .5, z); g = np.random.default_rng(seed+int(x0)*7+int(y1))
    for i in range(n): t = g.uniform(.12, .9); p.blob(x0+(x1-x0)*t, y0+(y1-y0)*t, 1.5, 1.6, light or PALE, .3, base=z-.4, glow=light and A(light)*.9)
def rib(p, x, lean, w=4.4, col=(128, 108, 100), z=4, y1=112): bow(p, curve(x, 14, x+lean*.35, y1, x+lean*1.6, 58, 17), w*.7, w, col, z, .15, 2)
def spine(p, x0, x1, y, col=(172, 150, 132), z=8, drop=30, sag=6):
    """something large that died here: back and ribs"""
    n = int((x1-x0)/9)
    for i in range(n+1):
        t = i/n; X = x0+(x1-x0)*t; Y = y+sag*4*t*(1-t); L = drop*(.45+1.1*math.sin(math.pi*min(1, t*1.15+.05)))
        if i % 2 == 0 and 0 < i < n: bow(p, curve(X, Y, X-3, Y+L, X+11, Y+L*.55, 7), 2.4, 1.1, A(col)*.84, z-3)
        p.blob(X, Y, 5.2, 4.5, col, .2, base=z); p.tube(X, Y-3, X+2, Y-9, 1.7, A(col)*.9, base=z-1, r1=.7)
def skull(p, x, y, r, f=1, light=PINK, z=8, col=(188, 166, 146)):
    p.blob(x-f*r*.2, y-r*.1, r*.82, r*.5, col, .2, sq=1.12, base=z); bow(p, curve(x, y+r*.05, x+f*r*1.35, y+r*.42, x+f*r*.8, y-r*.05, 6), r*.56, r*.3, col, z-1); bow(p, curve(x-f*r*.35, y+r*.5, x+f*r*1.15, y+r*.86, x+f*r*.4, y+r*1.02, 6), r*.17, r*.12, A(col)*.8, z-1)
    for i in range(6): X = x+f*r*(.35+i*.17); p.tube(X, y+r*(.42+i*.02), X+f*.4, y+r*(.68+i*.02), r*.065, A(col)*1.15, base=z+r*.18, r1=r*.02)
    for a, b, q in ((.12, -.12, .2), (.98, .16, .07)): m = p.disc(x+f*r*a, y+r*b, r*q, sq=1.15) > .5; p.paint(m, (26, 12, 26), h=z, glow=(0, 0, 0))
    p.paint(p.disc(x+f*r*.15, y-r*.1, 1.5), light, glow=light)
def pipes(p, x, y, n=7, light=TEAL, z=7, col=(150, 126, 124)):
    """grown like an organ: the higher the tone the shorter the pipe"""
    for i in range(n):
        k = abs(i-(n-1)/2); X = x+(i-(n-1)/2)*9.5; h = 58-k*9; p.tube(X, y, X, y-h, 4.6, A(col)*(1-.05*k), base=z, spec=.3); p.blob(X, y-h, 5.4, 4, A(col)*1.15, .3, base=z+1, sq=1.5); p.paint(p.disc(X, y-h, 3.1, sq=1.7), (30, 14, 34), h=z+3)
        m = p.disc(X, y-15-(i % 2)*3, 2.1, sq=.55) > .5; p.paint(m, (20, 14, 30), h=z+2, glow=A(light)*.95)
    p.lamp(x, y-22, 32, light, 74, 1.1)


# ---------------------------------------------------------------- what it took
def speaker(p, x, y, w=22, h=34, z=8, light=PINK):
    p.slab(x-w/2, y-h, x+w/2, y, z+5, (74, 84, 104), rim=1.6, top=(50, 58, 78), spec=.35)
    for yy, r in ((y-h+9, 5.4), (y-13, 8.6)):
        d = np.hypot(p.dx(x), p.y-yy); m = d < r; p.H = np.where(m, z+1.5+np.abs(d-r*.55)*.5, p.H); p.paint(m, (92, 100, 118), spec=.4); p.paint(m & (np.abs(d-r*.62) < .7), (30, 32, 46)); p.blob(x, yy, r*.34, 2.4, (120, 126, 142), .5, base=z+1, glow=A(light)*.55); p.paint(np.abs(d-r) < .8, (128, 138, 156), add=.8)
def scope(p, x, y, w, h, col=TEAL, seed=1, z=9):
    """a screen: what somebody said last"""
    p.slab(x-2.5, y-2.5, x+w+2.5, y+h+2.5, z+2, (70, 78, 96), spec=.4); m = p.rect(x, y, x+w, y+h) > .5; p.paint(m, A(col)*.08, h=z, glow=A(col)*.07); t = (p.dx(x+w/2)+w/2)/w; g = np.random.default_rng(seed); v = sum(g.uniform(.3, 1)*np.sin(t*g.uniform(12, 60)+g.uniform(0, 6)) for _ in range(4))*np.sin(np.clip(t, 0, 1)*math.pi)*h*.16; p.paint(m & (np.abs(p.y-y-h/2) < .35), A(col)*.4, glow=A(col)*.3); p.paint(m & (np.abs(p.y-y-h/2-v) < .9+np.abs(np.gradient(v, axis=1))*2.4), col, glow=A(col)*1.1); p.lamp(x+w/2, y+h/2, 26, col, 40, .5)
def dish(p, x, y, r, z=7, light=PINK):
    p.tube(x, y, x+r*.3, y+r*1.7, 2.6, (72, 80, 98), base=z-2, spec=.4); d = np.hypot(p.dx(x), p.y-y); m = d < r; p.H = np.where(m, z+4+(d/r)**2*7, p.H); p.paint(m, (104, 114, 134), spec=.45); a = np.arctan2(p.y-y, p.dx(x)); p.paint(m & ((np.abs(np.sin(a*4)) < 1.2/np.maximum(d, 1)) | (np.abs(d-r*.55) < .6)), (62, 70, 90)); p.paint(np.abs(d-r) < 1.1, (168, 178, 196), add=1)
    for t in (.5, 2.6, 4.7): p.cable([(x+math.cos(t)*r*.8, y+math.sin(t)*r*.8), (x, y)], (150, 160, 178), .7, z+15)
    p.blob(x, y, 2.4, 2, (200, 200, 210), .4, base=z+14, glow=light)
def scrap(p, x0, y0, x1, y1, seed=0):
    """a wall of the station, grown over"""
    n = p.noise(9, 3, seed=seed+900); m = (p.rect(x0, y0, x1, y1) > .5) & (np.minimum(np.minimum(p.dx((x0+x1)/2)+(x1-x0)/2, (x1-x0)/2-p.dx((x0+x1)/2)), np.minimum(p.y-y0, y1-p.y))+(n-.55)*26 > 0); p.H = np.where(m, 4, p.H); p.G[m] = 0; plates(p, (74, 86, 108), 16, 16, .26, seed, m=m, spec=.3)


# ---------------------------------------------------------------- the place
def paint(p, g, deco):
    n1 = own(p, 38, 3, 61); n2 = p.noise(6, 3, seed=62); low = np.clip((p.y-40)/64, 0, 1); f = n1*6.4+n2*.22+np.sin(p.x*2*math.pi/256*2+p.y*.03)*.5; t = np.abs((f % 1)-.5)*2; t = t*t*(3-2*t)             # folds: lines of equal height of a soft land
    p.H = 2.5*t+n2*.7; p.RGB = mix((13, 26, 38), (34, 68, 74), t*.6+n2*.4-.05)*(.7+.5*n1)[..., None]; v = np.clip((p.noise(30, 3, seed=64)-.5)*5, 0, 1); p.RGB *= (1-.35*v)[..., None]; p.S[:] = .12
    for a in deco.get('scrap', []): scrap(p, *a)
    for a in deco.get('rib', [(22, 14), (236, -14)]): rib(p, *a)
    for k, fn in (('drum', drum), ('ear', ear), ('pipes', pipes), ('spine', spine), ('skull', skull), ('speaker', speaker), ('scope', scope), ('dish', dish), ('funnel', funnel)):
        for a in deco.get(k, []): fn(p, *a)
    for a in deco.get('string', []): string(p, *a)
    dark = np.clip((p.y-34)/22, 0, 1); deep = 1-np.clip((p.y-100)/20, 0, 1)*.85; p.RGB *= ((.4+.6*dark)*deep)[..., None]; p.G *= ((.5+.5*dark)*deep)[..., None]
    m = solid(p, g); d = inside(p, m); q = np.sin(d*.95+n2*4+n1*7); r = np.clip((d-3)/13, 0, 1); p.H = np.where(m, 19+3.4*np.clip(d/3.4, 0, 1)+q*.9+n2, p.H); p.RGB = np.where(m[..., None], mix((214, 180, 148), (78, 44, 70), r*1.15+n2*.3-.1)*(.86+.17*q)[..., None], p.RGB); p.G[m] = 0; p.S = np.where(m, .12, p.S)
    lip(p, g, (255, 240, 204), (150, 104, 98), 2.3, 1., 2.6)
    for a, b, r, k in tops(g):
        if k == 2: (skin if (a+r+p.seed) % 2 else shelf)(p, a*8, b*8+8, r*8, a+r)
        else: hairs(p, a*8, b*8+8, r*8, a+r)
    brine(p, g)
    for x, y, c in deco.get('bud', []): bud(p, x, y, c)
    for x, y, c in deco.get('glow', []): p.lamp(x, y, 30, c, 74, 1.5)
    p.sun((-.35, -.8, .55), (255, 226, 190), .44); p.sun((.7, -.1, .5), (110, 120, 220), .18); p.amb = A((.27, .26, .31))
def brine(p, g):
    m = solid(p, g, (3,))
    if not m.any(): return
    y0 = p.y[m].min(); v = np.clip((p.y-y0)/(p.h-y0), 0, 1); n = p.noise(4, 3, sx=3.4); q = np.abs(np.sin(p.y*1.1+n*7))**3; p.H = np.where(m, 8+n*2, p.H); p.RGB = np.where(m[..., None], A((44, 6, 32))/255, p.RGB); p.S = np.where(m, .25, p.S); p.G = np.where(m[..., None], mix((214, 44, 142), (60, 8, 60), v*1.25)*(.55+.9*q*n)[..., None], p.G); p.paint(m & (p.y < y0+1.7), (255, 170, 214), glow=(255, 170, 214)); xs = p.x[m]
    for x in range(int(xs.min())+12, int(xs.max()), 30): p.lamp(x, y0-6, 22, PINK, 40, .8)
def shelf(p, x0, x1, y, s):
    """cartilage, gills below"""
    c, w = (x0+x1)/2, (x1-x0)/2; u = p.dx(c)/w; th = 3.4+5.2*np.sqrt(np.clip(1-u*u, 0, 1)); q = (np.abs(u) < 1) & (p.y >= y) & (p.y < y+th); v = (p.y-y)/th; p.H = np.where(q, 21-v*3, p.H); p.RGB = np.where(q[..., None], mix((206, 172, 152), (96, 58, 82), v*1.1), p.RGB); p.G[q] = 0; p.S = np.where(q, .15, p.S); p.paint(q & (v > .38) & ((p.dx(c)*(1-.12*v)) % 4 < 1.4), (70, 40, 66), add=-1.2); edge(p, x0, x1, y)
    for x in (x0+4, x1-4): string(p, x, 20, x, y+1, z=11, n=1, seed=s)
def skin(p, x0, x1, y, s):
    """a skin between two knuckles, light in it"""
    c, w = (x0+x1)/2, (x1-x0)/2; u = p.dx(c)/w; th = 3.2+3.4*(1-u*u); q = (np.abs(u) < 1) & (p.y >= y) & (p.y < y+th); v = (p.y-y)/th; p.H = np.where(q, 20, p.H); p.RGB = np.where(q[..., None], A((40, 110, 112))/255, p.RGB); p.G = np.where(q[..., None], A(TEAL)/255*(np.clip(.62-.55*v, 0, 1)*(.6+.4*(np.abs(p.dx(c)) % 6 > 1.2)))[..., None], p.G); edge(p, x0, x1, y); p.lamp(c, y+13, 17, TEAL, w+22, .75)
    for X, f in ((x0+3.4, -1), (x1-3.4, 1)): p.blob(X, y+3.6, 4.2, 3, (206, 178, 160), .25, base=20); p.tube(X, y+5, X+f*1.5, y+13, 2., (150, 120, 118), base=13, r1=.7)
    edge(p, x0, x1, y)
def edge(p, x0, x1, y): p.paint((p.x >= x0) & (p.x < x1) & (p.y >= y) & (p.y < y+1.9), (255, 240, 212), h=24, spec=.1)
def hairs(p, x0, x1, y, s):
    """small things that stand up and turn to every step"""
    g = np.random.default_rng(s*37+p.seed); x = x0+5
    while x < x1-4:
        if g.random() < .34: h = g.uniform(4, 9); b = g.uniform(-3, 3); bow(p, curve(x, y+1, x+b, y-h, x, y-h*.6, 4), 1.1, .7, (138, 116, 120), 12); p.blob(x+b, y-h, 1.7, 1.4, (190, 160, 150), .2, base=12)
        x += g.uniform(7, 15)
def bud(p, x, y, col):
    for i, (dx, h) in enumerate(((-7, 10), (0, 18), (7, 13))): bow(p, curve(x+dx*.4, y+1, x+dx, y-h, x+dx*.2, y-h*.6, 5), 1.5, 1., (170, 144, 140), 20); p.blob(x+dx, y-h, 3.6, 3, (190, 160, 152), .2, base=20, sq=1.2); p.paint(p.disc(x+dx, y-h, 2.1, sq=1.2), A(col)*.5, h=22, glow=A(col)*1.1)
    p.lamp(x, y-14, 36, col, 50, 1.2 if col == TEAL else .6)


def sky(h):
    """a hall too large to see the end of: horns that hang from its roof; nearer the rims of things that lean and listen"""
    x, y = cv(h); I = ramp(y, [(0, (9, 20, 32)), (6, (22, 62, 74)), (14, (48, 124, 122)), (23.9, (84, 176, 162)), (24, (84, 176, 162)), (33, (40, 104, 108)), (40, (10, 24, 36))]); n = pnoise(h*SS, 256*SS, 12*SS, 5, 3, sx=2.5); I *= (.72+.5*n)[..., None]; r = np.random.default_rng(8); I = np.where((np.abs(y-24) < 1.2)[..., None], A((82, 172, 158))/255*.97, I)
    def horn(J, cx, L, w1, w0, col, light, tilt=0., rim=1.9):
        d = (x-cx-tilt*np.minimum(y, L)+128) % 256-128; w = w0+(w1-w0)*np.clip(y/L, 0, 1)**2.4; J = lay(J, np.where(y < L, (w-np.abs(d))*2, 0), col); J = lay(J, np.where(y < L, (.8-np.abs(d+w*.62))*1.4, 0)*np.clip(y/L-.2, 0, 1), A(col)*1.7); e = np.hypot(d/w1, (y-L)/(w1*.36)); J = lay(J, (1-e)*w1*1.4, A(col)*rim); return lay(J, (.78-e)*w1*1.4, light)
    for i in range(7): I = horn(I, 17+i*36.6+r.uniform(-4, 4), r.uniform(8, 12), 4.4, .9, (26, 74, 84), (96, 190, 174), r.uniform(-.1, .1), 1.5)      # the farthest
    for i, (cx, L, w) in enumerate(((34, 17, 9.5), (98, 13.5, 7.5), (150, 18.5, 10.5), (222, 15.5, 8.5))): I = horn(I, cx, L, w, 2., (9, 20, 32), (150, 244, 222), (-.2, .16, .12, -.16)[i], 4.2)
    m = 4.4-ridge(x, 31, 3.4, 3.8, 9); I = lay(I, np.where(y < 24, (m-y)*2, 0), (9, 20, 32))
    b = y >= 24
    for i in range(6):                                         # rims of ears against the light
        cx = 20+i*42.6+r.uniform(-6, 6); R = (13, 10, 12)[i % 3]; f = 1 if i % 2 else -1; X = ((x-cx+128) % 256-128)*f; Y = y-39; d = np.hypot(X/.8, Y); I = lay(I, np.where(b, (R-d)*2, 0), (9, 24, 36)); I = lay(I, np.where(b & (X < R*.5), (1.-np.abs(d-R+.9))*2, 0), (150, 226, 206)); I = lay(I, np.where(b & (X < R*.25), (.8-np.abs(d-R*.52))*2, 0)*.8, (48, 124, 122)); I = lay(I, (R*.2-d)*2, (110, 226, 206))
    c = 38.4-2.*np.abs(np.sin(x*2*math.pi/256*13+1))-1.3*np.abs(np.sin(x*2*math.pi/256*31)); return small(lay(I, np.where(b, (y-c)*2, 0), (9, 15, 26)), h)


# ---------------------------------------------------------------- the plan
S = stage('THE SECOND HIVE', 's6', bands=((3, 3, 0), (2, 1, 0)), pals=('moss', 'violet', 'pink'), song='second', weather=7)
S.seg('''G 0 31 13; P 9 14 10; P 18 23 8
E hound 14 12; E puffer 18 6; E spitter 21 7; E hound 23 12; E leaper 28 12; E hound 31 12''', scrap=[(4, 30, 104, 108, 3)], scope=[(34, 58, 26, 14, TEAL, 1)], ear=[(196, 74, 32, 1, PINK)], rib=[(128, -12), (236, -14)], bud=[(88, 104, TEAL)])
S.seg('''G 0 31 13; G 7 13 11; P 15 20 9; W 22 26; P 22 26 10
E borer 5 12; E leaper 11 10; E eyebud 17 11; E capsule 20 5 rail; E eel 24 15; E puffer 25 6; E spitter 29 12''', drum=[(82, 65, 25, 20, TEAL), (152, 57, 15, 12, WARM), (212, 61, 19, 17, TEAL)], rib=[(24, 12), (118, 8), (246, -10)])
S.seg('''G 0 31 13; W 5 10; P 6 9 10; P 12 15 8; X 15 19; P 16 19 11; G 24 27 11
E eel 7 15; E stalker 13 12; E spitter 13 7; E puffer 18 6; E leaper 22 12; E bloomer 26 10; E hound 30 12''', string=[(120+i*7, 26, 112+i*8.5, 126, (TEAL, None, PINK)[i % 3], 10, 3, i) for i in range(8)], ear=[(66, 62, 22, -1, TEAL)], funnel=[(214, 88, 200, 52, 14, TEAL)], rib=[(106, -10), (188, 8)], bud=[(176, 104, PINK)])
S.seg('''G 0 31 13; P 2 6 10; P 13 17 10; P 7 12 7
E HOLD 0 0 0; E leaper 27 12; E hound 29 12; E CHECK 30 12''', ear=[(80, 78, 36, 1, PINK), (198, 72, 24, -1, TEAL)], rib=[(24, 12), (136, -12), (236, -12)], bud=[(160, 104, TEAL)])
S.seg('''G 0 31 13; G 10 14 11; G 15 20 9; G 21 24 11; P 26 30 9
E stalker 12 10; E spitter 16 8; E priest 19 5; E leaper 20 8; E hound 23 10; E puffer 26 5; E eyebud 28 11; E bloomer 30 12''', funnel=[(40, 106, 56, 62, 17, TEAL), (92, 90, 100, 50, 12, PINK), (180, 90, 196, 54, 15, TEAL)], rib=[(16, 8), (140, 12)], bud=[(226, 104, PINK)])
S.seg('''G 0 31 13; P 8 11 11; B 14 19 8 9; B 19 19 10 12; W 23 27; P 24 27 10
E LOG 17 12; E eyebud 16 11; E puffer 17 5; E hound 21 12 L; E borer 21 12; E leaper 25 9; E priest 28 6; E hound 30 12; E hound 31 12''', spine=[(20, 116, 46)], skull=[(196, 62, 20, 1, PINK)], rib=[(150, -10), (244, -10)], bud=[(40, 104, TEAL)], glow=[(130, 90, (40, 120, 116))])
S.seg('''G 0 31 13; B 8 9 11 12; P 10 15 8; B 16 17 10 12; P 19 24 9; B 27 28 11 12
E spitter 12 12; E eyebud 12 10; E stalker 15 12; E capsule 18 5 dragon; E nest 22 8; E leaper 21 12; E leaper 25 12; E bloomer 30 12''', scrap=[(30, 34, 226, 106, 5)], speaker=[(48, 104), (152, 80, 20, 30)], scope=[(84, 78, 28, 16, PINK, 4), (176, 82, 24, 14, TEAL, 6)], dish=[(212, 56, 14)], rib=[(18, 10), (244, -12)])
S.seg('''G 0 31 13; P 3 7 10; P 12 16 10
E CAPT 0 0 priest; E leaper 27 12; E puffer 29 6; E CHECK 30 12''', pipes=[(80, 106, 9, TEAL)], ear=[(206, 70, 26, 1, PINK)], rib=[(20, 12), (142, -12), (244, -10)])
S.seg('''G 0 31 13; W 6 11; P 7 10 10; W 15 23; P 14 17 10; P 19 22 8; G 26 28 11
E eel 9 15; E stalker 13 12; E capsule 15 5 swarm; E eel 17 15; E puffer 18 5; E eyebud 20 10; E eel 22 15; E priest 24 6; E bloomer 27 10; E leaper 30 12''', drum=[(72, 61, 19, 16, WARM), (168, 74, 29, 25, TEAL)], funnel=[(104, 106, 112, 64, 13, TEAL)], rib=[(24, 10), (132, 8), (236, -12)], string=[(200+i*6, 26, 204+i*7, 112, (None, PINK)[i % 2], 9, 2, i) for i in range(4)])
S.seg('''G 0 31 13; P 5 9 10; P 12 17 7; B 20 21 11 12
E borer 11 12; E HEART 14 6; E stalker 16 12; E spitter 17 12; E priest 21 6; E hound 22 12 L; E leaper 24 12; E nest 27 12; E leaper 29 12; E hound 30 12; E puffer 31 5''', ear=[(52, 66, 25, 1, TEAL)], drum=[(212, 74, 35, 31, WARM, 6, (176, 150, 138), 1.)], pipes=[(122, 106, 5, TEAL)], rib=[(20, 8), (92, -8), (160, 14)])
