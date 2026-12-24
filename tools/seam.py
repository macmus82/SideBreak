"""Palettes without patches. A tile has four colours; when two neighbours take different palettes for the same wall or the same sky, their
common edge shows as a line, and a group of such tiles as a box. Here the palette of a tile is chosen together with those of its
neighbours: what counts is not only how wrong a point is, but whether it is wrong in the same way on both sides of the edge."""
import numpy as np
from numba import njit
from quant import W, WI, BAYER, _km


BY = np.tile(BAYER, (2, 2)).ravel()
TINT = 2.                                                  # how much more the colour of an area counts than that of a point


@njit(cache=True)
def _near(T, P, dit=.5):
    """for every tile and palette: the price, and the error (three numbers) at the 28 points of the rim. Points are mixed as quant.indices()
    does it; the price is that of the points and that of the average of each quarter: an area with the wrong tint is what one sees as a patch"""
    n = len(T); k = len(P); E = np.zeros((n, k)); R = np.zeros((n, k, 4, 8, 3), np.float32); M = np.zeros((4, 3))
    for i in range(n):
        for p in range(k):
            M[:] = 0
            for q in range(64):
                b = 1e9; b2 = 1e9; c = 0; c2 = 0
                for j in range(4):
                    d = (T[i, q, 0]-P[p, j, 0])**2+(T[i, q, 1]-P[p, j, 1])**2+(T[i, q, 2]-P[p, j, 2])**2
                    if d < b: b2 = b; c2 = c; b = d; c = j
                    elif d < b2: b2 = d; c2 = j
                E[i, p] += b; y, x = q >> 3, q & 7; u = np.sqrt(b); v = np.sqrt(b2)
                if u/(u+v+1e-9)+BY[q]*dit > .5: c = c2
                for z in range(3):
                    e = P[p, c, z]-T[i, q, z]; M[(y >> 2)*2+(x >> 2), z] += e
                    if y == 0: R[i, p, 0, x, z] = e
                    if y == 7: R[i, p, 1, x, z] = e
                    if x == 0: R[i, p, 2, y, z] = e
                    if x == 7: R[i, p, 3, y, z] = e
            E[i, p] += TINT*(M**2).sum()/16
    return E, R
@njit(cache=True)
def _one(T, P, E, wt, C, f, pin=0, dit=.5):
    """the best exchange of a single colour: P (k x 4) holds numbers of colours in C; the first f palettes stay, and in each the first `pin` colours. Changes P until nothing helps"""
    n, k, m = len(T), len(P), len(C); D = np.zeros((n, 64, m), np.float32); M = np.zeros((4, 3)); O = np.zeros(n)
    for i in range(n):
        for q in range(64):
            for c in range(m): D[i, q, c] = (T[i, q, 0]-C[c, 0])**2+(T[i, q, 1]-C[c, 1])**2+(T[i, q, 2]-C[c, 2])**2
    S = np.zeros(4, np.int64); N = np.zeros(n)
    for rnd in range(12):
        ch = 0
        for p in range(f, k):
            for j in range(pin, 4):
                for i in range(n):                         # without this palette
                    b = 1e9
                    for r in range(k):
                        if r != p and E[i, r] < b: b = E[i, r]
                    O[i] = b
                bc = -1; bs = 0.
                for i in range(n): bs += min(O[i], E[i, p])*wt[i]
                bs -= 1e-9; Bn = np.zeros(n)
                for c in range(m):
                    if c == P[p, 0] or c == P[p, 1] or c == P[p, 2] or c == P[p, 3]: continue
                    for z in range(4): S[z] = P[p, z]
                    S[j] = c; s = 0.
                    for i in range(n):
                        lim = O[i]; e = 0.; M[:] = 0
                        for q in range(64):
                            b = 1e9; b2 = 1e9; g = 0; g2 = 0
                            for z in range(4):
                                d = D[i, q, S[z]]
                                if d < b: b2 = b; g2 = g; b = d; g = S[z]
                                elif d < b2: b2 = d; g2 = S[z]
                            e += b
                            if e >= lim: break
                            u = np.sqrt(b); v = np.sqrt(b2)
                            if u/(u+v+1e-9)+BY[q]*dit > .5: g = g2
                            h = (q >> 5)*2+((q >> 2) & 1)
                            for z in range(3): M[h, z] += C[g, z]-T[i, q, z]
                        if e < lim: e += TINT*(M**2).sum()/16
                        else: e = 1e9
                        N[i] = e; s += min(e, lim)*wt[i]
                        if s >= bs: break
                    if s < bs: bs = s; bc = c; Bn[:] = N
                if bc >= 0: P[p, j] = bc; E[:, p] = Bn; ch += 1
        if ch == 0: break
    return P
