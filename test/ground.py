"""Is the ground right? Plays with the sprites switched off and holds every single picture against what the artist's program made: each pixel
of the place, the skies and the giants must be where it belongs, in one of the five states of the light. Nothing is forgiven.
Blood is painted into the ground: a cell that has some must be what the game has in its memory for it, in the colours of the blood, and
except for what lies on a floor nothing in it may differ from the drawing but what is red. GORE=0, 1, 2: how much of it.
ground.py [what: s1-7,g1-7] [frames] [hard] [folder for pictures of what is wrong]"""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor as Pool
import numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools')]
from gb import *


def luts(PAL):
    from gen_level import STATES; import quant
    o = []
    for f in STATES: c = quant.to555(f(PAL)).reshape(-1, 3); o.append(np.concatenate([(c[:, 0] | c[:, 1] << 5 | c[:, 2] << 10), [0]*32])[:32].astype(np.uint16))
    return np.array(o)
def flat(ix, own, w):                                      # tiles -> a picture of numbers 0..27: palette * 4 + colour
    import quant
    return quant.join(np.repeat((own[:, None]*4+ix)[..., None], 3, 2), w)[..., 0].astype(np.uint8)
def screen(g): p = np.frombuffer(C.string_at(L.m_px(g.m), 160*144*4), np.uint8).reshape(144, 160, 4)[:128].astype(np.uint16) >> 3; return p[..., 0] | p[..., 1] << 5 | p[..., 2] << 10
SHAKE = int(os.environ.get('SHAKE', 0)); SEG = int(os.environ.get('SEG', 0))      # the ground shakes all the time; which piece to begin at
class Judge:
    def __init__(s, name, folder): s.name, s.folder = name, folder; s.n = s.bad = s.worst = 0; s.notes = []; s.pics = []; s.states = [0]*5; s.last = 0; s.was = set(); s.bars = 0; s.blood = None
    def look(s, scr, want, f, extra=''):
        """want: list of (light, numbers -> colours done) pictures, best is taken"""
        s.n += 1; b = None
        for k, w in want:
            e = int((scr != w).sum())
            if b is None or e < b[0]: b = (e, k, w)
            if not e: break
        s.states[b[1]] += 1
        if b[0]:
            s.bad += 1; s.worst = max(s.worst, b[0]); y, x = np.where(scr != b[2])
            if (f-s.last > 20 or s.bad in (60, 300)) and len(s.pics) < 24: s.notes.append(f'{f}: {b[0]} points in {x.min()},{y.min()}-{x.max()},{y.max()} {extra}'); s.pics.append(np.hstack([rgb(scr), rgb(b[2]), (scr != b[2])[..., None]*np.uint8([255, 60, 60])]))
            s.last = f
    def bar(s, g, f):
        """the status bar keeps its own four colours, whatever happens to the ground above it"""
        p = np.frombuffer(C.string_at(L.m_px(g.m), 160*144*4), np.uint8).reshape(144, 160, 4)[128:].astype(np.uint16) >> 3; now = {g.rd(0xC0A0+i) | g.rd(0xC0A1+i) << 8 for i in range(0, 8, 2)}
        odd = set(np.unique(p[..., 0] | p[..., 1] << 5 | p[..., 2] << 10).tolist())-now-s.was; s.was = now
        if odd: s.bars += 1; len(s.notes) < 12 and s.notes.append(f'{f}: colours in the status bar {[hex(o) for o in odd]}')
    def end(s):
        if s.pics and s.folder: a = np.vstack(s.pics[:10]); Image.fromarray(a.astype(np.uint8)).resize((a.shape[1]*2, a.shape[0]*2), 0).save(os.path.join(s.folder, f'ground_{s.name}.png'))
        return f'{s.name}: {s.n} pictures, wrong {s.bad+s.bars+(s.blood.bad if s.blood else 0)} (at most {s.worst} points), states of the light {s.states}' + (f', at most {s.blood.most} cells with blood on the screen, painted wrong {s.blood.bad}' if s.blood else '') + ''.join('\n    '+n for n in s.notes[:12]+(s.blood.notes if s.blood else []))
