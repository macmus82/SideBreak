"""Blood on the ground. Every place of a stage has its own tile, so a drop can be painted into it for good; what it needs is red. A cell that
is hit changes to one palette of four, the same for the whole stage: a dark and a middle colour of the ground, blood, and something pale (bone,
skin, a glint). Here: that palette for each stage and light, and which of its colours takes the place of which old one."""
import os
import numpy as np
import plans, quant
from pack import GEN
RED = np.array((178, 14, 12))/255; PALE = np.array((236, 196, 164))/255


def surface(s, q):
    """cells where blood comes down: the top of what one can stand on, and what is right above and below; how often they count"""
    w = 20 if s.up else 32; nb = sum(b[0] for b in s.bands); out = []
    for k, ((txt, _), (ix, own)) in enumerate(zip(s.segs, q)):
        g, _ = plans.grid(txt, s.up, (s.theme, k)); so = np.isin(g, (1, 2, 4)); W = np.zeros(g.shape); top = so.copy(); top[1:] &= ~so[:-1]; W[top] = 3
        up = np.zeros_like(top); up[:-1] = top[1:]; W[up & ~so] += 2; dn = np.zeros_like(top); dn[1:] = top[:-1]; W[dn & so] += 1; W[:nb] = 0; out.append(W.reshape(-1))
    return out
def fit(PAL, N):
    """PAL: the old palettes; N: how often each of their colours lies where blood falls. -> 4 colours (dark, middle, blood, pale), for each old
    palette the new place of its four, and how far that is from what was there"""
    P = PAL.reshape(-1, 3); w = np.asarray(N, float).reshape(-1); L = P@quant.W; best = None
    for i in np.where(w > 0)[0]:                            # the two that serve all the ground there is; pale takes the lightest points
        for j in np.where(w > 0)[0]:
            if L[i, 0] >= L[j, 0] or L[j, 0]-L[i, 0] < .10: continue
            d = np.minimum(((L-L[i])**2).sum(1), ((L-L[j])**2).sum(1)); d = np.minimum(d, ((L-PALE@quant.W)**2).sum(1)*1.6); e = (d*w).sum()
            if best is None or e < best[0]: best = (e, i, j)
    _, i, j = best; Q = np.array([P[i], P[j], RED, PALE]); K = Q@quant.W; d = ((L[:, None]-K[None])**2).sum(-1); d[:, 2] = 9; e = d.min(1); d[:, 3] *= 1.6; M = np.zeros((8, 4), int); M[:len(PAL)] = d.argmin(1).reshape(-1, 4); return Q, M, e.reshape(-1, 4)
