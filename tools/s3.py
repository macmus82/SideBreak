"""3: THE FLUE. The shaft the station breathed through, straight up: acid shines from below, daylight comes from above, and where it is
light the webs begin. The pieces stand on top of each other, so everything is painted in the height of the whole shaft."""
import math
import numpy as np
from scipy.ndimage import map_coordinates
from plans import stage
from paint import SS
from themes import solid, inside, tops
A = np.array; N, TOT = 6, 6*256; AMBER, ACID, DAY = (255, 176, 84), (120, 255, 70), (176, 214, 255); EDGE = (255, 232, 166)
# lamps on the wall, piece by piece from below; they shine into the pieces next to theirs
LAMPS = [[(46, 196, AMBER), (118, 116, AMBER), (44, 44, AMBER)], [(24, 214, AMBER), (136, 172, AMBER), (118, 34, AMBER)], [(80, 206, AMBER), (112, 122, AMBER), (48, 60, AMBER)], [(30, 220, AMBER), (124, 160, AMBER), (44, 84, DAY)], [(122, 224, DAY), (92, 112, DAY), (46, 28, DAY)], [(46, 200, DAY), (112, 120, DAY)]]


def mix(a, b, t): return A(a, float)/255+(A(b, float)-A(a, float))/255*np.clip(t, 0, 1)[..., None]
def wide(p, k, scale, octaves, seed, sx=1.):
    """noise that runs on from piece to piece"""
    r = np.random.default_rng(seed); h, w = p.H.shape; out = np.zeros((h, w)); tot = 0; a = 1.
    for o in range(octaves):
        s = max(scale*SS/2**o, 1.); gw = max(2, round(w/(s*sx))); g = np.pad(r.random((int(TOT*SS/s)+4, gw)), ((0, 0), (3, 3)), mode='wrap'); y = (np.arange(h)+(N-1-k)*256*SS)/s+1; x = np.arange(w)*gw/w; out += a*map_coordinates(g, np.meshgrid(y, x+3, indexing='ij'), order=2, mode='nearest'); tot += a; a *= .5
    return np.clip(out/tot, 0, 1)
def hashy(i, j, s): return ((np.sin(i*127.1+j*311.7+s*74.7)*43758.5453) % 1+1) % 1


# ---------------------------------------------------------------- what the shaft is made of
def wall(p, k, Y):
    """plates on the far side of a round shaft: they curve, and crowd together towards the sides"""
    c = np.clip((p.x-80)/75, -.995, .995); co = np.sqrt(1-c*c); V = Y-8*co; U = np.arcsin(c)*60+94.3; j = np.floor(V/32); pw = 188.6/6; uu = U+(j % 2)*pw/2; i = np.floor(uu/pw); u, v = uu-i*pw, V-j*32; t = hashy(i, j, 3); e = np.minimum(np.minimum(u, pw-u)*co, np.minimum(v, 32-v)); s = np.clip((.8-e)/.5+.5, 0, 1)
    n = wide(p, k, 26, 4, 31); st = wide(p, k, 7, 3, 32, .30); rust = np.clip((n*.6+st*.7-.58)*5+(t-.5)*1.2, 0, 1); high = np.clip(1-Y/760, 0, 1)
    p.RGB = mix((70, 74, 92), (138, 66, 34), rust*(1-.55*high)+.12)*((.62+.34*t+.2*(st-.5))*(1-.6*s))[..., None]; p.H = 5*(1-co)-s*1.1+(t-.5)*.8; p.S[:] = .22; q = (np.hypot(np.minimum(u, pw-u)*co-2.8, np.minimum(v, 32-v)-2.8) < .9); p.paint(q, (150, 120, 96), add=.7)
    d = np.clip((wide(p, k, 5, 2, 33, .2)-.62)*7, 0, 1)*np.clip(1-v/26, 0, 1); p.RGB *= (1-.45*d)[..., None]                                                    # what ran down from the seams
    r = V % 128; m = r < 10; p.H = np.where(m, p.H+4.5, p.H); p.paint(m, (74, 72, 84), spec=.35); p.paint(m & ((r < 1.4) | (r > 8.4)), (128, 116, 110), add=.8); p.paint(m & (np.hypot((U % 13-6.5)*co, r-5) < 1.4), (150, 132, 112), add=1)       # rings that hold it
    return co
