"""7: THE HEART. Black flesh with gold light in its veins, burnt crust that glows in the cracks, and the station coming down through the roof."""
import math
import numpy as np
from plans import stage
from paint import pnoise, SS
from skies import cv, ramp, lay, ridge, small, glow
from themes import solid, inside, tops, lip
A = np.array; GOLD, FIRE, COLD, STEEL = (255, 196, 84), (255, 112, 34), (96, 166, 255), (80, 98, 132)


def mix(a, b, t): return A(a, float)/255+(A(b, float)-A(a, float))/255*np.clip(t, 0, 1)[..., None]
def heat(t):
    """0..1 -> black, red, orange, gold: everything that glows here takes its colour from this"""
    t = np.clip(t, 0, 1); return np.stack([np.interp(t, (0, .3, .62, 1), c) for c in ((.02, .50, 1., 1.), (.0, .06, .40, .84), (.02, .05, .10, .42))], -1)
def own(p, scale, octaves, seed):
    """noise that is the same in every piece at the seams and its own in the middle"""
    w = np.clip(np.minimum(p.x, p.w-p.x)/46-.35, 0, 1); return p.noise(scale, octaves, seed=seed)*(1-w)+p.noise(scale, octaves, seed=seed+p.seed*17)*w
def lines(n, at=.5):
    """how far (in pixels) it is to where the noise has this value: lines of even width that branch and close"""
    gy, gx = np.gradient(n, 1/SS); return np.abs(n-at)/(np.hypot(gx, gy)+.004)
def curve(x0, y0, x1, y1, bx, by, n=9): return [((1-t)**2*x0+2*t*(1-t)*bx+t*t*x1, (1-t)**2*y0+2*t*(1-t)*by+t*t*y1) for t in np.linspace(0, 1, n)]
def bow(p, pts, r0, r1, col, z=6, spec=.2):
    n = len(pts)-1
    for i, ((a, b), (c, d)) in enumerate(zip(pts, pts[1:])): p.tube(a, b, c, d, r0+(r1-r0)*i/n, col, base=z, spec=spec, r1=r0+(r1-r0)*(i+1)/n)


# ---------------------------------------------------------------- flesh
def artery(p, pts, r, z=6, lit=1., col=(118, 34, 34)):
    """thick as a man, rings around it, light going through"""
    bow(p, pts, r, r, col, z, .35)
    for i, ((a, b), (c, d)) in enumerate(zip(pts, pts[1:])):
        q, t = p.seg(a, b, c, d); L = math.hypot(c-a, d-b); on = (q < r) & (t > 0) & (t < 1) & (p.H < z+r+1.5); p.paint(on & (t*L < 1.6), A(col)*.45, add=-.8); k = np.clip(1-q/(r*.42), 0, 1)*np.clip(np.minimum(t, 1-t)*L/2-.7, 0, 1); p.G += (heat(k*.95)*(k > .05)[..., None])*on[..., None]*lit*.65
        if i % 3 == 1: p.lamp((a+c)/2, (b+d)/2, z+r+12, FIRE, r*5, .35*lit)
