"""Rusk and Vey -> the cartridge. A picture: how many pieces, then y, x, x when it looks left, palette of each; then their tiles. 256 bytes."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import soldiers as M, spr
from pack import cached
SRC = ['rt.py', 'soldiers.py', 'spr.py', 'gen_soldiers.py']
def figure(img, ax, ay, pal_a, pal_b, most=7):
    r = spr.figure(img, ax, ay, pal_a, pal_b, most); n = r[0]; h = bytearray([n])
    for i in range(n): y, x, p = r[1+i*3:4+i*3]; h += bytes(((y) & 255, x, (16-x) & 255, p))
    assert len(h) <= 32; return bytes(h)+b'\0'*(32-len(h))+r[32:]
_P = {}
def one(a):
    who, i = a
    if who not in _P: _P[who] = M.poses(who)
    return figure(M.photo(who, _P[who][i][1]), M.AX, M.AY, 0 if who == 'rusk' else 1, 2)
def make(who):
    with ProcessPoolExecutor(8) as p: return list(p.map(one, [(who, i) for i in range(len(M.poses(who)))], chunksize=4))
NAMES = ('stand', 'breath', 'run', 'rise', 'flip', 'prone', 'dash', 'slide', 'slam', 'land', 'cut', 'hurt', 'down', 'proud', 'cheer')
def build(pk):
    for who in ('rusk', 'vey'): fr = cached('soldier-'+who, SRC, make, who); print(who, len(fr), 'pictures, pieces', np.mean([f[0] for f in fr]).round(2)); pk.run('MAN_'+who.upper(), fr, 256)
    L = [n for n, _ in M.poses('rusk')]
    for n in NAMES: pk.define('PIC_'+n.upper(), next(i for i, x in enumerate(L) if x.startswith(n)))
