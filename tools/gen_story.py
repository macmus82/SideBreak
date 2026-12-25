"""Packs the title, the story pictures, the armoury's pictures and the letters; wraps the texts."""
import itertools, os, sys, textwrap
from multiprocessing import Pool
import numpy as np
import quant, seam, story, arms, faces
from scenes import TXT0
from gen_ui import F57
from pack import cached, GEN
SRC = ['scenes.py', 'quant.py', 'seam.py', 'rt.py', 'giant.py', 'paint.py']
F57 = dict(F57); F57.update(dict(a='2054545478', b='7F48444438', c='3844444420', d='384444487F', e='3854545418', f='087E090102', g='0C5252523E', h='7F08040478', i='00447D4000', j='2040443D00', k='7F10284400', l='00417F4000', m='7C04180478', n='7C08040478', o='3844444438', p='7C14141408', q='081414187C', r='7C08040408', s='4854545420', t='043F444020', u='3C4040207C', v='1C2040201C', w='3C4030403C', x='4428102844', y='0C5050503C', z='4464544C44'))
F57[';'] = '0056360000'; F57['&'] = '3649552250'; F57['#'] = '147F147F14'
PICT = {'{': ['........', '....22..', '...222..', '..2222..', '.22222..', '..2222..', '...222..', '....22..'], '}': ['........', '..22....', '..222...', '..2222..', '..22222.', '..2222..', '..222...', '..22....'], '|': ['........', '.222222.', '.233332.', '.233322.', '.233222.', '.222222.', '........', '........'], '~': ['........', '.222222.', '.2....2.', '.2....2.', '.2....2.', '.222222.', '........', '........'],
    '`': ['........', '...22...', '..2332..', '.233332.', '.222222.', '..2222..', '...22...', '........'], '\x7f': ['........', '........', '.222222.', '..2222..', '...22...', '........', '........', '........'], '_': ['........']*3+['22222222']+['........']*4, '^': ['........', '...22...', '..2222..', '.222222.', '........', '........', '........', '........']}


def letters():
    T = []
    for n in range(32, 128):
        c = chr(n); a = np.zeros((8, 8), np.uint8)
        if c in PICT: a = np.array([[0 if q == '.' else int(q) for q in r] for r in PICT[c]], np.uint8)
        elif c in F57:
            g = np.zeros((9, 9), bool)
            for i in range(5):
                v = int(F57[c][i*2:i*2+2], 16)
                for y in range(8):
                    if v >> y & 1: g[y, i+1] = True
            s = np.zeros((9, 9), bool); s[1:, 1:] = g[:-1, :-1]; a = np.where(g, 3, np.where(s, 1, 0)).astype(np.uint8)[:8, :8]
        T.append(a)
    return quant.enc(np.array(T).reshape(-1, 64))


BLACK = 'title fleet s1 s2 s3 charge hold hold2 dawn1 log choose'.split()               # these look better when every palette has the words' black
PAIRS = np.array([(i, j) for i in range(4) for j in range(i+1, 4)])
def blend(X, P, dit):
    """each point as a mixture of two of the palette's four colours: what the eye will see, which pair, how much of the second"""
    A = P[PAIRS[:, 0]]; D = P[PAIRS[:, 1]]-A; n = (D*D).sum(-1)+1e-6; f = np.clip(((X[..., None, :]-A)*D).sum(-1)/n, 0, 1); f = np.clip((f-.5)/dit[..., None]+.5, 0, 1); Y = A+D*f[..., None]; e = ((X[..., None, :]-Y)**2).sum(-1)+.16*f*(1-f)*n
    k = e.argmin(-1)[..., None]; return np.take_along_axis(Y, k[..., None], -2)[..., 0, :], k[..., 0], np.take_along_axis(f, k, -1)[..., 0], np.take_along_axis(e, k, -1)[..., 0]
