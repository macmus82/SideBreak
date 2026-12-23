"""Stages -> cartridge. A piece: 32 columns of 16 tiles, every place its own tile, so nothing ever repeats; the console keeps 32 columns and
exchanges those that have left the screen."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import plans, themes, quant, skies
from paint import Paint, tone
from pack import cached
SRC = ['paint.py', 'themes.py', 'quant.py', 'gen_level.py']; CM = np.array([0, 1, 2, 4, 9], np.uint8); JOBS = 10
STATES = [lambda c: c, lambda c: np.clip(c*1.32+np.array((.10, .06, .01)), 0, 1), lambda c: np.clip(c*1.5+np.array((.12, .16, .26)), 0, 1), lambda c: c*np.array((.30, .34, .52)), lambda c: np.clip(c*np.array((1.25, .55, .5))+np.array((.08, 0, 0)), 0, 1)]
def piece(theme, gain, txt, deco, seed): g, _ = plans.grid(txt); p = Paint(seed=seed); getattr(themes, theme)(p, g, dict(deco)); return tone(p.render(), gain)
def _piece(a): theme, gain, txt, deco, seed = a; return cached('piece-'+theme, SRC[:2]+['gen_level.py'], piece, *a)
def colmajor(a, w): """rows x columns things -> column by column"""; return a.reshape(a.shape[0]//w, w, *a.shape[1:]).swapaxes(0, 1).reshape(a.shape)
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
    s = plans.STAGES[i]; ims = [_piece((s.theme, s.gain, t, tuple(sorted(d.items())), 100*i+k)) for k, (t, d) in enumerate(s.segs)]; nb = sum(b[0] for b in s.bands)
    for m in ims: m[:nb*8] = m[nb*8:nb*8+1]*0          # hidden behind the sky
    if nb: ims.append(getattr(skies, s.theme)(nb*8))
    PAL, q = quantise(ims, i, sky=nb or None); return PAL, q, ims
def words(P): c = quant.to555(P).reshape(-1, 3); return (c[:, 0] | c[:, 1] << 5 | c[:, 2] << 10).astype('<u2').tobytes()
def pals(PAL): return b''.join(words(f(PAL)) for f in STATES)
def one(i): s = plans.STAGES[i]; return cached('stage', SRC+['skies.py'], do_stage, i, key=repr((s.theme, s.gain, s.bands, s.segs)))
def build(pk):
    N = range(len(plans.STAGES))
    with ProcessPoolExecutor(JOBS) as ex:              # the pieces first, all at once; then the stages
        list(ex.map(_piece, [(s.theme, s.gain, t, tuple(sorted(d.items())), 100*i+k) for i, s in enumerate(plans.STAGES) for k, (t, d) in enumerate(s.segs)])); R = list(ex.map(one, N))
    segs = []; rows = []
    for s, (PAL, q, _) in zip(plans.STAGES, R):
        nb = sum(b[0] for b in s.bands); pb, pa = pk.add('_pal', pals(PAL)); first = len(segs); sky = (0, 0)
        for (txt, _), (ix, own) in zip(s.segs, q):
            g, E = plans.grid(txt); t = quant.enc(colmajor(ix, 32)); tb, ta = pk.add('_level', t); at = colmajor(own, 32).astype(np.uint8); at = at+np.repeat(np.arange(32) >= 16, 16).astype(np.uint8)*8
            ab, aa = pk.add('_plan', at.tobytes()+CM[g].T.tobytes()+b''.join(bytes(e) for e in E)+b'\xff'); segs.append((tb, ta, ab, aa))
        if nb: ix, own = q[-1]; at = colmajor(own, 32).astype(np.uint8)+np.repeat(np.arange(32) >= 16, nb).astype(np.uint8)*8; sky = pk.add('_sky', quant.enc(colmajor(ix, 32))+at.tobytes())
        b = list(s.bands)+[(0, 0, 0)]*(3-len(s.bands)); import hive
        rows.append(f'{{{pb},(const u8*){pa},{first},{len(s.segs)},{sky[0]},(const u8*){sky[1]},{nb},{{'+','.join('{%d,%d,%d}' % x for x in b)+'},{'+','.join(str(list(hive.COL).index(c)) for c in s.pals)+f'}},M_{s.song.upper()},{s.weather},{s.auto},{int(s.up)}}}')
    pk.head.append('typedef struct { u8 tb; const u8 *t; u8 ab; const u8 *a; } seg_t;\ntypedef struct { u8 rows, shift, own; } band_t;\ntypedef struct { u8 pb; const u8 *p; u8 seg0, segs, kb; const u8 *k; u8 top; band_t band[3]; u8 ap[3], song, weather, own, up; } stage_t;')
    pk.head.append(f'extern const seg_t segs[{len(segs)}]; extern const stage_t stages[{len(rows)}];'); pk.define('N_STAGES', len(rows))
    pk.tabs.append(f'const seg_t segs[{len(segs)}] = {{'+','.join(f'{{{a},(const u8*){b},{c},(const u8*){d}}}' for a, b, c, d in segs)+'};'); pk.tabs.append(f'const stage_t stages[{len(rows)}] = {{'+',\n'.join(rows)+'};')
def show(i, path, z=2):
    from PIL import Image
    s = plans.STAGES[i]; PAL, q, ims = one(i); L = [quant.join(np.take_along_axis(PAL[o], x[..., None], 1), 32) for x, o in q]; nb = sum(b[0] for b in s.bands)
    if nb:
        for m in L[:-1]: m[:nb*8] = L[-1]
        L = L[:-1]
    while len(L) % 3: L.append(L[0]*0)
    a = np.vstack([np.hstack(L[k:k+3]) for k in range(0, len(L), 3)]); im = Image.fromarray((a*255).astype(np.uint8)); im.resize((im.width*z, im.height*z), 0).save(path)
if __name__ == '__main__':
    with ProcessPoolExecutor(JOBS) as ex: i = int(sys.argv[1]); s = plans.STAGES[i]; list(ex.map(_piece, [(s.theme, s.gain, t, tuple(sorted(d.items())), 100*i+k) for k, (t, d) in enumerate(s.segs)]))
    show(i, sys.argv[2])
