"""Two consoles and a cable: they connect through the menus, a bot plays on each side, and the whole game is compared at every step.
link.py seed ppm frames out.png [stage=N] [seg=N, 99: the giant] [run|rush] [hard] [god] [cut=N] [swap] [skip] [gore=02: none here, brutal there]
ppm: how far the second console's crystal is off; cut: the cable is pulled after so many frames; skip: stages end by themselves"""
import sys, time, random
from bot import *
from figures import Eye
t0 = time.time(); seed, ppm, N, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; opt = sys.argv[5:]; val = lambda n, d=0: next((int(o.split('=')[1]) for o in opt if o.startswith(n+'=')), d)
mode = next((m for m in ('run', 'rush') if m in opt), 'camp'); L.m_steps.argtypes = (C.c_int, vp, C.c_int, C.c_int); L.m_stepr.restype = u8p; L.m_stepr.argtypes = (C.c_int, C.c_uint, C.POINTER(C.c_int)); L.m_poked.argtypes = (C.c_int,)
a = GB(dirty=seed); b = GB(dirty=seed+9); L.m_run(b.m, 7+seed % 5); L.m_link(a.m, b.m); T = (a, b); I = []; bad = []; rk = random.Random(seed)
def both(n, ka=None, kb=None):
    if ka is not None: a.hold(ka)
    if kb is not None: b.hold(kb)
    L.m_run2(a.m, b.m, n, ppm)
def tap(ka, kb, after=12): both(4, ka, kb); both(after, '', '')
def pair(): im = Image.new('RGB', (324, 144), (90, 90, 90)); im.paste(a.shot(), (0, 0)); im.paste(b.shot(), (164, 0)); I.append(im)
def w(g, n): return g.get(n) | g.get(n, 1) << 8
def fail(t): bad.append(t); print('FAIL', t)
both(330, '', '')
for g, k in zip(T, next((o[5:] for o in opt if o.startswith('gore=')), '')): g.set('opt', (39, 7, 23)[int(k)]); g.set('gore', int(k))      # everybody has the blood he likes: the game must not notice
tap('s', 's', 30)
for _ in range(3): tap('r', 'r')
tap('a', 'a', 90); pair(); n = 0
while not (a.get('lk_on') and b.get('lk_on')) and n < 1500: both(5); n += 5
print('linked after', n, 'frames; me', a.get('me'), b.get('me'), 'co', a.get('co'), b.get('co')); pair()
if not a.get('co') or not b.get('co'): fail('no link'); sheet(I, 2, out, 2); sys.exit(1)
P1, P2 = (a, b) if a.get('me') == 0 else (b, a); stage = val('stage')
if stage:                                                    # a saved game for two
    d = [0, 0, stage, val('seg'), int('hard' in opt), 0, 1, 7, 7, 0]+[1]*8+[0, 1, 1, 0, 1, 1, 0, 0, 1, 0]
    for g in T:
        for i, v in enumerate(d): g.set('sv', v, i)
both(110)
for _ in range(dict(camp=0, run=1, rush=2)[mode]): tap('r', '')
pair(); tap('a', '')
if not stage:
    if 'hard' in opt: tap('', 'r')
    tap('', 'a')
if 'swap' in opt: tap('r', '')
pair(); tap('a', '', 60)
F = {n: fields(t) for n, t in (('pl', 'soldier'), ('en', 'alien'), ('bu', 'bullet'), ('it', 'item'))}; NUM = dict(pl=2, en=12, bu=val('nb', 16), it=6)
VIS = dict(en=('shown', 'an', 'at', 'tile', 'pal', 'flash'), bu=('tile', 'at'), pl=(), it=('sent',))
SINGLE = [('lives', 1), ('rs', 2), ('cores', 2), ('marks', 8), ('secs', 2), ('owned', 2), ('logs', 1), ('kills', 2), ('en_n', 1), ('bo_hp', 2), ('gst', 1), ('combo', 1), ('stage', 1), ('depth', 1), ('cam', 2), ('tide', 1), ('slow_t', 1), ('stop_t', 1), ('ex', 16), ('ey', 16), ('er', 16), ('sh', 256), ('cm', 1024), ('charge', 1), ('sky_t', 1), ('capt', 1), ('gold_n', 1), ('boon', 10), ('hurts', 1), ('fever', 1), ('combo_t', 1), ('rips', 1), ('parries', 1), ('grazes', 1), ('deal', 1), ('deal_st', 1), ('mk_t', 6), ('mk_x', 6)]
MASK = {n: np.array([not any(o <= k % F[n][1] < o+z for q in VIS[n] for o, z, _ in (F[n][0][q],)) for k in range(F[n][1]*NUM[n])]) for n in F}
for i, g in enumerate(T): L.m_steps(i, g.m, g.ad('pads'), g.ad('tick')); g.sl = 0; g.tk = None      # the memory of both at the end of every single step
def state(M):
    o = {n: M[q:q+len(MASK[n])][MASK[n]].tobytes() for n in F for q in (a.ad(n)-0xC000,)}
    for n, k in SINGLE: q = a.ad(n)-0xC000; o[n] = M[q:q+k].tobytes()
    return o
