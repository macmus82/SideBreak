"""The giants' arenas and films -> cartridge. Each giant is a module b1.py .. b7.py:
  NAME       'GATEKEEPER'
  W, H       size of its picture in cells of 8 pixels
  ROAM       True: it goes about in front of plain darkness (colour BG) between a ceiling (rows 0-1) and a floor (rows 13-15); False: it is part of the painting
  AT         (column, row) of its picture's corner in the arena (for one that goes about: where it stands)
  BG         (r, g, b) 0-255: the darkness (only ROAM)
  FILM       [(name, {arguments}), ...] in the order of the game; frames of one name follow each other
  frame(i)   -> (picture H*8 x W*8 x 3, 0..1; mask, True where the giant is; parts [(x, y, half width, half height), ...] places to hit)
  arena()    -> picture 128 x 160 x 3, 0..1 (one that goes about: rows 2-12 don't matter, they become BG)
  CEIL       the ceiling runs by (src/boss.c): it repeats after so many columns
  PLAN       where one can stand, in the words of plans.py, 20 columns wide
gen_boss.py 3 picture.png [frames]   shows it as the console will."""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import gore, plans, quant, seam
from gen_level import colmajor, pals, CM
from pack import cached, ROOT
FILMS = {n: [(w.split('*')[0], int(w.split('*')[1])) for w in t.split()] for n, t in {1: 'shut*2 open*2 fire*2 shutb*2 openb*2 fireb*2 die*3', 2: 'idle*2 walk*6 aim*1 fire*2 crouch*1 jump*1 land*1 stun*2 die*3', 3: 'idle*4 spit*2 lay*2 pounce*2 stun*2 die*3',
    4: 'idle*4 wind*1 bite*2 spit*2 stun*2 die*3', 5: 'idle*2 walk*6 wind*1 punch*2 crouch*1 jump*1 land*1 throw*2 stun*2 die*3', 6: 'idle*3 left*1 mid*1 right*1 all*2 hurt*1 die*3', 7: 'idle*4 raise*2 cast*2 swoop*2 scream*2 stun*2 die*4'}.items()}      # what src/boss.c counts on
