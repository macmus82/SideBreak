"""The aliens -> the cartridge: pictures that look right; the console turns them over."""
from concurrent.futures import ProcessPoolExecutor
import hive as A, spr
from pack import cached
SRC = ['rt.py', 'hive.py', 'troops.py', 'soldiers.py', 'spr.py', 'gen_hive.py']
def slot(k): c, r = A.KINDS[k][1:3]; n = c*r*32; return next(s for s in (32, 64, 128, 256, 512) if s >= n)
def one(a): k, q = a; c, r = A.KINDS[k][1:3]; return spr.grid(A.shot(k, *q), c, r)
def job(k): return cached('hive-'+k, SRC, lambda k: [one((k, q)) for q in A.poses(k)], k)
def build(pk):
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(job, A.KINDS))
    rows = []; kg = bytearray(8)
    for i, (k, fr) in enumerate(zip(A.KINDS, R)):
        fn, c, r, ax, ay, st, sc, yaw = A.KINDS[k]; sz = slot(k); pk.define('K_'+k.upper(), i+1); pk.define('ST_'+k.upper(), st); rows.append(pk.add('hive_'+k, b''.join(f+b'\0'*(sz-len(f)) for f in fr)))
        kg += bytes(((8-ax) & 255, ax & 255, (16-ay) & 255, c, r, c*r, sz >> 5, st))
    pk.define('N_KINDS', len(rows)); pk.table('hive_art', rows); pk.head.append(f'extern const u8 kg[{len(kg)}];'); pk.tabs.append(f'const u8 kg[{len(kg)}] = {{'+','.join(map(str, kg))+'};')