def heart(p, x, y, r, z=6):
    """the thing itself: three bodies of muscle, a tree of light on them"""
    for dx, x1, w in ((-.50, -1.2, .20), (-.08, -.25, .26), (.42, .95, .19)): artery(p, curve(x+dx*r, y-.6*r, x+x1*r, 30, x+dx*r*1.1, y-1.3*r, 6), r*w, z-2, .8)
    n = p.noise(3.5, 3, sx=.7); f = np.zeros_like(p.x)
    for a, b, q, sq, c in ((.40, -.30, .62, 1.1, (104, 26, 34)), (-.44, -.26, .62, 1.05, (132, 34, 38)), (.04, .16, .84, .98, (150, 40, 40))):
        X, Y = p.dx(x+a*r), p.y-y-b*r; X = X+Y*.18; d = np.hypot(X, Y*sq)/(q*r); m = d < 1; h = z+r*.62*np.sqrt(np.clip(1-d*d, 0, 1))+q*7; m &= h > p.H; s = np.sin((np.arctan2(Y, X)*3+d*5)*2+n*3)*.5+.5; p.H = np.where(m, h+s*.7, p.H); p.RGB = np.where(m[..., None], A(c)/255*(.55+.45*s*n+.45*np.clip(1-d, 0, 1))[..., None], p.RGB); p.S = np.where(m, .45, p.S); p.G[m] = 0; f = np.where(m, 1-d, f); rim = m & (d > .9); p.RGB[rim] *= .4
    for q in (((-.62, -.55), (-.30, -.20), (-.34, .22), (-.05, .62), (.02, .92)), ((-.30, -.20), (.16, -.06), (.44, -.34), (.62, -.40)), ((.16, -.06), (.30, .30), (.18, .66)), ((-.34, .22), (-.62, .30)), ((.30, .30), (.60, .22)), ((-.30, -.20), (-.10, -.56))):
        for (ax, ay), (bx, by) in zip(q, q[1:]):
            mx, my = (ax+bx)/2+(by-ay)*.16, (ay+by)/2-(bx-ax)*.16
            for u, v in (((ax, ay), (mx, my)), ((mx, my), (bx, by))): d, _ = p.seg(x+u[0]*r, y+u[1]*r, x+v[0]*r, y+v[1]*r); g = np.clip(1.5-d*.9, 0, 1)*(f > 0); p.H += g*1.1; p.G = np.maximum(p.G, heat(g*.95)*(g > .1)[..., None])
    p.lamp(x-r*1.3, y-r*1.2, 44, FIRE, r*4, 1.1); p.lamp(x+r*1.4, y+r*.4, 22, GOLD, r*3, .7)
def valve(p, x, y, r, z=5):
    """a door of muscle"""
    dx, dy = p.dx(x), (p.y-y); d = np.hypot(dx, dy); e = d/r; a = np.arctan2(dy, dx)+e*1.1; f = np.abs(np.sin(a*4.5)); m = e < 1; p.H = np.where(m, z+f*5.5*np.clip(e*1.6, 0, 1)-3*(1-e), p.H); p.RGB = np.where(m[..., None], mix((44, 10, 18), (150, 44, 40), f**1.4*(.35+.65*e)), p.RGB); p.S = np.where(m, .4*f, p.S); p.G[m] = 0
    k = np.clip(1-e/.34, 0, 1); q = np.clip(1-f*3.2, 0, 1)*np.clip(1.05-e*1.15, 0, 1); p.G += (heat(np.maximum(k**.7*.9, q*.7))*(np.maximum(k, q) > .02)[..., None])*m[..., None]; t = np.abs(d-r-1.5); q = t < 5; p.H = np.where(q, z+np.sqrt(np.clip(25-t*t, 0, None))*1.3, p.H); p.paint(q, (128, 40, 40), spec=.4)
    for i in range(14): t = i*math.pi/7; p.blob(x+math.cos(t)*(r+1.5), y+math.sin(t)*(r+1.5), 3.2, 3, (206, 150, 112), .3, base=z+5)
    p.lamp(x, y, 24, FIRE, r*2.4, 1.1)
def cyst(p, x, y, r, z=6):
    """something asleep in a bag of light"""
    d = np.hypot(p.dx(x), (p.y-y)*.88)/r; m = d < 1; p.H = np.where(m, z+r*.8*np.sqrt(np.clip(1-d*d, 0, 1)), p.H); p.paint(m, (90, 24, 24), spec=.8); n = p.noise(4, 2); p.G = np.where(m[..., None], heat(np.clip(.74-.66*d+.2*(n-.5), 0, 1)), p.G); q = (np.hypot((p.dx(x)+r*.1)/1., (p.y-y-r*.05)*1.25)/r < .44+.1*np.sin(np.arctan2(p.y-y, p.dx(x))*3+r)); p.paint(q, (30, 6, 12), glow=(60, 8, 8)); p.lamp(x, y, z+r+16, FIRE, r*4, .5)
