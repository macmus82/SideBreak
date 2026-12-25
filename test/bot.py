"""Plays the game. It looks at the console's memory like a player looks at the screen, tries a few moves in its head and takes the best one.
skill: how many frames it needs to react (0: at once)."""
import numpy as np
from numba import njit
from gb import *
KP = 200
# what one can do for the next moments: direction, jump (frames A is held), prone, slide
MOVES = np.array([(0, 0, 0, 0), (1, 0, 0, 0), (-1, 0, 0, 0), (0, 14, 0, 0), (1, 14, 0, 0), (-1, 14, 0, 0), (1, 3, 0, 0), (-1, 3, 0, 0), (0, 0, 1, 0), (1, 0, 0, 1), (-1, 0, 0, 1)], np.int64)


@njit(cache=True)
def solid(cm, cx, cy, x, y):
    c = int(x+cx) >> 3 & 31; r = int(y+cy) >> 3 & 31; return cm[r*32+c]
@njit(cache=True)
def tryall(cm, cx, cy, px, py, vy, gnd, run, S, E, M, goal, up, T, wide, tide, low):
    """for each move: what it costs (hits, falls) and what it brings"""
    n = len(M); out = np.zeros(n)
    for i in range(n):
        d, j, pr, sl = M[i]; x, y, v, g = px, py, vy, gnd; cost = 0.; gain = 0.
        if (pr or sl) and not g: out[i] = -1e9; continue
        if j and not g: j = 0; cost += .5
        if j: v = -4.16; g = False
        hs = 0; ty = y
        for t in range(1, T+1):
            sp = run if not sl else max(.6, 2.75-t/16.)
            if sl and t > 25: sp = run
            if pr: sp = 0.
            nx = x+d*sp; tall = 9 if (pr or (sl and t < 26)) else 21; q = nx+4*d
            if d and not ((solid(cm, cx, cy, q, y-9) | solid(cm, cx, cy, q, y-tall)) & 1) and 8 <= nx <= 152:
                if solid(cm, cx, cy, q, y-1) & 1:
                    if g: y = float((int(y+cy)-1 & ~7)-cy); x = nx
                else: x = nx
            v += .19 if (v < 0 and t < j) else (.29 if v > -1.5 or t < j else .66); v = min(v, 4.)
            ny = y+v
            if v < 0:
                if (solid(cm, cx, cy, x-2, ny-21) | solid(cm, cx, cy, x+2, ny-21)) & 1: v = 0.
                else: y = ny
                g = False
            else:
                c = solid(cm, cx, cy, x-3, ny) | solid(cm, cx, cy, x+3, ny); f = float((int(ny+cy) & ~7)-cy)
                if (c & 1) or ((c & 2) and ny-y >= (int(ny+cy) & 7)): y = f; v = 0.; g = True
                else: y = ny; g = False
            if y > (145 if not up else min(tide, 150)) or solid(cm, cx, cy, x, y-2) & 4: cost += 900.; break
            safe = sl and t < 16; ch = y-(4 if pr else 6 if sl and t < 26 else 14)
            if not safe:
                for k in range(len(S)):
                    dx = S[k, 0]+S[k, 2]*t-x; dy = S[k, 1]+S[k, 3]*t-ch
                    if abs(dx) < 5+wide and abs(dy) < 5+wide: cost += 260./(4+t)*(1. if abs(dx) < 5 and abs(dy) < 5 else .35)
                for k in range(len(E)):
                    dx = E[k, 0]+E[k, 4]*t-x; dy = E[k, 1]+E[k, 5]*t-ch
                    if abs(dx) < E[k, 2]+4+wide and abs(dy) < E[k, 3]+8+wide: cost += (300./(6+t))*(1. if abs(dx) < E[k, 2]+4 and abs(dy) < E[k, 3]+8 else .3)
        if goal > 0: gain += (x-px)*.12
        elif goal == 0:                                       # stay where something can be hit: in line, not too close
            b = -30.
            for k in range(len(E)):
                if not E[k, 6]: continue
                dx = abs(E[k, 0]-x); dy = E[k, 1]-(y-17); a = min(abs(dy), abs(abs(dx)-abs(dy)) if dy < 0 else 99., dx+6 if dy < 0 else 99.); b = max(b, -a*.10-abs(dx-62)*.03)
            gain += b*.6
        if up: gain += (py-y)*.25 if g else (py-y)*.05
        if not g and not up: gain -= .4
        out[i] = gain-cost
    return out