W_ = quant.W; NPARTS = 4; JOBS = int(os.environ.get('JOBS', 5))
def mod(n): return importlib.import_module(f'b{n}')
def frame(n, i): f, k, p = mod(n).frame(i); return np.asarray(f, np.float32), np.asarray(k, bool), [tuple(int(round(v)) for v in q) for q in p]
def _frame(a): n, i = a; return cached(f'giant{n}', ['rt.py', 'giant.py', 'paint.py', f'b{n}.py'], frame, n, i)
def fit(a): T, k, NB, m, sd, pin, dit = a; return seam.master(T, k, NB, m, None, None, 2., (sd,), pin=pin, dit=dit)
def among(NB, keep): b = np.full(len(NB)+1, -1); b[np.where(keep)[0]] = np.arange(keep.sum()); return b[NB[keep]]      # neighbours when only some tiles are left
def make(n):
    m = mod(n); w, h = m.W, m.H; N = len(m.FILM); assert w*h <= 168, 'too many tiles'
    with ProcessPoolExecutor(JOBS) as ex:
        F = list(ex.map(_frame, [(n, i) for i in range(N)])); A = np.clip(np.asarray(m.arena(), float), 0, 1).copy(); assert A.shape == (128, 160, 3); bg = np.round(np.array(m.BG)/255*31)/31 if m.ROAM else None; r = np.random.default_rng(3)
        if m.ROAM: A[16:104] = bg
        c, q = m.AT; crop = np.broadcast_to(bg, (h*8, w*8, 3)) if m.ROAM else A[q*8:(q+h)*8, c*8:(c+w)*8]; I = [np.where(k[..., None], np.clip(f, 0, 1), crop) for f, k, _ in F]
        T = [quant.split(i) for i in I]; blank = [quant.split(np.repeat(k[..., None], 3, 2)*1.)[..., 0].max(1) < .5 if m.ROAM else np.zeros(w*h, bool) for _, k, _ in F]; TA = quant.split(A); rows = np.arange(320)//20
        NA = seam.grid(16, 20); X = np.concatenate(T); XB = np.concatenate(blank); NX = np.concatenate([seam.grid(h, w, i*w*h) for i in range(N)]); out = []; ia = np.zeros((320, 64), int); oa = np.zeros(320, int)
        few = np.isin(np.arange(N*w*h)//(w*h), np.arange(0, N, max(1, N//8)))      # the palettes come from some of the pictures
        def many(T, k, NB, ms, pin, dit): return min(ex.map(fit, [(T, k, NB, m, sd, pin, dit) for m in ms for sd in range(3)]), key=lambda e: e[2])[0]
        if m.ROAM:
            use = (rows < 2) | (rows > 12); NA[20:40, 1] = -1; NA[260:280, 0] = -1; q = few & ~XB; PB = many(X[q], 4, among(NX, q), (7, 9, 11), bg, 0.); PA = many(TA[use], 3, among(NA, use), (6, 8, 10), None, .4); PAL = np.concatenate([PB, PA])
            oa[use] = seam.choose(TA[use], PA, among(NA, use), 2*seam.calm(TA[use]), dit=.4)+4; ia[use] = quant.indices(TA[use], PAL, oa[use], .4); q = ~XB; own = np.zeros(len(X), int); ix = np.zeros((len(X), 64), int); own[q] = seam.choose(X[q], PB, among(NX, q), 2*seam.calm(X[q]), dit=0.); ix[q] = quant.indices(X[q], PAL, own[q])
        else:
            nx = among(NX, few); Z = np.concatenate([TA, X[few]]); NZ = np.concatenate([NA, nx+320*(nx >= 0)]); PAL = many(Z, 7, NZ, (12, 15, 18), None, .4)
            oa = seam.choose(TA, PAL, NA, 2*seam.calm(TA), dit=.4); ia = quant.indices(TA, PAL, oa, .4); cell = (np.arange(w*h)//w+q)*20+np.arange(w*h) % w+c; same = np.abs(X-np.tile(TA[cell], (N, 1, 1))).max((1, 2)) < .004      # where the giant isn't, nothing may change from picture to picture
            own = seam.choose(X, PAL, NX, 2*seam.calm(X), own=np.tile(oa[cell], N).astype(np.int64), dit=.4, held=same); ix = quant.indices(X, PAL, own, .4)
        for i in range(N): k = slice(i*w*h, (i+1)*w*h); out.append((ix[k], own[k], blank[i]))
    return dict(PAL=PAL, arena=(ia, oa), film=out, parts=[p for *_, p in F])
def get(n): m = mod(n); return cached(f'boss{n}', ['rt.py', 'giant.py', 'paint.py', 'quant.py', 'seam.py', 'gen_boss.py', f'b{n}.py'], make, n)
def lights(PAL, roam):
    """the five states of the light. When one that goes about is hit, only the giant lights up, not the darkness around it"""
    b = bytearray(pals(PAL))
    if roam:
        for p in range(4): b[64+p*8:66+p*8] = b[p*8:p*8+2]
    return bytes(b)
def build(pk):
    rows = []
    for n in range(1, 8):
        k = 0
        for f, c in FILMS[n]: pk.define(f'B{n}_{f.upper()}', k); k += c
        assert [f for f, _ in mod(n).FILM] == [f for f, c in FILMS[n] for _ in range(c)], f'b{n}: the film is not what the game counts on'
        m = mod(n); D = get(n); w, h = m.W, m.H; g, _ = plans.grid(m.PLAN); g = CM[g[:, :20]].astype(np.uint8); g[:13] *= not m.ROAM; ia, oa = D['arena']; pb, pa = pk.add('_bpal', gore.table(D['PAL'], *gore.room(D['PAL'], ia, oa), lambda P: lights(P, m.ROAM))); film = b''; WI = np.array([c if c < 20 else 19 if c < 26 else 0 for c in range(32)]); WC = np.arange(32) % m.CEIL if hasattr(m, 'CEIL') else WI
        # the place: its tiles from number 1 on, its walls, its map. For one that goes about: seven rows for the second map (ceiling, floor), else all of it but the giant's own cells
        oa = oa.reshape(16, 20); num = np.zeros((16, 20), int); use = np.zeros((16, 20), bool)
        if m.ROAM: use[:2] = use[13:] = True
        else: use[:] = True; use[m.AT[1]:m.AT[1]+h, m.AT[0]:m.AT[0]+w] = False
        num[use] = np.arange(1, use.sum()+1); ab, aa = pk.add('_barena', quant.enc(ia[use.ravel()])); sel = [1, 0, 1, 13, 14, 15, 15] if m.ROAM else range(16); two = lambda t, a: (t & 255).astype(np.uint8).tobytes()+(a | (t >> 8) << 3).astype(np.uint8).tobytes()
        Z = [np.concatenate([z[sel[:3]][:, WC], z[sel[3:]][:, WI]]) if m.ROAM else z[:, WI] for z in (num, oa)]
        if m.ROAM: Z[1][6] |= 0x40                            # below the picture: the last row upside down
        cb, ca = pk.add('_bplan', g[:, WI].tobytes()+two(*Z))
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
        fb, fa = pk.add('_bidx', film); rows.append(f'{{{pb},(const u8*){pa},{ab},(const u8*){aa},{int(use.sum())},{cb},(const u8*){ca},{fb},(const u8*){fa},{w},{h},{m.AT[0]},{m.AT[1]},{int(m.ROAM)},{len(m.FILM)}}}')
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
