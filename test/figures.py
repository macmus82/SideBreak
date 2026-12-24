"""Are the figures right? Plays, and looks at every single picture the way the console shows it: sprite table and video memory at the end of the
picture. Each soldier must be one whole picture from the cartridge, tiles and places together; every alien, blast and badge must have all its
tiles from one and the same picture of its own kind, standing where they belong.
The 40 places for tiles that come and go are counted too: each one in use must belong to somebody, and nobody may use one that is free.
figures.py [what: s1-7,g1-7] [frames] [hard] [folder for pictures of what is wrong]"""
import os, re, sys
from concurrent.futures import ProcessPoolExecutor as Pool
from gb import *

H = open(os.path.join(ROOT, 'build/gen/assets.h')).read(); CC = open(os.path.join(ROOT, 'build/gen/assets.c')).read()
D = {k: int(v, 0) for k, v in re.findall(r'#define ([AB]_\w+) (0x\w+|\d+)', H)}
rom = open(ROM, 'rb').read(); at = lambda b, a: b*0x4000+(a & 0x3FFF)
ART = [at(int(b), int(p, 16)) for b, p in re.findall(r'\{(\d+),\(const u8\*\)(0x\w+)\}', re.search(r'hive_art\[\d+\] = \{(.*?)\};', CC, re.S).group(1))]
NP = int(re.search(r'#define NP (\d+)', open(os.path.join(ROOT, 'src/sb.h')).read()).group(1))
KG = [int(v) for v in re.search(r'kg\[\d+\] = \{(.*?)\};', CC, re.S).group(1).split(',')]
def men(bank):                                              # tiles -> places of every picture: down, across, across in a mirror, colours
    o = {}
    for f in range(128):
        q = at(bank+(f >> 6), (f & 63) << 8); n = rom[q]
        if 0 < n < 9: l = [tuple(rom[q+1+4*i:q+5+4*i]) for i in range(n)]; o.setdefault(rom[q+32:q+32+32*n], []).append(l)
    return o
MEN = [men(D['B_MAN_RUSK']), men(D['B_MAN_VEY'])]
L.m_dir.restype = vp; L.m_dir.argtypes = (vp, C.c_int, C.POINTER(C.c_int))
def direct(g, w): n = C.c_int(); p = L.m_dir(g.m, w, C.byref(n)); return C.string_at(p, n.value)

def count(g):
    r = lambda n, k: bytes(g.ram[g.ad(n)-0xC000+i] for i in range(k)); used = {i for i, c in enumerate(r('cells', 40)) if c}; own = []
    for i in range(12):
        if 0 < g.get('en', i, 'kind') <= len(ART): c = g.get('en', i, 'cell'); own += range(c, c+g.get('en', i, 'sz'))
    for i in range(NP):
        if g.get('it', i, 'k') and g.get('it', i, 'cell') != 255: c = g.get('it', i, 'cell'); own += (c, c+1)
    for c in r('boom_c', 2):
        if c != 255: own += range(c, c+8)
    if g.get('sky_up'): c = g.get('sky_c'); own += range(c, c+8)
    return '' if len(own) == len(set(own)) and set(own) == used else f'places: lost {sorted(used-set(own))}, not reserved {sorted(set(own)-used)}, twice {len(own)-len(set(own))}'