class Blood:
    """what the console shows of the cells that have blood. mode: 0 the columns of a stage, 1 the rows of the way up, 2 a giant's room"""
    def __init__(s, g, mode, M=None): s.g, s.mode, s.M = g, mode, M; s.past = []; s.bad = s.most = 0; s.notes = []; s.seen = {}
    def remember(s): s.past = s.past[-19:]+[direct_(s.g, 1)[0x2000:0x6000]]      # after every picture, also those nobody looks at
    def cells(s, f, top=0):
        """-> {(row, column): 8x8 points}. The memory of the last pictures counts: what is painted waits for the blank"""
        g = s.g; r8 = direct_(g, 1); v = direct_(g, 3); o = {}
        if s.mode == 2: roam, na = g.get('roam_'), g.get('na_'); base = 0x1C60 if roam else 0x1800; R = (13, 14)
        else: base = 0x1800; R = range(top, 16) if s.mode == 0 else [((g.get('camy') >> 3)+i) & 31 for i in range(-1, 20) if i*8-(g.get('camy') & 7) < 148]      # rows beside the screen may have lost their tiles already; what is shown may be some steps behind the game
        for r in R:
            for c in range(32 if s.mode == 0 else 20):
                if v[0x2000+base+r*32+c] & 7 != 7: continue
                if s.mode == 0: k = c & 15; a = (0x1000 if k < 8 else 0)+(k << 8)+(r << 4)+(0x2000 if c > 15 else 0)
                elif s.mode == 1: k = r8[0x1EA0+r]; b = k > 11; k -= 12*b; a = (0x1000 if k < 6 else 0x800)+(k if k < 6 else k-6)*320+(c << 4)+(0x2000 if b else 0)
                else: n = ((na-(16-r)*20+c) & 0xFFFF)+1; a = (0 if n & 128 else 0x1000)+((n & 255) << 4)+(0x2000 if n >> 8 & 1 else 0)
                q = ((r >> 3) << 12) | ((r << 5 | c) & 255) << 4; t = v[a:a+16]
                if len(s.past) > 3 and not any(p[q:q+16] == t for p in s.past) and not s.half(q, t) and (s.mode == 2 or ((r*8-g.get('camy')) & 255 < 126 if s.mode else (c*8-g.get('camx')+8) & 255 < 169)): s.note(f'{f}: cell {r},{c} is not what was painted')
                z = np.frombuffer(t, np.uint8); bits = np.unpackbits(z.reshape(8, 2), axis=1).reshape(8, 2, 8); o[r, c] = bits[:, 0]+2*bits[:, 1]
        s.most = max(s.most, len(o)); return o
    def half(s, q, t):
        """copied while it was being painted: every point is as it was or as it will be in the next picture"""
        P = [np.frombuffer(x, np.uint8).reshape(8, 2) for x in [t]+[p[q:q+16] for p in s.past]]
        return any(not (((P[0]^a)[:, 0] | (P[0]^a)[:, 1]) & ((P[0]^b)[:, 0] | (P[0]^b)[:, 1])).any() for a, b in zip(P[1:], P[2:]))
    def note(s, t): s.bad += 1; len(s.notes) < 8 and s.notes.append(t)
    def same(s, f, key, was, now, floor):
        """was: numbers of the drawing, now: points in the colours of the blood; floor: somebody may lie here"""
        if floor or s.seen.get(key) == now.tobytes(): return
        s.seen[key] = now.tobytes(); w = s.M.reshape(-1)[was]
        if ((now != w) & (now != 2)).any(): s.note(f'{f}: cell {key} is no longer what it was, and not red'); os.environ.get('SHOW') and s.bad < 5 and print(f, key, 'numbers', was.tolist(), 'should', w.tolist(), 'is', now.tolist(), flush=True)
def direct_(g, w): n = C.c_int(); p = L.m_dir(g.m, w, C.byref(n)); return C.string_at(p, n.value)
def rgb(a): return np.stack([(a & 31) << 3, (a >> 5 & 31) << 3, (a >> 10 & 31) << 3], -1).astype(np.uint8)


def camera(g, was):
    """where the picture is in the stage; read between two writes of the game one half of the number may be the old one"""
    c = g.get('cam')+256*g.get('cam', 1); return c+256 if 200 < was-c < 300 else c-256 if 200 < c-was < 300 else c