def riser(p, x, r, Y, col, z=4, every=48, off=0, spec=.5):
    """a pipe that goes all the way"""
    d = np.abs(p.x-x); m = d < r; h = z+np.sqrt(np.clip(r*r-d*d, 0, None)); m &= h > p.H; p.H = np.where(m, h, p.H); p.paint(m, col, spec=spec); f = ((Y+off) % every) < 5; q = f & (d < r+1.4); p.H = np.where(q, z+np.sqrt(np.clip((r+1.4)**2-d*d, 0, None))+.6, p.H); p.paint(q, A(col)*.74, spec=spec); p.paint(q & (np.abs((Y+off) % every-2.5) < .5), A(col)*.3)
def bundle(p, x, Y, z=7):
    for i, (o, r, c) in enumerate(((-3, 1.5, (52, 46, 58)), (0, 1.7, (120, 48, 40)), (3.2, 1.3, (56, 74, 88)), (5.6, 1.1, (44, 40, 50)))): f = x+o+2.6*np.sin(Y*.031+i*.5)+1.2*np.sin(Y*.083+i*2); d = np.abs(p.x-f); m = (d < r) & (z > p.H-2); p.H = np.where(m, z+np.sqrt(np.clip(r*r-d*d, 0, None)), p.H); p.paint(m, c, spec=.3)
    q = (np.abs(p.x-x-1.2-2.6*np.sin(Y*.031)) < 7.5) & (Y % 40 < 3); p.paint(q, (58, 56, 66), h=z+2.4, spec=.2)
def mix_(a, b, t): return A(a, float)*(1-t)+A(b, float)*t
def lamp(p, x, y, col):
    p.slab(x-6, y-3.6, x+6, y+3.6, 9, (66, 64, 74), spec=.4); m = p.disc(x, y, 4.4, sq=1.6) > .5; p.paint(m, mix_(col, (255, 246, 214), .6), h=12, glow=mix_(col, (255, 246, 214), .6))
    for d in (-2.6, 0, 2.6): p.paint(p.rect(x+d-.5, y-3.4, x+d+.5, y+3.4), (56, 54, 62), h=13)
def fan(p, x, y, r, back=AMBER, blades=5, turn=.3, z=5, k=1.):
    """still now, light behind it"""
    dx, dy = p.x-x, p.y-y; d = np.hypot(dx, dy); a = np.arctan2(dy, dx)+turn; m = d < r; p.H = np.where(m, z-4, p.H); p.RGB[m] = A((12, 11, 16))/255; g = np.clip(1.02-(d/r)**2*.72, 0, 1)*(.62+.38*(np.abs((p.y-y) % 9-4.5) > .9)); p.G = np.where(m[..., None], A(back)/255*(.52*g*k)[..., None], p.G); p.S[m] = 0
    s = ((a+d*.018)*blades/(2*math.pi)) % 1; q = m & (s < .56) & (d < r-2); p.H = np.where(q, z+1+s*9, p.H); p.paint(q, (74, 66, 72), spec=.4); rs = np.clip((wide_(p, 9)-.5)*6, 0, 1); p.RGB = np.where(q[..., None], p.RGB*(1-.4*rs)[..., None]+A((60, 26, 14))/255*(.5*rs)[..., None], p.RGB); p.paint(q & ((s < .035) | (s > .53)), (170, 158, 150), add=.4)
    for i in range(3): t = i*2*math.pi/3+.5; p.tube(x, y, x+math.cos(t)*(r+2), y+math.sin(t)*(r+2), 2.2, (72, 70, 82), base=z+9, spec=.4)
    o = np.abs(d-r-2.5); q = o < 4.2; p.H = np.where(q, z+5+np.sqrt(np.clip(17.6-o*o, 0, None)), p.H); p.paint(q, (110, 96, 92), spec=.45)
    for i in range(16): t = i*math.pi/8; p.paint(p.disc(x+math.cos(t)*(r+2.5), y+math.sin(t)*(r+2.5), 1.3), (190, 170, 146), add=1)
    p.blob(x, y, r*.2+2, 5, (120, 110, 112), .6, base=z+9); p.lamp(x, y, 30, back, r*2.2, .7*k)
