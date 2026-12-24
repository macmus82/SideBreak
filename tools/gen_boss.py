"""The giants' arenas and films -> cartridge. Each giant is a module b1.py .. b7.py:
  NAME       'GATEKEEPER'
  W, H       size of its picture in cells of 8 pixels
  ROAM       True: it goes about in front of plain darkness (colour BG) between a ceiling (rows 0-1) and a floor (rows 13-15); False: it is part of the painting
  AT         (column, row) of its picture's corner in the arena (for one that goes about: where it stands)
  BG         (r, g, b) 0-255: the darkness (only ROAM)
  FILM       [(name, {arguments}), ...] in the order of the game; frames of one name follow each other
  frame(i)   -> (picture H*8 x W*8 x 3, 0..1; mask, True where the giant is; parts [(x, y, half width, half height), ...] places to hit)
  arena()    -> picture 128 x 160 x 3, 0..1 (one that goes about: rows 2-12 don't matter, they become BG)
  PLAN       where one can stand, in the words of plans.py, 20 columns wide
gen_boss.py 3 picture.png [frames]   shows it as the console will."""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import plans, quant
from gen_level import colmajor, _err, pals, CM
from pack import cached, ROOT
FILMS = {n: [(w.split('*')[0], int(w.split('*')[1])) for w in t.split()] for n, t in {1: 'shut*2 open*2 fire*2 shutb*2 openb*2 fireb*2 die*3', 2: 'idle*2 walk*6 aim*1 fire*2 crouch*1 jump*1 land*1 stun*2 die*3', 3: 'idle*4 spit*2 lay*2 pounce*2 stun*2 die*3',
    4: 'idle*4 wind*1 bite*2 spit*2 stun*2 die*3', 5: 'idle*2 walk*6 wind*1 punch*2 crouch*1 jump*1 land*1 throw*2 stun*2 die*3', 6: 'idle*3 left*1 mid*1 right*1 all*2 hurt*1 die*3', 7: 'idle*4 raise*2 cast*2 swoop*2 scream*2 stun*2 die*4'}.items()}      # what src/boss.c counts on
W_ = quant.W; NPARTS = 4; JOBS = int(os.environ.get('JOBS', 5))
def mod(n): return importlib.import_module(f'b{n}')
SKIP = os.environ.get('SB_SKIP', '').split(',')
def here(): return [n for n in range(1, 8) if os.path.exists(os.path.join(ROOT, 'tools', f'b{n}.py')) and f'b{n}' not in SKIP]
def frame(n, i): f, k, p = mod(n).frame(i); return np.asarray(f, np.float32), np.asarray(k, bool), [tuple(int(round(v)) for v in q) for q in p]
def _frame(a): n, i = a; return cached(f'giant{n}', ['rt.py', 'giant.py', 'paint.py', f'b{n}.py'], frame, n, i)
def fit(T, npal, bg, seed, it=14):
    """palettes for tiles; with bg their first colour is fixed"""
    r = np.random.default_rng(seed); X = T@W_; F = np.hstack([np.median(X, 1), X.std(1)]); C = quant._km(F, npal, seed); own = ((F[:, None]-C)**2).sum(-1).argmin(1); P = np.zeros((npal, 4, 3)); k = 0 if bg is None else 1
    for t in range(it):
        for p in range(npal):
            Y = X[own == p].reshape(-1, 3)
            if not len(Y): continue
            if len(Y) > 6000: Y = Y[r.choice(len(Y), 6000, False)]
            if t == 0: 
                if k: b = np.asarray(bg)@W_; Z = Y[((Y-b)**2).sum(-1) > .003]; P[p] = np.vstack([b, quant._km(Z if len(Z) > 50 else Y, 3, seed+p)])
                else: P[p] = quant._km(Y, 4, seed+p)
            for _ in range(2):
                a = ((Y[:, None]-P[p])**2).sum(-1).argmin(1)
                for j in range(k, 4):
                    if (a == j).any(): P[p][j] = Y[a == j].mean(0)
        E = np.stack([((X[:, :, None]-P[p])**2).sum(-1).min(-1).sum(-1) for p in range(npal)], 1); own = E.argmin(1)
    return E.min(1).sum(), np.round(np.clip(P@np.linalg.inv(W_), 0, 1)*31)/31
