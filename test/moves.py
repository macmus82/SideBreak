"""Every move that has a rule of its own, tried out one at a time: does it do what it should? moves.py [folder for pictures] [names]
Each case plays the real stage, waits for (or prepares) the situation, presses the buttons and looks at what became of it."""
import os, re, sys
from concurrent.futures import ProcessPoolExecutor as Pool
from gb import *
W = 'PISTOL SHOTGUN RIPPER MACHINE RIFLE BAZOOKA ROTARY GRENADE'.split()
K = {k: i+1 for i, k in enumerate('mite hound spitter ram snapper eel wasp leaper husk stalker bloomer puffer slag borer guard shielder drone priest brute sapper nest turret capsule eyebud runner sniper gren commando jet heavy'.split())}
GUNNERS = [K[k] for k in 'guard sniper gren jet'.split()]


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


def rip(kind, stage, seg):
    """a big one that staggers is finished by hand"""
    g, b = begin(stage, seg=seg); i = wait_alien(g, b, (K[kind],), 6000); L = []; g.hold(()); c = g.get('cur')
    for j in aliens(g):
        if j != i: g.set('en', 1, j, 'hp')
    for _ in range(400):                                     # walk up to it, as a player would
        d = (g.get('en', i, 'x')-g.get('pl', c, 'x')) >> 8; d = (d+128 & 255)-128
        if abs(d) < 40 and g.get('pl', c, 'act') == 0: break
        g.set('en', 60, i, 'hp'); g.run(1, 'r' if d > 0 else 'l')
    g.set('en', 98, i, 'stun'); g.set('en', 5, i, 'hp'); g.set('stag_t', 90); r0, k0, c0 = g.get('rips'), g.get('kills'), g.get('charge'); g.run(5); pic(g, L); a = 0
    g.run(2, 'b'); pic(g, L)
    for n in range(40):
        g.run(1, ()); a = max(a, g.get('pl', c, 'act') == 6 or g.get('rips') > r0)
        if n % 4 == 0: pic(g, L)
    ok = a and g.get('rips') == r0+1 and g.get('kills') > k0
    return ok, dict(leapt=a, rips=g.get('rips'), kills=g.get('kills')-k0, charge=(c0, g.get('charge')), combo=g.get('combo')), L, g
def stagger():
    """shots alone make a big one stagger, and when it is left alone it gets up again"""
    g, b = begin(5, seg=6, w0=4, w1=4); L = []; seen = up = 0
    for _ in range(9000):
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
        if g.get('pl', c, 'act'): continue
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
        g.run(1, 'rb'); g.set('combo_t', max(g.get('combo_t'), 60)); hot = max(hot, g.get('pl', g.get('cur'), 'cool')) if g.get('pl', g.get('cur'), 'hot') and n > 12 else hot
        if n % 15 == 0: pic(g, L)
    g.hold(()); g.set('combo_t', 1); g.run(6); off = not g.get('fever'); return on and off and 0 < hot < 7, dict(on=on, off=off, steps_between_shots=hot), L, g
def link(w, seg=0):
    """what the partner's weapon w does to the pistols. An ordinary soldier falls to the first shot and shows nothing of it: without a tougher one another place is tried"""
    g, b = begin(1, w0=0, w1=w, seg=seg); L = []; seen = {}; c = g.get('cur'); gone = 0
    for n in range(2600):
        g.hold(b.think()-{'e'}); g.run(1); g.set('pl', 0, c, 'wpn'); g.set('pl', 0, c, 'rapid'); g.set('combo', 0)
        if g.get('cur') != c: break
        if g.get('pl', c, 'cool') and not g.get('pl', c, 'hot'): seen['between'] = max(seen.get('between', 0), g.get('pl', c, 'cool'))
        for i in range(16):
            k = g.get('bu', i, 'k')
            if k in (2, 4, 7): seen[{2: 'pellet', 4: 'blade', 7: 'grenade'}[k]] = 1
            if k == 1 and g.get('bu', i, 'dmg') == 9: seen['harder'] = 1
            if k == 1 and g.get('bu', i, 'hits'): seen['pierce'] = 1
        if any(g.get('fx', i, 'k') == 7 and g.get('fx', i, 't') == 12 for i in range(14)) and not gone: seen['burst'] = 1          # a burst that isn't the puff of a fallen soldier
        gone = any(g.get('en', i, 'kind') and g.get('en', i, 'st') == 249 and g.get('en', i, 't') < 5 for i in range(12))
        if n % 200 == 0: pic(g, L)
    seen['shots'] = g.get('pl', c, 'shots'); want = ('', 'pellet', 'blade', '', 'pierce', 'burst', 'harder', 'grenade')[w]; ok = want in seen if want else seen.get('between') == 7
    return (ok, dict(seen, pictures=n+1, piece=seg), L, g) if ok or seg > 7 else link(w, seg+4)
