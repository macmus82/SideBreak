"""Skyfire: what a gunship's cannon looks like from below. A column 16 wide full of falling shots, in two pictures, and the place where they tear up the ground, 32x16. Sprite colours 1-3 (dark red to white)."""
import numpy as np, spr
from paint import pnoise
SS = 6
def lev(v, w, h, t):
    c = v.reshape(h, SS, w, SS).mean((1, 3)); a = np.zeros((h, w), np.uint8)
    for i, q in enumerate(t): a[c > q] = i+1
    return a
def frames():
    y, x = np.mgrid[0:16*SS, 0:16*SS]; x = (x+.5)/SS; y = (y+.5)/SS; out = []
    for k in (0, 1):                                          # each shot: a bright head, a tail above it; top and bottom fit together
        g = np.random.default_rng(11+k); v = np.full(x.shape, -1.)
        for i, c in enumerate((2.2, 4.8, 7.4, 9.6, 12.2, 14.2)): h = (g.uniform(0, 16)+i*5.3) % 16; d = (h-y) % 16; L = 9.5 if 1 < i < 4 else 7; v = np.maximum(v, np.where(d < L, (1-np.abs(x-c)/(1.35-.8*d/L))*(1.1-.75*d/L), -1))
        out.append(lev(v, 16, 16, (.0, .22, .55)))
    y, x = np.mgrid[0:16*SS, 0:32*SS]; x = (x+.5)/SS-16; y = (y+.5)/SS-8; a = np.arctan2(y*2, x); d = np.hypot(x, y*1.9); n = pnoise(32*SS, 32*SS, 4*SS, 5, 3)[:16*SS]
    r = 13.5*(1+.13*np.sin(a*9)+.08*np.sin(a*5+1)); v = 1-d/r+(n-.5)*.35; out.append(lev(v, 32, 16, (.0, .26, .54))); return out
def build(pk): a, b, c = frames(); pk.add('BEAM', spr.grid(a, 2, 1)+spr.grid(b, 2, 1)+spr.grid(c, 4, 1))
if __name__ == '__main__':
    import sys; from PIL import Image
    c = np.array([(60, 60, 84), (120, 24, 8), (255, 140, 24), (255, 244, 180)], np.uint8); a, b, g = frames(); im = np.vstack([np.pad(v, ((0, 0), (8, 8))) for v in (a, b, a, b)]+[g]); im = Image.fromarray(c[im]); im.resize((im.width*8, im.height*8), 0).save(sys.argv[1])