def make(n):
    m = mod(n); w, h = m.W, m.H; N = len(m.FILM); assert w*h <= 168, 'too many tiles'
    with ProcessPoolExecutor(JOBS) as ex:
        F = list(ex.map(_frame, [(n, i) for i in range(N)])); A = np.clip(np.asarray(m.arena(), float), 0, 1).copy(); assert A.shape == (128, 160, 3); bg = np.round(np.array(m.BG)/255*31)/31 if m.ROAM else None; r = np.random.default_rng(3)
        if m.ROAM: A[16:104] = bg
        c, q = m.AT; crop = np.broadcast_to(bg, (h*8, w*8, 3)) if m.ROAM else A[q*8:(q+h)*8, c*8:(c+w)*8]; I = [np.where(k[..., None], np.clip(f, 0, 1), crop) for f, k, _ in F]
        T = [quant.split(i) for i in I]; blank = [quant.split(np.repeat(k[..., None], 3, 2)*1.)[..., 0].max(1) < .5 if m.ROAM else np.zeros(w*h, bool) for _, k, _ in F]; TA = quant.split(A); rows = np.arange(320)//20
        if m.ROAM:
            use = (rows < 2) | (rows > 12); X = np.concatenate([t[~b] for t, b in zip(T, blank)]); X = X[r.choice(len(X), min(2400, len(X)), False)]
            PB = min(ex.map(fit, [X]*5, [4]*5, [bg]*5, range(5)), key=lambda e: e[0])[1]; PA = min(ex.map(fit, [TA[use]]*5, [3]*5, [None]*5, range(5)), key=lambda e: e[0])[1]; PAL = np.concatenate([PB, PA]); pb = range(4); pa = range(4, 7)
        else:
            X = np.concatenate(T); X = np.concatenate([X[r.choice(len(X), min(2000, len(X)), False)], TA, TA]); PAL = min(ex.map(fit, [X]*5, [7]*5, [None]*5, range(5)), key=lambda e: e[0])[1]; pb = pa = range(7)
    def q_(t, ps, dit): own = np.array(list(ps))[_err(t, PAL[list(ps)]).argmin(1)]; return quant.indices(t, PAL, own, dit), own
    ia, oa = q_(TA, pa, .4); out = []
    if m.ROAM: k = (rows > 1) & (rows < 13); ia[k] = 0; oa[k] = 0
    for t, b in zip(T, blank): ix, own = q_(t, pb, 0. if m.ROAM else .25); ix[b] = 0; own[b] = 0; out.append((ix, own, b))
    return dict(PAL=PAL, arena=(ia, oa), film=out, parts=[p for *_, p in F])
