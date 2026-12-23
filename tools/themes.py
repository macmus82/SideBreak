"""How each place looks. A painter gets a Paint and the plan of the piece (see plans.py) and fills the height field."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
from paint import Paint, SS
A = np.array
def hashy(i, j, s=1): return ((np.sin(i*127.1+j*311.7+s*74.7)*43758.5453) % 1+1) % 1
def solid(p, g, v=(1, 4)): return np.kron(np.isin(g, v), np.ones((8*SS, 8*SS))) > .5
def inside(p, m): q = np.pad(np.pad(m, ((0, 0), (60, 60)), mode='wrap' if p.wrap else 'edge'), ((60, 60), (0, 0)), mode='edge'); return edt(q)[60:-60, 60:-60]/SS
def tops(g):
    """runs of cells one can stand on: (first column, last column, row, what)"""
    o = []
    for r in range(1, g.shape[0]):
        c = 0
        while c < g.shape[1]:
            v = g[r, c]
            if v in (1, 2, 4) and g[r-1, c] not in (1, 4) and (v != 2 or True):
                k = c
                while k+1 < g.shape[1] and g[r, k+1] == v and g[r-1, k+1] not in (1, 4): k += 1
                o.append((c, k, r, v)); c = k+1
            else: c += 1
    return o
def lip(p, g, col, dark, depth=2.4, rough=1.6, h=2., over=0., v=(1, 4), seed=5):
    """the bright edge of everything that can be stood on"""
    n = p.noise(3.4, 2, seed=seed); 
    for a, b, r, k in tops(g):
        if k not in v: continue
        x0, x1, y = a*8, (b+1)*8, r*8; m = (p.x >= x0-over) & (p.x < x1+over) & (p.y >= y-.01) & (p.y < y+depth+n*rough*2-rough); p.paint(m, col, add=h, spec=.1); q = (p.x >= x0) & (p.x < x1) & (p.y >= y+depth+n*rough*2-rough) & (p.y < y+depth+2+n*rough*2-rough); p.paint(q, dark, add=-h*.4)


# ---------------------------------------------------------------- 1: the jungle at dusk
def leaves(p, m, cols, s=6., h=5., seed=0, base=None):
    d1, d2, w = p.cells(s, sq=1.35, seed=seed); t = np.random.default_rng(seed+9).random(w.max()+1)[w]; k = np.clip(1-d1/s*1.15, 0, 1); c = A(cols, float)[(t*len(cols)).astype(int) % len(cols)]/255
    m = np.clip(m*1., 0, 1); p.RGB += (c*(.66+.5*k)[..., None]-p.RGB)*m[..., None]; p.H = p.H+m*(k*h+t*h*.7); p.S *= 1-m; p.G *= (1-m)[..., None]
def fern(p, x, y, r, col, z=14, seed=0):
    g = np.random.default_rng(seed)
    for i in range(7):
        a = -math.pi/2+(i-3)*.42+g.uniform(-.1, .1); L = r*g.uniform(.75, 1.1); pts = [(x+math.cos(a)*L*t, y+math.sin(a)*L*t+t*t*L*.55) for t in (0, .35, .7, 1)]
        for (a0, b0), (a1, b1), w in zip(pts, pts[1:], (1.7, 1.4, .9)): d, t = p.seg(a0, b0, a1, b1); m = (d < w) & (z > p.H-2); p.paint(m, A(col)*(.8+.3*(i % 2)), h=z+i % 3, spec=.1)
def trunk(p, x, w, col, z=5, seed=0, lean=0., y0=-10, y1=140):
    n = p.noise(9, 3, seed=seed*3+1, sx=.35); d, t = p.seg(x+lean, y0, x, y1); ww = w*(1+.5*np.clip((p.y-84)/30, 0, 1)**2); m = d+(n-.5)*3 < ww; h = z+np.sqrt(np.clip(ww*ww-d*d, 0, None))*.8+np.sin(p.dx(x)*1.7+n*9)*.8; m &= h > p.H; p.H = np.where(m, h, p.H); p.RGB = np.where(m[..., None], A(col)/255*(.7+.6*n)[..., None], p.RGB); p.S = np.where(m, .05, p.S); p.G[m] = 0
def vine(p, x, y0, y1, col=(64, 120, 52), z=13, seed=0):
    g = np.random.default_rng(seed); y = y0; x_ = x
    while y < y1: nx = x+3*math.sin(y*.13+seed); p.cable([(x_, y), (nx, y+5)], col, .8, z); p.blob(nx+g.uniform(-2.4, 2.4), y+3, 1.9, 2, A(col)*1.35, 0, base=z); x_ = nx; y += 5
def jungle(p, g, deco):
    n1 = p.noise(40, 4, seed=1); n2 = p.noise(7, 3, seed=2); up = np.clip((104-p.y)/70, 0, 1)
    p.RGB[:] = (A((18, 40, 42))/255*(.6+.7*n1)[..., None]); leaves(p, np.ones_like(p.x), [(16, 44, 42), (22, 60, 48), (30, 70, 46), (14, 36, 44)], 9, 4, 11)
    leaves(p, np.clip((n1-.46)*9, 0, 1)*np.clip((p.y-50)/10, .2, 1), [(34, 86, 50), (46, 100, 48), (28, 70, 54)], 6, 5, 12)
    for x, w, s in deco.get('trunk', [(38, 7, 1), (118, 9, 2), (206, 8, 3)]): trunk(p, x, w, (92, 72, 60), 5, s, lean=(s % 3-1)*6)
    for x, y0, y1, s in deco.get('vine', [(70, 40, 84, 1), (150, 40, 72, 2), (236, 40, 80, 3)]): vine(p, x, y0, y1, seed=s)
    m = solid(p, g); d = inside(p, m); d1, d2, w = p.cells(11, sq=1.3, seed=21); t = np.random.default_rng(5).random(w.max()+1)[w]; rn = p.noise(4, 3, seed=22); e = m & (d+(rn-.5)*2.4 > .2)
    p.H = np.where(e, 19+4*np.clip(d/5, 0, 1)+t*3-np.clip(1.5-(d2-d1), 0, 2)*2.2+rn*1.6, p.H); p.RGB = np.where(e[..., None], (A((112, 78, 58))*(.62+.5*t+.25*rn)[..., None]/255), p.RGB); p.G[e] = 0; p.S[e] = .08
    for x, y, r in deco.get('stone', []): q, k = p.blob(x, y, r, r*.8, (118, 118, 128), .25, base=10); p.H = np.where(q, p.H+rn*1.5, p.H)
    lip(p, g, (126, 190, 62), (52, 84, 40), 2.6, 1.7, 3.)
    for a, b, r, k in tops(g):
        if k == 2:                                                 # a mossy trunk laid across
            y = r*8; x0, x1 = a*8, b*8+8; q, t_, dd = p.tube(x0+3, y+4, x1-3, y+4, 4.2, (124, 88, 60), base=18, rough=.9); p.paint(q & (np.abs(np.sin(p.x*.9+rn*5)) < .3) & (dd < 3.4), (78, 54, 44), add=-1); mm = (p.x >= x0) & (p.x < x1) & (p.y >= y-.01) & (p.y < y+1.8+rn*1.8); p.paint(mm, (140, 204, 70), h=23, spec=.1)
            for xx in (x0+3, x1-3): p.blob(xx, y+4, 3.8, 1.2, (188, 150, 104), .1, base=20)
            for i in range((x1-x0)//16): vine(p, x0+8+i*16, y+7, y+13+(i*7 % 9), z=15, seed=i+a)
        else:
            rr = np.random.default_rng(a*31+r)
            for x in range(a*8+6, b*8+2, 13):
                if rr.random() < .5: fern(p, x+rr.uniform(-3, 3), r*8+1, rr.uniform(7, 11), (74, 146, 60), 14, int(x)+r)
    water(p, g, (34, 120, 130), (120, 230, 220))
    for x, y in deco.get('shroom', []):
        for i in range(3): X = x+i*5-5; Y = y-(3, 7, 4)[i]; p.cable([(X, y), (X, Y)], (150, 190, 180), .8, 22); p.blob(X, Y, 3-(i != 1)*.8, 2.4, (110, 240, 220), .2, sq=1.5, base=22, glow=(60, 190, 170))
        p.lamp(x, y-9, 30, (70, 230, 210), 52, 1.5)
    for x, y in deco.get('fire', []): burning(p, x, y)
    p.sun((-.5, -.72, .62), (255, 176, 120), .62); p.sun((.6, -.3, .6), (70, 110, 190), .42); p.amb = A((.25, .30, .40)); f = np.clip((p.y-46)/40, 0, 1); p.RGB *= (.55+.45*f)[..., None]
def burning(p, x, y):
    n = p.noise(4, 3); d = np.hypot(p.dx(x), (p.y-y+5)*.7)+n*7; q = np.clip((9.5-d)/4, 0, 1); p.G += q[..., None]*A((1.7, .75, .18)); p.lamp(x, y-9, 30, (255, 136, 48), 78, 1.7)
def water(p, g, col, foam):
    m = solid(p, g, (3,)); 
    if not m.any(): return
    n = p.noise(6, 3, sx=2.4); d = inside(p, m); y = d; p.H = np.where(m, 8+n, p.H); p.G[m] = 0; p.RGB = np.where(m[..., None], A(col)/255*(.45+.6*n)[..., None], p.RGB); p.S = np.where(m, .7, p.S)
    top = m & ~np.vstack([np.zeros((5, m.shape[1]), bool), m[:-5]]); p.paint(top, foam, glow=A(foam)*.35)


# ---------------------------------------------------------------- 2: the station
def plates(p, col, w=32, h=24, vary=.16, seed=0, gap=.6, depth=.9, off=0, spec=.25, m=None, rivet=True):
    j = np.floor(p.y/h).astype(int); x = p.x+(j % 2)*off; i = np.floor(x/w).astype(int) % round(p.w/w); u, v = x % w, p.y-j*h; t = hashy(i, j, seed); e = np.minimum(np.minimum(u, w-u), np.minimum(v, h-v)); s = np.clip((gap-e)/.4+.5, 0, 1); m = np.ones_like(p.x) if m is None else m*1.
    c = A(col)/255*(1-vary/2+vary*t)[..., None]*(1-s[..., None]*.55); p.RGB += (c-p.RGB)*m[..., None]; p.H = p.H+m*(1-s*depth); p.S += (spec*(1-s)-p.S)*m
    if rivet: q = (np.hypot(np.minimum(u, w-u)-2.8, np.minimum(v, h-v)-2.8) < .85) & (m > .5); p.paint(q, np.minimum(A(col)*1.4, 255), add=.6)
    return t, e
def ceiling_lamp(p, x, y, col, reach=84, power=1.5, w=9): p.slab(x-w, y-2, x+w, y+2.5, 16, (70, 76, 90), spec=.5); p.paint(p.rect(x-w+1.5, y+.2, x+w-1.5, y+2.6), col, h=17, glow=A(col)*1.15); p.lamp(x, y+10, 30, col, reach, power)
def screen(p, x, y, w, h, col, seed=0, z=9):
    p.slab(x-2, y-2, x+w+2, y+h+2, z+1.4, (52, 58, 72), spec=.4); n = np.random.default_rng(seed); m = p.rect(x, y, x+w, y+h) > .5; p.paint(m, A(col)*.25, h=z, glow=A(col)*.22)
    for i in range(int(h//3)): L = n.uniform(.3, .95)*w; p.paint(p.rect(x+1, y+1+i*3, x+1+L, y+2.3+i*3), col, glow=A(col)*.85)
    p.lamp(x+w/2, y+h/2, 24, col, 44, .9)
def fan(p, x, y, r, col=(84, 90, 104)):
    p.paint(p.disc(x, y, r+3), A(col)*1.1, h=7, spec=.5); p.paint(p.disc(x, y, r), (16, 18, 28), h=1); a = np.arctan2(p.y-y, p.dx(x)); d = np.hypot(p.dx(x), p.y-y); q = (d < r-1) & (np.sin(a*3+d*.12) > .25); p.paint(q, col, h=3, add=0, spec=.5); p.H += q*np.sin(a*3+d*.12)*2; p.paint(p.disc(x, y, 3), A(col)*1.3, h=6, spec=.6)
def station(p, g, deco):
    plates(p, (72, 84, 108), 32, 24, .2, 3); n = p.noise(16, 4, seed=4); p.RGB *= (.72+.45*n)[..., None]; rust = np.clip((p.noise(20, 4, seed=5)-.6)*8, 0, 1); p.paint(rust*.55, (98, 62, 54))
    for y, r, c in deco.get('pipe', [(20, 4.5, (120, 88, 70)), (32, 3, (88, 108, 120))]): p.tube(-20, y, 276, y, r, c, base=3, bands=32, spec=.7)
    for x in deco.get('beam', [0, 128]):
        p.slab(x-5, 0, x+5, 128, 9, (88, 98, 122), rim=2, top=(62, 70, 92), spec=.4)
        for y in range(4, 128, 12): p.paint(p.disc(x, y, 1.3), (140, 150, 170), add=.8)
    for x, y, r in deco.get('fan', []): fan(p, x, y, r)
    for x, y, w, h, c, s in deco.get('screen', []): screen(p, x, y, w, h, c, s)
    for x, y in deco.get('sign', []): m = p.rect(x, y, x+26, y+11) > .5; p.stripes(m); p.paint(p.rect(x+2, y+2, x+24, y+9), (212, 60, 44), add=.4)
    m = solid(p, g); d = inside(p, m); e = m; p.H = np.where(e, 20, p.H); p.G[e] = 0; j = np.floor(p.y/8).astype(int); i = np.floor(p.x/16).astype(int) % 16; t = hashy(i, j//2, 9); p.RGB = np.where(e[..., None], A((104, 112, 132))/255*(.72+.3*t+.2*n)[..., None], p.RGB); p.S = np.where(e, .35, p.S)
    u, v = p.x % 16, p.y % 16; s = e & ((u < .8) | (v < .8)); p.paint(s, (44, 48, 62), add=-1.2); p.paint(e & (d > 4) & (np.hypot(u-8, v-8) < 4.4), (72, 78, 96), add=-1.4); p.paint(e & (np.hypot((p.x % 16)-3, (p.y % 16)-3) < .8), (160, 168, 186), add=.7)
    for a, b, r, k in tops(g):
        x0, x1, y = a*8, b*8+8, r*8; q = (p.x >= x0) & (p.x < x1)
        if k == 2:                                                 # a catwalk
            m = q & (p.y >= y) & (p.y < y+5); p.paint(m, (92, 102, 122), h=20, spec=.5); p.paint(m & (p.y > y+2) & (((p.x+p.y) % 5) < 2), (24, 26, 36), add=-3); p.paint(q & (p.y >= y) & (p.y < y+1.7), (232, 196, 104), h=22, spec=.4)
            for x in (x0+3, x1-3): p.slab(x-1.2, y+5, x+1.2, y+10, 14, (70, 78, 96)); p.cable([(x, y+10), (x+(5 if x < (x0+x1)/2 else -5), y+5)], (70, 78, 96), 1.1, 13)
        else: p.paint(q & (p.y >= y) & (p.y < y+2), (206, 216, 232), h=23, spec=.5); m = q & (p.y >= y+2) & (p.y < y+5.4); p.stripes(m, (226, 170, 44), (46, 42, 50), 8)
    acid(p, g)
    for x, y, c in deco.get('lamp', [(64, 6, (190, 220, 255)), (192, 6, (190, 220, 255))]): ceiling_lamp(p, x, y, c)
    for x, y, c in deco.get('glow', []): p.lamp(x, y, 26, c, 66, 1.5)
    p.sun((-.3, -.8, .55), (130, 150, 210), .30); p.amb = A((.22, .25, .36))
def acid(p, g, col=(90, 220, 60)):
    m = solid(p, g, (3,))
    if not m.any(): return
    n = p.noise(5, 3, sx=2.2); p.H = np.where(m, 9+n*2, p.H); p.paint(m*1., A(col)*.6); p.G = np.where(m[..., None], A(col)/255*(.25+.8*np.clip(n*1.6-.5, 0, 1))[..., None], p.G); top = m & ~np.vstack([np.zeros((5, m.shape[1]), bool), m[:-5]]); p.paint(top, A(col)*1.1, glow=A(col)*1.1); xs = np.where(m.any(0))[0]; ys = np.where(m.any(1))[0]
    for x in range(int(xs.min()/SS)+10, int(xs.max()/SS), 34): p.lamp(x, ys.min()/SS-5, 24, col, 48, 1.2)
