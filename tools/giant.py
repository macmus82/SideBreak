"""What the giants are made with. A giant is a model of soft primitives (rt.py) in full colour, seen from the side: x to the right, z up,
y towards the eye (the models face SOUTH = the eye; turn them with yaw, 90 = looks to the left).
photo() -> (picture h x w x 3, 0..1, finished; mask h x w: where the giant is)."""
import math
import numpy as np
from scipy.ndimage import map_coordinates
from rt import Model, shoot, rot
from paint import tone
S, C, PI = math.sin, math.cos, math.pi
V = lambda *a: np.array(a, float)


class M:
    """a stuff: colour, shine, own light; dirt: how blotchy; bump: how rough; scale: how coarse; vein, crack: colour that shows in its cracks"""
    def __init__(s, rgb, spec=.3, glow=0., rim=.16, gloss=18, dirt=.8, bump=.5, scale=5., vein=None, crack=.0): s.rgb = np.array(rgb)/255; s.spec, s.glow, s.rim, s.gloss, s.dirt, s.bump, s.scale, s.vein, s.crack = spec, glow, rim, gloss, dirt, bump, scale, None if vein is None else np.array(vein)/255, crack
_L = np.random.default_rng(11).random((24, 24, 24))
def grain(p, sc): return (map_coordinates(_L, (p/sc).T % 24, order=1, mode='grid-wrap')*.62+map_coordinates(_L, (p*2.1/sc+7).T % 24, order=1, mode='grid-wrap')*.38)
def mix(a, b, k): return a+(b-a)*k
def pt(a, b, k): return tuple(mix(np.array(a, float), np.array(b, float), k))
def spike(m, mat, a, b, r): m.cap(mat, a, b, r, r*.18)
def photo(m, mats, w, h, ax, ay, yaw=0., pitch=7., ss=3, gain=1.35, sun=(1.05, .98, 1.0), amb=(.30, .32, .44), key=(-.55, .45, .75), back=(.16, .24, .50), cover=.5):
    """ax, ay: where the model's origin (x = z = 0) is in the picture. key: where the light comes from. back: colour of the light from behind"""
    P = m.arr(); L = np.array(key, float); L /= np.linalg.norm(L); pi = math.radians(pitch); pr, o = shoot(P, w, h, ax, ay, yaw=yaw, ss=ss, light=L, pitch=pi); mid = P[:, 2].astype(int)[np.maximum(pr, 0)]
    nl = np.clip(o[..., 0], 0, 1); ao = o[..., 1]; sh = o[..., 2]; N = o[..., 4:7]; E = np.array((0, C(pi), S(pi))); H = L+E; H /= np.linalg.norm(H); nh = np.clip(N@H, 0, 1); nv = np.clip(N@E, 0, 1); out = np.zeros(pr.shape+(3,))
    for i, x in mats.items():
        q = (pr >= 0) & (mid == i)
        if not q.any(): continue
        n = N[q]; p = o[q][:, 7:10]; g0 = grain(p, x.scale)
        if x.bump: e = .7; n = n-x.bump*2.2*np.stack([grain(p+np.eye(3)[j]*e, x.scale)-g0 for j in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        N[q] = n; nl[q] = np.clip(n@L, 0, 1); nh[q] = np.clip(n@H, 0, 1)
        d = nl[q]*(.2+.8*sh[q]); a = (.35+.65*ao[q])[:, None]; bk = np.clip(n@np.array((.8, -.45, .35)), 0, 1)[:, None]
        c = x.rgb*(1-x.dirt*.5+x.dirt*1.0*g0)[:, None]*(d[:, None]*np.array(sun)*1.25+np.array(amb)*a*(.6+.4*n[:, 2:3])+bk*np.array(back)*a)*(.4+.6*a)+x.spec*(nh[q]**x.gloss*(.3+.7*sh[q]))[:, None]*np.array(sun)+x.rim*((1-nv[q])**3)[:, None]*np.array((.25, .32, .55))*a
        if x.crack: v = np.clip(1-np.abs(grain(p+40, x.scale*2.2)-.5)/x.crack, 0, 1)[:, None]; c = c*(1-v*.85)+(0 if x.vein is None else x.vein*v**2*1.3)
        hot = np.clip((nh[q]*.9+nv[q]*.5-.35), 0, 1)[:, None]; out[q] = c*(1-min(1, x.glow))+x.glow*(x.rgb*np.array((1., .55, .2))*(1-hot)+x.rgb*np.array((1.5, 1.75, 1.6))*hot)
    k = (pr >= 0).reshape(h, ss, w, ss).sum((1, 3)); img = out.reshape(h, ss, w, ss, 3).sum((1, 3))/np.maximum(k, 1)[..., None]; mask = k > ss*ss*cover; return tone(img, gain, 1.15, .45), mask
def where(m, p, ax, ay, yaw=0., pitch=7.):
    """a point of the model (its own units, before m.sc) -> its place in the picture"""
    x, y, z = np.array(p, float)*m.sc; a = math.radians(yaw); q = math.radians(pitch); x, y = x*C(a)-y*S(a), x*S(a)+y*C(a); return round(ax+x), round(ay+y*S(q)-z*C(q))