def fine(a, npal, limit, seed=0, dit=None, w=None, iters=22, seam=1.6, black=False):
    """like quant.picture, but it knows that two mixed colours look like a third one, and it avoids edges between tiles that aren't in the picture"""
    h, wd = a.shape[0]//8, a.shape[1]//8; T = quant.split(a); X = T@quant.W; n = len(T); dit = np.full((n, 64), .12) if dit is None else quant.split(np.repeat(dit[..., None], 3, 2))[..., 0]; w = np.ones(n) if w is None else w; PAL, own = quant.palettes(T, npal, seed, 10, w); P = PAL@quant.W; g = np.arange(64).reshape(8, 8); ed = ((g[:, 7], g[:, 0], 1), (g[:, 0], g[:, 7], -1), (g[7], g[0], wd), (g[0], g[7], -wd)); r = np.random.default_rng(seed)
    for it in range(iters):
        B = [blend(X, P[p], dit) for p in range(npal)]; Y = np.stack([b[0] for b in B], 1); E = np.stack([b[3].sum(-1) for b in B], 1)
        for _ in range(3):                                    # which palette for each tile
            for c in (0, 1):
                i = np.arange(n); i = i[(i//wd+i % wd) % 2 == c]; S = E[i].copy()
                for m, o, d in ed:
                    j = i+d; ok = (j >= 0) & (j < n) & ((d != 1) | (i % wd < wd-1)) & ((d != -1) | (i % wd > 0)); q, j = i[ok], j[ok]; S[ok] += seam*((Y[q][:, :, m]-Y[j, own[j]][:, None, o]-(X[q][:, m]-X[j][:, o])[:, None])**2).sum((-1, -2))
                own[i] = S.argmin(1)
        if it == iters-1: break
        for p in range(npal):                                 # the best four colours for its tiles
            q = own == p
            if not q.any(): j = (E.min(1)*w).argmax(); P[p] = quant._km(X[j].copy(), 4, seed+it); own[j] = p; continue
            _, k, f, _ = B[p]; k, f = k[q].ravel(), f[q].ravel(); W4 = np.zeros((len(k), 4)); u = np.arange(len(k)); W4[u, PAIRS[k, 0]] = 1-f; W4[u, PAIRS[k, 1]] += f; z = np.repeat(w[q], 64)[:, None]; A = W4.T@(W4*z)+np.eye(4)*2.; P[p] = np.linalg.solve(A, W4.T@(X[q].reshape(-1, 3)*z)+2.*P[p])
        P = np.clip(P@quant.WI, 0, 1)
        if black and it > 4: P[np.arange(npal), (P@quant.W)[:, :, 0].argmin(1)] = TXT0          # each has the black
        if it > iters-7: near = ((P-TXT0)@quant.W); P[(near**2).sum(-1) < .006] = TXT0; P = np.round(P*31)/31        # one black for all, that of the words
        P = P@quant.W
    PAL = np.round(np.clip(P@quant.WI, 0, 1)*31)/31
    for p in range(npal): PAL[p] = PAL[p][np.argsort(PAL[p]@quant.W[:, 0], kind='stable')]
    P = PAL@quant.W; idx = np.zeros((n, 64), int); by = np.tile(quant.BAYER+.47+1/32, (2, 2)).ravel(); tot = 0
    for p in range(npal):
        q = own == p
        if q.any(): Y, k, f, e = blend(X[q], P[p], dit[q]); idx[q] = np.where(f > by, PAIRS[k, 1], PAIRS[k, 0]); tot += (e.sum(1)*w[q]).sum()
    pat, inv = np.unique(idx, axis=0, return_inverse=True); inv = inv.reshape(-1); assert len(pat) <= limit, len(pat); z = np.zeros(n, int)
    return dict(pal=PAL, tiles=pat, map=inv, own=own, fx=z, fy=z, rgb=quant.join(np.take_along_axis(PAL[own], idx[..., None], 1), wd), err=tot)
def best(a, np_, lim, dit=None, w=None, seeds=3, black=False): return min((fine(a, np_, lim, sd, dit, w, black=black) for sd in range(seeds)), key=lambda q: q['err'])
SHARED = 'both dawn1 dawn3'.split()                                                # large soft light: these are better off when all palettes share their colours
def shared(a, w, black):
    T = quant.split(a); N = seam.grid(len(T)//20, 20); P, o, _ = min((seam.master(T, 7, N, m, None, w, 2., (sd,), dit=.8) for m, sd in ((13, 0), (16, 0), (16, 1), (16, 2))), key=lambda q: q[2]); near = (((P-TXT0)@quant.W)**2).sum(-1) < (.006 if black else .0008); P[near] = TXT0
    ix = quant.indices(T, P, o, .8); pat, inv = np.unique(ix, axis=0, return_inverse=True); z = np.zeros(len(T), int); return dict(pal=P, tiles=pat, map=inv.reshape(-1), own=o, fx=z, fy=z, rgb=quant.join(np.take_along_axis(P[o], ix[..., None], 1), 20))
def halves(a, w, d, left=4):
    """the left half and the right half, each with palettes of its own"""
    q = [best(a[:, x:x+80], k, 120, d[:, x:x+80], w.reshape(-1, 20)[:, x//8:x//8+10].ravel(), 6, True) for x, k in ((0, left), (80, 7-left))]; L, R = q; h = a.shape[0]//8; j = lambda f, o: np.hstack([L[f].reshape(h, 10), R[f].reshape(h, 10)+o]).ravel(); z = np.zeros(h*20, int)
    return dict(pal=np.concatenate([L['pal'], R['pal']]), tiles=np.concatenate([L['tiles'], R['tiles']]), map=j('map', len(L['tiles'])), own=j('own', left), fx=z, fy=z, rgb=np.hstack([L['rgb'], R['rgb']]), err=L['err']+R['err'])
def pic(n):
    """palettes (56), map 18 x 32, colours 18 x 32, tiles"""
    a, w, d = story.PICS[n](); h = a.shape[0]//8; q = halves(a, w, d) if n == 'choose' else shared(a, w, n in BLACK) if n in SHARED else best(a, 7, 328 if h == 18 else 240, d, w, 6 if n == 'title' else 4, n in BLACK); M = np.zeros((18, 32), np.uint8); A = np.full((18, 32), 0x0F, np.uint8); k = q['map'].reshape(h, 20)
    M[:h, :20] = (128+k) & 255; A[:h, :20] = q['own'].reshape(h, 20) | (k > 255) << 3 | q['fx'].reshape(h, 20) << 5 | q['fy'].reshape(h, 20) << 6; P = np.zeros((7, 4, 3)); P[:len(q['pal'])] = q['pal']
    return bytes([len(q['tiles']) & 255, len(q['tiles']) >> 8])+bytes(6)+quant.word(P).astype('<u2').tobytes()+M.tobytes()+A.tobytes()+quant.enc(q['tiles']), q['rgb']
def small(i):
    """weapons 0-7 (8 x 3 tiles, two palettes), then the faces (5 x 5; Rusk's second palette is Vey's first): palettes, a colour for each tile, tiles"""
    if i > 7:
        w = ('rusk', 'vey')[i-8]; P, own, idx, _ = faces.face(w); P = np.concatenate([np.repeat(TXT0[None, None], 2, 0), P], 1); return quant.word(P).astype('<u2').tobytes()+bytes(own.astype(np.uint8).tolist())+bytes(-(16+len(own)) % 16)+quant.enc(idx), faces.shown(w)
    a = arms.arm(i); X = quant.split(a)@quant.W*np.array((1, 1.7, 1.7)); K = np.array(arms.colours(i)); R = np.array(list(itertools.combinations(range(len(K)), 3))); Q = np.concatenate([np.repeat(TXT0[None, None], len(R), 0), K[R]], 1)@quant.W*np.array((1, 1.7, 1.7))
    D = ((X[:, None, :, None]-Q[None, :, None])**2).sum(-1); E = D.min(-1).sum(-1); u, v = np.unravel_index(np.minimum(E[:, :, None], E[:, None]).sum(0).argmin(), (len(R),)*2)          # the best two sets of three there are
    PAL = np.stack([np.vstack([TXT0, K[R[q]]]) for q in (u, v)]); own = E[:, [u, v]].argmin(1); idx = D[np.arange(len(X)), np.array((u, v))[own]].argmin(-1)
    return quant.word(PAL).astype('<u2').tobytes()+bytes(own.astype(np.uint8).tolist())+bytes(-(16+len(own)) % 16)+quant.enc(idx), quant.join(np.take_along_axis(PAL[own], idx[..., None], 1), a.shape[1]//8)


# ---------------------------------------------------------------- the words. '|' begins a new line
STORY = [('fleet', ['The night Deepwell 9 burned, a relief ship was sent. Two hundred soldiers.', 'She never got there. Over a moon called Verge something shot her down.', 'Nobody lives on Verge. That is what it says on the map.']),
    ('verge', ['One pod got out. Two seats, both taken.', 'Vey: I see a light.|Rusk: Good.|Vey: Nobody lives there, Rusk.']),
    ('s1', ['Sgt. Bram Rusk.|Cpl. Ilse Vey.|Everyone else: no answer.', 'Rusk: Anything broken?|Vey: The pod. The ship. My good mood.', 'Rusk: Soldiers. Halden colours.|Vey: They are not here to help.']),
    ('s2', ['Site Thirteen. Halden Deep told the world that there was one hole.', 'Vey: They dug a second. And left an army on it.|Rusk: Door\'s open.|Vey: Never good.', 'From inside somebody calls for help. It is the pilot. She died in the crash.']),
    ('s3', ['The flue goes down two miles. Something at the bottom has begun to rise.', 'Vey: It\'s only acid.|Rusk: Only.|Vey: I said that to make you climb.']),
    ('s4', ['An ore train runs all night with nobody on it. It has never been late.', 'Rusk: Tickets?|Vey: Roof class.|Rusk: Something\'s under the bridge.|Vey: Don\'t wave.']),
    ('s5', ['Cold store. Halden kept one of each, just in case.', 'Vey: It looks at me.|Rusk: It\'s frozen.|Vey: It looked left a minute ago.']),
    ('s6', ['The first hive sang. This one never made a sound. It listens.', 'It knows our steps. It knows our names. It has been trying them on.', 'Hive: Door\'s open.|Rusk: That\'s my line.|Vey: It says it better.']),
    ('s7', ['Under everything a heart is beating. It has learned to beat like ours.', 'Rusk: One charge left. It goes there.|Vey: And then?|Rusk: Up. Fast.']),
    ('charge', ['The timer is dead. The last charge has to be held down by hand.', 'Rusk: I\'ve got it.|Vey: No, I\'ve got it.|Rusk: Vey.|Vey: Rusk.', 'The lift takes one minute. The heart gives them less.']),
    ('hold', ['Rusk throws her into the lift like a kit bag.', 'Vey: You said together!|Rusk: I said fast.', 'It listens to him. He has nothing more to say.']),
    ('dawn1', ['Morning on Verge. One walks out, with two helmets.', 'Vey talks to him all the way down the hill. She leaves gaps for the answers.', '|      THE END||Seven logs. One says|how to save two.']),
    ('hold2', ['Vey kicks him into the lift. He is twice her size. She is quicker.', 'Rusk: That\'s an order, Corporal!|Vey: Put it in my file.', 'It listens to her. For once she says nothing.']),
    ('dawn3', ['Morning on Verge. One walks out, with two helmets.', 'Rusk was never a talker. He tells her about the sunrise anyway.', '|      THE END||Seven logs. One says|how to save two.']),
    ('both', ['Seven logs, and one line at the end: give it back its own silence.', 'They play it nothing. The heart waits for the next beat. It is still waiting.', 'Vey: You weigh a ton.|Rusk: It\'s the armour.|Vey: It\'s the soup.']),
    ('dawn2', ['On the third morning a ship comes down. She is called the Morrow.', 'She is taking home the survivors of Deepwell 9.', 'Vey: Room for two?|Pilot: Always. Next stop Port Meridian.', '      THE END|| to be continued in|    HIVEBREAK 2'])]
LOGS = ['Log 1. I keep the hive at Site Thirteen. It makes no sound. So I talk to it.', 'Log 2. Today it said good morning. In my voice. The company sent cake.', 'Log 3. Deepwell\'s hive sings. Ours is the ear. What one sings, the other hears.', 'Log 4. It runs the trains now. It learned them by listening. It is never late.', 'Log 5. We froze a few. They stopped, but they went on listening. I hum less.', 'Log 6. Deepwell 9 is gone. Its hive died in the middle of a note. Ours held its breath.', 'Log 7. That is the way. Play back its own silence, and it waits for ever. Forgive me.']
ARMT = [('TWIN PISTOLS', 'Left, right, left. Aim for the head.'), ('SHOTGUN', 'Five at once. Up close it takes them off their feet.'), ('SAW RIPPER', 'A blade that cuts them all and comes back for more.'), ('MACHINE GUN', 'Hold it down and they dance until they drop.'), ('ARMY RIFLE', 'Three rounds at a time, and each goes through one.'), ('BAZOOKA', 'A rocket. Slow to load. Leaves boots.'), ('ROTARY GUN', 'Six barrels. Give it a moment to spin up.'), ('GRENADES', 'Thrown in a curve. They go off in the middle.')]
def wrap(t, rows, w=20):
    L = [];
    for part in t.split('|'): L += textwrap.wrap(part, w) if part.strip() and not part.startswith(' ') else [part]
    assert len(L) <= rows and max(map(len, L)) <= w, (t, L); assert len(L) < 5 or rows < 5 or len(L[4]) < w, t          # the blinking arrow stands in the last corner
    assert all(c == ' ' or c in F57 for c in ''.join(L)), t; return '\\n'.join(L).replace('"', '\\"')
def texts():
    o = ['/* made by tools/gen_story.py */']; pages = []; first = []
    for n, P in STORY: first.append(len(pages)); pages += [wrap(p, 5) for p in P]
    o += [f'#define ST_{n.upper()} {i}' for i, (n, _) in enumerate(STORY)]                    # for ui_story(from, to)
    o.append('static const u8 st_first[] = { '+','.join(map(str, first+[len(pages)]))+' };'); o.append('static const char *const st_page[] = {\n'+',\n'.join(f'"{p}"' for p in pages)+' };')
    o.append('static const char *const log_t[7] = {\n'+',\n'.join(f'"{wrap(p, 5)}"' for p in LOGS)+' };'); o.append('static const char *const arm_n[8] = { '+','.join(f'"{n}"' for n, _ in ARMT)+' };'); o.append('static const char *const arm_t[8] = {\n'+',\n'.join(f'"{wrap(t, 3)}"' for _, t in ARMT)+' };')
    t = '\n'.join(o)+'\n'; p = os.path.join(GEN, 'texts.h')
    if not os.path.exists(p) or open(p).read() != t: open(p, 'w').write(t)
CODE = open(os.path.abspath(__file__)).read().split('# ------------')[0]          # what makes the bytes; new words alone don't repaint anything
def one(n): return cached('pic-'+n, SRC+['story.py', 'hive.py'], pic, n, key=CODE) if isinstance(n, str) else cached(f'small-{n}', SRC+['arms.py', 'faces.py'], small, n, key=CODE)
def build(pk):
    N = list(story.PICS); assert N == ['title']+[n for n, _ in STORY]+['over', 'log', 'choose'], N
    with Pool(int(os.environ.get('JOBS', 5))) as p: out = p.map(one, N+list(range(10)), 1)
    for i, n in enumerate(N): pk.define('PIC_'+n.upper(), i)
    pk.table('pics', [pk.add('_pic_'+n, o[0]) for n, o in zip(N, out)]); pk.table('smalls', [pk.add(f'_small_{i}', o[0]) for i, o in enumerate(out[len(N):])]); pk.add('LETTERS', letters()); texts(); return out
def show(path, names, z=4, cols=2):
    """the finished pictures as the console shows them, with the first page of their words"""
    from PIL import Image
    L = np.frombuffer(letters(), np.uint8).reshape(-1, 8, 2); G = np.unpackbits(L[..., 0]).reshape(-1, 8, 8)+2*np.unpackbits(L[..., 1]).reshape(-1, 8, 8); TP = np.array([TXT0, TXT0, [31/31, 20/31, 7/31], [31/31, 29/31, 27/31]]); W = dict(STORY); o = []
    with Pool(int(os.environ.get('JOBS', 5))) as p: out = p.map(one, names, 1)
    for n, (_, a) in zip(names, out):
        c = np.zeros((144, 160, 3))+TXT0; c[:a.shape[0], :a.shape[1]] = a
        for y, l in enumerate(wrap(W[n][0], 5).split('\\n') if n in W else []):
            for x, ch in enumerate(l.replace('\\"', '"')): c[104+y*8:112+y*8, x*8:x*8+8] = TP[G[ord(ch)-32]]
        o.append(np.pad(c, ((0, 4), (0, 4), (0, 0))))
    while len(o) % cols: o.append(o[-1]*0)
    a = np.vstack([np.hstack(o[i:i+cols]) for i in range(0, len(o), cols)]); im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)); im.resize((im.width*z, im.height*z), 0).save(path)
if __name__ == '__main__':                                    # gen_story.py out.png [names of pictures, numbers of small ones]; Z: how big, COLS: how many side by side
    texts(); N = [int(n) if n.isdigit() else n for n in sys.argv[2:]] or list(story.PICS); show(sys.argv[1], N, int(os.environ.get('Z', 4)), int(os.environ.get('COLS', 2)))