def get(n): m = mod(n); return cached(f'boss{n}', ['rt.py', 'giant.py', 'paint.py', 'quant.py', 'gen_boss.py', f'b{n}.py'], make, n)
def build(pk):
    rows = []; have = here(); done = {}
    for n in range(1, 8):
        k = 0
        for f, c in FILMS[n]: pk.define(f'B{n}_{f.upper()}', k); k += c
        q = n if n in have else 0                               # not made yet: the sketch stands in
        if q: assert [f for f, _ in mod(n).FILM] == [f for f, c in FILMS[n] for _ in range(c)], f'b{n}: the film is not what the game counts on'
        if q in done: rows.append(done[q]); continue
        m = mod(q); D = get(q); w, h = m.W, m.H; g, _ = plans.grid(m.PLAN); g = CM[g[:, :20]].astype(np.uint8); g[:13] *= not m.ROAM; ia, oa = D['arena']; pb, pa = pk.add('_bpal', pals(D['PAL'])); film = b''; WI = np.array([c if c < 20 else 19 if c < 26 else 0 for c in range(32)])
        # the place: its tiles from number 1 on, its walls, its map. For one that goes about: seven rows for the second map (ceiling, floor), else all of it but the giant's own cells
        oa = oa.reshape(16, 20); num = np.zeros((16, 20), int); use = np.zeros((16, 20), bool)
        if m.ROAM: use[:2] = use[13:] = True
        else: use[:] = True; use[m.AT[1]:m.AT[1]+h, m.AT[0]:m.AT[0]+w] = False
        num[use] = np.arange(1, use.sum()+1); ab, aa = pk.add('_barena', quant.enc(ia[use.ravel()])); sel = [1, 0, 1, 13, 14, 15, 15] if m.ROAM else range(16); two = lambda t, a: (t & 255).astype(np.uint8).tobytes()+(a | (t >> 8) << 3).astype(np.uint8).tobytes()
        cb, ca = pk.add('_bplan', g[:, WI].tobytes()+two(num[sel][:, WI], oa[sel][:, WI]))
        for (ix, own, blank), parts in zip(D['film'], D['parts']):      # places to hit; tiles; its rows of the map for either half of the video memory (and seen in a mirror)
            k = (np.cumsum(~blank)-1).reshape(h, w); bl = blank.reshape(h, w); ow = own.reshape(h, w); hd = b''
            for p in range(NPARTS): hd += bytes(max(0, min(255, v)) for v in (parts[p] if p < len(parts) else (0, 0, 0, 0)))
            hd += quant.enc(ix[~blank])
            for buf in (0, 1):
                for mir in ((0, 1) if m.ROAM else (0,)):
                    t = np.where(bl, 0, k+512-w*h*(1+buf)); a = np.where(bl, 0, ow | (0x20 if mir else 0)); a = np.where(bl & (a == 0), 0, a)
                    if mir: t = t[:, ::-1]; a = a[:, ::-1]
                    if m.ROAM: tt = np.zeros((h, 32), int); aa_ = tt.copy(); tt[:, :w] = t; aa_[:, :w] = a
                    else: R = range(m.AT[1], m.AT[1]+h); tt = num[R][:, WI]; aa_ = oa[R][:, WI].copy(); tt[:, m.AT[0]:m.AT[0]+w] = t; aa_[:, m.AT[0]:m.AT[0]+w] = a; tt[:, 20:26] = tt[:, 19:20]; aa_[:, 20:26] = aa_[:, 19:20]; tt[:, 26:] = tt[:, :1]; aa_[:, 26:] = aa_[:, :1]
                    hd += two(tt, aa_)
            b, a = pk.add('_bfilm', hd); film += bytes((b, a & 255, a >> 8, int((~blank).sum())))
        fb, fa = pk.add('_bidx', film); done[q] = f'{{{pb},(const u8*){pa},{ab},(const u8*){aa},{int(use.sum())},{cb},(const u8*){ca},{fb},(const u8*){fa},{w},{h},{m.AT[0]},{m.AT[1]},{int(m.ROAM)},{len(m.FILM)}}}'; rows.append(done[q])
    pk.head.append('typedef struct { u8 pb; const u8 *p; u8 ab; const u8 *a; u16 na; u8 cb; const u8 *c; u8 fb; const u8 *f; u8 w, h, col, row, roam, n; } giant_t;'); pk.head.append('extern const giant_t giants[7];')
    pk.tabs.append('const giant_t giants[7] = {'+',\n'.join(rows)+'};')
def show(n, path, sel=None, z=2):
    from PIL import Image
    m = mod(n); D = get(n); P = D['PAL']; w, h = m.W, m.H; j = lambda ix, own, c: quant.join(np.take_along_axis(P[own], ix[..., None], 1), c); A = j(*D['arena'], 20); L = []
    for i in (sel or range(len(m.FILM))):
        a = A.copy(); c, r = m.AT; f = j(D['film'][i][0], D['film'][i][1], w); y0, x0 = r*8, c*8; hh = min(h*8, 128-y0); a[y0:y0+hh, x0:x0+w*8] = f[:hh, :160-x0]
        if m.ROAM: a[:16] = A[:16]; a[104:] = A[104:]
        for x, y, rx, ry in D['parts'][i]:
            if rx:
                for yy in (y-ry, y+ry-1): a[np.clip(y0+yy, 0, 127), max(0, x0+x-rx):x0+x+rx:2] = (1, .3, 1)
                for xx in (x-rx, x+rx-1): a[max(0, y0+y-ry):y0+y+ry:2, np.clip(x0+xx, 0, 159)] = (1, .3, 1)
        L.append(a)
    while len(L) % 4: L.append(A*0)
    a = np.vstack([np.hstack([np.pad(x, ((2, 2), (2, 2), (0, 0))) for x in L[k:k+4]]) for k in range(0, len(L), 4)]); im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)); im.resize((im.width*z, im.height*z), 0).save(path); print(m.NAME, 'tiles in a picture, at most', max(int((~b).sum()) for *_, b in D['film']))
if __name__ == '__main__': show(int(sys.argv[1]), sys.argv[2], [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None)