class Eye:
    """watches one console; look() after every picture"""
    def __init__(s, g): s.g = g; s.past = []; s.figs = 0; s.glow = [0, 0]
    def look(s, there=True):
        g = s.g; own = [(g.get('en', i, 'cell'), g.get('en', i, 'sz'), g.get('en', i, 'kind')) for i in range(12)]; own = [o for o in own if 0 < o[2] <= len(ART)]; s.past = past = s.past[-9:]+[own]
        if not there: return []
        o = direct(g, 7)[:160]; v = direct(g, 3); wrong = []; z = max([i+4 for i in range(0, 160, 4) if o[i]], default=0); E = [(o[i], o[i+1], o[i+2] & 254, o[i+3]) for i in range(0, z, 4)]
        if any(e[1:] == (0, 0, 0) for e in E): wrong.append('half a sprite')
        for w in (0, 1):                                     # the soldiers; the barrier makes them glow
            q = [e for e in E if not e[3] & 8 and e[2] >> 4 == w]
            if not q: continue
            s.figs += 1; T = v[w << 8:(w << 8)+32*len(q)]; ok = 0
            if [e[2] for e in q] == [(w << 4)+2*i for i in range(len(q))]:
                for l in MEN[w].get(T, []):
                    for m in (1, 2): ok |= len(l) == len(q) and len({((e[0]-p[0]) & 255, (e[1]-p[m]) & 255) for e, p in zip(q, l)}) == 1 and any(all(e[3] == p[3] ^ (0x20 if m == 2 else 0) ^ x for e, p in zip(q, l)) for x in ((0, 3, 4) if s.glow[w] or g.get('pl', w, 'shield') else (0,)))
            if not ok: wrong.append(f'soldier {w}: {len(q)} pieces')
        s.glow = [3 if g.get('pl', w, 'shield') else max(0, s.glow[w]-1) for w in (0, 1)]
        used = {}
        for e in E:
            if e[3] & 8 and e[2] < 80: used.setdefault(e[2] >> 1, []).append(e)
        VR = lambda c, k: v[0x2000+(c << 5):0x2000+((c+k) << 5)]; todo = set(used)
        for c, sz, kd in {x for p in past for x in p}:
            mine = [x for x in range(c, c+sz) if x in used]
            if not mine: continue
            s_ = KG[kd*8+6] << 5; r = VR(c, sz); u = 0
            while u < 40 and rom[ART[kd-1]+u*s_:ART[kd-1]+u*s_+(sz << 5)] != r: u += 1
            if u == 40: continue
            nc = KG[kd*8+3]; nr = KG[kd*8+4]; pl = set()
            for x in mine:                                   # rows and columns; seen in a mirror when it looks the other way
                for y, xx, t, at_ in used[x]: j = x-c; i, z = j % nc, j//nc; pl.add(((y-16*z) & 255, (xx-8*(nc-1-i if at_ & 0x20 else i)) & 255))
            pl2 = set()
            for x in mine:
                for y, xx, t, at_ in used[x]: j = x-c; z, i = j % nr, j//nr; pl2.add(((y-16*z) & 255, (xx-8*(nc-1-i if at_ & 0x20 else i)) & 255))
            s.figs += 1
            if min(len(pl), len(pl2)) == 1: todo -= set(mine)
        for c in sorted(todo):
            if c not in todo: continue
            for c0 in range(max(0, c-7), c+1):
                r = VR(c0, 8)
                if len(r) == 256 and (any(rom[at(D['B_BOOM'], D['A_BOOM'])+256*u:][:256] == r for u in range(8)) or rom[at(D['B_BEAM'], D['A_BEAM']):][:256] == r): todo -= set(range(c0, c0+8)); s.figs += 1; break
            if c in todo:
                for c0 in (c-1, c):
                    r = VR(c0, 2) if c0 >= 0 else b''
                    if any(rom[at(D['B_BADGES'], D['A_BADGES'])+64*u:][:64] == r for u in range(12)): todo -= {c0, c0+1}; s.figs += 1; break
        if todo: wrong.append('cells '+' '.join(map(str, sorted(todo)))+' of '+str(own))
        return wrong
def one(a):
    k, n, frames, hard, folder = a; from bot import start, Bot
    g = start(n if k == 's' else 0, 0 if k == 's' else n, int(os.environ.get('SEG', 0)), 1, diff=hard); books = []; g.watch(lambda: books.append(count(g))); b = Bot(g); E = Eye(g); pics = bad = 0; notes = []; ims = []; end = 0
    for f in range(frames):
        g.hold(b.think()); g.run(1); there = f >= 110 and g.get('wy') == 128
        if there and g.get('gst') in (4, 7): end += 1
        if there and (end > 100 or g.get('gst') in (5, 6)): break
        wrong = E.look(there); pics += there; wrong += [x for x in books if x][:1]; books.clear()
        if wrong:
            bad += 1
            if len(notes) < 12: notes.append(f'{f}: '+'; '.join(wrong)); ims.append(g.shot())
    if ims and folder: sheet(ims, 6, os.path.join(folder, f'figures_{k}{n}.png'), 2)
    return f'{k}{n}: {pics} pictures, {E.figs} figures, wrong {bad}'+''.join('\n    '+x for x in notes)
if __name__ == '__main__':
    from war import names
    a = sys.argv[1:]+[None]*5; folder = a[3]
    if folder: os.makedirs(folder, exist_ok=True)
    with Pool(14) as p:
        for r in p.map(one, [(k, n, int(a[1] or 2500), int(a[2] or 0), folder) for k, n in names(a[0] or 's1-7,g1-7')]): print(r, flush=True)
