"""Where the time goes. prof.py [frames] [over]: a bot fights; the costliest functions, in per cent. over: only steps longer than
that many frames (a step includes its wait, so 1.1 means the late ones)."""
import bisect, sys
from gb import *
L.m_prof.restype = C.c_int; L.m_prof.argtypes = (vp, C.c_void_p, C.c_int, C.c_int, C.c_int)
def names(g): return sorted((((v >> 16)*0x4000+(v & 0x3FFF)) if v & 0x4000 else v & 0x3FFF, k) for k, v in g.sym.items() if v < 0x1000000 and (v & 0xFFFF) < 0x8000 and k[0] == '_' and not k.startswith('___') and '$' not in k and not k.startswith('_r'))
if __name__ == '__main__':
    from bot import Bot, start
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400; over = float(sys.argv[2]) if len(sys.argv) > 2 else 0; E = lambda k, d=0: int(os.environ.get(k, d))
    g = start(E('STAGE', 1), E('BOSS'), E('SEG'), 1); b = Bot(g); b.play(E('SKIP', 100)); a = np.zeros(0x400000, np.uint32); st = 0; f = 2; L.m_prof2.argtypes = (vp, vp, C.c_void_p, C.c_int, C.c_int, C.c_int)
    for _ in range(n//f): g.hold(b.think()); st += L.m_prof2(g.m, None, a.ctypes.data, f, int(over*140448), g.sym['_post'])
    s = names(g); at = [x[0] for x in s]; T = {}
    for i in np.nonzero(a)[0]: k = s[bisect.bisect_right(at, i)-1][1]; T[k] = T.get(k, 0)+int(a[i])
    tot = max(st, 1)*1404.48; print(st, 'steps, sum', round(sum(T.values())/tot, 1))
    for k, p in sorted(T.items(), key=lambda x: -x[1])[:48]: print(f'{p/tot:6.1f}  {k}')