def gun(w, mk=0):
    """hold B with weapon w: shots of the right kind fly right across the screen, never stop coming, and somebody falls"""
    g, b = begin(1, w0=w, w1=0); L = []; c = g.get('cur'); g.set('pl', mk, c, 'mk'); far = 0; kinds = set(); k0 = g.get('kills'); born = {}; gap = quiet = 0
    for n in range(500):
        g.run(1, 'b' if n < 420 else 'rb'); live = 0; g.set('pl', w, c, 'wpn')
        for i in range(16):
            k = g.get('bu', i, 'k')
            if k:
                live = 1; x = g.get('bu', i, 'x') >> 8; t = g.get('bu', i, 't'); o = born.get(i)
                if o is None or o[0] != k or t > o[2]: born[i] = (k, x, t)
                else: born[i] = (k, o[1], t); far = max(far, abs((x-o[1]+128 & 255)-128))
                kinds.add(k)
            else: born.pop(i, None)
        quiet = 0 if live else quiet+1; gap = max(gap, quiet)
        if n % 14 == 0: pic(g, L)
    want = (1, 2, 4, 1, 1, 6, 1, 7)[w]; return want in kinds and far > 90 and g.get('kills') > k0 and gap < 40, dict(kinds=sorted(kinds), furthest=far, kills=g.get('kills')-k0, longest_pause=gap), L, g
def lives(n):
    """both down: they get up where they are while there are lives left, then it is over"""
    g, b = begin(1, god=0); L = []; g.set('lives', n); up = 0; cams = []
    for k in range(n+1):
        for i in (0, 1): g.set('pl', 0, i, 'hp'); g.set('pl', 10, i, 'act'); g.set('pl', 0, i, 't')
        for f in range(90):
            g.run(1, ())
            if f % 15 == 0: pic(g, L)
            if g.get('gst') == 5: return up == n, dict(got_up=up, over_after=k), L, g
        up += g.get('pl', g.get('cur'), 'hp') == g.get('pl', g.get('cur'), 'hpmax') and g.get('lives') == n-k-1 and g.get('pl', g.get('cur'), 'act') < 6 and g.get('pl', g.get('cur'), 'inv') > 20
    return False, dict(got_up=up, gst=g.get('gst')), L, g
def badge(a):
    """9: rapid fire, 10: the barrier, 11: one more life. Dropped on the soldier's head"""
    g, b = begin(1, god=0, seg=4); L = []; c = g.get('cur'); l0 = g.get('lives'); cool = {0: 0, 1: 0}; hurts = g.get('hurts'); k0 = g.get('kills'); held = 0
    for n in range(420):
        g.run(1, 'b' if a == 9 else 'r')
        if a == 9: cool[n > 200] = max(cool[n > 200], g.get('pl', c, 'cool'))
        if n == (100 if a == 9 else 4):
            for f, v in dict(x=(g.get('pl', c, 'x') >> 8), y=(g.get('pl', c, 'y') >> 8)-10, t=255, a=a, vy=0, cell=255, sent=0, k=6).items(): g.set('it', v & 255, 0, f)
            g.set('it_n', g.get('it_n')+1)
        held += g.get('pl', c, 'shield') > 0
        if n % 20 == 0: pic(g, L)
    ok = cool[1] < cool[0] if a == 9 else held > 380 and g.get('hurts') == hurts and g.get('kills') > k0 if a == 10 else g.get('lives') == l0+1
    return ok, dict(steps_between_shots=cool, barrier=held, hurts=g.get('hurts')-hurts, ran_over=g.get('kills')-k0, lives=(l0, g.get('lives'))), L, g