# ways to get from one place to stand on to another: direction, frames A is held, frames before steering begins, frame of the ram in the air (0: none)
WAYS = np.array([(d, 0, 0, 0) for d in (1, -1)]+[(d, j, w, a) for d in (1, -1) for j in (3, 9, 16) for w in (0, 9, 17) for a in (0, 14, 24)], np.int64)
@njit(cache=True)
def ride(cm, cx, cy, x, y, way, rv, tide, vey):
    """the soldier's own arithmetic (src/soldier.c) for one way: where it ends (8.8) and how long it takes; ok = 0: fell"""
    d, j, w, a = way; vx = 0; vy = 0; g = True; dash = 0; used = False
    if j: vy = -0x42A; g = False
    for t in range(1, 110):
        want = d*rv if (j == 0 or t > w) else 0
        if a and t == a and not used and not g: dash = 16; used = True; vx = d*0x340; vy = 0
        if dash:
            dash -= 1
            if dash == 0: vx = vx//2; vy = 0
        else:
            by = 0x48 if g else 0x20; e = want-vx; vx = vx+by if e > by else vx-by if e < -by else want
            if vy < 0x400: vy += 0x31 if vy < 0 and t < j else 0x4A
            vy = min(vy, 0x400)
            if vy < -0x180 and t >= j: vy += 0x60
        nx = x+vx; q = (nx >> 8)+4*(1 if vx > 0 else -1); yy = y >> 8
        if vx and 8 <= (nx >> 8) <= 152 and not ((solid(cm, cx, cy, q, yy-9) | solid(cm, cx, cy, q, yy-21)) & 1):
            if solid(cm, cx, cy, q, yy-1) & 1:
                if g and not solid(cm, cx, cy, x >> 8, yy-29) & 1: y = ((((yy+cy)-1) & ~7)-cy) << 8; x = nx
                else: vx = 0
            else: x = nx
        else: vx = 0
        xx = x >> 8; ny = y+vy
        if dash: pass
        elif vy < 0:
            if (solid(cm, cx, cy, xx-2, (y >> 8)-21) | solid(cm, cx, cy, xx+2, (y >> 8)-21)) & 1: vy = 0
            else: y = ny
            g = False
        else:
            c = solid(cm, cx, cy, xx-3, ny >> 8) | solid(cm, cx, cy, xx+3, ny >> 8)
            if (c & 1) or ((c & 2) and (ny >> 8)-(y >> 8) >= (((ny >> 8)+cy) & 7)): y = ((((ny >> 8)+cy) & ~7)-cy) << 8; vy = 0; g = True
            else: y = ny; g = False
        if (y >> 8) > tide or solid(cm, cx, cy, xx, (y >> 8)-2) & 4: return x, y, t, 0
        if g and (j or t >= 6): return x, y, t, 1
    return x, y, t, 0
@njit(cache=True)
def route(cm, cx, cy, px, py, rv, tide, up, vey):
    """the quickest way over what can be seen -> number of the first step to take, how good the end is"""
    W = 40; H = 22; INF = 10**9; cost = np.full((H, W), INF); first = np.full((H, W), -1); done = np.zeros((H, W), np.bool_); best = -1e9; bf = -1; X = np.zeros((H, W), np.int64); Y = np.zeros((H, W), np.int64)
    a, b = (py+cy >> 3 & 31), px >> 2; r0 = py >> 3
    if not (0 <= r0 < H and 0 <= b < W): return -1, -1e9
    cost[r0, b] = 0; X[r0, b] = px << 8; Y[r0, b] = py << 8
    while True:
        m = INF; r = c = -1
        for i in range(H):
            for k in range(W):
                if not done[i, k] and cost[i, k] < m: m = cost[i, k]; r = i; c = k
        if r < 0: break
        done[r, c] = True; sc = (-(Y[r, c] >> 8)*3. if up else (X[r, c] >> 8)*3.)-m*.12
        if sc > best: best = sc; bf = first[r, c]
        for n in range(len(WAYS)):
            if WAYS[n, 3] and vey: continue
            x, y, t, ok = ride(cm, cx, cy, X[r, c], Y[r, c], WAYS[n], rv, tide, vey)
            if not ok: continue
            i = y >> 11; k = x >> 10
            if not (0 <= i < H and 0 <= k < W): continue
            q = m+t+(8 if WAYS[n, 1] else 0)+(25 if WAYS[n, 3] else 0)
            if q < cost[i, k]: cost[i, k] = q; first[i, k] = n if first[r, c] < 0 else first[r, c]; X[i, k] = x; Y[i, k] = y
    return bf, best