def wide_(p, scale): return p.noise(scale, 3, seed=44)
def niche(p, x0, y0, x1, y1, light=(190, 90, 210)):
    """a side shaft, and something in it"""
    m = p.rect(x0, y0, x1, y1) > .5; c = (x0+x1)/2; d = np.minimum(np.abs(p.y-y0), np.abs(p.y-y1)); p.H = np.where(m, -3, p.H); p.RGB = np.where(m[..., None], mix((14, 11, 18), (58, 44, 48), (4-d)/4), p.RGB); p.G[m] = 0; p.S[m] = 0
    for i in range(int((x1-x0)//7)+1): p.paint(p.rect(x0+i*7, y0, x0+i*7+1.6, y1)*1., (52, 42, 46), add=1.5)
    p.lamp(c, (y0+y1)/2, 6, light, 26, .8)
def valve(p, x, y, r=9, col=(168, 52, 40)):
    d = np.hypot(p.x-x, p.y-y); a = np.arctan2(p.y-y, p.x-x); p.tube(x, y, x, y+r+9, 3, (92, 84, 84), base=5, spec=.4); q = (np.abs(d-r) < 1.7) | ((d < r) & (np.abs(np.sin(a*2.5+.4))*d < 1.3)); p.H = np.where(q, 14, p.H); p.paint(q, col, spec=.5); p.blob(x, y, 2.8, 3, (150, 130, 120), .5, base=13)
def gauge(p, x, y, r=6, a=2.2):
    p.blob(x, y, r+1.6, 3, (120, 104, 96), .5, base=5); p.paint(p.disc(x, y, r-.3), (222, 214, 186), h=8.4, glow=(60, 54, 36)); p.cable([(x, y), (x+math.cos(a)*r*.75, y+math.sin(a)*r*.75)], (180, 40, 30), .6, 9)
def leak(p, x, y0, y1, w=1.6):
    """acid out of a broken pipe"""
    n = wide_(p, 4); m = (np.abs(p.x-x+(n-.5)*1.6) < w*(.6+.5*(p.y-y0)/(y1-y0))) & (p.y > y0) & (p.y < y1); p.paint(m, (40, 90, 24), h=9, glow=A(ACID)*.75); p.tube(x-(9 if x > 80 else -9), y0-2, x, y0, 3.6, (118, 74, 52), base=6, spec=.5); p.blob(x, y0+.5, 3.4, 2, (24, 20, 20), .1, base=9)
    for y in range(int(y0)+8, int(y1), 26): p.lamp(x, y, 18, ACID, 34, .9)
def sign(p, x, y, w=26, h=11): m = p.rect(x, y, x+w, y+h) > .5; p.stripes(m); p.paint(p.rect(x+2, y+2, x+w-2, y+h-2), (196, 62, 42), add=.4)


# ---------------------------------------------------------------- what moved in
SILK = (206, 214, 220)
def web(p, x, y, R, a0, a1, n=6, gap=7., seed=0, z=15):
    """threads from a corner, others across them that hang through"""
    dx, dy = p.x-x, p.y-y; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); t = (a-a0)/(a1-a0)*n; i = np.floor(t); f = t-i; on = (t >= -.02) & (t <= n+.02) & (d < R*(.72+.28*hashy(i, 1, seed))); r = np.minimum(f, 1-f)*(a1-a0)/n*d < .6; q = d*(1+.16*np.sin(np.clip(f, 0, 1)*math.pi)); j = np.floor(q/gap); c = (np.abs(q % gap-gap/2) < .55) & (hashy(i, j, seed+5) > .22) & (d > 5); m = on & (r | c); p.paint(m, SILK, h=z, spec=.2, glow=(34, 40, 46))
    fog = on*np.clip(1-d/(R*.62), 0, 1)*.42; p.RGB += (A(SILK)/255*.72-p.RGB)*fog[..., None]
def cocoon(p, x, y, w, h, y0=None, seed=0):
    """somebody, wrapped"""
    if y0 is not None:
        for o in (-2, 0, 2): p.cable([(x+o*2, y0), (x+o*.5, y-h+3)], SILK, .5, 12)
    u, v = (p.x-x)/w, (p.y-y)/h; uu = u/(1-.22*v); e = np.hypot(uu, v); m = e < 1; hh = 10+w*np.sqrt(np.clip(1-e*e, 0, 1)); m &= hh > p.H; s = np.sin((p.y-y)*1.5+(p.x-x)*.5*np.where(np.sin(p.y*.35+seed) > 0, 1, -1)); p.H = np.where(m, hh+s*.7, p.H); p.RGB = np.where(m[..., None], mix((132, 124, 132), (222, 222, 218), .55+.45*s), p.RGB); p.S = np.where(m, .15, p.S); p.G[m] = 0
def eggs(p, x, y, n=5, seed=0, light=(255, 150, 90)):
    g = np.random.default_rng(seed)
    for i in range(n): a = g.uniform(0, 6.3); d = g.uniform(0, 1)**.6*(3+n*1.5); X, Y, r = x+math.cos(a)*d*1.4, y-abs(math.sin(a))*d*.8, g.uniform(3.4, 5.4); q, e = p.blob(X, Y-r*.6, r, r*.9, (150, 134, 136), .5, sq=.86, base=10+i*.3); p.G += (q*np.clip(.8-e, 0, 1)*.8)[..., None]*A(light)/255
    p.lamp(x, y-6, 26, light, 36, .7)
def sheet(p, x0, y0, x1, y1, sag, seed=0):
    """silk between two points, hanging"""
    for i in range(6): q = i/5; p.hang(x0, y0+q*7, x1, y1+q*7, sag*(1+q*.9), SILK, .5, 12)
    for i in range(1, 9): t = i/9; X = x0+(x1-x0)*t; Y = y0+(y1-y0)*t+sag*4*t*(1-t); p.cable([(X, Y), (X+(i % 3-1), Y+7+sag*.9*4*t*(1-t)+(3 if i % 3 == 0 else 0))], SILK, .45, 12)
def opening(p, x, y, rx, ry):
    """the end of it: sky behind a grille"""
    e = np.hypot((p.x-x)/rx, (p.y-y)/ry); m = e < 1; v = np.clip((p.y-y+ry)/(2*ry), 0, 1); p.H = np.where(m, 0, p.H); p.paint(m, (60, 80, 100)); p.G = np.where(m[..., None], mix((150, 190, 226), (232, 242, 250), v)*.86, p.G); u = p.x-x; b = m & ((np.abs(u % 16-8) < 1.3) | (np.abs((p.y-y) % 11-5.5) < 1.2)); p.paint(b, (30, 32, 42), h=6, spec=.3); q = np.abs(e-1)*min(rx, ry) < 2.6; p.paint(q & (p.y > 0), (118, 118, 130), h=9, spec=.5)


# ---------------------------------------------------------------- the place
def paint(p, g, deco):
    k = deco['k']; Y = p.y+(N-1-k)*256; D = TOT-Y; wall(p, k, Y); riser(p, 21, 5, Y, (124, 74, 52), 5, 48); riser(p, 30.5, 2.6, Y, (92, 100, 108), 4, 64, 20); riser(p, 139, 4.2, Y, (96, 102, 112), 5, 56, 9); riser(p, 131, 2.2, Y, (128, 82, 56), 4, 40, 30); bundle(p, 106, Y)
    for name, fn in (('opening', opening), ('fan', fan), ('niche', niche), ('valve', valve), ('gauge', gauge), ('sign', sign), ('leak', leak), ('cocoon', cocoon), ('eggs', eggs), ('sheet', sheet)):
        for a in deco.get(name, []): fn(p, *a)
    for x, y, c in LAMPS[k]: lamp(p, x, y, c)
    p.RGB *= .82; m = solid(p, g); d = inside(p, m); n = wide(p, k, 12, 3, 35); u, v = p.x % 16, Y % 16; t = hashy(np.floor(p.x/16), np.floor(Y/16), 9); rs = np.clip((wide(p, k, 9, 3, 36, .5)-.5)*6, 0, 1); p.H = np.where(m, 19, p.H); p.G[m] = 0; p.S = np.where(m, .35, p.S); p.RGB = np.where(m[..., None], mix((104, 100, 112), (150, 76, 42), rs*.85)*(.62+.26*t+.22*n)[..., None], p.RGB)
    p.paint(m & ((u < .9) | (v < .9)), (38, 32, 38), add=-1.2); p.paint(m & (d > 1.5) & (np.hypot(u-8, v-8) < 4.2), (70, 58, 60), add=-1.3); p.paint(m & (np.hypot(np.minimum(u, 16-u)-3, np.minimum(v, 16-v)-3) < .8), (176, 158, 144), add=.7); p.paint(m & (d < 1.3), (168, 150, 138), add=.8)
    if k > 2: p.RGB = np.where(m[..., None], p.RGB*A((.86, .95, 1.1)), p.RGB)
    pp = deco.get('pipe', ())
    for a, b, r, kind in tops(g):
        x0, x1, y = a*8, b*8+8, r*8
        if kind == 2: (tube if r in pp else catwalk)(p, x0, x1, y, k)
        elif x1-x0 > 8: q = (p.x >= x0) & (p.x < x1); p.stripes(q & (p.y >= y+2) & (p.y < y+5.2), (220, 160, 48), (44, 38, 42), 8); edge(p, x0, x1, y)
    for a in deco.get('web', []): web(p, *a)
    for q in (k-1, k, k+1):
        if 0 <= q < N:
            for x, y, c in LAMPS[q]: p.lamp(x, y+(k-q)*256+5, 27, c, 74, 1.25 if c == AMBER else .95)
    for x, y, c, r in deco.get('glow', []): p.lamp(x, y, 26, c, r, 1.2)
    lo = np.exp(-np.clip(D-20, 0, None)/150)[..., None]; hi = np.exp(-np.clip(Y, 0, None)/300)[..., None]; p.amb = A((.23, .20, .25))+A((.20, .44, .09))*lo+A((.34, .48, .66))*hi; p.G += A((.02, .10, .015))*np.exp(-np.clip(D-24, 0, None)/60)[..., None]*(p.H < 14)[..., None]
    s = p.x+Y*.30; ray = np.clip(np.sin(s*.075)+.6*np.sin(s*.19+1)-.25, 0, 1.2)*np.exp(-Y/230); p.G += (ray*.13)[..., None]*A(DAY)/255*(1.2-.5*(p.H > 14))[..., None]; p.sun((-.25, -.85, .5), (150, 170, 210), .12+.05*k)
    if k < 2:
        for x in (30, 80, 130): p.lamp(x, 256+k*256-26, 34, ACID, 120, .5)
    if k > 3:
        for x in (50, 110): p.lamp(x, -30-(N-1-k)*256, 40, DAY, 250, 1.3)
def edge(p, x0, x1, y, col=EDGE): p.paint((p.x >= x0) & (p.x < x1) & (p.y >= y) & (p.y < y+1.9), col, h=25, spec=.2, glow=A(col)*.42)
def catwalk(p, x0, x1, y, k):
    q = (p.x >= x0) & (p.x < x1); m = q & (p.y >= y) & (p.y < y+6); p.paint(m, (134, 104, 82), h=20, spec=.4); p.paint(m & (p.y > y+2.4) & (p.y < y+5) & (((p.x+p.y) % 4.6) < 2), (22, 18, 24), add=-3); edge(p, x0, x1, y)
    for x, f in ((x0+3, 1), (x1-3, -1)): p.slab(x-1.3, y+5.5, x+1.3, y+11, 15, (92, 80, 78)); p.cable([(x, y+11), (x+f*5.5, y+5.5)], (92, 80, 78), 1.1, 14)
    if k > 3:                                                  # silk hangs from it
        g = np.random.default_rng(int(x0*7+y+k)); X = x0+3
        while X < x1-2: L = g.uniform(3, 11); p.cable([(X, y+5), (X+g.uniform(-1, 1), y+5+L)], SILK, .5, 21); X += g.uniform(3, 8)
def tube(p, x0, x1, y, k):
    """an old pipe one can still walk on"""
    n = wide_(p, 5); d = np.abs(p.y-y-4.4); m = (p.x >= x0) & (p.x < x1) & (d < 4.4) & ~((n > .66) & (p.y > y+3)); p.H = np.where(m, 15+np.sqrt(np.clip(20-d*d, 0, None)), p.H); p.paint(m, (150, 88, 58), spec=.5); r = np.clip((n-.48)*7, 0, 1)*m; p.RGB += (A((78, 38, 28))/255-p.RGB)*(r*.7)[..., None]
    for X in list(range(int(x0)+2, int(x1), 16))+[x1-2]: q = (np.abs(p.x-X) < 1.9) & (p.y >= y) & (p.y < y+9.4); p.paint(q, (120, 78, 58), h=21, spec=.5)
    for X in (x0+6, x1-6): p.cable([(X, y-1), (X, y+10)], (70, 64, 70), .9, 22)
    edge(p, x0, x1, y)


# ---------------------------------------------------------------- the plan, from below upwards
S = stage('THE FLUE', 's3', pals=('steel', 'ember', 'violet'), song='flue', weather=1, up=True)
W = 'B 0 0 0 31; B 19 19 0 31; '
PI = math.pi
S.seg(W+'''G 0 19 29; P 10 16 26; P 3 8 23; P 9 14 20; B 15 18 17 18; P 8 12 14; P 2 6 11; P 7 14 8; P 13 18 5; P 5 11 2
E mite 12 19; E mite 17 16; E wasp 5 13; E slag 10 13; E mite 4 10; E mite 9 7; E turret 16 4; E wasp 3 5''', k=0, leak=[(120, 82, 134), (62, 134, 230)], valve=[(84, 200)], gauge=[(66, 206)], sign=[(66, 104)], fan=[(80, 40, 14, AMBER, 4, .3, 5, .7)], pipe=(20, 11))
S.seg(W+'''P 12 17 30; P 6 10 27; P 1 4 24; P 3 16 21; P 1 4 18; P 15 18 18; P 5 8 15; P 12 14 15; P 1 3 12; P 16 18 12; P 5 13 9; P 14 18 6; P 6 11 2; P 9 12 4
E wasp 9 24; E leaper 11 20; E capsule 18 16 saw; E eyebud 3 20; E drone 10 14; E wasp 14 10; E slag 9 8; E puffer 4 6; E turret 17 5''', k=1, fan=[(80, 118, 38, AMBER, 5, .3, 5, 1.1)], leak=[(50, 190, 236), (118, 34, 66)], sign=[(70, 232)], gauge=[(60, 44), (76, 40, 5, 4)], pipe=(27, 6))
S.seg(W+'''P 3 16 30; P 5 9 27; P 10 14 24; B 1 3 22 25; B 1 3 14 18; P 5 8 21; P 11 14 18; B 16 18 16 20; P 6 10 15; B 16 18 8 12; P 11 15 12; P 5 10 9; P 11 14 5; P 5 10 2
E CHECK 10 29; E wasp 12 22; E eyebud 2 20; E eyebud 17 14; E leaper 8 14; E puffer 12 9; E mite 13 11; E slag 17 7; E drone 8 5; E mite 7 1''', k=2, niche=[(8, 152, 32, 176), (128, 104, 152, 128)], fan=[(58, 156, 16, AMBER, 4, .1), (100, 58, 18, AMBER, 6, .5)], valve=[(48, 216, 8), (70, 214, 6, (70, 120, 130))], leak=[(112, 200, 234)], pipe=(24, 15, 5))
S.seg(W+'''P 12 17 30; P 6 9 27; P 13 17 25; B 1 12 23 24; P 3 6 20; P 8 11 17; P 2 5 15; B 7 18 13 14; P 14 17 10; P 9 12 7; P 3 7 4; P 9 15 1
E leaper 5 22; E slag 10 22; E drone 9 19; E capsule 18 18 arc; E mite 12 12; E turret 17 12; E mite 9 12; E wasp 5 8; E puffer 13 5; E leaper 12 0''', k=3, fan=[(84, 152, 24, (190, 190, 150), 5, .7), (70, 66, 17, DAY, 4, .2)], gauge=[(48, 170), (124, 62)], sign=[(60, 208)], cocoon=[(40, 58, 5, 10, 40, 1)], web=[(8, 40, 34, 0., PI/2, 5, 6., 2), (152, 0, 30, PI/2, PI, 5, 6., 3)], pipe=(27, 20, 17, 10, 7))
S.seg(W+'''P 3 17 29; P 13 17 26; P 9 12 23; B 1 4 24 25; B 1 4 17 20; P 13 17 20; P 7 11 17; P 14 18 14; P 7 12 11; P 1 5 8; P 14 17 8; P 7 12 5; P 13 18 2
E CHECK 9 28; E LOG 2 23; E eyebud 4 22; E leaper 15 19; E puffer 6 14; E drone 12 14; E leaper 9 10; E eyebud 16 10; E slag 3 7; E wasp 10 8; E nest 9 4; E leaper 16 1''', k=4, niche=[(8, 168, 40, 192)], fan=[(80, 72, 26, DAY, 5, .5, 5, .8)], cocoon=[(60, 176, 6, 13, 140, 1), (126, 196, 5, 11, 168, 2), (32, 112, 5, 11, 72, 3), (118, 98, 5, 10, 68, 4)], web=[(152, 120, 44, PI/2, PI, 6, 7., 1), (8, 72, 40, 0., PI/2, 6, 7., 2), (40, 168, 26, PI*.02, PI*.5, 4, 6., 5), (152, 24, 46, PI/2, PI, 6, 7., 3), (8, 216, 30, -PI/2, 0., 5, 6., 6)], eggs=[(80, 232, 6, 2)], sheet=[(8, 20, 100, 6, 5)])
S.seg(W+'''P 6 11 30; P 1 5 27; P 13 17 27; P 7 12 24; P 14 18 21; P 8 12 18; P 1 4 16; P 14 18 15; P 7 12 12; P 2 5 9; P 14 17 9; P 7 12 6; P 2 17 3
E leaper 15 26; E puffer 9 21; E wasp 4 20; E slag 10 17; E HEART 2 15; E capsule 18 13 dragon; E nest 10 11; E leaper 16 8; E eyebud 9 8; E wasp 14 5; E leaper 12 2''', k=5, opening=[(80, 4, 58, 19)], cocoon=[(44, 96, 6, 13, 60, 1), (122, 146, 6, 12, 126, 2), (58, 178, 5, 11, 146, 3), (106, 172, 4, 9, 146, 4), (24, 184, 5, 11, 150, 5)], web=[(8, 28, 60, 0., PI/2, 7, 7., 1), (152, 28, 60, PI/2, PI, 7, 7., 2), (152, 176, 40, PI/2, PI, 6, 7., 3), (8, 136, 36, 0., PI/2, 5, 7., 4), (8, 246, 40, -PI/2, 0., 6, 7., 5)], eggs=[(84, 142, 7, 1), (128, 118, 5, 4), (30, 214, 5, 6)], sheet=[(8, 100, 152, 88, 9), (30, 212, 152, 196, 8)])