def fall(p, x, y0, y1, w):
    """blood that burns, from above"""
    n = p.noise(5, 3, sx=.22); m = (np.abs(p.dx(x)+(n-.5)*2) < w*(.8+.35*np.clip((p.y-y1+14)/14, 0, 1))) & (p.y > y0) & (p.y < y1); e = 1-np.abs(p.dx(x))/w; p.H = np.where(m, 7+e*2, p.H); p.paint(m, (80, 14, 10)); s = np.sin(p.dx(x)*2.6+n*9)*.5+.5; p.G = np.where(m[..., None], heat(.20+.62*np.clip(e, 0, 1)*s*n*1.5), p.G)
    for y in range(int(y0)+12, int(y1), 26): p.lamp(x, y, 26, FIRE, 46, .8)
def rib(p, x, lean, w=4.2, z=4, col=(140, 84, 72)):
    q = curve(x, 40, x+lean*.3, 114, x+lean*1.7, 66, 15); bow(p, q, w*.6, w, col, z, .3)
    for i, (a, b) in enumerate(q[1:-1]): p.paint(p.disc(a, b, w*(.7+.4*i/13)+.4, sq=3.2), A(col)*.42, add=-1.2)
def fire(p, x, y):
    n = p.noise(5, 3, seed=int(x), sx=.6); e = np.full_like(p.x, 9.)
    for dx, w, h in ((-5, 3.6, 9), (0, 5, 17), (5.5, 3.8, 11)): t = np.clip((y-p.y)/h, 0, 1.4); e = np.minimum(e, np.abs(p.dx(x+dx+np.sin(p.y*.5+dx)*t*1.6))/(w*np.clip(1-t**1.3, .02, 1)*(.8+.5*n))+t*.55+(p.y > y+1)*9)
    m = e < 1; p.G = np.where(m[..., None], heat(1.12-.75*e), p.G); p.RGB[m] *= .2; p.lamp(x, y-10, 34, FIRE, 60, 1.05)
def tendon(p, x0, y0, x1, y1, z=8, w=1.5): bow(p, curve(x0, y0, x1, y1, (x0+x1)/2, (y0+y1)/2+4, 6), w*1.7, w*.7, (132, 48, 44), z)


# ---------------------------------------------------------------- what has fallen in
def hull(p, x, y, w, h, ang=0., seed=0, z=10, stripe=False, col=STEEL):
    """a piece of the station's wall, torn at its ends"""
    c, s = math.cos(ang), math.sin(ang); dx, dy = p.dx(x), p.y-y; u, v = dx*c+dy*s, dy*c-dx*s; n = p.noise(5, 3, seed=seed+70); m = (np.abs(v) < h/2) & (np.abs(u) < w/2-(n-.3)*9); d = np.minimum(h/2-np.abs(v), w/2-(n-.3)*9-np.abs(u)); i, j = np.floor(u/13), np.floor((v+h/2)/13); t = ((np.sin(i*127.1+j*311.7+seed)*43758.5) % 1+1) % 1; k = np.minimum(np.abs(u % 13-6.5), 9)
    p.H = np.where(m, z+u*.03, p.H); p.RGB = np.where(m[..., None], A(col)/255*(.62+.5*t)[..., None], p.RGB); p.G[m] = 0; p.S = np.where(m, .45, p.S); seam = m & ((np.abs(u % 13-.5) < .6) | (np.abs((v+h/2) % 13-.5) < .6)); p.paint(seam, A(col)*.36, add=-1); p.paint(m & (np.hypot(u % 13-3, (v+h/2) % 13-3) < .8), A(col)*1.6, add=.6)
    if stripe: q = m & (v > h/2-6) & (v < h/2-1); p.paint(q, (34, 30, 36)); p.paint(q & ((u+v) % 7 < 3.5), (232, 172, 44))
    p.paint(m & (d < 1.1), A(col)*1.55, add=.8); b = np.clip((p.noise(12, 3, seed=seed+7)-.52)*6, 0, 1); p.RGB = np.where(m[..., None], p.RGB*(1-.6*b)[..., None], p.RGB)