class Bot:
    def __init__(s, g, skill=0): s.g = g; s.skill = skill; s.a = 0; s.t = 0; s.plan = 0; s.keys = set(); s.hist = []; s.last = 0; s.stuck = 0; s.px = 0; s.tap = 0; s.side = 1; s.way = None; s.wt = 0; s.lastcam = 0; s.still = 0; s.routes = 0; s.wait = 0; s.hadb = False
    def ram(s, a, n): return np.ctypeslib.as_array(s.g.ram, (0x2000,))[a-0xC000:a-0xC000+n].copy()
    def see(s):
        g = s.g; cx, cy = g.get('camx'), g.get('camy'); rel = lambda v, c: ((v-c) & 255)-(256 if ((v-c) & 255) > 215 else 0); cur = g.get('cur'); me = {f: g.get('pl', cur, f) for f in 'x y vy act gnd wpn air hp inv dir sel'.split()}
        s.me = me; s.cur = cur; s.cx, s.cy = cx, cy; s.x = rel(me['x'] >> 8, cx); s.y = rel(me['y'] >> 8, cy) if (me['y'] >> 8) else 0; s.gst = g.get('gst'); s.up = g.get('up_'); s.cm = s.ram(0xD000, 1024); s.boss = g.get('bo_on')
        S = []
        q = s.ram(0xC480, 256).reshape(32, 8)
        for r in q:
            if r[0] and not r[0] & 4: S.append((rel(int(r[4]), cx), rel(int(r[7]), cy) if int(r[7]) < 250 else 0, (int(r[2])-(256 if r[2] > 127 else 0))/16., (int(r[5])-(256 if r[5] > 127 else 0))/16.))
        s.S = np.array(S, float).reshape(-1, 4); E = []; ex, ey, er, eh = (s.ram(a, 16).astype(int) for a in (0xC400, 0xC410, 0xC420, 0xC430)); en = s.ram(0xC700, 384).reshape(12, 32)
        s.old = (getattr(s, 'old', [])+[(ex, ey)])[-5:]; ox, oy = s.old[0]; m = max(1, len(s.old)-1); sg = lambda v: ((int(v)+128) & 255)-128
        for i in range(12):
            if er[i] and en[i][0]: vx = int(en[i][8]); vy = int(en[i][9]); part = en[i][0] == 200; E.append((rel(int(ex[i]), cx), rel(int(ey[i]), cy), er[i], eh[i], sg(ex[i]-ox[i])/m if part and abs(sg(ex[i]-ox[i])) < 24 else 0 if part else (vx-(256 if vx > 127 else 0))/16., sg(ey[i]-oy[i])/m if part and abs(sg(ey[i]-oy[i])) < 24 else 0 if part or not en[i][17] & 2 else (vy-(256 if vy > 127 else 0))/16., 1., en[i][0]))
        s.E = np.array(E, float).reshape(-1, 8)
    def aim(s):
        """direction keys for the best shot from here, or None"""
        best = None
        for e in s.E:
            dx, dy = e[0]-s.x, e[1]-(s.y-17); r = e[2]+3; h = e[3]+3; adx = abs(dx); k = 'r' if dx > 0 else 'l'
            if adx > 150: continue
            if abs(dy) < h: c = (adx, {k})
            elif dy < 0 and adx < r+2: c = (abs(dy), {'u'})
            elif dy < 0 and abs(adx-abs(dy)) < r+h: c = (adx*1.2, {'u', k})
            elif dy > 0 and adx < r and not s.me['gnd']: c = (dy, {'d'})
            elif dy > 0 and abs(adx-dy) < r+h: c = (adx*1.2, {'d', k})
            else: continue
            if best is None or c[0] < best[0]: best = c
        return best and best[1]
    def think(s):
        """what the hands do; and when somebody staggers within reach, a tap on B finishes it"""
        k = s.plan_(); s.wait = s.wait+1 if s.g.get('rip_at') != 255 and s.me['act'] < 2 else 0
        if s.wait > 5+s.skill: k = k-{'b'} if s.hadb else k | {'b'}
        s.hadb = 'b' in k; return k
    def plan_(s):
        s.see(); g = s.g; me = s.me; s.t += 1; act = me['act']
        if s.gst in (4, 5, 6) or act > 8: return set()
        if s.skill: s.hist.append((s.S, s.E)); S, E = s.hist[0]; s.hist = s.hist[-s.skill:]
        else: S, E = s.S, s.E
        r = s.travel()
        if r is not None: return r
        r = s.brave()
        if r is not None: return r
        goal = 1 if s.gst in (0, 7) else 0; run = 1.22 if s.cur == 0 else 1.375
        if s.up: goal = 2
        near = E[(np.abs(E[:, 0]-s.x) < 74) & (E[:, 0] < 170)] if len(E) else E
        if goal == 1 and len(near) and s.stuck < 90: goal = 0 if len(near) > 1 or near[0, 0] > s.x+20 else 1
        low = 0; tide = g.get('tide'); v = tryall(s.cm, s.cx, s.cy, float(s.x), float(s.y), me['vy']/256., bool(me['gnd']), run, S, E, MOVES, goal, bool(s.up), 34 if goal != 2 else 40, 1.5, tide, low)
        if goal == 0 and s.gst == 0: v += np.array([0, .8, -.4, 0, .5, -.3, .5, -.3, 0, .2, -.2])
        if s.up: v = s.climb(v)
        i = int(v.argmax()); d, j, pr, sl = MOVES[i]; k = set()
        if s.a: s.a -= 1
        if me['gnd'] and act <= 1:
            if j and not s.last: s.a = int(j)
            if sl and not s.last: k |= {'d'}; s.a = 2
        elif not me['gnd'] and v[0] < -20 and me['air'] and not s.last and s.a == 0 and not me['inv']: s.a = 2; k |= {'u'} if s.cur else set()      # in trouble in the air
        if d: k.add('r' if d > 0 else 'l')
        if pr: k.add('d')
        w = s.aim(); fire = False
        if w:
            fire = True; h = w & {'l', 'r'}
            if not d and not pr: k |= w
            elif d and h == ({'r'} if d > 0 else {'l'}): k |= w & {'u', 'd'} if not sl else set()
            elif d and v.max()-v[0] < 1.: k -= {'l', 'r'}; k |= w
            if v[0] < -8 and d: k = (k-w) | {'r' if d > 0 else 'l'}
        if s.a: k.add('a')
        if 'd' in k and 'a' in k and not sl: k.discard('d')
        s.last = 'a' in k
        if fire or (goal == 1 and s.t % 40 < 20): k.add('b')
        if g.get('charge') == 240 and len(E) and (len(E) > 3 or s.boss or me['hp'] < 3): s.tap = 6
        if s.tap: s.tap -= 1; k |= {'e'} if s.tap > 2 else set()
        elif me['hp'] == 1 and g.get('pl', s.cur ^ 1, 'hp') > 2 and not g.get('pl', s.cur, 'swap') and me['sel'] == 0 and g.get('charge') < 240: s.tap = 6
        s.stuck = s.stuck+1 if abs(s.x-s.px) < .5 and goal else 0; s.px = s.x if s.stuck < 2 else s.px
        return k
    def brave(s):
        """an ambush that doesn't end because everybody keeps their distance: go there, lie down, shoot"""
        g = s.g; q = (g.get('kills'), g.get('kills', 1), s.gst)
        if q != getattr(s, 'last_k', None) or s.gst not in (1, 2): s.last_k = q; s.quiet = 0; return None
        s.quiet += 1
        if s.quiet < 480 or s.quiet % 400 > 300 or not len(s.E) or s.me['act'] > 1 or s.me['hp'] < 2: return None
        i = int(np.abs(s.E[:, 0]-s.x).argmin()); dx = s.E[i, 0]-s.x; dy = s.E[i, 1]-(s.y-8); side = {'r' if dx > 0 else 'l'}; k = s.quiet % 60; s.last = False
        if dy > 14 and s.me['gnd'] and k < 4: s.last = True; return {'d', 'a'} if k > 1 else {'d'}
        if abs(dx) > 34: s.last = k in range(30, 42); return side | {'b'} | ({'a'} if s.last else set())
        return side if k < 3 else {'d', 'b'} if dy > -8 else side | {'u', 'b'}
    def travel(s):
        """when the screen has not moved for a while: follow the route"""
        g = s.g; me = s.me; cam = g.get('cam')+256*g.get('cam', 1)
        if abs(cam-s.lastcam) > 7: s.lastcam = cam; s.still = 0
        elif s.gst in (0, 7): s.still += 1
        rv = 0x138 if s.cur == 0 else 0x160
        if s.gst == 7 and not s.up and s.x > 118 and me['act'] < 2: s.way = None; s.last = s.t % 40 < 12; return {'r', 'b'} | ({'a'} if s.last else set())
        if s.way is None:
            if s.gst not in (0, 7) or s.boss or not me['gnd'] or me['act'] > 1 or s.still < (50 if s.up else 110) or s.still % 700 > 600: return None
            tide = min(148, g.get('tide')-2) if s.up else 146; n, b = route(s.cm, s.cx, s.cy, s.x, s.y, rv, tide, bool(s.up), s.cur == 1)
            if n < 0: return None
            s.way = WAYS[n]; s.wt = 0; s.routes += 1
        d, j, w, a = (int(v) for v in s.way); s.wt += 1; k = set()
        if s.wt > 1 and me['act'] > 5: s.way = None; return None
        if j and s.wt == 1 and s.last: s.wt = 0; s.last = False; return set()
        if j == 0: k = {'r' if d > 0 else 'l'}; end = s.wt >= 6
        else:
            if s.wt <= j: k.add('a')
            if s.wt > w: k.add('r' if d > 0 else 'l')
            if a and s.wt >= a and s.wt < a+3 and not me['gnd']: k.add('a')
            end = s.wt > 3 and me['gnd']
        if s.wt % 4 < 3: k.add('b')
        q = s.aim()
        if q and 'u' in q and s.wt > w: k.add('u')
        if end or s.wt > 110: s.way = None
        s.last = 'a' in k; return k
    def climb(s, v):
        """upwards: which ledge next, and from where to jump"""
        fx = s.x; row = lambda y: int(y+s.cy) >> 3 & 31; m = s.cm.reshape(32, 32); y0 = s.y; best = None
        for dy in range(8, 48, 8):
            r = row(y0-dy)
            for c in range(1, 19):
                if m[r, c] & 3 and not (m[r-1 & 31, c] | m[r-2 & 31, c]) & 5 and m[r, c-1 if c > 1 else c] | m[r, c+1]:
                    x = c*8+4; q = dy*1.6-abs(x-fx)*.55
                    if m[r, c] & 1 and m[r+1 & 31, c] & 1: q -= 6*(abs(x-fx) < 10)
                    if best is None or q > best[0]: best = (q, x, dy)
        if best is None or not s.me['gnd']:
            if best: v = v+np.array([0, 1, -1, 0, 1, -1, 1, -1, 0, 0, 0])*np.sign(best[1]-fx)*min(1, abs(best[1]-fx)/6)
            return v
        d = best[1]-fx
        if abs(d) < 40: v = v+np.where(MOVES[:, 1] == 14, 4, 0)
        return v+MOVES[:, 0]*np.sign(d)*(2.5 if abs(d) > 5 else 0)
    def play(s, n, every=1, stop=None):
        for i in range(n):
            if i % every == 0: s.g.hold(s.think())
            s.g.run(1)
            if stop and stop(): return i
        return n