def troops(stage):
    """every kind of soldier in a stage does what he is there for: shows his pictures, shoots, falls back when hit and is gone a moment later"""
    pics = {}; fell = {}; long_ = 0; there = {}; shots = 0; L = []; age = {}
    for seg in (0, 4, 8):
        g, b = begin(stage, seg=seg)
        for n in range(2000):
            g.hold(b.think()-{'e'}); g.run(1)
            if g.get('gst') == 7: break
            for i in range(12):
                k = g.get('en', i, 'kind')
                if k in (0, 200) or not (k >= K['runner'] or k in (K['guard'], K['shielder'])): age.pop(i, 0); continue
                pics.setdefault(k, set()).add(g.get('en', i, 'shown')); there[k] = there.get(k, 0)+1
                if g.get('en', i, 'st') == 249: fell[k] = fell.get(k, 0)+(i not in age); age[i] = age.get(i, 0)+(not g.get('stop_t') and not g.get('slow_t')); long_ = max(long_, age[i])
                else: age.pop(i, 0)
            if n % 150 == 0: pic(g, L)
    N = {v: k for k, v in K.items()}; need = dict(runner=6, guard=4, sniper=4, gren=4, commando=12, jet=5, heavy=9, shielder=9); few = {N[k]: len(v-{255}) for k, v in pics.items() if len(v-{255}) < need[N[k]] and there[k] > 700}
    return not few and long_ < (40, 130, 250)[g.get('gore')] and len(fell) >= 4, dict(too_few=few, pictures={N[k]: len(v-{255}) for k, v in pics.items()}, fell={N[k]: v for k, v in fell.items()}, longest=long_), L, g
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
                for f, v in dict(x=g.get('camx')+90 & 255, y=60, t=255, a=(0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11)[k//60 % 11], vy=224, cell=c, sent=0, k=6).items(): g.set('it', v, q, f)
                g.set('it_n', g.get('it_n')+1)
        g.hold(b.think()); g.run(1); w = E.look(True); shown += any(g.get('it', i, 'k') == 6 for i in range(6))
        if w: wrong += 1; pic(g, L, 1); print(k, w) if wrong < 5 else 0
    return shown > 500 and not wrong, dict(pictures=shown, wrong=wrong), L, g

def bled(g):
    """how many cells wear the colours of the blood: on the way up those on the screen, for a row below it has no tiles any more"""
    from ground import direct_
    v = direct_(g, 3); u = g.get('up_'); return sum(v[0x3800+r*32+c] & 7 == 7 for r in ([(g.get('camy')+7 >> 3)+i & 31 for i in range(16)] if u else range(16)) for c in range(20 if u else 32))
def ways(go):
    """every way to go, by every weapon. Off: not a drop. Bloody: a head or an arm at most, and the legs stay on. Brutal: all of it"""
    N = 'none fall stand legs crawl dance lie gone'.split(); seen = {}; L = []; most = blood = drops = burst = trod = 0; mach = [K[k] for k in 'drone sapper turret capsule'.split()]; odd = 0
    from bot import start, Bot
    for stage, w in ((1, 0), (2, 1), (4, 2), (6, 3), (1, 4), (6, 4), (1, 5), (2, 6), (4, 7)):
        g = start(stage, 0, 1, 1, gore=go); g.watch(); b = Bot(g); was = [0]*12; kinds = [0]*12
        for n in range(1500):
            if n % 30 == 0: [g.set('pl', w, q, 'wpn') for q in (0, 1)]
            g.hold(b.think()-{'e'}); g.run(1); m = 0
            if g.get('gst') == 7: break
            for i in range(12):
                k = g.get('en', i, 'kind'); c = g.get('cs_', i) if k else 0; m += c > 127; c &= 15
                if c and c != was[i]: seen[N[c]] = seen.get(N[c], 0)+1; odd += k in mach; c in (2, 3, 4, 5) and len(L) < 40 and pic(g, L)
                trod += was[i] in (2, 3, 4) and not k; was[i] = c
            most = max(most, m); G = bytes(g.ram[0x1F50:0x1FD0])[::8]; drops = max(drops, sum(1 for x in G if x)); burst += sum(1 for x in G if x) > 10
            if n % 100 == 99: blood = max(blood, bled(g))
        x = g.seen()
        if any(x[k] for k in ('tiles', 'palettes', 'sprites', 'wild', 'over', 'torn')): break
    want = {0: set(), 1: {'fall', 'dance'}, 2: {'fall', 'stand', 'legs', 'crawl', 'dance', 'lie'}}[go]; no = {0: set(N), 1: {'legs', 'crawl'}, 2: set()}[go]
    ok = want <= set(seen) and not no & set(seen) and not odd and most <= go+1 and (blood > 20 and drops > 3 if go else not blood and not drops)
    return ok, dict(ways=seen, cells_with_blood=blood, pieces_in_the_air=drops, long_ones=most, machines=odd, cut_short=trod), L, g
def jolt(go, kind='guard', stage=1, seg=0):
    """what a bullet does to one who lives: he goes back, away from the gun, bent by it, and does nothing else meanwhile; the big ones are only shaken. With and without blood"""
    from bot import start, Bot
    L = []; what = {}; ok = 1; big = kind == 'heavy'
    for w in (0, 1, 3, 4, 6):
        far = seen = n = 0; back = 1; X = lambda: g.get('en', i, 'x')
        for st, sg in [(k, m) for m in range(5, 13, 2) for k in (1, 2, 4, 5)] if big else [(stage, k) for k in range(seg, 16, 2)]:      # another place, until there was enough to see
            if n > 20: break
            g = start(st, 0, sg, 1, gore=go); g.watch(); b = Bot(g)
            while g.get('wy') != 128: g.run(1)
            for q in (0, 1): g.set('pl', w, q, 'wpn')
            i = level(g, b, K[kind], 2500)
            if i is None: continue
            c = g.get('cur'); g.hold(()); first = kg_struck(g, kind)
            for _ in range(500):
                for j in aliens(g):
                    if j != i: g.set('en', 1, j, 'hp')
                if g.get('en', i, 'kind') != K[kind]: break
                d = ((g.get('en', i, 'x')-g.get('pl', c, 'x')) >> 8)+128 & 255; d -= 128
                if abs(d) > 100: break
                g.set('en', 100, i, 'hp'); g.set('en', 0, i, 'stun'); x0 = X()
                g.run(1, ('r' if d > 0 else 'l') if g.get('pl', c, 'dir') != (d < 0) else 'b' if abs(d) > 30 else 'l' if d > 0 else 'r'); g.set('pl', w, c, 'wpn')
                if g.get('en', i, 'jolt') > 1:
                    n += 1; dx = (X()-x0+32768 & 65535)-32768; far = max(far, abs(dx)); seen += first <= g.get('en', i, 'shown') < first+3; back &= dx == 0 or big or (dx > 0) == (d > 0) or abs(d) < 14 or g.get('en', i, 'jolt') > 8      # 9: the bullet has only just come in, that was still his own step
                    if len(L) < 40 and n % 4 == 1: pic(g, L)
        what[W[w]] = (n, far, seen); ok &= back and (n > 20 and seen > n*.5 and far > 128 if not big else far < 320 and (not n or seen > n*.4))
    return ok and sum(v[0] > 20 for v in what.values() if v != 'nobody') >= 3, dict(steps_px256_bent=what), L, g
def level(g, b, kind, most=6000):
    """plays on until one of them stands on the same ground as the soldier, in front of the gun, nothing between them, and with room behind him"""
    for _ in range(most):
        g.hold(b.think()-{'e'}); g.run(1); c = g.get('cur'); x, y = g.get('pl', c, 'x') >> 8, g.get('pl', c, 'y') >> 8
        for i in aliens(g):
            if g.get('en', i, 'kind') == kind: g.set('en', 100, i, 'hp')
            if g.get('en', i, 'kind') != kind or not g.get('en', i, 'gnd') or not g.get('pl', c, 'gnd') or g.get('en', i, 'st') == 250: continue
            e = g.get('en', i, 'x') >> 8; d = (e-x+128 & 255)-128
            if g.get('en', i, 'y') >> 8 == y and 30 < abs(d) < 90 and all(solid(g, e+(k if d > 0 else -k), y) for k in range(-8, 28, 4)) and not any(solid(g, x+(k if d > 0 else -k), y-h) for k in range(8, abs(d), 6) for h in (13, 20)): return i
def solid(g, x, y): return bool(g.ram[0x1000+((y+3 & 255) >> 3)*32+((x & 255) >> 3)] & 3)
def kg_struck(g, kind):
    """the first of his pictures in which something has hit him"""
    d = dict(guard=14, shielder=10, runner=9, sniper=4, gren=4, commando=17, jet=8, heavy=13)[kind]; return d+1+next(int(l.split()[2]) for l in open(os.path.join(os.path.dirname(__file__), '../build/gen/assets.h')) if l.startswith('#define P_STRUCK '))
def shred(w):
    """the dead can be shot to pieces: each further bullet may take something more off, never put anything back"""
    from bot import start, Bot
    L = []; steps = {}; wrong = 0; more = 0; N = 'whole nohead noarm upper legs trunk'.split(); may = {0: (1, 2, 4, 5), 1: (4, 5), 2: (4, 5), 3: (), 4: (), 5: (4,)}
    for stage in (1, 2, 5, 6):
        g = start(stage, 0, 1, 1, gore=2); g.watch(); b = Bot(g); was = [None]*12
        for n in range(1500):
            if n % 30 == 0: [g.set('pl', w, q, 'wpn') for q in (0, 1)]
            g.hold(b.think()-{'e'}); g.run(1)
            if g.get('gst') == 7: break
            for i in range(12):
                now = (g.get('cs_', i) & 15, g.get('cv_', i), g.get('ct_', i)) if g.get('en', i, 'kind') and g.get('cs_', i) and g.get('cv_', i) < 6 else None; o = was[i]; was[i] = now      # 255: nothing is left of him
                if o and now and now[1] != o[1] and (now[2] >= o[2] or (now[0] == 3 and o[0] == 5)): k = N[o[1]]+'-'+N[now[1]]; steps[k] = steps.get(k, 0)+1; wrong += now[1] not in may[o[1]]; more += 1; len(L) < 40 and pic(g, L)
    return more >= (12 if w != 4 else 5) and not wrong, dict(torn=steps, wrong=wrong), L, g
def switch(stage, boss):
    """START, then A: brutal, off, bloody, brutal. Off wipes away every stain there is, and it all stays as it was chosen"""
    from bot import start, Bot
    g = start(stage, boss, 0, 1, gore=2); g.watch(); b = Bot(g); L = []; o = []; k = 0
    while k < 3000 and (k < 600 or bled(g) < (8 if stage else 2)): g.hold(b.think()-{'s', 'e'}); g.run(1); k += 1
    was = bled(g); g.run(2, ()); pic(g, L); g.tap('s'); g.run(40); pic(g, L)
    for m in range(3): g.tap('a'); g.run(70); o.append((g.get('gore'), g.get('opt') & 48, bled(g))); pic(g, L)
    g.tap('s'); g.run(60); pic(g, L)
    for _ in range(500): g.hold(b.think()-{'s', 'e'}); g.run(1)
    pic(g, L); return was > 1 and [x[:2] for x in o] == [(0, 32), (1, 0), (2, 16)] and not o[0][2] and g.get('gore') == 2, dict(cells_before=was, gore_opt_cells=o, after=bled(g)), L, g


def pose(who):
    """left alone for a moment, they turn to the player and stand there, proud; one button and they are ready again, and they never do it while running or shooting"""
    P = int(re.search(r'PIC_PROUD (\d+)', open(os.path.join(ROOT, 'build', 'gen', 'assets.h')).read())[1]); g, b = begin(1); L = []; f = lambda: g.get('mshown', who) in (P, P+1)
    def go(n, k=''):
        o = 0
        for _ in range(n):
            for i in range(12): g.set('en', 0, i, 'kind')
            g.run(1, set(k)); o += f()
        return o
    go(40)
    if who: g.tap('e'); go(60)
    run = go(60, 'r')+go(60, 'l'); fire = go(120, 'b'); go(20); early = go(20); go(160); still = f(); pic(g, L); go(4, 'b'); ready = not f(); pic(g, L); up = go(150, 'u'); pic(g, L)
    return not run and not fire and not early and still and ready and not up, dict(running=run, shooting=fire, early=early, still=still, ready=ready, looking_up=up), L, g
CASES = {'pose-rusk': (pose, 0), 'pose-vey': (pose, 1), 'rip-heavy': (rip, 'heavy', 5, 9), 'rip-brute': (rip, 'brute', 5, 7), 'stagger': (stagger,), 'parry': (parry,), 'cover': (cover,), 'fever': (fever,), **{'link-'+W[w].lower(): (link, w) for w in range(8)}, **{'gun-'+W[w].lower(): (gun, w) for w in range(8)}, **{'better-'+W[w].lower(): (gun, w, 2) for w in range(8)}, 'lives0': (lives, 0), 'lives2': (lives, 2), 'rapid': (badge, 9), 'barrier': (badge, 10), 'one-up': (badge, 11), **{f'troops{n}': (troops, n) for n in range(1, 8)}, **{f'giant{n}': (giant, n) for n in range(1, 8)}, **{f'dead{n}': (dead, n) for n in range(1, 8)}, 'drop': (drop,), **{f'gore-{n}': (ways, i) for i, n in enumerate(('off', 'bloody', 'brutal'))}, **{f'recoil-{n}': (jolt, i) for i, n in enumerate(('off', 'bloody', 'brutal'))}, 'recoil-heavy': (jolt, 1, 'heavy', 5, 9), **{'shred-'+W[w].lower(): (shred, w) for w in (0, 3, 4, 6)}, 'switch-stage': (switch, 2, 0), 'switch-up': (switch, 3, 0), 'switch-giant': (switch, 0, 6), 'switch-ice': (switch, 5, 0)}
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