@njit(cache=True)
def _seam(a, b, S):
    """how much an edge shows: the error's jump, smoothed over three points so that dithering doesn't count"""
    s = 0.
    for x in range(8):
        for z in range(3):
            v = 0.; n = 0
            for u in range(max(0, x-1), min(8, x+2)): v += a[u, z]-b[u, z]; n += 1
            s += (v/n)**2
    return s*S
@njit(cache=True)
def _relax(E, R, own, NB, V, rounds, held):
    """NB: for each tile the numbers of its upper, lower, left and right neighbour (-1: none)"""
    n, k = E.shape; opp = (1, 0, 3, 2)
    for r in range(rounds):
        ch = 0
        for m in range(n):
            i = m if r % 2 == 0 else n-1-m; best = 1e18; bp = own[i]
            if held[i]: continue
            for p in range(k):
                c = E[i, p]
                for s in range(4):
                    j = NB[i, s]
                    if j >= 0: c += _seam(R[i, p, s], R[j, own[j], opp[s]], (V[i]+V[j])*.5)
                    if c >= best: break
                if c < best: best = c; bp = p
            if bp != own[i]: own[i] = bp; ch += 1
        if ch == 0: break
    return own


def grid(h, w, first=0, wrap=False):
    """who lies next to whom in a picture of h x w tiles whose first tile has the number `first`"""
    n = np.arange(h*w).reshape(h, w); o = np.full((h*w, 4), -1)
    o[n[1:].ravel(), 0] = n[:-1].ravel(); o[n[:-1].ravel(), 1] = n[1:].ravel(); o[n[:, 1:].ravel(), 2] = n[:, :-1].ravel(); o[n[:, :-1].ravel(), 3] = n[:, 1:].ravel()
    if wrap: o[n[:, 0], 2] = n[:, -1]; o[n[:, -1], 3] = n[:, 0]
    return np.where(o >= 0, o+first, -1)
def calm(T):
    """an edge shows most where nothing else is going on: 1 on a rough wall, up to 9 in a plain sky"""
    return np.clip(.10/(.012+(T@W).std(1).sum(-1)), 1, 9)
def choose(T, PAL, NB, lam=3., rounds=30, own=None, dit=.5, held=None):
    """held: tiles whose palette (in own) must stay"""
    E, R = _near(T@W, PAL@W, dit); lam = np.broadcast_to(np.asarray(lam, float), len(T)).copy(); own = E.argmin(1) if own is None else own.copy(); return _relax(E, R, own.astype(np.int64), NB, lam, rounds, np.zeros(len(T), np.bool_) if held is None else held)
def price(T, PAL, own, NB):
    """(how wrong the points are, how much the edges show), both per tile"""
    E, R = _near(T@W, PAL@W); n = len(T); s = sum(_seam(R[i, own[i], 3], R[NB[i, 3], own[NB[i, 3]], 2], 1.) for i in range(n) if NB[i, 3] >= 0)+sum(_seam(R[i, own[i], 1], R[NB[i, 1], own[NB[i, 1]], 0], 1.) for i in range(n) if NB[i, 1] >= 0)
    return E[np.arange(n), own].sum()/n, s/n