def start(stage=0, boss=0, seg=0, god=0, gore=None, **v):
    """gore: 0 none, 1 bloody, 2 brutal; left out, it is what GORE says, or that of a new cartridge"""
    g = GB(boot=0); gore = os.environ.get('GORE') if gore is None else gore
    def want(): g.set('dbg_stage', stage); g.set('dbg_boss', boss); g.set('dbg_seg', seg); g.set('dbg_god', god); [g.set(k, x) for k, x in v.items()]
    for _ in range(230): want(); g.run(1)
    if gore is not None:
        for _ in range(200):                                 # the options have been read
            if g.get('opt') == 23 and g.get('gore') == 2: break
            want(); g.run(1)
        g.set('opt', (39, 7, 23)[int(gore)]); g.set('gore', int(gore))
    return g
if __name__ == '__main__':                                    # bot.py out.png stage seg boss frames every god
    a = sys.argv; st, sg, bo, n, ev, god = [int(x) for x in a[2:8]]; g = start(st, bo, sg, god); g.watch(); b = Bot(g); ims = []
    for i in range(n):
        g.hold(b.think()); g.run(1)
        if i % ev == 0: ims.append(g.shot())
    sheet(ims, 8, a[1], 1)
    print(g.seen(), dict(gst=g.get('gst'), cam=g.get('cam')+256*g.get('cam', 1), hurts=g.get('hurts'), kills=g.get('kills'), skipped=g.get('skipped')+256*g.get('skipped', 1), hp=[g.get('pl', i, 'hp') for i in (0, 1)], bar=g.get('boss_bar'), secs=g.get('secs')))