def beam(p, x0, y0, x1, y1, w=3.4, z=9, col=STEEL):
    """a lattice girder"""
    d, t = p.seg(x0, y0, x1, y1); L = math.hypot(x1-x0, y1-y0); m = d < w; e = (t*L) % (w*2.6)/(w*2.6); sd = ((p.dx(x0))*(y1-y0)-(p.y-y0)*(x1-x0))/L; x = np.minimum(np.abs(sd/w-(2*e-1)), np.abs(sd/w+(2*e-1))) < .34; q = m & ((np.abs(d-w+.6) < .7) | x); p.H = np.where(q, z, p.H); p.paint(q, col, spec=.5)
def lampfall(p, x, y, col=COLD, tilt=.35):
    """a ceiling lamp that still burns, on its cable"""
    p.hang(x-14, 44, x-6, y-1, 5, (40, 40, 52), .8, 13); c, s = math.cos(tilt), math.sin(tilt); u, v = p.dx(x)*c+(p.y-y)*s, (p.y-y)*c-p.dx(x)*s; m = (np.abs(u) < 9) & (np.abs(v) < 2.6); p.H = np.where(m, 15, p.H); p.paint(m, (92, 102, 124), spec=.5); p.paint((np.abs(u) < 7.4) & (v > .4) & (v < 2.7), col, h=16, glow=A(col)*1.1); p.lamp(x+4, y+14, 30, col, 60, 1.05)
def rotor(p, x, y, r, z=8):
    """a fan of the flue, fallen"""
    d = np.hypot(p.dx(x), p.y-y); a = np.arctan2(p.y-y, p.dx(x)); p.paint(d < r-1.4, (18, 12, 18), h=z-4); q = (d < r-1.5) & (np.sin(a*3+d*.1+1) > .2); p.paint(q, A(STEEL)*.9, h=z, spec=.5); p.H += q*np.sin(a*3+d*.1+1)*2; q = np.abs(d-r) < 2; p.paint(q, A(STEEL)*1.1, h=z+4, spec=.5); p.paint(d < 3.4, A(STEEL)*1.4, h=z+5, spec=.6)