hist = {}
def steps(keep):
    for i, g in enumerate(T):
        n = L.m_stepn(i); t = C.c_int()
        if n-g.sl > 63: g.sl = n-63
        while g.sl < n:
            r = L.m_stepr(i, g.sl, C.byref(t)); g.sl += 1; g.tk = t.value if g.tk is None else g.tk+((t.value-g.tk) & 255)
            if keep: hist.setdefault(g.tk, {})[i] = state(np.ctypeslib.as_array(r, (0x2000,)))
eye = Eye(a); seen_ = odd = 0; A, B = Bot(a, 3), Bot(b, 3); IN = lambda g: g.get('wy') == 128; f = cmp_ = alone_ = diff = menus = lost = gf = vf = 0; cut = val('cut'); rooms = set(); snap = godT = skipT = 0; ended = 0; ge = 7
while f < N:
    if IN(a) and IN(b):
        rooms.add((a.get('stage')+1, 'giant' if a.get('bo_on') else a.get('depth'))); a.hold(A.think()); b.hold(B.think()); t1 = a.get('tick')
        for _ in range(2):
            both(1); f += 1; q = IN(a) and eye.look(vf > 120); seen_ += vf > 120
            if q: odd += 1; odd < 5 and print('figures at', f, q); odd < 5 and pair()
            lost or steps(True)
        gf += (a.get('tick')-t1) & 255; vf += 2; W = []; free = L.m_poked(0) and L.m_poked(1)
        if free and 'god' in opt and f-godT > 20: godT = f; W += [('pl', 6, i, 'hp') for i in (0, 1)]
        if free and 'skip' in opt and f-skipT > 240 and not a.get('lk_why'):
            skipT = f
            if a.get('bo_on'): W += [('gst', 4, 0, None)]
            elif a.get('gst') == 0: u_ = a.get('lead'); v = a.get('up_'); W += [('gst', 7, 0, None), ('pl', (a.get('camy')+30 if v else a.get('camx')+150) & 255, u_, 'y' if v else 'x')]
        if W:
            for j, q in enumerate(W):
                if q[0] == 'pl' and q[3] in 'xy': W[j] = q[:1]+(q[1] << 8,)+q[2:]
            poke_both(T, W)
    else:
        menus += 1; k = menus % 8; q = lambda j: 's' if k == j else rk.choice('lraud') if k in (1, 2, 3, 5, 6) and rk.random() < .5 else ''; both(3, q(0), q(4)); both(9, '', ''); f += 12
        lost or steps(True)
        if menus % 6 == 0: pair()
    for k in [k for k in hist if k < max(hist)-12]:
        h = hist.pop(k); alone_ += len(h) == 1
        if len(h) == 2:
            cmp_ += 1
            if h[0] != h[1]:
                diff += 1
                if diff < 4:
                    print('DIFF at step', k, 'frame', f, [n for n in h[0] if h[0][n] != h[1][n]], 'stage', a.get('stage'), 'gst', a.get('gst'), 'giant', a.get('bo_on'))
                    for n in h[0]:
                        if h[0][n] != h[1][n] and diff == 1: print('   ', n, [(i, x, y) for i, (x, y) in enumerate(zip(h[0][n], h[1][n])) if x != y][:6], 'size', len(h[0][n]))
    if cut and f >= cut and not lost: L.m_cut(a.m, b.m); lost = f; print('cable pulled at', f)
    if lost and f > lost+100: break
    if not cut and not (a.get('lk_on') and b.get('lk_on')): ended = 1; print('link ended at', f, 'why', a.get('lk_why'), b.get('lk_why')); break
    if f-snap > max(N//14, 300): snap = f; pair()
print(f'{mode} seed {seed} ppm {ppm}: {len(rooms)} places {sorted(rooms, key=str)[:9]}, {menus} looks at screens, kills {w(a, "kills")}, compared {cmp_} steps ({alone_} on one side only), {diff} differ, damaged bytes {a.get("lk_bad")} {b.get("lk_bad")}, speed {100*gf//max(vf, 1)}%', 'lost' if lost else '')
if odd: fail(f'{odd} of {seen_} pictures with a wrong figure')
if diff: fail('the two games differ')
if cmp_ < .4*f: fail(f'only {cmp_} of {f} steps compared')
if ended and (a.get('lk_why') or b.get('lk_why')): fail('the link was lost')
elif ended: print('both fell and the game was over: back to the title')
if lost:                                                     # each one must be able to go on alone
    both(260, '', ''); pair()
    if a.get('co') or b.get('co') or a.get('lk_on') or b.get('lk_on'): fail('still believes in the cable')
    for g, k in ((a, A), (b, B)):
        m = 0
        for q in range(2400):
            if IN(g): k.play(1); m += 1
            else: g.tap('s' if q % 2 else 'a'); L.m_run(g.m, 20)
            if m > 600: break
        print('went on alone for', m, 'frames, kills', w(g, 'kills'))
        if m < 200: fail('could not go on alone')
    pair()
pair(); print('ok' if not bad else 'FAILED '+str(bad), round(time.time()-t0, 1), 's'); sheet(I, 4, out, 1)