def stage(n, frames, hard, folder):
    import gen_level as G, plans, gore
    from bot import start, Bot
    st = plans.STAGES[n-1]; PAL, q, _ = G.one(n-1); Q, M, _ = gore.palette(st, PAL, q); lut = luts(np.concatenate([PAL, Q[None]])); w = 20 if st.up else 32; nb = sum(b[0] for b in st.bands); P = [flat(ix, o, w) for ix, o in q]
    sky = P.pop() if nb else None; W = np.vstack(P[::-1]) if st.up else np.hstack(P[SEG:])
    if not st.up: W = np.vstack([W, W[-1:]])                 # shaken, it shows its last line twice
    g = start(n, 0, SEG, 1, diff=hard); L.m_objs(g.m, 1); g.watch(); b = Bot(g); J = Judge(f's{n}', folder); at = None; off = [None]*3; top = 0; tide = 255; dark = 0; five = [list(c[:28]) for c in lut.tolist()]; far = 0; Bl = J.blood = Blood(g, 1 if st.up else 0, M); undo = []; kc = None; rows = []
    for f in range(frames):
        g.hold(b.think()); tide = min(tide, g.get('tide')) if st.up else 255; t0 = g.get('tide'); g.run(1); Bl.remember()
        if SHAKE: g.set('shake', 9)
        if f < 90 or g.get("wy") != 128: continue
        cam = camera(g, far)
        if g.get('gst') in (5, 6) or (top and (g.get('bo_on') or cam < far-64)): break      # over, or it has begun anew
        far = cam; now = [g.get('bgp', i) | g.get('bgp', i+1) << 8 for i in range(0, 56, 2)]; dark = 4 if not any(now == c for c in five) else max(0, dark-1)
        if dark: continue                                    # a fade between two places
        if g.get('gst') == 7: top += 1
        if top > 200: break
        J.bar(g, f); s = screen(g); lim = 128 if not st.up else min(128, min(tide, g.get('tide'))-1); tide = t0
        want = []; best = None
        for a_, b_, o_ in undo[::-1]: W[a_, b_] = o_
        undo = []; cm_ = np.frombuffer(bytes(g.ram[0x1000:0x1400]), np.uint8).reshape(32, 32); cam = camera(g, far)
        known = kc is not None
        for (r, c), t in Bl.cells(f, nb).items():
            if st.up:
                if kc is None: continue
                y = r*8+kc; y += (at-64-y+255)//256*256; a_, b_ = slice(y, y+8), slice(c*8, c*8+8)
                if y < 0 or y+8 > len(W): continue
            else: x = (cam-14)//8; x += (c-x) % 32; a_, b_ = slice(r*8, r*8+8), slice(x*8, x*8+8)
            if x > (cam+162)//8 if not st.up else not at-24 < y < at+140: continue      # beside the screen the map may still have the place that was there before
            o_ = W[a_, b_].copy()
            if o_.shape != (8, 8): continue
            Bl.same(f, (a_.start//8, b_.start//8), o_, t, cm_[(r+1) & 31, c] & 3); undo.append((a_, b_, o_)); W[a_, b_] = 28+t
            if r == 15 and not st.up: undo.append((slice(128, 129), b_, o_[7:])); W[128:129, b_] = 28+t[7:]
        if st.up:
            if lim < 8: continue
            for R in ([] if at is None else [range(max(0, at-8), min(len(W)-128, at+8)+1)])+[range(0, len(W)-127)]:      # near the last place, else anywhere
                for k in (0, 3, 2, 1, 4):
                    for y in R:
                        e = int((lut[k][W[y:y+lim:3]] != s[:lim:3]).sum())
                        if best is None or e < best[0]: best = (e, k, y, 0)
                        if not e: break
                    if not best[0]: break
                if not best[0]: break
            e, k, y, dx = best; at = y; rows.append(round(((y-g.get('camy')) & 255)/8)*8 & 255); kc = max(set(rows), key=rows.count) if kc is None and len(rows) > 14 else kc; full = np.full((128, 160), 65535, np.uint16); full[:lim] = s[:lim]; full[:lim, max(0, -dx):160-max(0, dx)] = lut[k][W[y:y+lim, max(0, dx):160+min(0, dx)]]; s = s.copy(); s[lim:] = 65535
            if known: J.look(s, [(k, full)], f, f'row {y} tide {lim}')      # after some of them it is known which row is where: one alone may be shaken by half a cell
            continue
        h = nb*8; cam = camera(g, far)
        for k in (0, 3, 2, 1, 4):
            for dx in range(max(0, cam-14), min(W.shape[1]-160, cam+4)+1):
                for dy in (0, 1):
                    e = int((lut[k][W[h+dy:128+dy, dx:dx+160]] != s[h:128]).sum())
                    if best is None or e < best[0]: best = (e, k, dx, dy)
                    if not e: break
                if not best[0]: break
            if not best[0]: break
        e, k, dx, dy = best; full = s.copy(); full[h:128] = lut[k][W[h+dy:128+dy, dx:dx+160]]; y = 0
        for i, (rows, _, _) in enumerate(st.bands):          # every band of the sky for itself
            z = lut[k][np.hstack([sky[y:y+rows*8]]*2)]; r = s[y:y+rows*8]; m = None
            for x in ([] if off[i] is None else [(off[i]+v) % 256 for v in (0, 1, -1, 2, 3, -2, 4, 5, 6)])+list(range(256)):
                e = int((z[:, x:x+160] != r).sum())
                if m is None or e < m[0]: m = (e, x)
                if not e: break
            off[i] = m[1]; full[y:y+rows*8] = z[:, m[1]:m[1]+160]; y += rows*8
        J.look(s, [(k, full)], f, f'cam {cam}, {dx} {dy}')
    return J.end()
def giant(n, frames, hard, folder):
    import gen_boss as B, gore
    from bot import start, Bot
    m = B.mod(n); D = B.get(n); Q, M, _ = gore.room(D['PAL'], *D['arena']); lut = luts(np.concatenate([D['PAL'], Q[None]])); lut[1][[0, 4, 8, 12]] = lut[0][[0, 4, 8, 12]] if m.ROAM else lut[1][[0, 4, 8, 12]]; w, h = m.W, m.H; A = flat(*D['arena'], 20); F = [flat(ix, o, w) for ix, o, _ in D['film']]; bg = 0; c0, r0 = m.AT
    if not m.ROAM: Z = [np.concatenate([A[:r0*8], np.hstack([A[r0*8:(r0+h)*8, :c0*8], x[:128-r0*8], A[r0*8:(r0+h)*8, (c0+w)*8:]]), A[(r0+h)*8:]]) for x in F]; assert Z[0].shape == (128, 160)
    else: F += [x[:, ::-1] for x in F]
    pad = lambda z: np.vstack([np.hstack([z[:, :8], z]), np.hstack([z[-1:, :8], z[-1:]])])      # shaken, a room shows its left edge and its last line twice
    A = pad(A); Z = [] if m.ROAM else np.array([pad(z) for z in Z]); A0 = A.copy(); Z0 = Z if m.ROAM else Z.copy()
    g = start(0, n, 0, 1, diff=hard); L.m_objs(g.m, 1); g.watch(); b = Bot(g); J = Judge(f'g{n}', folder); last = 0; hp = 0; Bl = J.blood = Blood(g, 2, M); was = {}
    for f in range(frames):
        g.hold(b.think()); g.run(1); Bl.remember()
        if SHAKE: g.set('shake', 9)
        if f < 110 or g.get("wy") != 128: continue
        if g.get('gst') == 4: hp += 1
        if hp > 150 or g.get('gst') in (5, 6): break
        J.bar(g, f); s = screen(g); best = None; now = Bl.cells(f)
        for r, c in set(was)-set(now):
            for x in {c*8+8, 0 if c == 0 else c*8+8}:
                A[r*8:r*8+8, x:x+8] = A0[r*8:r*8+8, x:x+8]
                if not m.ROAM: Z[:, r*8:r*8+8, x:x+8] = Z0[:, r*8:r*8+8, x:x+8]
        for (r, c), t in now.items():
            if (r, c) in was and (was[r, c] == t).all(): continue
            Bl.same(f, (r, c), A0[r*8:r*8+8, c*8+8:c*8+16], t, 0)
            for x in {c*8+8, 0 if c == 0 else c*8+8}:
                A[r*8:r*8+8, x:x+8] = 28+t
                if not m.ROAM: Z[:, r*8:r*8+8, x:x+8] = 28+t
        was = now
        for k in (0, 3, 2, 1, 4):
            for dx in (0, -1, -2, -3):
                X = slice(8+dx, 168+dx)
                for dy in (0, 1):
                    if m.ROAM: q = (int((lut[k][A[104+dy:128+dy, X]] != s[104:128]).sum())+(0 if hasattr(m, 'CEIL') else int((lut[k][A[:16, X]] != s[:16]).sum())), k, dx, dy)
                    else: e = min((int((lut[k][z[dy:128+dy, X]] != s).sum()), i) for i, z in ((i, Z[i]) for i in [last]+[j for j in range(len(Z)) if j != last])); q = (e[0], k, dx, dy, e[1])
                    if best is None or q[0] < best[0]: best = q
                    if not best[0]: break
                if not best[0]: break
            if not best[0]: break
        k, dx, dy = best[1:4]; X = slice(8+dx, 168+dx); full = s.copy()
        if not m.ROAM: last = best[4]; full = lut[k][Z[last][dy:128+dy, X]]; J.look(s, [(k, full)], f, f'picture {last} {dx} {dy}'); continue
        full[104:128] = lut[k][A[104+dy:128+dy, X]]; full[:16] = lut[k][A[:16, X]]
        if hasattr(m, 'CEIL'): U = np.tile(A[:16, 8:8+m.CEIL*8], (1, 3)); full[:16] = min(((int((c != s[:16]).sum()), o, c) for o in range(m.CEIL*8) for c in [lut[k][U[:, o:o+160]]]), key=lambda v: v[:2])[2]      # its ceiling runs by
        r = s[16:104]; back = lut[k][0]; on = r != back; mm = (int((r != back).sum()), None)
        for k in ((k, 1) if on.any() else ()):               # the giant alone lights up when it is hit
            back = lut[k][0]; on = r != back
            if not on.any() or not mm[0]: break
            ys, xs = np.where(on); T_, B_, L_, R_ = ys.min(), ys.max(), xs.min(), xs.max(); order = [last]+[j for j in range(len(F)) if j != last]
            near = []
            for j in order:
                a = F[j]; vis = lut[k][a] != back; vy, vx = np.where(vis)
                for oy in {B_-vy.max(), T_-vy.min()}:
                    vx = np.where(vis[max(0, -oy):max(0, 88-oy)])[1]      # what the ceiling and the floor leave of it
                    if not len(vx): continue
                    for ox in {L_-vx.min(), R_-vx.max()}:
                        pic = np.full((88, 160), back, np.uint16); y0, y1, u0, u1 = max(0, oy), min(88, oy+h*8), max(0, ox), min(160, ox+w*8)
                        if y0 < y1 and u0 < u1: pic[y0:y1, u0:u1] = lut[k][a[y0-oy:y1-oy, u0-ox:u1-ox]]
                        e = int((pic != r).sum())
                        if e < mm[0]: mm = (e, pic, j, ox, oy)
                        if not e: break
                        if len(near) < 40 and e < 2500: near.append((e, j, ox, oy))
                    if not mm[0]: break
                if not mm[0]: break
            if mm[0]:                                        # partly hidden: where it is can't be read from its outline
                for _, j, ox, oy in sorted(near)[:3]:
                    for u in range(-6, 7):
                        for v in range(-6, 7):
                            pic = np.full((88, 160), back, np.uint16); oy_, ox_ = oy+v, ox+u; y0, y1, u0, u1 = max(0, oy_), min(88, oy_+h*8), max(0, ox_), min(160, ox_+w*8)
                            if y0 < y1 and u0 < u1: pic[y0:y1, u0:u1] = lut[k][F[j][y0-oy_:y1-oy_, u0-ox_:u1-ox_]]
                            e = int((pic != r).sum())
                            if e < mm[0]: mm = (e, pic, j, ox_, oy_)
        if mm[1] is not None: full[16:104] = mm[1]; last = mm[2]
        else: full[16:104] = back
        J.look(s, [(k, full)], f, f'picture {mm[2:] if mm[1] is not None else None} {dx} {dy}')
    return J.end()
def one(a): return (stage if a[0] == 's' else giant)(*a[1:])
if __name__ == '__main__':
    from war import names
    a = sys.argv[1:]+[None]*5; folder = a[3]
    if folder: os.makedirs(folder, exist_ok=True)
    with Pool(14) as p:
        for r in p.map(one, [(k, n, int(a[1] or 3000), int(a[2] or 0), folder) for k, n in names(a[0] or 's1-7,g1-7')]): print(r, flush=True)
