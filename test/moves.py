"""Every move that has a rule of its own, tried out one at a time: does it do what it should? moves.py [folder for pictures] [names]
Each case plays the real stage, waits for (or prepares) the situation, presses the buttons and looks at what became of it."""
import sys
from concurrent.futures import ProcessPoolExecutor as Pool
from gb import *
W = 'RIFLE BREACH DRAGON ARC LONG RIPSAW SWARM FROST'.split()


def begin(stage=0, boss=0, god=1, seg=0, w0=0, w1=1):
    from bot import start, Bot
    g = start(stage, boss, seg, god)
    while g.get('wy') != 128: g.run(1)
    g.run(30); g.set('pl', w0, 0, 'wpn'); g.set('pl', w1, 1, 'wpn'); g.watch(); return g, Bot(g)
def aliens(g): return [i for i in range(12) if g.get('en', i, 'kind') and g.get('er', i)]
def wait_alien(g, b, kinds=None, most=4000):
    """plays on until somebody worth it is on the screen, close to the soldier"""
    for _ in range(most):
        g.hold(b.think()-{'e'}); g.run(1); c = g.get('cur'); x, y = g.get('pl', c, 'x') >> 8, g.get('pl', c, 'y') >> 8
        for i in aliens(g):
            k = g.get('en', i, 'kind'); dx = (g.get('ex', i)-x+128 & 255)-128; dy = (g.get('ey', i)-y+12+128 & 255)-128
            if (kinds is None or k in kinds) and abs(dx) < 50 and abs(dy) < 26 and g.get('pl', c, 'act') < 2 and g.get('en', i, 'st') != 250: return i
    raise SystemExit('nobody came')
def pic(g, L, every=2):
    L.append(g.shot())


def rip(kind):
    g, b = begin(1 if kind < 4 else 4, seg=0); i = wait_alien(g, b, (kind,)); L = []; g.hold(()); c = g.get('cur')
    for j in aliens(g):
        if j != i: g.set('en', 1, j, 'hp')
    g.set('en', 98, i, 'stun'); g.set('en', 5, i, 'hp'); g.set('stag_t', 90); g.set('pl', 200, c, 'heat'); r0, k0, c0 = g.get('rips'), g.get('kills'), g.get('charge'); g.run(5); pic(g, L); a = 0
    g.run(2, 'b'); pic(g, L)
    for n in range(40):
        g.run(1, ()); a = max(a, g.get('pl', c, 'act') == 6 or g.get('rips') > r0)
        if n % 4 == 0: pic(g, L)
    ok = a and g.get('rips') == r0+1 and g.get('kills') > k0 and g.get('pl', c, 'heat') < 60
    return ok, dict(leapt=a, rips=g.get('rips'), kills=g.get('kills')-k0, heat=g.get('pl', c, 'heat'), charge=(c0, g.get('charge')), combo=g.get('combo')), L, g
def stagger():
    """shots alone make them stagger, and one that is left alone gets up again"""
    g, b = begin(1, w1=0); L = []; seen = up = 0
    for _ in range(7000):
        g.hold(b.think()-{'e'}); g.run(1); s = [i for i in aliens(g) if g.get('en', i, 'stun') > 8 and g.get('en', i, 'kind') < 100]
        if s:
            seen += 1; i = s[0]; k, h = g.get('en', i, 'kind'), g.get('en', i, 'hp'); g.hold(()); pic(g, L)
            for n in range(110):
                g.run(1)
                if n % 24 == 0: pic(g, L)
                if g.get('en', i, 'kind') != k: break
                if g.get('en', i, 'stun') == 0: up += g.get('en', i, 'hp') > h; break
            if up: break
    return seen and up, dict(staggered=seen, up_again=up), L, g