# ---------------------------------------------------------------- the place
def paint(p, g, deco):
    n1 = own(p, 34, 3, 71); n2 = p.noise(5, 3, seed=72, sx=.5); fib = np.sin((n1*9+p.y*.055)*2*math.pi+n2*1.6); p.H = 1.7*fib+n2; p.RGB = mix((22, 8, 16), (62, 19, 26), .45+.32*fib+.3*(n2-.5))*(.55+.75*n1)[..., None]; p.S[:] = .12
    v = lines(own(p, 27, 2, 75)); live = np.clip((own(p, 50, 2, 77)-.46)*6, 0, 1); q = np.clip(2.6-v, 0, 1); p.H += np.sqrt(np.clip(9-v*v, 0, None))*1.1; p.RGB += (A((86, 26, 30))/255-p.RGB)*(q*.8)[..., None]; k = np.clip(1.25-v, 0, 1)*live; p.G += heat(k*(.36+.26*n2))*(k > .02)[..., None]
    for a in deco.get('rib', [(20, 10), (238, -10)]): rib(p, *a)
    for k, fn in (('fall', fall), ('valve', valve), ('artery', lambda p, x0, y0, x1, y1, bx, by, r: artery(p, curve(x0, y0, x1, y1, bx, by, 11), r)), ('heart', heart), ('cyst', cyst), ('tendon', tendon), ('beam', beam), ('hull', hull), ('rotor', rotor), ('lampfall', lampfall)):
        for a in deco.get(k, []): fn(p, *a)
    dark = np.clip((p.y-50)/18, 0, 1); deep = 1-np.clip((p.y-102)/16, 0, 1)*.8; p.RGB *= ((.45+.55*dark)*deep)[..., None]; p.G *= ((.55+.45*dark)*(.35+.65*deep))[..., None]
    m = solid(p, g); d = inside(p, m); rn = p.noise(4, 3, seed=79); d1, d2, w = p.cells(11, sq=1.25, seed=78); t = np.random.default_rng(6).random(w.max()+1)[w]; c = d2-d1; r = np.clip((d-3.4)/6, 0, 1); p.H = np.where(m, 19+3*np.clip(d/3, 0, 1)+t*2.4-np.clip(1.7-c, 0, 2)*2.2+rn*1.2, p.H); p.RGB = np.where(m[..., None], mix((46, 32, 42), (104, 68, 68), t*.7+rn*.4)*(1-.45*r)[..., None], p.RGB); p.S = np.where(m, .15, p.S); p.G = np.where(m[..., None], heat(np.clip(1.25-c, 0, 1)*r*(.26+.34*rn)+.10*r*np.exp(-c/1.8)), p.G)
    lip(p, g, (255, 222, 150), (104, 52, 44), 2.2, 1.3, 2.8)
    for a, b, r, k in tops(g):
        if k == 2: (slab if (a*3+r+p.seed) % 3 == 0 else truss)(p, a*8, b*8+8, r*8, a+r)
    blood(p, g)
    for x, y in deco.get('fire', []): fire(p, x, y)
    for x, y, c in deco.get('glow', []): p.lamp(x, y, 30, c, 76, 1.5)
    p.sun((-.4, -.75, .55), (255, 190, 140), .40); p.sun((.7, -.35, .5), (120, 110, 190), .20); p.amb = (A((.24, .17, .20))+A((.20, .06, .01))*np.clip((p.y-64)/44, 0, 1)[..., None])
def edge(p, x0, x1, y, col=(255, 236, 196)): p.paint((p.x >= x0) & (p.x < x1) & (p.y >= y) & (p.y < y+1.9), col, h=24, spec=.1)
def truss(p, x0, x1, y, s):
    """a girder that found something to lie on"""
    q = (p.x >= x0) & (p.x < x1); u = p.x-x0; p.paint(q & (p.y >= y) & (p.y < y+7.6), (20, 12, 18), h=16); a = np.abs((u/8) % 2-1)*5; p.paint(q & (p.y >= y+1.6) & (p.y < y+7) & (np.abs(p.y-y-1.4-a) < 1.), (124, 138, 162), h=19, spec=.5); p.paint(q & (p.y >= y+5.8) & (p.y < y+7.8), (112, 126, 150), h=20, spec=.5); p.paint(q & (p.y >= y+1.6) & (p.y < y+3), (120, 134, 158), h=21, spec=.5); edge(p, x0, x1, y)
    for x in (x0+3, x1-3): p.slab(x-2, y+1.5, x+2, y+8, 21, (96, 108, 132), spec=.4); tendon(p, x, y+7, x+(4 if x > (x0+x1)/2 else -4), y+16, 9, 1.1)