def merge(PAL, near, fixed=0):
    """colours of different palettes that are almost the same become the same"""
    k = len(PAL); C = (PAL@W).reshape(-1, 3); g = np.arange(len(C))
    D = np.sqrt(((C[:, None]-C[None])**2).sum(-1)); D[np.arange(len(C))[:, None]//4 == np.arange(len(C))[None]//4] = 9
    while True:
        i, j = np.unravel_index(D.argmin(), D.shape)
        if D[i, j] > near: break
        a, b = g[i], g[j]; A = np.where(g == a)[0]; B = np.where(g == b)[0]
        if a == b or set(A//4) & set(B//4) or (min(A) < fixed*4 and min(B) < fixed*4): D[i, j] = D[j, i] = 9; continue
        g[B] = a; M = np.concatenate([A, B]); f = M[M < fixed*4]; C[M] = C[f[0]] if len(f) else C[M].mean(0)
        for m in M: D[m] = D[:, m] = np.sqrt(((C-C[m])**2).sum(-1))
        for m in M:
            D[m, np.concatenate([M, np.arange(m//4*4, m//4*4+4)])] = 9; D[np.concatenate([M, np.arange(m//4*4, m//4*4+4)]), m] = 9
    return np.round(np.clip(C@WI, 0, 1)*31).reshape(k, 4, 3)/31
def refit(T, PAL, own, wt, fixed=0):
    """each colour moves to the middle of the points that take it"""
    X = T@W; P = PAL@W
    for p in range(fixed, len(P)):
        m = own == p
        if not m.any(): continue
        x = X[m].reshape(-1, 3); q = np.repeat(wt[m], 64); a = ((x[:, None]-P[p][None])**2).sum(-1).argmin(1)
        for j in range(4):
            if (a == j).any(): P[p, j] = np.average(x[a == j], 0, q[a == j])
    return np.clip(P@WI, 0, 1)
def solve(T, PAL, NB, wt=None, lam=3., near=.02, rounds=8, fixed=0):
    """palettes to begin with -> palettes and the palette of each tile. The first `fixed` stay as they are"""
    wt = np.ones(len(T)) if wt is None else wt; own = None; v = calm(T); lam = lam*v; wt = wt*np.sqrt(v)
    for r in range(rounds): own = choose(T, PAL, NB, lam*min(1, (r+1)/3), 8, own); PAL = refit(T, PAL, own, wt, fixed); PAL = merge(PAL, near*(r+1)/rounds, fixed)
    for p in range(len(PAL)): PAL[p] = PAL[p][np.argsort(PAL[p]@W[:, 0], kind='stable')]
    return PAL, choose(T, PAL, NB, lam, 30)
def cost(T, PAL, own, NB, lam=3., dit=.5):
    """what solve() makes as small as it can"""
    v = calm(T); E, R = _near(T@W, PAL@W, dit); return ((E[np.arange(len(T)), own]*np.sqrt(v)).sum()+lam*_edges(R, own.astype(np.int64), NB, v))/len(T)
@njit(cache=True)
def _edges(R, own, NB, v):
    s = 0.
    for i in range(len(own)):
        for a, b in ((3, 2), (1, 0)):
            j = NB[i, a]
            if j >= 0: s += _seam(R[i, own[i], a], R[j, own[j], b], (v[i]+v[j])*.5)
    return s
def best(T, k, NB, wt=None, lam=3., near=.02, seeds=6, first=None, sample=2600):
    """k palettes (after those in `first`, which are given) from several beginnings"""
    import quant
    o = None; v = np.sqrt(calm(T))*(1 if wt is None else wt); f = 0 if first is None else len(first)
    for sd in range(seeds):
        r = np.random.default_rng(sd); ps = r.choice(len(T), min(sample, len(T)), False, v/v.sum()) if len(T) > sample else np.arange(len(T)); P, _ = quant.palettes(T[ps], k, sd, 9)
        if f: P = np.concatenate([first, P])
        P, own = solve(T, P, NB, wt, lam, near, fixed=f); c = cost(T, P, own, NB, lam)
        if o is None or c < o[0]: o = (c, P, own)
    return o[1], o[2]
def _refit(X, C, P, own, w, f, g):
    """each colour of the set moves to the middle of the points that take it, in whatever palette. The first f palettes stay, and the first g colours"""
    a = np.zeros((len(C), 3)); b = np.zeros(len(C))
    for p in range(f, len(P)):
        q = own == p
        if q.any(): y = X[q].reshape(-1, 3); c = P[p][((y[:, None]-C[P[p]][None])**2).sum(-1).argmin(1)]; z = np.repeat(w[q], 64); np.add.at(a, c, y*z[:, None]); np.add.at(b, c, z)
    u = b > 0; u[:g] = False; C = C.copy(); C[u] = a[u]/b[u, None]; return np.round(np.clip(C@WI, 0, 1)*31)/31@W, b
def master(T, k, NB, m=12, first=None, wt=None, lam=3., seeds=(0, 1, 2), sample=900, rounds=5, start=None, pin=None, dit=.5):
    """k palettes (after those in `first`) whose colours all come from one small set of m: neighbours with different palettes still have
    colours in common, and what they share looks the same in both. start: palettes to begin with; then the set is made of theirs and m more.
    pin: a colour that every palette has as its first"""
    X = T@W; v = calm(T); w = (np.ones(len(T)) if wt is None else wt)*np.sqrt(v); f = 0 if first is None else len(first); o = None; F = (first@W).reshape(-1, 3) if f else np.zeros((0, 3)); h = 0
    if pin is not None: F = np.concatenate([F, np.array(pin)[None]@W]); h = 1
    g = len(F)
    for sd in seeds:
        r = np.random.default_rng(sd); ps = r.choice(len(T), min(sample, len(T)), False, w/w.sum()) if len(T) > sample else np.arange(len(T)); x = X[ps]; ws = np.ones(len(ps)) if len(T) > sample else w; Y = x.reshape(-1, 3)[r.choice(len(ps)*64, 6000)]; own = None
        if start is None: C = np.concatenate([F, _km(Y, m, sd)]); P = np.concatenate([np.arange(f*4).reshape(f, 4), np.array([r.choice(len(C), 4, False) for _ in range(k)])])
        else:
            q = start[f:].reshape(-1, 3); u, P = np.unique(np.round(q*31), axis=0, return_inverse=True); C = np.concatenate([F, u/31@W, _km(Y, m, sd)]); P = np.concatenate([np.arange(f*4), P.reshape(-1)+g]).reshape(-1, 4)
        P = P.astype(np.int64)
        if h: P[f:, 0] = f*4
        for it in range(rounds):
            P = _one(x, P, _near(x, C[P], dit)[0], ws, C, f, h, dit); own = choose(T, C[P]@WI, NB, lam*v*(1 if start is not None else min(1, (it+1)/3)), 8, own, dit); C, b = _refit(X, C, P, own, w, f, g)
            for c in np.where(b[g:] == 0)[0]:            # nobody wants it: something from the worst tiles
                e = _near(X, C[P])[0].min(1)*w; C[g+c] = X[r.choice(len(T), p=e/e.sum()), r.integers(64)]
            PAL = np.round(np.clip(C[P]@WI, 0, 1)*31)/31; own = choose(T, PAL, NB, lam*v, 30, own, dit); c = cost(T, PAL, own, NB, lam, dit)
            if o is None or c < o[0]: o = (c, PAL, own)
    PAL = o[1]
    for p in range(f, len(PAL)): PAL[p, h:] = PAL[p, h:][np.argsort(PAL[p, h:]@W[:, 0], kind='stable')]
    return PAL, o[2], o[0]
