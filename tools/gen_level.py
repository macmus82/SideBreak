"""Stages -> cartridge. A piece: 32 columns of 16 tiles, every place its own tile, so nothing ever repeats; the console keeps 32 columns and
exchanges those that have left the screen."""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import plans, themes, quant, skies
from paint import Paint, tone
from pack import cached
CM = np.array([0, 1, 2, 4, 9], np.uint8); JOBS = int(os.environ.get('JOBS', 5)); NO = {s.name: i for i, s in enumerate(plans.STAGES)}
STATES = [lambda c: c, lambda c: np.clip(c*1.32+np.array((.10, .06, .01)), 0, 1), lambda c: np.clip(c*1.5+np.array((.12, .16, .26)), 0, 1), lambda c: c*np.array((.30, .34, .52)), lambda c: np.clip(c*np.array((1.25, .55, .5))+np.array((.08, 0, 0)), 0, 1)]
def look(theme):
    """the painter and the sky of a place: stage 1 has them in themes.py and skies.py, s2 to s7 are modules of their own"""
    if hasattr(themes, theme): return getattr(themes, theme), getattr(skies, theme, None), ['themes.py']
    m = importlib.import_module(theme); return m.paint, getattr(m, 'sky', None), ['themes.py', theme+'.py']
def piece(theme, gain, txt, deco, seed, up):
    g, _ = plans.grid(txt, up); p = Paint(g.shape[1]*8, g.shape[0]*8, seed=seed); p.wrap = not up; look(theme)[0](p, g, dict(deco)); return tone(p.render(), gain)