def slab(p, x0, x1, y, s):
    """a shelf of flesh gone hard"""
    c, w = (x0+x1)/2, (x1-x0)/2; u = p.dx(c)/w; n = p.noise(3, 2); th = 3.6+4.6*np.sqrt(np.clip(1-u*u, 0, 1))+n*2; q = (np.abs(u) < 1) & (p.y >= y) & (p.y < y+th); v = (p.y-y)/th; p.H = np.where(q, 21-v*3, p.H); p.RGB = np.where(q[..., None], mix((168, 82, 62), (58, 16, 24), v*1.2), p.RGB); p.S = np.where(q, .3, p.S); p.G = np.where(q[..., None], heat(.55*np.clip(1.1-np.abs(((p.dx(c)+n*3) % 9)-4.5), 0, 1)*np.clip(v*3-.9, 0, 1)), p.G); edge(p, x0, x1, y, (255, 222, 150))
    for i in range(int((x1-x0)//15)): x = x0+8+i*15; tendon(p, x, y+5, x+(i % 3-1)*2, y+11+(i*5+s) % 6, 13, .9)
def blood(p, g):
    m = solid(p, g, (3,))
    if not m.any(): return
    y0 = p.y[m].min(); v = np.clip((p.y-y0)/(p.h-y0), 0, 1); n = p.noise(4, 3, sx=3.2); q = np.abs(np.sin(p.y*1.05+n*8))**2.5; p.H = np.where(m, 8+n*2, p.H); p.RGB = np.where(m[..., None], A((50, 8, 8))/255, p.RGB); p.S = np.where(m, .2, p.S); p.G = np.where(m[..., None], heat(.66-.40*v+.34*(q*n-.25)), p.G); p.paint(m & (p.y < y0+1.7), GOLD, glow=(255, 236, 160)); xs = p.x[m]
    for x in range(int(xs.min())+10, int(xs.max()), 26): p.lamp(x, y0-6, 24, FIRE, 62, 1.35)


def sky(h):
    """three depths: the roof that comes down, the hall with the heart far off in it, and the ruins between"""
    x, y = cv(h); hb = 2*math.pi/256; ca, cb, dk = (104, 24, 26), (132, 36, 28), (22, 6, 13); X = (x-140+128) % 256-128; near = np.exp(-(X/62)**2); b = (y >= 8) & (y < 32); I = ramp(y, [(0, (44, 10, 17)), (7.9, ca), (8, ca), (20, (240, 112, 46)), (31.9, cb), (32, cb), (46, (92, 20, 24))])
    lo = ramp(y, [(0, (44, 10, 17)), (7.9, ca), (8, ca), (20, (196, 66, 34)), (31.9, cb), (32, cb), (46, (92, 20, 24))]); I = lo+(I-lo)*near[..., None]; d = np.hypot(X, y-20); I = np.where(b[..., None], lay(I, np.clip(1.5-d/15, 0, 1)*np.clip(np.minimum(y-8, 32-y)/2.5, 0, 1), (255, 150, 60)), I)
    m = 31-10*np.clip(.5*np.sin(x*hb*2+2.4)+.5*np.sin(x*hb*5+.4), 0, 1)-1.2*np.abs(np.sin(x*hb*17)); I = lay(I, np.where(b & (np.abs(X) > 15), (y-m)*2, 0), (76, 16, 22))
    for a, k, s in ((13, 7, 2.1), (18, -5, 1.5)):              # the great vessels go right across the hall
        u = np.abs(X)/128; c = a+k*np.sin(u*math.pi)+np.sin(u*9)*1.2; I = lay(I, np.where(b, (s-np.abs(y-c))*2, 0), dk); I = lay(I, np.where(b, (.6-np.abs(y-c+s-.3))*2, 0)*np.clip(1.15-u*1.3, 0, 1), (255, 160, 70))
    u, v = X+(y-20)*.2, y-20
    for a, c, q, col in ((4.6, -3.4, 6., (74, 14, 24)), (-4.6, -3.2, 6.4, (120, 26, 28)), (.4, 1.6, 8.6, (150, 36, 30))): e = np.hypot(u-a, (v-c)*.98); I = lay(I, np.where(b, (q+.7-e)*2, 0), dk); I = lay(I, np.where(b, (q-.3-e)*2, 0), col); I = lay(I, np.where(b & (u-a+v-c < 0), (.7-np.abs(e-q+.9))*2, 0), (255, 150, 66))
    for q in (((-7, -5), (-3, -2), (-4, 3), (-1, 7), (0, 10)), ((-3, -2), (2, -1), (5, -5)), ((2, -1), (4, 4))):
        for (ax, ay), (bx, by) in zip(q, q[1:]): t = np.clip(((u-ax)*(bx-ax)+(v-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2), 0, 1); I = lay(I, np.where(b, (.7-np.hypot(u-ax-t*(bx-ax), v-ay-t*(by-ay)))*2.4, 0), (255, 220, 120))
    m = 1.6+3.4*np.abs(((x/256*9) % 1)-.5)**.7*np.abs(np.sin(x*hb*2.5+.6))+3.6*np.clip(1-np.abs(((x/256*11+.3) % 1)-.5)*6, 0, 1)*(.5+.5*np.sin(x*hb*3)); I = lay(I, np.where(y < 8, (m-y)*2, 0), (12, 4, 10)); r = np.random.default_rng(5)
    c = y >= 32
    def wall(m, col, J): return lay(J, np.where(c, (y-m)*2, 0), col)
    I = wall(41-5.5*np.clip(np.sin(x*hb*3+.7)+.3*np.sin(x*hb*7), 0, 1), (64, 14, 21), I)
    for i in range(8):                                         # ruins: walls of the station stuck in the flesh
        cx, w, t = 16+i*32+r.uniform(-7, 7), r.uniform(4, 8), r.uniform(33.8, 38.5); tl = r.uniform(-.35, .35); dx = (x-cx-tl*(y-48)+128) % 256-128; q = c & (np.abs(dx) < w) & (y > t+np.abs(dx)*.25*(i % 3)); I = lay(I, q*1., dk); I = lay(I, (q & (np.abs(dx+w-.6) < .7))*1., (214, 84, 40)); I = lay(I, (q & (dx % 4 < 1.4) & ((y+i) % 5 < 1.4) & (np.abs(dx) < w-2) & (y < 44) & (i % 2 == 0))*1., (255, 180, 80))
    I = wall(44.6-1.8*np.abs(np.sin(x*hb*11))-1.2*np.abs(np.sin(x*hb*26+1)), (12, 5, 11), I); return small(I, h)


# ---------------------------------------------------------------- the plan
S = stage('THE HEART', 's7', bands=((1, 1, 0), (3, 3, 0), (2, 2, 0)), pals=('violet', 'bone', 'ice'), song='heart', weather=6)
S.seg('''G 0 31 13; P 9 14 10; B 19 20 11 12; P 22 27 9
E stalker 14 12; E hound 17 12; E leaper 12 9; E capsule 24 5 dragon; E slag 25 8; E hound 26 12; E brute 31 12''', hull=[(50, 80, 74, 50, 0., 1, 8, True), (118, 66, 30, 22, -.5, 2)], lampfall=[(58, 60)], fire=[(142, 104)], artery=[(166, 40, 240, 114, 184, 104, 6)], rib=[(238, -10)])
S.seg('''G 0 31 13; W 5 9; G 12 17 11; W 20 25; P 20 23 10; G 27 29 11
E eel 7 15; E leaper 13 10; E stalker 16 10; E slag 18 12; E priest 21 6; E eel 22 15; E leaper 28 10; E hound 31 12''', fall=[(62, 44, 114, 6), (196, 44, 114, 8)], artery=[(84, 52, 176, 52, 128, 96, 6)], tendon=[(100, 48, 108, 88), (152, 48, 146, 88)])
S.seg('''G 0 31 13; P 6 11 10; P 13 18 7; P 20 25 10
E borer 10 12; E leaper 15 6; E borer 18 12; E priest 20 6; E bloomer 23 9; E hound 24 12 L; E borer 26 12; E slag 28 12; E hound 31 12''', artery=[(14, 40, 150, 112, 40, 84, 8), (92, 116, 240, 40, 226, 122, 9), (120, 42, 222, 112, 206, 40, 5)], cyst=[(34, 94, 9), (184, 70, 7)])
S.seg('''G 0 31 13; P 1 5 10; P 14 18 10; P 7 12 8
E HOLD 0 0 0; E slag 26 12; E leaper 28 12; E CHECK 30 12''', valve=[(80, 80, 23)], artery=[(156, 42, 214, 110, 214, 58, 6)], cyst=[(188, 92, 9)], rib=[(16, 8), (142, -8), (240, -10)])
S.seg('''G 0 31 13; P 7 12 9; B 14 15 10 12; P 18 24 8; B 27 28 11 12
E hound 13 12; E ram 19 12; E capsule 20 5 rail; E slag 21 7; E stalker 24 12; E leaper 26 12; E priest 29 6; E ram 31 12''', hull=[(70, 84, 62, 34, .22, 3, 8, True), (176, 88, 86, 40, -.10, 4, 7)], rotor=[(200, 86, 17)], beam=[(96, 46, 122, 106)], lampfall=[(150, 72)], fire=[(36, 104), (236, 104)])
S.seg('''G 0 31 13; X 6 9; X 14 19; P 14 17 10; P 16 17 15; X 23 27; P 23 26 9
E stalker 11 12; E leaper 12 12; E LOG 16 14; E slag 16 9; E priest 18 6; E leaper 25 8; E borer 21 12; E hound 29 12; E brute 31 12''', beam=[(30, 100, 88, 60), (110, 48, 168, 122), (180, 58, 226, 116)], tendon=[(52, 46, 60, 118), (74, 46, 68, 122), (126, 46, 120, 124), (150, 46, 146, 126), (190, 46, 198, 124), (214, 46, 212, 122)], hull=[(92, 70, 26, 22, .7, 6)], glow=[(64, 124, FIRE), (136, 126, FIRE), (204, 124, FIRE)], cyst=[(236, 92, 8)])
S.seg('''G 0 31 13; G 8 12 11; P 14 19 9; G 21 24 10
E slag 10 10; E stalker 14 12; E bloomer 17 8; E eyebud 16 11; E hound 19 12; E nest 22 9; E capsule 25 5 arc; E stalker 27 12; E leaper 28 12; E hound 30 12''', cyst=[(34, 88, 12), (54, 72, 9), (52, 96, 7), (108, 92, 9), (204, 78, 8), (226, 90, 12), (222, 66, 7)], artery=[(60, 42, 176, 104, 112, 50, 6)], rotor=[(142, 86, 13)], rib=[(14, 6), (244, -8)])
S.seg('''G 0 31 13; P 3 7 10; P 12 16 10
E CAPT 0 0 brute; E leaper 27 12; E stalker 29 12; E CHECK 30 12''', rib=[(14, 22), (44, 18), (70, 9), (92, -9), (118, -18), (148, -22), (240, -10)], cyst=[(81, 70, 12)], artery=[(170, 42, 246, 108, 176, 100, 7)], fire=[(206, 104)])
S.seg('''G 0 31 13; W 5 10; P 6 9 10; W 13 16; W 20 27; P 20 22 10; P 24 27 8
E eel 8 15; E priest 12 6; E eel 14 15; E leaper 18 12; E eel 21 15; E slag 22 9; E eyebud 25 10; E priest 27 6; E stalker 29 12; E brute 31 12''', fall=[(50, 44, 114, 5), (120, 44, 114, 9), (188, 44, 114, 6), (214, 44, 114, 4)], beam=[(84, 50, 100, 104), (152, 50, 142, 104)], hull=[(92, 66, 22, 18, .3, 8)])
S.seg('''G 0 31 13; P 3 7 10; P 9 13 7; B 23 24 11 12; P 25 30 9
E borer 10 12; E HEART 11 6; E stalker 15 12; E ram 20 12; E hound 22 12 L; E slag 26 8; E priest 27 6; E bloomer 29 8; E leaper 27 12; E brute 30 12; E hound 31 12''', heart=[(150, 79, 25)], artery=[(168, 92, 246, 40, 236, 122, 6), (132, 94, 14, 40, 24, 120, 7)], fire=[(74, 104)], rib=[(20, 10), (100, -8)])