def drawn(PAL, Q, M, cells):
    """nearest colours alone turn bark or rock into one flat patch. So for each palette: of all the ways that keep dark dark and light light, the one
    that stays close and still leaves the drawing in the cells. cells: for each palette, its cells (n, 64)"""
    from itertools import product
    L = PAL@quant.W; K = Q@quant.W; M = M.copy(); E = np.zeros((len(PAL), 4))
    for p in range(len(PAL)):
        a = cells[p]; o = np.argsort(L[p, :, 0]); best = None
        if not len(a): continue
        a = a[::max(1, len(a)//400)]; x = L[p, a, 0].std(1); n = np.bincount(a.reshape(-1), minlength=4)/a.size
        for c in product((0, 1, 3), repeat=4):
            m = np.zeros(4, int); m[o] = c
            if any(c[i] > c[i+1] for i in range(3)): continue
            d = ((L[p]-K[m])**2).sum(1)*np.where(m == 3, 1.6, 1); y = K[m[a], 0].std(1); flat = ((y < .02) & (x > .035)).mean(); k = (d*n).sum()+.030*flat+.006*abs(np.log(max(y.mean(), 1e-3)/max(x.mean(), 1e-3)))
            if best is None or k < best[0]: best = (k, m, d)
        M[p], E[p] = best[1], best[2]
    return M, E
def palette(s, PAL, q):
    """a stage"""
    N = np.zeros((len(PAL), 4)); A = N.copy()
    for (ix, own), W in zip(q, surface(s, q)):
        n = np.stack([(ix == c).sum(1) for c in range(4)], 1)
        for p in range(len(PAL)): N[p] += (n*W[:, None])[own == p].sum(0); A[p] += n[own == p].sum(0)
    Q, M, _ = fit(PAL, N/N.sum()+(0 if s.auto else .8)*A/A.sum()); M, e = drawn(PAL, Q, M, [np.concatenate([ix[own == p] for ix, own in q]) for p in range(len(PAL))]); return Q, M, good(e, A)*(3 if s.auto else 1)      # 3: behind the train there is only air
def room(PAL, ia, oa):
    """a giant's arena: its floor, rows 13 and 14"""
    N = np.zeros((len(PAL), 4))
    for k, w in ((13, 3), (14, 1)):
        for c in range(k*20, k*20+20): N[oa[c]] += np.bincount(ia[c], minlength=4)*w
    Q, M, _ = fit(PAL, N); a = [i for i in range(260, 300)]; M, _ = drawn(PAL, Q, M, [np.array([ia[c] for c in a if oa[c] == p]).reshape(-1, 64) for p in range(len(PAL))]); return Q, M, np.ones(8, int)
def good(e, A): """palettes whose cells look the same in the new colours: only those get blood on a wall"""; v = (e*A).sum(1)/np.maximum(A.sum(1), 1); return np.array([int(x < BAR) for x in v]+[0]*(8-len(v)))
BAR = .0165
def table(PAL, Q, M, G, states):
    """what the console wants: five states of the light with 8 palettes each, the last one ours; then for each palette how the two bits of a point
    become the new ones, written as a*lo*hi + b*lo + c*hi + d (without carry), first the low bit, then the high one; then which are good"""
    o = states(np.concatenate([PAL, Q[None]])) if len(PAL) == 7 else None; assert len(o) == 320
    for m in M:
        for b in (0, 1): f = [int(v) >> b & 1 for v in m]; o += bytes(255*(v & 1) for v in (f[0]+f[1]+f[2]+f[3], f[0]+f[1], f[0]+f[2], f[0]))
    return o+bytes(int(v) for v in G)


# ---------------------------------------------------------------- what flies: eight pieces of 8x16 that take the place of the sparks T_GORE0 to T_BIT1 when there is gore
DROP = ['.11.', '1111', '1111', '.11.']; THIN = ['.1', '11', '11', '11', '11', '11', '11', '1.', '1.']      # a piece of a stream
HEAD = ['.11111..', '1222221.', '12222221', '12233331', '11333131', '.1333331', '.133331.', '..1331..']
ARM = ['......33', '.....333', '....1331', '...1221.', '..1221..', '.12221..', '12221...', '1331....']
LEG = ['1331....', '12221...', '122221..', '.12221..', '..1221..', '..1221..', '..122111', '..111111']
CHUNK = ['..111...', '.113311.', '11313111', '13111331', '11331311', '.1131111', '..11311.', '...11...']
SPLASH = ['...1...1', '.1...1..', '..11..11', '1..11111', '..111113', '.1111133', '..111113', '1..11111', '..11..11', '.1...1..', '...1...1']      # half of it
SPRAY = ['......3.', '...3....', '.2....2.', '...2.3.2', '.....2..', '..3..2..', '......1.', '...2.1..', '..1..1..']
def px(rows, w=8, h=16):
    o = np.zeros((h, w), np.uint8); y0 = (h-len(rows))//2; x0 = (w-max(map(len, rows)))//2
    for j, r in enumerate(rows):
        for i, c in enumerate(r): o[y0+j, x0+i] = int(c) if c in '123' else 0
    return o
PIECES = [('DROP', DROP), ('THIN', THIN), ('HEAD', HEAD), ('ARM', ARM), ('LEG', LEG), ('CHUNK', CHUNK), ('SPLASH', SPLASH), ('SPRAY', SPRAY)]

# ---------------------------------------------------------------- what is painted. Masks of one cell, eight bytes each, a point: blood
def bits(m): return bytes(int(sum(int(v) << (7-i) for i, v in enumerate(r))) for r in m)
def disc(x, y, r): yy, xx = np.mgrid[0:8, 0:8]; return (xx+.5-x)**2+(yy+.5-y)**2 < r*r
def dots():
    """a small and a bigger drop at each of 4 x 4 places"""
    return b''.join(bits(disc(1.4+i*1.75, 1.4+j*1.75, r)) for r in (1.15, 1.75) for j in range(4) for i in range(4))
def splats():
    """what a wall gets, 16x16: 0-2 thrown to the right, 3-5 to the left, 6-8 straight at it, 9-11 only specks. Nothing of it touches the edge, so it never looks cut"""
    o = []; yy, xx = np.mgrid[0:16, 0:16]; D = lambda x, y, r: (xx+.5-x)**2+(yy+.5-y)**2 < r*r
    for k in range(12):
        g = np.random.default_rng(40+k % 3+(0 if k < 6 else k)); m = np.zeros((16, 16), bool)
        if k < 6:                                           # thick where it hit first, thinner and further apart the further it flew
            for _ in range(4): m |= D(4.2+g.normal()*.9, 8+g.normal()*1.3, g.uniform(1.2, 2.1))
            for a in np.linspace(-.74, .74, 8)+g.normal(size=8)*.05:
                n = g.uniform(4, 10.4)
                for u in np.arange(0, n, .5): m |= D(4+np.cos(a)*u, 8+np.sin(a)*u, max(.5, 1.05*(1-u/n)))
                m |= D(4.2+np.cos(a)*(n+.6), 8+np.sin(a)*(n+.6), g.uniform(.6, 1.1))
        elif k < 9:
            for _ in range(6): m |= D(8+g.normal()*1.5, 7.4+g.normal()*1.3, g.uniform(1.4, 2.6))
            for a in np.arange(9)*.698+g.uniform(0, 1): n = g.uniform(3.6, 6.4); m |= D(8+np.cos(a)*n, 7.6+np.sin(a)*n, g.uniform(.6, 1.3)); m |= D(8+np.cos(a)*n*.6, 7.6+np.sin(a)*n*.6, .8)
        else:
            for _ in range(9): m |= D(8+g.normal()*3.2, 8+g.normal()*3, g.uniform(.55, 1.2))
        m[[0, 15]] = 0; m[:, [0, 15]] = 0; o.append(m[:, ::-1] if 2 < k < 6 else m)
    return o
def shifted(m):
    """at each of four places across, three cells wide, with eight empty rows above and below: a cell of the screen is always eight bytes in a row"""
    o = b''
    for s in range(4): w = np.zeros((32, 24), bool); w[8:24, s*2:s*2+16] = m; o += b''.join(bits(w[:, c*8:c*8+8]) for c in range(3))
    return o
def tops():
    """where a drop comes down on the ground: by the place in the cell; now and then it runs a little"""
    g = np.random.default_rng(5); o = b''
    for k in range(16):
        m = np.zeros((8, 8), bool); x = k & 7; w = 2+(k > 7); m[0, max(0, x-w+1):x+w] = 1; m[1, max(0, x-w+2):x+w-1] = 1
        if k % 3 == 0: m[:int(g.integers(3, 7)), min(7, x+int(g.integers(-1, 2))) if x else 0] = 1
        o += bits(m)
    return o

# ---------------------------------------------------------------- what stays where it fell: pictures in the four colours of the palette above (dark, middle, blood, pale) and what of the cell they cover
def lying(k, v, flip):
    """a soldier on his back, four cells wide. v: 0 whole, 1 no head, 2 no arm, 3 only the upper half, 4 only the legs, 5 neither head nor arms"""
    import math, hive as A
    from rt import shoot, pixels
    fn, *_, sc, yaw = A.KINDS[k]; P = fn(v, 'lie').arr(); sc *= .92 if k == 'heavy' else 1.02; P[:, [1, 3, 4, 5, 6, 7, 8, 9, 10]] *= sc
    pr, o = shoot(P, 32, 16, 17, 15.4, yaw=270, ss=5, pitch=math.radians(4), light=A.LIGHT_); a = pixels(pr, o, A.MATS, P, 32, 16, 5, cover=.40, edge=3.)[8:]
    g = np.random.default_rng(v*7+len(k)); m = a > 0; b = np.array([0, 0, 1, 3])[a]
    xs = np.where(m.any(0))[0]; w = {0: (xs[0]+xs[-1])//2-2, 1: xs[0], 2: xs[0]+7, 3: xs[-1], 4: xs[0], 5: xs[0]+1}[v]      # where he is open
    yy, xx = np.mgrid[0:8, 0:32]; d = np.abs(xx-w)*(1. if v else .8)+g.uniform(0, 3, a.shape); b[(d < (6.6 if v == 5 else 5.2 if v else 4.6)) & m] = 2; b[(g.random(a.shape) < .16) & m] = 2
    if v in (1, 3, 4, 5): b[(np.abs(xx-w) < 1.2) & (yy > 3) & (yy < 6) & m] = 3
    if flip: b = b[:, ::-1]; m = m[:, ::-1]
    return b, m
def rest(rows):
    """a piece that lies there: always on the bottom of the cell"""
    a = px(rows, 8, len(rows)); a = a[a.any(1)]; o = np.zeros((8, 8), np.uint8); a = a[-8:]; o[8-len(a):] = a; m = o > 0; b = np.array([0, 0, 1, 3])[o]; return b, m
def cell(b, m): b = np.where(m, b, 0); p = b & 1; q = b >> 1; return b''.join(bytes((int(sum(int(v) << (7-i) for i, v in enumerate(r))) for r in (p[y:y+1][0], q[y:y+1][0], m[y:y+1][0]))) for y in range(8))      # low, high, covered: 24 bytes
def lie_(a): return lying(*a)
def turn(rows): return [''.join(c) for c in zip(*[r.ljust(8, '.') for r in rows[::-1]])]
def stay():
    """pieces: head, arm, leg, lump, ribs, guts, each in two ways"""
    red = lambda b, m, p: (np.where(m & (np.random.default_rng(p).random((8, 8)) < .34), 2, b), m); o = b''
    lump = lambda r: tuple(np.where(x == 0, 2, x) if i == 0 else x for i, x in enumerate(rest(r)))
    from fxsheet import RIBS, GUTS
    for i, r in enumerate((HEAD, ARM, turn(LEG), CHUNK, RIBS, GUTS)):
        for f in (0, 1): b, m = lump(r) if i > 2 else rest(r); b, m = red(b, m, i*2+f); o += cell(b[:, ::-1], m[:, ::-1]) if f else cell(b, m)
    return o
def build(pk):
    from concurrent.futures import ProcessPoolExecutor
    import spr, troops
    pk.add('GOREFX', b''.join(spr.tiles816(px(r)) for _, r in PIECES))
    for i, (n, _) in enumerate(PIECES): pk.define('T_'+n, f'(T_GORE0+{i*2})')
    K = list(troops.WEAR); J = [(k, v, f) for k in K for v in range(6) for f in (0, 1)]; u8 = lambda n, v: f'static const u8 {n}[{len(v)}] = {{'+','.join(map(str, v))+'};\n'; import hive
    A_ = [a for _, a in troops.GORY]; gp = [0]+[len(troops.POSES[k])-len(troops.GORY) if k in K else 0 for k in hive.KINDS]; ly = [0]+[K.index(k) if k in K else 0 for k in hive.KINDS]
    open(os.path.join(GEN, 'gore_tab.h'), 'w').write('/* 32 drops, 16 landings, 8 bytes each; for each kind whose body it leaves */\n'+u8('mask_', dots()+tops())+u8('ly_', ly)); open(os.path.join(GEN, 'gore_kinds.h'), 'w').write('/* for each kind its first picture without something, 0: it has none */\n'+u8('gp_', gp))
    for n in dict.fromkeys(A_): pk.define('P_'+n.upper(), A_.index(n))      # the pictures at the end of tools/troops.py, counted from gp_
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(lie_, J))
    pk.add('SPLAT', b''.join(map(shifted, splats()))); pk.add('STAY', stay()); pk.add('LYING', b''.join(cell(b[:, x:x+8], m[:, x:x+8]) for b, m in R for x in range(0, 32, 8))); pk.head.append('/* lying: for each of the soldiers '+', '.join(K)+': six ways, each looking left and right, four cells of 24 bytes */')


if __name__ == '__main__':                                 # gore.py picture.png: a try on every stage
    import sys, gen_level
    from PIL import Image
    rows = []; g = np.random.default_rng(3)
    for i, s in enumerate(plans.STAGES):
        PAL, q, _ = gen_level.one(i); Q, M, G = palette(s, PAL, q); w = 20 if s.up else 32; nb = sum(b[0] for b in s.bands); k = 1 if len(s.segs) > 1 else 0; ix, own = q[k]; ix = ix.copy(); h = len(ix)//w
        A = quant.join(np.take_along_axis(PAL[own], ix[..., None], 1), w); gr, _ = plans.grid(s.segs[k][0], s.up, (s.theme, k)); so = np.isin(gr, (1, 2, 4)); red = np.zeros((h*8, w*8), bool)
        for x in range(w*8):
            for r in range(max(nb, 1), h):
                if so[r, x//8] and not so[r-1, x//8] and np.sin(x/17+r) > .1:
                    n = int(2+2*np.sin(x/9)**2+(g.random() < .16)*g.integers(3, 14)); red[r*8:r*8+n, x] = 1
        for _ in range(26):
            x, y = g.integers(10, w*8-10), g.integers(nb*8+8, h*8-24); yy, xx = np.ogrid[:h*8, :w*8]
            for _ in range(14): a, b, z = x+g.normal()*9, y+g.normal()*6, g.uniform(.6, 2.2); red |= (xx-a)**2+(yy-b)**2 < z*z
        red[:nb*8] = 0; T = red.reshape(h, 8, w, 8).swapaxes(1, 2).reshape(-1, 64); T[((G[own] == 0) | ((G[own] == 3) & ~so.reshape(-1))) & (surface(s, q)[k] < 1)] = 0; hit = T.any(1); n = np.where(hit[:, None], np.take_along_axis(M[own], ix, 1), ix); n = np.where(T, 2, n); own2 = np.where(hit, len(PAL), own); P2 = np.concatenate([PAL, Q[None]])
        B = quant.join(np.take_along_axis(P2[own2], n[..., None], 1), w); d = np.linalg.norm((Q[2]-Q[:2])@quant.W, axis=1); print(s.name, 'red against dark and middle:', d.round(2), (Q*255).astype(int).tolist(), 'walls', G.tolist())
        if s.up: A, B = A[-128:], B[-128:]; A = np.pad(A, ((0, 0), (0, 96), (0, 0))); B = np.pad(B, ((0, 0), (0, 96), (0, 0)))
        rows.append(np.hstack([A, B]))
    a = (np.clip(np.vstack(rows), 0, 1)*255).astype(np.uint8); im = Image.fromarray(a); im.resize((im.width*2, im.height*2), 0).save(sys.argv[1])