def _piece(a): return cached('piece-'+a[0], ['paint.py', 'gen_level.py']+look(a[0])[2], piece, *a, key=repr(a))
def jobs(i): s = plans.STAGES[i]; return [(s.theme, s.gain, t, tuple(sorted(d.items())), 100*NO[s.name]+k, s.up) for k, (t, d) in enumerate(s.segs)]
def colmajor(a, w): """rows x columns things -> column by column"""; return a.reshape(a.shape[0]//w, w, *a.shape[1:]).swapaxes(0, 1).reshape(a.shape)
TIDE = [(8, 40, 24), (30, 120, 30), (120, 214, 40), (226, 255, 140)]
def tide():
    """what rises in the shaft: 8 tiles of surface, 8 of depth, closed in themselves"""
    from paint import pnoise
    y, x = np.mgrid[0:16, 0:64]; n = pnoise(16, 64, 9, 5, 3); s = 2.5+1.4*np.sin(x*2*np.pi/32)+.9*np.sin(x*2*np.pi/64*3+1); v = np.where(y < s, 0, np.where(y < s+1.3, 3, np.where(y < s+3+n*2, 2, 1))); d = np.where(n > .66, 2, np.where(n < .3, 0, 1)); v = np.where(y > 7, d, v)
    b = [(9, 11), (30, 13), (47, 10), (20, 9)]
    for i, j in b: v[(np.hypot(x-i, y-j) < 1.6)] = 2; v[j-1, i-1] = 3
    return v.reshape(2, 8, 8, 8).swapaxes(1, 2).reshape(-1, 64).astype(np.uint8)
def quantise(ims, seed=0, npal=7, sky=None):
    """pictures that share their palettes -> palettes, and for each: tiles (n x 64), palette of each"""
    T = [quant.split(i) for i in ims]; A = np.concatenate(T); r = np.random.default_rng(seed); wt = np.ones(len(A))
    if sky is not None: wt[-len(T[-1]):] = 2.
    pick = r.choice(len(A), min(2600, len(A)), False); best = None
    for sd in range(3):
        PAL, _ = quant.palettes(A[pick], npal, sd, 12, wt[pick]); E = _err(A[pick], PAL); e = (E.min(1)*wt[pick]).sum(); best = (e, PAL) if best is None or e < best[0] else best
    PAL = best[1]; out = []
    for t in T: own = _err(t, PAL).argmin(1); out.append((quant.indices(t, PAL, own, .5), own))
    return PAL, out
def _err(T, PAL): T = T@quant.W; return np.stack([((T[:, :, None]-(PAL[p]@quant.W)[None, None])**2).sum(-1).min(-1).sum(-1) for p in range(len(PAL))], 1)
def do_stage(i):
    s = plans.STAGES[i]; ims = [_piece(a) for a in jobs(i)]; nb = sum(b[0] for b in s.bands)
    for m in ims: m[:nb*8] = m[nb*8:nb*8+1]*0          # hidden behind the sky
    if nb: ims.append(look(s.theme)[1](nb*8))
    PAL, q = quantise(ims, i, 6 if s.up else 7, sky=nb or None)
    if s.up: PAL = np.concatenate([PAL, np.array(TIDE)[None]/255])      # the last one is the tide's
    return PAL, q, ims
def words(P): c = quant.to555(P).reshape(-1, 3); return (c[:, 0] | c[:, 1] << 5 | c[:, 2] << 10).astype('<u2').tobytes()
def pals(PAL): return b''.join(words(f(PAL)) for f in STATES)
def one(i): s = plans.STAGES[i]; return cached('stage-'+s.theme, ['paint.py', 'quant.py', 'gen_level.py', 'skies.py']+look(s.theme)[2], do_stage, i, key=repr((s.theme, s.gain, s.bands, s.segs)))
def build(pk):
    N = range(len(plans.STAGES))
    with ProcessPoolExecutor(JOBS) as ex:              # the pieces first, all at once; then the stages
        list(ex.map(_piece, [a for i in N for a in jobs(i)])); R = list(ex.map(one, N))
    segs = []; rows = []; pk.add('TIDE', quant.enc(tide()))
    for s, (PAL, q, _) in zip(plans.STAGES, R):
        nb = sum(b[0] for b in s.bands); pb, pa = pk.add('_pal', pals(PAL)); first = len(segs); sky = (0, 0)
        for (txt, _), (ix, own) in zip(s.segs, q):
            g, E = plans.grid(txt, s.up)
            if s.up:                                        # row by row: 32 rows of 20 tiles; colours and walls 32 bytes a row
                tb, ta = pk.add('_level', quant.enc(ix)); at = np.zeros((32, 32), np.uint8); at[:, :20] = own.reshape(32, 20); cm = np.full((32, 32), 1, np.uint8); cm[:, :20] = CM[g]
                ab, aa = pk.add('_plan', at.tobytes()+cm.tobytes()+b''.join(bytes(e) for e in E)+b'\xff'); segs.append((tb, ta, ab, aa)); continue
            t = quant.enc(colmajor(ix, 32)); tb, ta = pk.add('_level', t); at = colmajor(own, 32).astype(np.uint8); at = at+np.repeat(np.arange(32) >= 16, 16).astype(np.uint8)*8
            ab, aa = pk.add('_plan', at.tobytes()+CM[g].T.tobytes()+b''.join(bytes(e) for e in E)+b'\xff'); segs.append((tb, ta, ab, aa))
        if nb: ix, own = q[-1]; at = colmajor(own, 32).astype(np.uint8)+np.repeat(np.arange(32) >= 16, nb).astype(np.uint8)*8; sky = pk.add('_sky', quant.enc(colmajor(ix, 32))+at.tobytes())
        b = list(s.bands)+[(0, 0, 0)]*(3-len(s.bands)); import hive
        rows.append(f'{{{pb},(const u8*){pa},{first},{len(s.segs)},{sky[0]},(const u8*){sky[1]},{nb},{{'+','.join('{%d,%d,%d}' % x for x in b)+'},{'+','.join(str(list(hive.COL).index(c)) for c in s.pals)+f'}},M_{s.song.upper()},{s.weather},{s.auto},{int(s.up)}}}')
    pk.head.append('typedef struct { u8 tb; const u8 *t; u8 ab; const u8 *a; } seg_t;\ntypedef struct { u8 rows, shift, own; } band_t;\ntypedef struct { u8 pb; const u8 *p; u8 seg0, segs, kb; const u8 *k; u8 top; band_t band[3]; u8 ap[3], song, weather, own, up; } stage_t;')
    pk.head.append(f'extern const seg_t segs[{len(segs)}]; extern const stage_t stages[{len(rows)}];'); pk.define('N_STAGES', len(rows))
    pk.tabs.append(f'const seg_t segs[{len(segs)}] = {{'+','.join(f'{{{a},(const u8*){b},{c},(const u8*){d}}}' for a, b, c, d in segs)+'};'); pk.tabs.append(f'const stage_t stages[{len(rows)}] = {{'+',\n'.join(rows)+'};')
def show(i, path, z=2):
    from PIL import Image
    s = plans.STAGES[i]; PAL, q, ims = one(i); w = 20 if s.up else 32; L = [quant.join(np.take_along_axis(PAL[o], x[..., None], 1), w) for x, o in q[:len(s.segs)]]; nb = sum(b[0] for b in s.bands)
    if nb: K = quant.join(np.take_along_axis(PAL[q[-1][1]], q[-1][0][..., None], 1), 32)
    for m, (t, _) in zip(L, s.segs):
        if nb: m[:nb*8] = K
        for a, b, k, v in plans.grid(t, s.up)[1]:             # where somebody waits: a small mark
            x, y = (b, (31-a)*8+4) if s.up else (a*8+4, b+4); m[max(0, y-2):y+2, max(0, x-2):x+2] = (1, .2, 1) if k < 128 else (.2, 1, 1)
    n = 8 if s.up else 3
    while len(L) % n: L.append(L[0]*0)
    a = np.vstack([np.hstack(L[k:k+n]) for k in range(0, len(L), n)]); im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)); im.resize((im.width*z, im.height*z), 0).save(path)
if __name__ == '__main__':                                 # gen_level.py s2 picture.png [pieces, e.g. 0,3]
    i = [s.theme for s in plans.STAGES].index(sys.argv[1])
    if len(sys.argv) > 3: plans.STAGES[i].segs = [plans.STAGES[i].segs[int(k)] for k in sys.argv[3].split(',')]
    with ProcessPoolExecutor(JOBS) as ex: list(ex.map(_piece, jobs(i)))
    show(i, sys.argv[2])
