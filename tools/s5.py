"""5: COLD STORE. Under the mountains the company kept what it had caught: galleries cut into the ice, cryo tanks, water that kills. Two bands far
behind: the icicles under the roof and the great hall with its rows of lights. Much of the ground is slippery."""
import numpy as np
from plans import stage
from paint import SS, pnoise
from themes import A, hashy, solid, inside, tops
from skies import cv, ramp, lay, small

S = stage('COLD STORE', 's5', bands=((2, 2, 0), (3, 3, 0)), gain=1.5, pals=('bone', 'rust', 'pink'), song='cold', weather=4)
# out of the train tunnel, into the cold: the first of them still look like people
S.seg('''G 0 31 13; I 12 31 13; P 9 14 10; P 20 26 9
E husk 13 12; E husk 18 12; E stalker 24 12; E spitter 23 8; E husk 29 12''', tank=[(60, 0, 0), (148, 1, 0)], lamp=[24, 120, 226], ice=[(196, 9)])
# the first basin
S.seg('''G 0 31 13; I 0 5 13; W 6 11; P 7 10 10; I 12 19 11; P 15 19 7; W 20 24; I 25 31 13; P 26 30 9
E eel 9 15; E snapper 15 10; E spitter 17 6; E capsule 18 5 dragon; E eel 22 15; E puffer 22 8; E snapper 28 12; E husk 30 12''', lamp=[24, 124, 236], tank=[(236, 2, 1)], ice=[(40, 7)])
# rows of tanks: he who walks past them is counted
S.seg('''I 0 31 13; P 4 9 10; B 12 13 11 12; P 14 20 9; P 22 28 7; B 24 25 11 12
E husk 9 12; E stalker 12 10; E spitter 18 8; E husk 16 12; E stalker 20 12; E puffer 22 5; E nest 26 6; E husk 29 12''', tank=[(24, 0, 0), (56, 1, 0), (88, 3, 1), (184, 2, 0), (216, 1, 0)], lamp=[120, 244])
# the sorting hall: they come from both sides
S.seg('''G 0 31 13; P 3 8 10; P 9 14 7; P 15 19 10
E HOLD 0 0 0; E CHECK 30 12''', big=[(96, 1)], lamp=[24, 156, 232], tank=[(200, 0, 0)])
# steps of ice, and a thing too heavy for them
S.seg('''G 0 31 13; I 7 12 11; I 13 20 9; I 21 26 11; P 15 19 6; P 27 31 8
E husk 8 10; E stalker 11 10; E brute 18 8; E snapper 23 10; E capsule 20 4 rail; E spitter 29 7; E husk 27 12; E snapper 30 12''', lamp=[36, 200], ice=[(16, 9)], beast=[(84, 66)])
# deep water; whoever looks up finds what somebody took to the grave
S.seg('''G 0 31 13; W 6 11; P 7 10 10; I 12 14 12; W 15 24; P 15 18 10; P 20 23 8; P 13 16 6; I 25 31 12
E eel 8 15; E puffer 10 7; E stalker 13 11; E eel 17 15; E spitter 22 7; E eel 21 15; E puffer 24 6; E snapper 27 11; E husk 30 11; E LOG 14 5''', lamp=[32, 212], ice=[(248, 8)])
# the nursery: they have been growing them on purpose
S.seg('''I 0 31 13; P 3 7 9; B 10 11 11 12; P 13 20 10; P 15 18 7; B 22 23 11 12; P 25 30 9
E nest 6 8; E husk 9 12; E stalker 14 12; E spitter 17 6; E nest 18 9; E puffer 21 6; E stalker 21 12; E brute 28 12; E snapper 31 12''', tank=[(20, 3, 1), (100, 2, 1), (140, 3, 0), (196, 0, 1), (244, 1, 1)], lamp=[72, 172], slime=1)
# nobody is here. That is, nobody can be seen
S.seg('''G 0 31 13; P 4 9 9; P 13 18 9
E CAPT 0 0 stalker; E CHECK 30 12''', big=[(88, 2)], lamp=[8, 168, 240], tank=[(212, 3, 1)])
# the pumps have stopped and the water has risen
S.seg('''G 0 31 13; W 6 10; P 6 9 10; I 11 14 11; W 15 19; P 16 18 9; I 20 21 12; W 22 27; P 22 24 9; P 25 27 7; I 28 31 11
E eel 8 15; E snapper 13 10; E eel 17 15; E spitter 17 8; E puffer 18 5; E capsule 21 4 cores; E eel 24 15; E stalker 26 6; E puffer 26 5; E brute 30 10''', lamp=[96, 236], ice=[(168, 6)], slime=1)
# the last chamber. The biggest tank is empty, from inside
S.seg('''G 0 31 13; I 6 26 13; B 8 9 11 12; P 11 17 9; P 19 23 6; B 20 21 11 12
E husk 7 12; E stalker 12 12; E spitter 15 8; E snapper 13 12; E husk 18 12; E puffer 20 8; E nest 26 12; E stalker 24 12; E brute 29 12; E HEART 21 5''', big=[(206, 3)], lamp=[28, 128], ice=[(100, 8)], slime=1)