def parry():
    L = []; tries = back = 0
    for f in range(12000):                                     # where many of them shoot; another place after a while
        if f % 3000 == 0: g, b = begin((4, 2, 7, 6)[f//3000])
        g.hold(b.think()-{'e'}); g.run(1); c = g.get('cur'); x, y, d = g.get('pl', c, 'x') >> 8, (g.get('pl', c, 'y') >> 8)-13, g.get('pl', c, 'dir')
        if g.get('pl', c, 'act') or g.get('pl', c, 'jam') or 'b' in g.held: continue
        for i in range(32):
            if g.get('sh', i, 'k') in (1, 2, 3) and abs((g.get('sh', i, 'x') >> 8)-(x+(-13 if d else 13))) < 11 and abs((g.get('sh', i, 'y') >> 8)-y) < 12:
                p0 = g.get('parries'); g.hold(()); g.run(1); pic(g, L); g.run(2, 'b'); tries += 1
                for n in range(16):
                    g.run(1, ())
                    if n % 3 == 0: pic(g, L)
                back += g.get('parries') > p0; break
        if tries == 6: break
    return back >= max(3, tries*2//3), dict(tries=tries, sent_back=back, over=g.seen()['over']), L, g
def cover():
    g, b = begin(1); L = []; wait_alien(g, b); g.hold(()); c = g.get('cur'); g.set('charge', 10); g.run(2); g.run(5, 'e'); g.run(3, ()); shots = 0; seen = 0
    for n in range(130):
        g.run(1); seen += g.get('pl', c, 'act') == 11; shots = max(shots, g.get('pl', c, 'shots'))
        if n % 12 == 0: pic(g, L)
    ok = g.get('cur') == c ^ 1 and 70 < seen < 100 and shots > 5 and g.get('pl', c, 'act') == 10
    return ok, dict(frames=seen, shots=shots, now=g.get('pl', c, 'act')), L, g
def fever():
    g, b = begin(1); L = []; g.set('combo', 14); g.set('combo_t', 255); n = 0
    while g.get('combo') < 15 and n < 3000: g.hold(b.think()-{'e'}); g.run(1); g.set('combo', max(14, g.get('combo'))); g.set('combo_t', max(g.get('combo_t'), 100)); n += 1
    g.run(14); on = g.get('fever'); c = g.get('cur'); hot = 0
    for n in range(150):
        g.run(1, 'rb'); g.set('combo_t', max(g.get('combo_t'), 60)); hot = max(hot, g.get('pl', g.get('cur'), 'heat'))
        if n % 15 == 0: pic(g, L)
    g.hold(()); g.set('combo_t', 1); g.run(6); off = not g.get('fever'); return on and off and hot < 40, dict(on=on, off=off, heat=hot), L, g
def link(w):
    """what the partner's weapon w does to a rifle (to the breach gun when it is the rifle's turn)"""
    g, b = begin(1, w0=0, w1=w, seg=0); L = []; seen = {}; c = g.get('cur')
    for n in range(2600):
        g.hold(b.think()-{'e'}); g.run(1); g.set('pl', 0, c, 'heat')
        if g.get('cur') != c: break
        for i in range(12):
            if g.get('en', i, 'kind') in (0, 200): continue
            for f in ('burn', 'cold'):
                if g.get('en', i, f): seen[f] = seen.get(f, 0)+1
        for i in range(16):
            k = g.get('bu', i, 'k')
            if k == 6: seen['rocket'] = 1
            if k == 2: seen['pellet'] = 1
            if k == 1 and g.get('bu', i, 'last') == 254: seen['bounced'] = seen.get('bounced', 0)+1
            if k == 1 and g.get('bu', i, 'hits'): seen['pierce'] = 1
        if any(g.get('fx', i, 'k') == 7 for i in range(14)): seen['zap'] = 1
        if n % 200 == 0: pic(g, L)
    seen['shots'] = g.get('pl', c, 'shots'); want = ('shots', 'pellet', 'burn', 'zap', 'pierce', 'bounced', 'rocket', 'cold')[w]; return want in seen, seen, L, g
def giant(n):
    """stunned, then ripped: how often does a leap reach it from where the bot happens to stand?"""
    g, b = begin(0, n); L = []; hit = miss = opened = 0
    for _ in range(9000):
        g.hold(b.think()-{'e'}); g.run(1)
        if g.get('gst') in (4, 5): break
        opened += g.get('bo_open')
        if g.get('bo_open') and g.get('rip_at') != 255 and g.get('pl', g.get('cur'), 'act') < 2:
            g.run(2, ()); r0, h0 = g.get('rips'), g.get('bo_hp')+256*g.get('bo_hp', 1); g.run(2, 'b')
            for k in range(36):
                g.run(1, ())
                if k % 6 == 0 and hit+miss < 3: pic(g, L)
            if g.get('rips') > r0: hit += 1
            else: miss += 1
    return hit > 0, dict(ripped=hit, missed=miss, frames_open=opened, gst=g.get('gst'), bar=g.get('boss_bar')), L, g

def dead(n):
    """killed at eight moments of its first minute, some of them out of sight: it comes to rest, and stays there until the stage is over"""
    L = []; bad = []; rest = set(); w = lambda g, k: (lambda v: v-65536 if v > 32767 else v)(g.get(k)+256*g.get(k, 1))
    for m in range(8):
        g, b = begin(0, n)
        for _ in range(330+m*97): g.hold(b.think()); g.run(1)
        g.set('bo_hp', 1); g.set('bo_hp', 0, 1); k = 0; ys = []
        while g.get('gst') < 4 and k < 1500: g.hold(b.think()); g.run(1); k += 1
        if g.get('gst') != 4: bad.append((m, 'still alive')); continue
        while g.get('wy') == 128 and g.get('gst') == 4 and len(ys) < 165: ys.append(w(g, 'bys')); g.run(1, ()); len(ys) % 40 == 1 and pic(g, L)
        rest.add(ys[-1]); y0 = min(ys); y1 = max(ys)
        if y1 > 120 or y1-y0 > 40 or ys[-1] != ys[-40]: bad.append((m, y0, y1))
    return not bad, dict(rests_at=sorted(rest), wrong=bad), L, g
def drop():
    """guns fall from capsules in the busiest moments: the badge is never shown before its picture is there"""
    from figures import Eye
    g, b = begin(1); E = Eye(g); wrong = shown = 0; L = []
    for k in range(3000):
        if k % 60 == 0:                                      # a free place for a badge, and one more gun (6: I_GUN), as item_new leaves it
            q = next((i for i in range(6) if not g.get('it', i, 'k')), None); c = next((i for i in range(0, 39) if not g.get('cells', i) and not g.get('cells', i+1)), None)
            if q is not None and c is not None:
                for i in (0, 1): g.set('cells', 1, c+i)
                for f, v in dict(x=g.get('camx')+90 & 255, y=60, t=255, a=k//60 % 8, vy=224, cell=c, sent=0, k=6).items(): g.set('it', v, q, f)
                g.set('it_n', g.get('it_n')+1)
        g.hold(b.think()); g.run(1); w = E.look(True); shown += any(g.get('it', i, 'k') == 6 for i in range(6))
        if w: wrong += 1; pic(g, L, 1); print(k, w) if wrong < 5 else 0
    return shown > 500 and not wrong, dict(pictures=shown, wrong=wrong), L, g


CASES = {**{f'rip{k}': (rip, k) for k in (2, 3, 15)}, 'stagger': (stagger,), 'parry': (parry,), 'cover': (cover,), 'fever': (fever,), **{'link-'+W[w].lower(): (link, w) for w in range(8)}, **{f'giant{n}': (giant, n) for n in range(1, 8)}, **{f'dead{n}': (dead, n) for n in range(1, 8)}, 'drop': (drop,)}
def one(a):
    n, out = a; f, *q = CASES[n]
    try: ok, what, L, g = f(*q)
    except SystemExit as e: return n, False, str(e)
    x = g.seen(); bad = {k: x[k] for k in ('tiles', 'palettes', 'sprites', 'wild', 'over', 'torn') if x[k]}
    if out and L: sheet(L[:40], 8, f'{out}/{n}.png', 1)
    return n, bool(ok) and not bad, f'{what} {bad or ""}'
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else None; names = sys.argv[2:] or list(CASES); fails = 0
    if out: os.makedirs(out, exist_ok=True)
    with Pool(min(12, os.cpu_count()-2)) as p:
        for n, ok, what in p.map(one, [(n, out) for n in names]): fails += not ok; print('ok  ' if ok else 'FAIL', n, what, flush=True)
    sys.exit(fails > 0)
