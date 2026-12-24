"""Plays the game. It looks at the console's memory like a player looks at the screen, tries a few moves in its head and takes the best one.
skill: how many frames it needs to react (0: at once)."""
import numpy as np
from numba import njit
from gb import *
KP = 200
# what one can do for the next moments: direction, jump (frames A is held), prone, slide
MOVES = np.array([(0, 0, 0, 0), (1, 0, 0, 0), (-1, 0, 0, 0), (0, 14, 0, 0), (1, 14, 0, 0), (-1, 14, 0, 0), (1, 3, 0, 0), (-1, 3, 0, 0), (0, 0, 1, 0), (1, 0, 0, 1), (-1, 0, 0, 1)], np.int64)
RL = (2, 1, 2, 3, 3, 2, 1, 2)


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


class Bot:
    def __init__(s, g, skill=0): s.g = g; s.skill = skill; s.a = 0; s.t = 0; s.plan = 0; s.keys = set(); s.hist = []; s.last = 0; s.stuck = 0; s.px = 0; s.tap = 0; s.side = 1; s.goal_x = None
    def ram(s, a, n): return np.ctypeslib.as_array(s.g.ram, (0x2000,))[a-0xC000:a-0xC000+n].copy()
    def see(s):
        g = s.g; cx, cy = g.get('camx'), g.get('camy'); rel = lambda v, c: ((v-c) & 255)-(256 if ((v-c) & 255) > 215 else 0); cur = g.get('cur'); me = {f: g.get('pl', cur, f) for f in 'x y vy act gnd wpn heat jam rl air hp inv dir sel'.split()}
        s.me = me; s.cur = cur; s.cx, s.cy = cx, cy; s.x = rel(me['x'] >> 8, cx); s.y = rel(me['y'] >> 8, cy) if (me['y'] >> 8) else 0; s.gst = g.get('gst'); s.up = g.get('up_'); s.cm = s.ram(0xD000, 1024); s.boss = g.get('bo_on')
        S = []
        q = s.ram(0xC480, 256).reshape(32, 8)
        for r in q:
            if r[0] and not r[0] & 4: S.append((rel(int(r[4]), cx), rel(int(r[7]), cy) if int(r[7]) < 250 else 0, (int(r[2])-(256 if r[2] > 127 else 0))/16., (int(r[5])-(256 if r[5] > 127 else 0))/16.))
        s.S = np.array(S, float).reshape(-1, 4); E = []; ex, ey, er, eh = (s.ram(a, 16) for a in (0xC400, 0xC410, 0xC420, 0xC430)); en = s.ram(0xC700, 384).reshape(12, 32)
        for i in range(12):
            if er[i] and en[i][0]: vx = int(en[i][8]); vy = int(en[i][9]); part = en[i][0] == 200; E.append((rel(int(ex[i]), cx), rel(int(ey[i]), cy), er[i], eh[i], 0 if part else (vx-(256 if vx > 127 else 0))/16., 0 if part or not en[i][17] & 2 else (vy-(256 if vy > 127 else 0))/16., 1.))
        s.E = np.array(E, float).reshape(-1, 7)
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
        s.see(); g = s.g; me = s.me; s.t += 1; act = me['act']
        if s.gst > 5 or act > 7: return set()
        if s.skill: s.hist.append((s.S, s.E)); S, E = s.hist[0]; s.hist = s.hist[-s.skill:]
        else: S, E = s.S, s.E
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
        if me['jam']:
            q = ((me['rl'] & 127)-8 >> 1)-(RL[me['wpn']] << 3)+1
            if not me['rl'] & 128 and 4 <= q <= 6 and me['rl'] > 8: k.add('b')
        elif fire or (goal == 1 and s.t % 40 < 20): k.add('b')
        if g.get('charge') == 240 and len(E) and (len(E) > 3 or s.boss or me['hp'] < 3): s.tap = 6
        if s.tap: s.tap -= 1; k |= {'e'} if s.tap > 2 else set()
        elif me['hp'] == 1 and g.get('pl', s.cur ^ 1, 'hp') > 2 and not g.get('pl', s.cur, 'swap') and me['sel'] == 0 and g.get('charge') < 240: s.tap = 6
        s.stuck = s.stuck+1 if abs(s.x-s.px) < .5 and goal else 0; s.px = s.x if s.stuck < 2 else s.px
        return k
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
def start(stage=0, boss=0, seg=0, god=0, **v):
    g = GB(boot=0)
    for _ in range(230): g.set('dbg_stage', stage); g.set('dbg_boss', boss); g.set('dbg_seg', seg); g.set('dbg_god', god); [g.set(k, x) for k, x in v.items()]; g.run(1)
    return g
if __name__ == '__main__':                                    # bot.py out.png stage seg boss frames every god
    a = sys.argv; st, sg, bo, n, ev, god = [int(x) for x in a[2:8]]; g = start(st, bo, sg, god); g.watch(); b = Bot(g); ims = []
    for i in range(n):
        g.hold(b.think()); g.run(1)
        if i % ev == 0: ims.append(g.shot())
    sheet(ims, 8, a[1], 1)
    print(g.seen(), dict(gst=g.get('gst'), cam=g.get('cam')+256*g.get('cam', 1), hurts=g.get('hurts'), kills=g.get('kills'), skipped=g.get('skipped')+256*g.get('skipped', 1), hp=[g.get('pl', i, 'hp') for i in (0, 1)], bar=g.get('boss_bar'), secs=g.get('secs')))
