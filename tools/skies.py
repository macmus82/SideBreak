"""What lies far behind: strips 256 pixels wide that close on themselves. Each band of a strip moves at its own speed."""
import math
import numpy as np
from paint import pnoise, SS
def cv(h): y, x = np.mgrid[0:h*SS, 0:256*SS]; return (x+.5)/SS, (y+.5)/SS
def ramp(y, st): ys = [q[0] for q in st]; c = np.array([q[1] for q in st], float)/255; return np.stack([np.interp(y, ys, c[:, i]) for i in range(3)], -1)
def lay(I, a, c): a = np.clip(a, 0, 1)[..., None]; return I*(1-a)+np.asarray(c, float)/255*a
def ridge(x, seed, amp, base, rough=5):
    """a skyline that repeats after 256"""
    r = np.random.default_rng(seed); o = np.zeros_like(x)
    for k in range(1, 14): o += r.uniform(.4, 1)*np.sin(2*np.pi*k*x/256+r.uniform(0, 6.3))/k**.95
    return base-amp*(o-o.min())/(o.max()-o.min())
def small(I, h): return I.reshape(h, SS, 256, SS, 3).mean((1, 3))
def glow(I, x, y, cx, cy, r, c, k): d = np.hypot((x-cx+128) % 256-128, y-cy); return I+k*np.exp(-(d/r)**2*2)[..., None]*np.array(c)/255
def jungle(h):
    x, y = cv(h); I = ramp(y, [(0, (62, 38, 74)), (7, (108, 46, 94)), (12, (116, 48, 94)), (22, (214, 92, 84)), (24, (238, 138, 88)), (48, (150, 80, 90))]); n = pnoise(h*SS, 256*SS, 8*SS, 3, 4, sx=5.)
    I = lay(I, np.clip((n-.55)*6, 0, 1)*np.clip((21-y)/8, 0, 1)*.7, (250, 140, 110)); d = np.hypot(x-150, y-11); I = lay(I, (8.5-d)*2, (255, 226, 170)); I = lay(I, np.clip((3.2-np.hypot(x-147, y-8))*2, 0, 1)*.4, (226, 170, 130)); I = lay(I, (3.4-np.hypot(x-176, y-7))*2, (236, 180, 170)); I = glow(I, x, y, 150, 11, 26, (255, 150, 90), .35)
    r = np.random.default_rng(4)
    for _ in range(26): sx, sy = r.integers(0, 256), r.integers(0, 10); I = lay(I, (np.abs(x-sx-.5) < .5) & (np.abs(y-sy-.5) < .5), (255, 220, 240))
    m = ridge(x, 11, 9, 24.5); I = lay(I, np.where(y < 24, (y-m)*2, 0), (122, 58, 104))                    # the first band ends at row 3
    b = y >= 24; m = 24+np.clip(ridge(x, 12, 13, 14), 0.4, 14); hz = ramp(y, [(24, (240, 140, 90)), (48, (150, 82, 96))]); I = np.where(b[..., None], hz, I); I = lay(I, np.where(b, (y-m)*2, 0), (104, 50, 92))
    m = 30+ridge(x, 13, 8, 8, 9); I = lay(I, np.where(b, (y-m)*2, 0), (62, 40, 76)); tr = np.abs(((x*.37) % 1)-.5)*2; m = 38+ridge(x, 14, 5, 5)+tr*4.5+np.abs(((x*.13+.2) % 1)-.5)*7; I = lay(I, np.where(b, (y-m)*2, 0), (24, 34, 54)); m2 = 43+tr*2.5+ridge(x, 15, 3, 2); I = lay(I, np.where(b, (y-m2)*2, 0), (15, 30, 36))
    I = lay(I, (np.abs(y-23.5) < .5)*1., (120, 62, 104)); return small(I, h)
jungle.pal = [[(15, 30, 38), (62, 38, 74), (112, 48, 94), (238, 138, 88)], [(112, 48, 94), (180, 76, 88), (238, 138, 88), (255, 246, 190)]]      # both have the purple and the orange: no edges between them
