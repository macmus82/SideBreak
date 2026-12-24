"""The two portraits of the armoury, 40 x 40, photographed from the same models as everything else, in three sets of colours: red, amber (skin,
hair and visor), teal. A tile can only use one set. Rusk has the first two, Vey the last two."""
from scenes import *
import quant
SETS = np.array([[(98, 20, 44), (206, 44, 50), (255, 126, 92)], [(98, 48, 58), (226, 142, 92), (255, 228, 168)], [(18, 54, 92), (34, 132, 164), (142, 238, 230)]])/255.


def bust(who):
    """40 x 40, painted only with the colours of the two sets"""
    p = Pic(40, 40, 4); p.I[:] = TXT0; R, A, T = [tuple(tuple(c*255) for c in s) for s in SETS]; r = who == 'rusk'; X = R if r else T; am = (A[1], A[2], A[2])
    tn = {ARM: X, PLATE: X, CLOTH: (TX, X[0], X[0]), DARK: (TX, TX, X[0]), STEEL: X, GUN: (TX, X[0], X[1]), STRAP: (A[0], A[0], A[1]), SKIN: A, GLOW: am, HAIR: (A[0], A[1], A[2]), VISOR: (A[2], A[2], A[2]), BAND: X, STUB: (A[0], A[0], A[1])}
    if r: tn[HAIR] = ((98, 48, 58), (150, 112, 108), (226, 190, 160))
    p.cel(hero(who, aim=None, lean=1, head=1, wind=.4, sc=3.25), tn, 19.5, 109.5 if r else 108.5, yaw=310, pitch=3, key=(.5, .5, .7), t=(.3, .6), wd=.4, inner=1.5); return p.done(1., 1., 0.)[0]
def face(who):
    """colours used by the armoury, a set for each tile (counted from the soldier's first), tiles"""
    b = 0 if who == 'rusk' else 1; a = bust(who); T = quant.split(a); P = np.concatenate([np.repeat(TXT0[None, None], 2, 0), SETS[b:b+2]], 1); E = (((T@quant.W)[:, :, None, None]-(P@quant.W)[None, None])**2).sum(-1); s = E.min(-1).sum(1); s[15:, b] *= .45; own = s.argmin(1); idx = E[np.arange(len(T)), :, own].argmin(-1); return SETS[b:b+2], own, idx, a
def shown(who, bg=TXT0): P, own, idx, _ = face(who); C_ = np.array([np.vstack([bg, P[o]]) for o in own]); return quant.join(np.take_along_axis(C_, idx[..., None], 1), 5)
if __name__ == '__main__':
    from PIL import Image
    im = np.hstack([q for w in ('rusk', 'vey') for q in (bust(w), shown(w))]); Image.fromarray((im*255).astype(np.uint8)).resize((im.shape[1]*8, im.shape[0]*8), 0).save(sys.argv[1])