DEEP, SNOW, STEEL, AMBER, CYAN, LIFE = (20, 38, 68), (232, 248, 255), (84, 98, 124), (246, 172, 40), (90, 230, 240), (112, 240, 196)
def sky(h):
    """the roof with its icicles | the great hall: pillars before the blue light, a gallery with more tanks than anybody could count"""
    x, y = cv(h); r = np.random.default_rng(12); n = pnoise(h*SS, 256*SS, 9*SS, 3, 4); I = ramp(y, [(0, (8, 14, 34)), (16, (14, 36, 76)), (25, (30, 84, 138)), (32, (92, 178, 208)), (36, (60, 140, 184)), (40, (30, 84, 134))]); a = y < 16; b = ~a
    for i in range(24): c = i*256/24+r.uniform(-4, 4); L = r.uniform(6, 17); w = r.uniform(2.4, 6.); d = (x-c+128) % 256-128; q = np.where(a, (w*(1-y/L)-np.abs(d))*2, 0); I = lay(I, q, (44, 88, 138)); I = lay(I, np.where((d > w*.1*(1-y/L)) & a, q-.4, 0), (170, 216, 244))
    I = lay(I, (1.6+n*3-y)*2, (30, 58, 98))
    for i in range(34):                                            # tanks, in groups
        c = 3+i*7.53
        if (i//4) % 2 == 0 or r.random() > .3: m = b & (np.abs(x-c) < 1.5) & (y > 26) & (y < 32); I = lay(I, m*1., (30, 74, 120)); I = lay(I, (m & (np.abs(x-c) < .9) & (y > 27))*1., (226, 252, 255) if r.random() < .8 else (255, 204, 120))
    I = lay(I, np.where(b, (.9-np.abs(y-32.6))*3, 0), (18, 44, 84)); I = lay(I, np.where(b & (y > 32) & (((x+1) % 4) < .8), 1, 0)*(y < 36), (24, 60, 104)); I = lay(I, np.where(b, (.6-np.abs(y-36))*3, 0), (18, 44, 84))
    for k, c in enumerate((18, 52, 92, 118, 160, 196, 236)):         # the pillars are ice as well
        w = (5, 3, 7, 3.4, 6, 3, 5)[k]; d = (x-c+128) % 256-128; ww = w*(1+((y-30)/13)**2*.8)+(n-.5)*7; q = np.where(b, (ww-np.abs(d))*2, 0); I = lay(I, q, (16, 40, 80)); I = lay(I, np.where((d > ww-1.7) & (d < ww-.3), q, 0), (110, 186, 220))
    return small(I, h)

def wall(p):
    """ice, cut by machines: big blocks with old cracks, darker towards the floor; along its top a girder"""
    d1, d2, w = p.cells(30, sq=1.2, seed=21); t = np.random.default_rng(5).random(w.max()+1)[w]; n = p.noise(22, 4, seed=22); f = p.noise(5, 3, seed=23); e = d2-d1; p.H = 1+t*3+n*2.4-np.clip(1.4-e, 0, 2); dn = np.clip((p.y-44)/64, 0, 1); p.RGB[:] = A(DEEP)/255*(.72+.4*t+.5*n)[..., None]*(1.12-.35*dn)[..., None]; p.S[:] = .35
    p.paint(e < .7, (52, 98, 142), add=.3); q = np.clip((f-.66)*6, 0, 1); p.paint(q*.4, (40, 78, 118))
    p.slab(-300, 40, 600, 46, 13, STEEL, spec=.5); p.paint((p.y > 41.5) & (p.y < 44.5) & ((p.x % 16) > 3), (44, 54, 78), add=-1.2); p.paint(p.y < 41, SNOW, h=14); k = 46+4*np.clip(p.noise(4, 2, seed=25)*2-.9, 0, 1)*2; p.paint((p.y >= 46) & (p.y < k), (168, 212, 240), h=12.5, spec=.5)
def icicles(p, x0, x1, y, seed, big=1.):
    r = np.random.default_rng(seed); x = x0+1.5
    while x < x1-1: L = r.uniform(2, 8)*big; w = r.uniform(1., 1.9)*min(big, 1.3); u = (p.y-y)/L; ww = w*(1-u); m = (np.abs(p.dx(x)) < ww) & (u >= 0) & (u < 1); p.H = np.where(m, 14+ww, p.H); p.paint(m, (150, 206, 240), spec=.9); x += r.uniform(2.4, 5.5)
def tank(p, x, what, broken=0, w=13, y0=54, y1=92):
    """a cryo tank with something in it, frozen through: 0 a man, or nearly, 1 claws, 2 an eel, 3 an egg"""
    u = p.dx(x)/w; m = p.rect(x-w, y0, x+w, y1) > .5; v = np.sqrt(np.clip(1-u*u, 0, 1)); n = p.noise(7, 3); p.H = np.where(m, 5+8*v, p.H); p.RGB[m] = A((24, 60, 84))/255; p.S[m] = .9; c = A(CYAN)
    if broken:
        k = m & (p.y > y0+7+np.abs(p.dx(x)*1.2 % 9-4.5)*2.2) & (p.y < y1-9+np.abs((p.dx(x)*.9+3) % 11-5.5)*2.); p.H[k] = 1; p.RGB[k] = A((12, 22, 40))/255; p.S[k] = 0; q = m & ~k; p.G[q] = c/255*.22; p.lamp(x, y1-4, 20, c, 34, .8)
    else:
        p.G = np.where(m[..., None], c/255*(.07+.26*v*(.35+.9*n))[..., None], p.G); specimen(p, x, (y0+y1)/2, what, m, (y1-y0)/38)
        fr = m & (np.minimum(p.y-y0, y1-p.y) < 1.5+n*6) & (n > .42); p.G[fr] = A((.42, .62, .72)); p.lamp(x, (y0+y1)/2, 26, c, w*3.4, .85)
    p.G[m & (np.abs(u+.80) < .06)] = A((.60, .80, .88))
    for y, h in ((y0-7, 8), (y1-1, 105-y1)): p.slab(x-w-2, y, x+w+2, y+h, 15, (104, 118, 144), rim=1.4, top=(74, 86, 112), spec=.6)
    p.paint(p.rect(x-w*.5, y1+4, x+w*.5, y1+6), (255, 80, 50) if broken else LIFE, h=15.4, glow=A((255, 80, 50) if broken else LIFE)*.8); p.paint((p.rect(x-w-2, y0-8, x+w+2, y0-5.6) > .5), SNOW, h=16)
def specimen(p, x, y, what, m, z=1.):
    d = p.dx(x)/z; e = (p.y-y)/z; col = A((3, 10, 22))/255; p.RGB[m] *= .5; q = np.zeros(m.shape, bool)
    if what == 0: q = (np.hypot(d+1, e+10) < 3.6) | ((np.abs(d) < 4.6-np.abs(e+1)*.14) & (np.abs(e+1) < 7)) | ((np.abs(np.abs(d)-5.2-e*.08) < 1.1) & (e > -6) & (e < 5)) | ((np.abs(np.abs(d)-2.3) < 1.6) & (e > 4) & (e < 15))
    elif what == 1: a = np.arctan2(e, d); R = np.hypot(d, e); q = (R < 7) | ((R < 14) & (np.abs(np.sin(a*3+R*.16)) > .93)) | (np.hypot(d-4, e+6) < 3.4)
    elif what == 2: q = np.abs(d-5*np.sin(e*.24)) < 3.2-np.abs(e)*.12; q |= np.hypot(d-5*np.sin(-11*.24), e+11) < 4
    else: q = (np.hypot(d, e*.8) < 8.4)
    q &= m; p.G[q] = col; p.RGB[q] = 0; p.S[q] = .05; o = np.roll(q, 2, 1) & ~q & m; p.G[o] = A((.52, .86, .90))
    if what == 3: k = m & (np.hypot(d-1.4, e*.9-1) < 4); p.G[k] = A((.86, .42, .30)); p.G[m & (np.hypot(d-2, e*.9-.4) < 1.6)] = A((1., .8, .6))
    elif what != 2: X = ((-1, -10), (4, -6))[what]; [p.G.__setitem__(m & (np.hypot(d-X[0]-s, e-X[1]) < .95), A((1., .74, .36))) for s in (-1.5, 1.5)]
def big(p, x, k):
    """the great tanks: 1 the sorting ring, 2 the row of the hunters, 3 the one that is empty"""
    if k == 1: tank(p, x, 1, 0, 32, 56, 90); [tank(p, x+s*52, 0, 0, 9, 60, 92) for s in (-1, 1)]
    if k == 2: [tank(p, x+(i-1)*42, 1, i == 1, 15, 56, 92) for i in range(3)]
    if k == 3: tank(p, x, 0, 1, 36, 56, 90); [p.tube(x+s*36, 62, x+s*49, 104, 3, (96, 108, 134), base=8, spec=.6) for s in (-1, 1)]; p.lamp(x, 80, 18, (255, 70, 50), 60, 1.4)
def beast(p, x, y):
    """in the ice itself, as big as a wagon: only its outline, and one eye"""
    d, e = p.dx(x), p.y-y; n = p.noise(5, 3); R = np.hypot(d*.62, e)+n*4-2; q = (R < 17) & (p.H < 12); p.RGB[q] *= .42; p.H[q] -= .8; a = np.arctan2(e, d); k = (R < 27) & (np.abs(np.sin(a*4+.6)) > .955) & (p.H < 12); p.RGB[k] *= .5; g = np.hypot(d+9, e+4); p.G[g < 2.6] = A((1., .62, .22)); p.G[g < 1.1] = A((1., .95, .7)); p.lamp(x-9, y-4, 14, (255, 160, 60), 24, .8)
def ground(p, g):
    m = solid(p, g); d = inside(p, m); ice = np.kron(g == 4, np.ones((8*SS, 8*SS))) > .5; n = p.noise(14, 4, seed=8); d1, d2, w = p.cells(15, sq=1.25, seed=28); t = np.random.default_rng(6).random(w.max()+1)[w]; e = d2-d1; p.G[m] = 0
    a = m & ice; p.H = np.where(a, 19+t*2.4-np.clip(1.2-e, 0, 1.2), p.H); p.RGB = np.where(a[..., None], A((44, 88, 136))/255*(.50+.34*t+.5*n)[..., None], p.RGB); p.S[a] = .75; p.paint(a & (e < .7), (96, 156, 200)); p.paint(a & (np.abs(np.mod(p.x+p.y*.8+n*20, 37)-9) < 1.1) & (d > 3), (120, 180, 220))
    b = m & ~ice; u, v = p.x % 16, p.y % 12; o = np.floor(p.y/12) % 2*8; u = (p.x+o) % 16; j = hashy(np.floor((p.x+o)/16) % 16, np.floor(p.y/12), 4); p.H = np.where(b, 20, p.H); p.RGB = np.where(b[..., None], A((84, 94, 118))/255*(.58+.3*j+.4*n)[..., None], p.RGB); p.S[b] = .25; p.paint(b & ((u < 1) | (v < 1)), (28, 36, 56), add=-1.4); p.paint(b & (np.clip((n-.6)*9, 0, 1) > .5), (130, 164, 194))
    for a0, b0, r, k in tops(g):
        x0, x1, y = a0*8, b0*8+8, r*8; q = (p.x >= x0) & (p.x < x1); f = p.noise(4, 2, seed=30)
        if k == 2:                                                 # a grating with frost on it
            p.paint(q & (p.y >= y) & (p.y < y+6), (72, 86, 114), h=20, spec=.5); z = q & (p.y > y+2.4) & (p.y < y+5.2); w_ = np.mod(p.x-x0, 8); p.paint(z, (12, 22, 42), add=-4); p.paint(z & ((np.abs(w_-(p.y-y-1.4)) < .8) | (np.abs(8-w_-(p.y-y-1.4)) < .8)), (110, 126, 156), h=19); p.paint(q & (p.y >= y) & (p.y < y+1), (255, 240, 200), h=22, spec=.4); p.paint(q & (p.y >= y+1) & (p.y < y+2.4), AMBER, h=22); icicles(p, x0, x1, y+6, a0*7+r, .8)
            continue
        if r < 13 and b0-a0 < 2:                                   # a box of the company's
            y1 = 104; p.slab(x0, y, x1, y1, 22, (96, 110, 138), rim=2, top=(66, 78, 104), spec=.3); p.paint(p.rect(x0+3, y+6, x1-3, y+9), AMBER, h=21.6); p.paint(q & (p.y >= y) & (p.y < y+2.4+f*2), SNOW, h=23.5, spec=.3); continue
        if k == 4: p.paint(q & (p.y >= y) & (p.y < y+2.2), (240, 252, 255), h=23, spec=.9); p.paint(q & (p.y >= y+2.2) & (p.y < y+4), (116, 196, 236), h=22, spec=.9)
        else: z = q & (p.y >= y) & (p.y < y+2.4+f*3.4); p.paint(z, SNOW, h=23.4, spec=.15); p.paint(q & (p.y >= y+2.4+f*3.4) & (p.y < y+3.8+f*3.4), (40, 54, 84), add=-1)
def water(p, g):
    m = solid(p, g, (3,))
    if not m.any(): return
    n = p.noise(6, 3, sx=2.6); r = (p.y-112)/16; p.H = np.where(m, 8+n*1.5, p.H); p.RGB = np.where(m[..., None], A((16, 66, 116))/255*(.6+.7*n)[..., None], p.RGB); p.S[m] = .8; p.G = np.where(m[..., None], A((.02, .16, .26))*(1-r*.6)[..., None]*(.4+n)[..., None], p.G); p.paint(m & (p.y < 113.6), (150, 236, 246), glow=(70, 170, 190)); f = p.noise(9, 2, seed=44); q = m & (p.y < 116) & (f > .56); p.paint(q, (224, 246, 255), h=12, glow=(60, 90, 110))
def lamp(p, x): p.slab(x-1.2, 46, x+1.2, 53, 14, (60, 70, 92)); p.slab(x-7, 53, x+7, 57, 16, (96, 108, 132), spec=.5); p.paint(p.rect(x-5.5, 55.4, x+5.5, 58), (255, 206, 120), h=17, glow=(255, 200, 112)); p.lamp(x, 66, 24, (255, 170, 84), 54, .46)
def slime(p, g):
    """what they grew has got out: dark, warm threads over the ice"""
    n = p.noise(34, 3, seed=61)+np.clip((p.y-70)/34, 0, 1)*.16; f = np.clip(1-np.abs(p.noise(17, 3, seed=62)-.5)*8, 0, 1); m = (f+np.clip((n-.6)*12, 0, 1) > .4) & (n > .5) & (p.H < 12) & (p.y > 47); k = p.noise(9, 2, seed=63); p.H = np.where(m, p.H+1.5+k*4+f*2, p.H); p.RGB = np.where(m[..., None], A((128, 40, 46))/255*(.45+.6*k+.5*f)[..., None], p.RGB); p.S[m] = .3
    for i in range(7):
        x = 20+i*37; c = int(x//8) % 32
        if g[13, c] in (1, 4) and g[12, c] == 0 and hashy(i, 3) < .7: s = 4+hashy(i, 5)*2.6; p.blob(x, 104-s*.7, s, s, (196, 84, 84), .8, base=9, glow=(84, 24, 20)); p.lamp(x, 96, 20, (255, 110, 80), 30, .8)
def paint(p, g, deco):
    wall(p)
    for x in deco.get('lamp', []):                                 # where a lamp hangs the ice looks like old amber
        d = np.hypot(p.dx(x), (p.y-68)*.9); k = np.exp(-(d/27)**2.)[..., None]*(p.H < 12)[..., None]; v = p.RGB.mean(-1, keepdims=True)/.18; p.RGB += (A((92, 54, 36))/255*v-p.RGB)*np.clip(k*1.5, 0, 1)
    for x, y in deco.get('beast', []): beast(p, x, y)
    if 'slime' in deco: slime(p, g)
    for x, k in deco.get('big', []): big(p, x, k)
    for a in deco.get('tank', []): tank(p, *a)
    for x, r in deco.get('ice', []):                               # broken off, and lying about
        for i in (-1, 1, 0): X = x+i*r*.8; h = r*(1.9 if i == 0 else 1.1); u = p.dx(X+i*1.5); m = (np.abs(u) < r*.55*np.clip((p.y-104+h)/h*1.5, 0, 1)) & (p.y < 105); p.H = np.where(m, 11+(u < i*1.) * 2-np.abs(u)*.3, p.H); p.paint(m, (108, 176, 220), spec=.9); p.paint(m & (u > 0), (196, 232, 250))
    ground(p, g); water(p, g)
    for x in deco.get('lamp', []): lamp(p, x)
    p.sun((-.25, -.8, .6), (150, 200, 250), .46); p.sun((.7, -.1, .6), (60, 100, 190), .2); p.amb = A((.19, .25, .37))
