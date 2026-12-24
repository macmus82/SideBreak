"""The music of SIDEBREAK. Every song has two halves: a stem (drums, bass, guitars, choirs), worked out here and streamed from
the cartridge, and notes for the two tone channels and the noise channel that play on top of it.
Melodies: note/length in sixteenths, ./length rests, ~/length holds on (over a bar line), @name changes the voice, | ends a bar
(each bar is checked to be 16 long). One tune runs through the whole game, 1 5 4 5 and a leap: it asks in the title (up to the
seventh), falls in 'over', is told back wrong by the second hive, turns to minor in the heart and gets its answer in 'ending'."""
import numpy as np
import synth
from synth import *
N = {'c': 0, 'c#': 1, 'db': 1, 'd': 2, 'd#': 3, 'eb': 3, 'e': 4, 'f': 5, 'f#': 6, 'gb': 6, 'g': 7, 'g#': 8, 'ab': 8, 'a': 9, 'a#': 10, 'bb': 10, 'b': 11}
def num(t): return N[t[:-1]]+12*(int(t[-1])+1)                    # midi: c4 = 60
Q = {'m': (0, 3, 7), 'M': (0, 4, 7), 'd': (0, 3, 6), 'p': (0, 1, 7), '5': (0, 7, 12), '7': (0, 3, 10), 'M7': (0, 4, 11), 's': (0, 5, 7), 'a': (0, 4, 8), 'D': (0, 4, 10), 'm9': (0, 3, 7, 14), 'M9': (0, 4, 7, 14), 'J': (0, 4, 7, 11), 'm7': (0, 3, 7, 10)}
def chord(c): r, q = c.split(':') if ':' in c else (c, 'm'); r = num(r); return r, [r+k for k in Q[q]]
def at(c, i): h = c.split(','); return h[i*len(h)//16]            # 'c3:M,d3:M': two chords share a bar

# voices of the tone channels: duty, envelope, arpeggio, vibrato depth, delay, second duty, after how many frames
ARP = [(0, 0, 0, 0), (0, 3, 7, 12), (0, 4, 7, 12), (0, 7, 12, 7), (0, 3, 6, 9), (0, 12, 0, 12), (0, 1, 7, 12), (0, 5, 7, 12), (0, 6, 12, 6), (0, 4, 8, 12)]
VOICE = {'lead': (0x80, 0x85, 0, 2, 12, 0x40, 4), 'bright': (0x40, 0x74, 0, 2, 10, 0x00, 3), 'soft': (0x80, 0x66, 0, 2, 14, 0x80, 0), 'echo': (0x40, 0x34, 0, 1, 8, 0x80, 6), 'hero': (0x80, 0x97, 0, 3, 14, 0x40, 10),
         'siren': (0x40, 0x77, 0, 4, 4, 0x80, 8), 'pluck': (0x00, 0x61, 0, 0, 0, 0x40, 2), 'tick': (0x00, 0x41, 0, 0, 0, 0x00, 0), 'stab': (0x40, 0x72, 1, 0, 0, 0x80, 3), 'stabM': (0x40, 0x72, 2, 0, 0, 0x80, 3), 'stab5': (0x80, 0x72, 3, 0, 0, 0x40, 3),
         'dim': (0x40, 0x63, 4, 0, 0, 0x80, 3), 'oct': (0x80, 0x63, 5, 0, 0, 0x40, 4), 'bell': (0x00, 0x63, 0, 1, 10, 0x40, 1), 'low': (0x80, 0x65, 0, 1, 20, 0x40, 6), 'wide': (0x80, 0x57, 1, 0, 0, 0x40, 12), 'wideM': (0x80, 0x57, 2, 0, 0, 0x40, 12),
         'riff': (0x80, 0x93, 0, 2, 16, 0x40, 3), 'twin': (0x40, 0x66, 0, 2, 13, 0x80, 5), 'icy': (0x00, 0x95, 0, 1, 12, 0x40, 2), 'song': (0x80, 0x90, 0, 3, 16, 0x80, 0), 'answer': (0x00, 0x75, 0, 2, 12, 0x40, 3), 'wrong': (0x00, 0x76, 0, 4, 2, 0x40, 7),
         'stabs': (0x40, 0x72, 7, 0, 0, 0x80, 3), 'staba': (0x40, 0x72, 9, 0, 0, 0x80, 3), 'under': (0x80, 0x55, 0, 1, 14, 0x40, 5), 'blip': (0x40, 0x71, 0, 0, 0, 0x00, 1), 'steel': (0x40, 0xA5, 0, 2, 12, 0x00, 5)}
VN = list(VOICE); HATS = {'h': 1, 'o': 2, 's': 3, 'r': 4, 'c': 5, 'n': 6}      # closed, open, snare top, shaker, crash, gust
def notes(txt, shift=0):
    o = bytearray(); tot = 0; bar = 0
    for t in txt.split():
        if t == '|': assert bar == 16, (txt[:60], 'bar of', bar); bar = 0; continue
        if t[0] == '@': o.append(0xC0 | VN.index(t[1:])); continue
        n, l = t.split('/') if '/' in t else (t, 1); l = int(l); bar += l; tot += l
        if n == '~': o[-1] += l; continue
        k = 0 if n == '.' else num(n)+shift-23; assert 0 <= k <= 84, (n, 'too low or too high'); o += bytes((k, l))
    assert bar in (0, 16), (txt[-60:], bar); return bytes(o)+b'\xff', tot
def hats(txt):
    o = bytearray(); txt = txt.replace(' ', ''); i = 0
    while i < len(txt):
        j = i+1
        while j < len(txt) and txt[j] == '.' and j-i < 60: j += 1
        o += bytes((HATS.get(txt[i], 0), j-i)); i = j
    return bytes(o)+b'\xff', len(txt)
NM = ['c', 'c#', 'd', 'd#', 'e', 'f', 'f#', 'g', 'g#', 'a', 'a#', 'b']
def nm(m): return NM[m % 12]+str(m//12-1)
def arp(ch, pat, v='pluck', up=12):
    """rolls through the chord of each bar; pat: 16 of 0-9 or ., or several of them, bar after bar"""
    o = ['@'+v]; P = pat if isinstance(pat, tuple) else (pat,)
    for b, c in enumerate(ch):
        pat = P[b % len(P)]; i = 0
        while i < 16:
            r, k = chord(at(c, i)); k = [x+12*o_ for o_ in (0, 1, 2) for x in k]; j = i+1
            while j < 16 and pat[j] == '-': j += 1
            o.append(('.' if pat[i] == '.' else nm(k[int(pat[i])]+up))+f'/{j-i}'); i = j
        o.append('|')
    return ' '.join(o)
def stabs(ch, pat, up=12):
    o = []; P = pat if isinstance(pat, tuple) else (pat,)
    for b, c in enumerate(ch):
        pat = P[b % len(P)]; i = 0; was = ''
        while i < 16:
            d = at(c, i); r, k = chord(d); q = d.split(':')[1] if ':' in d else 'm'; v = {'m': 'stab', 'M': 'stabM', '5': 'stab5', 'd': 'dim', 's': 'stabs', 'a': 'staba', 'D': 'stabM', 'J': 'stabM', 'M7': 'stabM', 'M9': 'stabM'}.get(q, 'stab'); j = i+1
            if v != was: o.append('@'+v); was = v
            while j < 16 and pat[j] in ('.' if pat[i] == '.' else '-'): j += 1
            o.append(('.' if pat[i] == '.' else nm(r+up))+f'/{j-i}'); i = j
        o.append('|')
    return ' '.join(o)

# a tune as a list: (voice, midi note or None, start, length), so that it can be cut, harmonised and answered
def events(txt):
    o = []; v = None; p = 0
    for t in txt.split():
        if t == '|': continue
        if t[0] == '@': v = t[1:]; continue
        n, l = (t.split('/')+[1])[:2]; l = int(l)
        if n == '~': o[-1][3] += l
        else: o.append([v, None if n == '.' else num(n), p, l])
        p += l
    return o
def text(ev):
    o = []; v = None
    for w, n, p, l in ev:
        if w != v: o.append('@'+w); v = w
        t = '.' if n is None else nm(n)
        while l > 0:
            k = min(l, 16-p % 16); o.append(f'{t}/{k}'); p += k; l -= k; t = '.' if n is None else '~'
            if p % 16 == 0: o.append('|')
    return ' '.join(o)
def second(txt, ch, side=-1, v='twin', gap=3):
    """another voice in the same rhythm: the next note of the chord below (or above) the tune"""
    o = []
    for w, n, p, l in events(txt):
        if n is not None:
            k = {x % 12 for x in chord(at(ch[p//16], p % 16))[1]}; m = n+side*gap
            while m % 12 not in k: m += side
            n = m
        o.append([v, n, p, l])
    return text(o)
def shadow(txt, d=3, v='echo', down=0):
    """the tune again, later and softer; a note that would rub against the tune is left out"""
    E = events(txt); tot = E[-1][2]+E[-1][3]; at_ = [None]*tot; o = [[v, None, 0, d]]
    for _, n, p, l in E: at_[p:p+l] = [n]*l
    for _, n, p, l in E:
        p += d; l = min(l, tot-p)
        if l <= 0: break
        if n is not None:
            hit = [i for i in range(l) if at_[p+i] is not None and (at_[p+i]-n) % 12 in (1, 2, 10, 11)]; k = hit[0] if hit else l
            if k < 2 < l or k == 0: o.append([v, None, p, l]); continue
            o.append([v, n-down, p, k])
            if k < l: o.append([v, None, p+k, l-k])
        else: o.append([v, None, p, l])
    return text(o)
def fill(txt, ch, more, *a, **k):
    """second(), but where the tune rests the other voice says something of its own"""
    A, B = events(second(txt, ch, *a, **k)), events(more); tot = B[-1][2]+B[-1][3]; g = [None]*tot
    for e in A:
        if e[1] is not None: g[e[2]:e[2]+e[3]] = [e]*e[3]
    for e in B:
        if e[1] is not None and not any(g[e[2]:e[2]+e[3]]): g[e[2]:e[2]+e[3]] = [e]*e[3]
    o = []; p = 0
    while p < tot:
        q = p+1
        while q < tot and g[q] is g[p]: q += 1
        o.append([g[p][0], g[p][1], p, q-p] if g[p] else ['twin', None, p, q-p]); p = q
    return text(o)
# what the second tone channel does, told by the tune and the chords it will meet
def AR(pat, v='pluck', up=12): return lambda l, c: arp(c, pat, v, up)
def ST(pat, up=12): return lambda l, c: stabs(c, pat, up)
def UN(v='twin', gap=3): return lambda l, c: second(l, c, -1, v, gap)
def OV(v='twin', gap=3): return lambda l, c: second(l, c, 1, v, gap)
def SH(d=3, v='echo', down=0): return lambda l, c: shadow(l, d, v, down)
def FI(more, *a, **k): return lambda l, c: fill(l, c, more, *a, **k)

# ------------------------------------------------------------ stems
B = {'saw': b_saw, 'dirt': b_dirt, 'sub': b_sub, 'reese': b_reese, 'fm': b_fm, 'acid': b_acid, 'pick': b_pick, 'oct': b_oct, 'warm': b_warm, 'growl': b_growl}
INS = {'mar': mar, 'brass': brass, 'wire': wire, 'horn': horn, 'alarm': alarm, 'ice': ice, 'bell': bell, 'gust': gust, 'swell': swell, 'vox': lambda m, s: choir([m], s+.05, 'a', .06), 'voo': lambda m, s: choir([m], s+.05, 'u', .08), 'str': lambda m, s: pad([m, m+12], s+.05, .1)}
def stem(R, bars, ch, drums, bass=None, gt=None, pads=None, extra=None, mix=(1., .62, .5, .34), loud=1., lines=(), vol=1.):
    """ch: a chord a bar (or two with a comma). drums: a list of layers, each a string of 16, or a tuple of them, bar after bar.
    bass: (voice, pattern): r root, o octave, f fifth, t minor third, T major third, x the chord's own third, s seventh, u a semitone up,
    d one down, - hold. gt: x open, m muted, - hold. pads: (kind, vowel). lines: (instrument, tune, loudness), over and over"""
    row = R*SR//256; n = bars*16*row; o = np.zeros(n+2*SR); L = lambda x: x if isinstance(x, list) else [x]; of = lambda x, b: x[b % len(x)] if isinstance(x, (list, tuple)) else x
    def put(x, r, g): o[int(r*row):int(r*row)+len(x)] += x*g
    def roll(p, f):
        i = 0
        while i < 16:
            j = i+1
            while j < 16 and p[j] == '-': j += 1
            if p[i] != '.': f(p[i], i, j-i)
            i = j
    for b in range(bars):
        c = ch[b % len(ch)]
        for lay in L(drums):
            p = of(lay, b).replace(' ', ''); assert len(p) in (0, 16), p
            for i, k in enumerate(p):
                if k != '.': put(drum(k.lower()), b*16+i, mix[0]*(1. if k.islower() else .5))
        if bass:
            v, p = bass; p = of(p, b); assert len(p) == 16, p
            def low(k, i, l):
                r, ks = chord(at(c, i))
                while r > 43: r -= 12
                while r < 31: r += 12
                put(B[v](r+(ks[1]-ks[0] if k == 'x' else {'r': 0, 'o': 12, 'f': 7, 't': 3, 'T': 4, 's': 10, 'u': 1, 'd': -1, 'w': -2, 'q': 5, 'b': 6}[k]), l*row/SR), b*16+i, mix[1])
            roll(p, low)
        if gt:
            p = of(gt, b); assert len(p) == 16, p
            def strum(k, i, l):
                g = chord(at(c, i))[0]
                while g > 51: g -= 12
                while g < 39: g += 12
                put(gtr(g+{'x': 0, 'm': 0, 'u': 1, 'M': 1, 't': 3, 'q': 5, 'b': 6}[k], l*row/SR, k in 'mM'), b*16+i, mix[2])
            roll(p, strum)
        if pads:
            k, v = pads; h = c.split(','); w = 16//len(h)
            for j, d in enumerate(h):
                ks = [x if x < 72 else x-12 for x in chord(d)[1]]; s = w*row/SR+.05; put(choir(ks, s, v) if k == 'choir' else pad(ks, s) if k == 'pad' else drone(ks[0]-24, s), b*16+j*w, mix[3])
    for ins, tune, g in lines:
        E = events(tune); tot = E[-1][2]+E[-1][3]; assert bars*16 % tot == 0, (tune[:50], tot)
        for z in range(0, bars*16, tot):
            for _, m, p, l in E:
                if m is not None: put(INS[ins](m, l*row/SR), z+p, g)
    if extra: extra(o, put, row)
    o[:2*SR] += o[n:n+2*SR]*1.; o = o[:n]                          # tails run on into the start
    return ready(o, loud) if vol == 1 else four(np.clip(down(squeeze(o, loud)), -1, 1)*vol)

class Song:
    def __init__(s, name, R): s.name = name; s.R = R; s.stems = []; s.secs = []; s.order = []; s.loop = 0; s.parts = []
    def stem(s, bars, *a, **k): s.stems.append((bars, a, k)); return len(s.stems)-1
    def sec(s, st, lead=None, harm=None, hat=None):
        bars = s.stems[st][0]; n = bars*16; f = lambda t, fn: fn(t) if t else (bytes((0, min(n, 255), 0xff)), n)
        L, H, C = f(lead, notes), f(harm, notes), f(hat*(n//len(hat.replace(' ', ''))) if hat else None, hats)
        for x, w in ((L, 'lead'), (H, 'harmony'), (C, 'hats')): assert x[1] == n, (s.name, len(s.secs), w, x[1], n)
        t = (st, L[0], H[0], C[0])
        if t not in s.secs: s.secs.append(t)
        return s.secs.index(t)
    def part(s, name, sts, lead=None, harm=None, hat=None):
        """a tune over several stems in a row. harm: a tune, or one of AR, ST, UN... hat: a string a bar, or a tuple of them"""
        bars = [s.stems[i][0] for i in sts]; tot = sum(bars)*16; ch = [c for i in sts for c in (list(s.stems[i][1][0])*s.stems[i][0])[:s.stems[i][0]]]
        if callable(harm): harm = harm(lead, ch)
        E = [events(x) if x else [] for x in (lead, harm)]
        for e, w in zip(E, ('lead', 'harmony')): assert not e or e[-1][2]+e[-1][3] == tot, (s.name, name, w, (e[-1][2]+e[-1][3])/16, tot/16)
        for x in (lead, harm): notes(x or '')                       # checks every bar
        out = []; p = 0; H = hat if isinstance(hat, tuple) else (hat,)
        for i, b in zip(sts, bars):
            cut = [text([[v, n, q-p*16, l] for v, n, q, l in e if p*16 <= q < (p+b)*16]) for e in E]
            out.append(s.sec(i, *cut, ''.join(H[k % len(H)] for k in range(p, p+b)) if hat else None)); p += b
        s.parts.append((name, sts, ch, lead, harm)); return out
    def play(s, *o, loop=0):
        """parts in their order; after the last it goes on with part number loop (255: silence)"""
        o = [x if isinstance(x, list) else [x] for x in o]; s.order = sum(o, []); s.loop = 255 if loop == 255 else len(sum(o[:loop], [])); return s

def make():
    S = []; H8 = 'h.h.h.hhh.h.h.h.'; UPS = 'h.o.h.o.h.o.h.o.'; X = '................'
    # ---- the theme: A, with the flat seventh and the flat sixth of a hero. 1 5 4 5 and up to 7: a question
    s = Song('title', 28)
    i = s.stem(2, ['f2:M', 'g2:M'], [('b.......v.......', 'b...v.v.uuuuttss')], ('warm', 'r---------------'), None, ('choir', 'a'), mix=(.8, .5, .5, .55), lines=[('brass', 'c4/3 f4/3 e4/2 f4/8 | b3/3 d4/3 b3/2 d4/8 |', .32)])
    a1 = s.stem(4, ['a2:M', 'd3:M', 'g2:M', 'e3:M'], [('x...............', X, X, X), ('k..k..k...k.k...', 'k..k..k...k...k.'), '....s.......s...'], ('dirt', 'r.r.r.rrr.r.r.of'), ('x--x--x-x-x-----', 'x-----x-x-------'), None, mix=(1., .55, .5, .3))
    a2 = s.stem(4, ['a2:M', 'f2:M', 'g2:M', 'a2:M'], [('k..k..k...k.k...', 'k..k..k...k...k.', 'k..k..k...k.k...', 'k.k.k...k.k.....'), ('....s.......s...', '....s.......s...', '....s.......s...', '....s...s.s.ssss')], ('dirt', ('r.r.r.rrr.r.r.of', 'r.r.r.rrr.r.r.rr', 'r.r.r.rrr.r.r.wd', 'r.r.r.rrr.r.f.o.')), ('x--x--x-x-x-----', 'x-----x-x-------'), None, mix=(1., .55, .5, .3))
    b1 = s.stem(4, ['d3:M', 'e3:M', 'c#3', 'f#2'], [('x...............', X, X, X), 'k...k...k...k...', '....g.......g...'], ('saw', 'r.o.r.o.r.o.r.o.'), None, ('choir', 'a'), mix=(1., .58, .5, .42))
    b2 = s.stem(4, ['d3:M', 'e3:M', 'f2:M', 'g2:M'], [('k...k...k...k...', 'k...k...k...k...', 'k...k...k...k...', 'k.k.k.k.k.k.k.k.'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...s.s.ssss')], ('saw', 'r.o.r.o.r.o.r.o.'), (X, X, 'x---------------', 'x-------x-x-x-x-'), ('choir', 'a'), mix=(1., .55, .42, .4))
    T1 = '@hero a4/3 e5/3 d5/2 e5/2 g5/6 | f#5/3 e5/3 d5/2 a4/8 | b4/3 d5/3 c#5/2 d5/2 g5/6 | g#5/3 f#5/3 e5/2 b4/6 g#4/2 | a4/3 e5/3 d5/2 e5/2 a5/6 | a5/3 g5/3 f5/2 c5/6 f5/2 | b4/3 d5/3 g5/2 a5/2 b5/6 |'
    T = T1+' a5/6 e5/2 c#5/4 e5/4 |'; T2 = T1+' c#6/3 b5/3 a5/10 |'
    U = '@hero ./2 f#5/2 a5/2 b5/2 a5/6 f#5/2 | g#5/6 f#5/2 e5/4 b4/4 | ./2 e5/2 g#5/2 a5/2 g#5/6 e5/2 | f#5/6 e5/2 c#5/4 f#5/4 | ./2 f#5/2 a5/2 b5/2 d6/6 c#6/2 | b5/6 a5/2 g#5/4 e5/4 | ./2 f5/2 a5/2 c6/2 a5/4 c6/4 | d6/4 c6/2 b5/2 d6/4 b5/4 |'
    I = s.part('intro', [i], None, AR('0-2-4-2-3-2-4-2-', 'bell', 24)); A = s.part('A', [a1, a2], T, SH(3), H8); A2 = s.part('A twin', [a1, a2], T2, UN(), 'h.hhh.hhh.hhh.ho')
    BB = s.part('B', [b1, b2], U, AR('0123210301232103', 'pluck', 24), UPS); BR = s.part('bridge', [i, i], '@soft a5/12 g5/2 f5/2 | d5/8 g5/4 b5/4 | c6/8 a5/4 f5/4 | b5/8 d6/8 |', AR('0-1-2-3-4-3-2-1-', 'bell', 24), 'r...r...r...r...')
    A3 = s.part('A high', [a1, a2], T2, AR('0213021302130213', 'pluck', 24), 'h.hhh.hhh.hhh.ho'); B2 = s.part('B high', [b1, b2], U, OV('twin', 3), 'h.oh..o.h.oh..oh'); S.append(s.play(I, A, A2, BB, BR, A3, B2, loop=1))
    # ---- story: the same tune, half as fast, in G minor
    s = Song('story', 32)
    a = s.stem(4, ['g2', 'bb2:M', 'c3', 'd3:s,d3:M'], [('b...............', X, X, X)], ('warm', 'r---------------'), None, ('choir', 'o'), mix=(.5, .38, .5, .8), vol=.72)
    b = s.stem(2, ['eb3:M', 'd3:M'], [('........v.......', X)], ('warm', 'r---------------'), None, ('choir', 'u'), mix=(.5, .38, .5, .8), vol=.72)
    P = '@soft g4/6 d5/6 c5/4 | d5/4 f5/12 | eb5/6 d5/2 c5/4 g4/4 | g4/4 a4/4 f#4/8 |'; P2 = '@soft g5/6 f5/2 eb5/8 | d5/8 a4/4 f#4/4 | bb4/6 c5/2 eb5/8 | a4/16 |'
    A = s.part('A', [a], P, AR('0---2---4---2---', 'bell', 24)); B_ = s.part('B', [b, b], P2, AR('0-2-4-2-3-2-1-2-', 'bell', 24)); A2 = s.part('A two', [a], P, UN('under'))
    S.append(s.play(A, B_, A2, B_))
    # ---- 1 jungle: hollow logs, a pedal on E, running
    s = Song('jungle', 25); LOG = 'L..J..L.I..J..I.'
    i = s.stem(2, ['e3', 'd3:M'], ['k..k..k...k..k..', ('v..u..v.u.v..u.t', 'v..u..v.t.u.vvut'), 'l.jl..i.l.ji..jl'], ('pick', 'r..r..r.r..r.ro.'), None, None, mix=(1., .6, .5, .3), lines=[('mar', 'e4/3 b4/3 d5/2 b4/3 g4/3 a4/2 | d4/3 a4/3 d5/2 a4/3 f#4/3 a4/2 |', .55)])
    a = s.stem(4, ['e3', 'e3', 'c3:M', 'd3:M'], [('k..k..k.k..k....', 'k..k..k.k..k..k.'), '....s.......s...', LOG], ('pick', ('r-.r.rr.r-.r.rof', 'r-.r.rr.r-.o.srr')), ('m.mm..m.m.mm..x-',), None, mix=(1., .62, .4, .3))
    a2 = s.stem(4, ['e3', 'g3:M', 'a3:M', 'c3:M,d3:M'], [('k..k..k.k..k....', 'k..k..k.k..k..k.'), ('....s.......s...', '....s.......s...', '....s.......s...', '....s..s..s.ssst'), LOG], ('pick', ('r-.r.rr.r-.r.rof', 'r-.r.rr.r-.o.srr')), ('m.mm..m.m.mm..x-', 'x-----m.x-----m.'), None, mix=(1., .62, .42, .3))
    b = s.stem(4, ['c3:M', 'd3:M', 'b2', 'e3'], [('x...............', X, X, X), ('k.k...k...k.k...', 'k.k...k...k.k...', 'k.k...k...k.k...', 'k.k...k.k.k.uttt'), '....g.......g...'], ('oct', 'r.rrr.rrr.rrr.of'), 'x-------x---x---', ('choir', 'a'), mix=(1., .5, .42, .36))
    d = s.stem(4, ['a2', 'e3', 'a2', 'b2:M'], ['b.........v.....', ('....u..u....t..u', '....u..u....ttuv'), 'l..l..j.l..l.ij.'], ('reese', 'r-------r-----f-'), None, ('choir', 'o'), mix=(1., .5, .5, .48))
    V = '@lead e5/2 e5/1 g5/3 e5/2 b4/2 d5/2 e5/4 | ./2 g5/2 a5/2 bb5/1 a5/1 g5/2 e5/2 d5/2 b4/2 | c5/2 c5/1 e5/3 c5/2 g4/2 a4/2 c5/4 | ./2 d5/2 f#5/2 a5/4 g5/2 f#5/2 d5/2 | e5/2 e5/1 g5/3 e5/2 b5/4 a5/2 g5/2 | b5/3 a5/3 g5/2 d5/4 g5/4 | c#6/3 b5/3 a5/2 e5/4 a5/4 | g5/3 e5/3 c5/2 f#5/3 a5/3 d6/2 |'
    W = '@hero g5/6 e5/2 g5/2 c6/6 | a5/6 f#5/2 a5/2 d6/6 | b5/3 a5/3 f#5/2 d5/4 f#5/4 | g5/6 f#5/2 e5/8 | g5/6 e5/2 g5/2 c6/6 | d6/6 c6/2 a5/2 f#5/6 | b5/3 d6/3 b5/2 f#5/2 a5/2 b5/4 | e5/2 g5/2 b5/2 e6/10 |'
    HJ = ('h.h.o.h.h.h.o.hh', 'h.h.o.h.h.hho.hh'); GO = '@riff e5/2 e5/2 g5/2 e5/2 b4/2 e5/2 g5/2 b5/2 | a5/2 f#5/2 d5/2 f#5/2 a5/2 f#5/2 d6/4 | e5/1 e5/1 g5/2 b5/2 g5/2 e5/1 e5/1 g5/2 b5/4 | f#5/1 f#5/1 a5/2 d6/2 a5/2 f#5/1 a5/1 d6/2 f#6/4 |'
    I = s.part('intro', [i, i], None, ST('x-.x-.x-....x-..'), 'r.h.r.h.r.h.r.hh'); A = s.part('A', [a, a2], V, ST('..x-..x-..x-.x-.'), HJ); A2 = s.part('A twin', [a, a2], V, UN(), HJ); BB = s.part('B', [b, b], W, AR('0123210321032103', 'pluck', 24), UPS)
    BR = s.part('bridge', [d, d], '@siren a4/3 e5/3 d5/2 e5/8 | g5/3 f#5/3 e5/2 b4/8 | a4/3 e5/3 d5/2 e5/2 g5/6 | f#5/8 d#5/4 b4/4 | @hero a5/6 e5/2 c5/4 e5/4 | b5/6 g5/2 e5/8 | c6/6 a5/2 e5/4 a5/4 | b5/8 d#6/8 |', '@answer ./8 a5/2 g5/2 e5/4 | ./8 e5/2 g5/2 b5/4 | ./10 c5/2 e5/4 | ./8 b4/2 d#5/2 f#5/4 | ./8 a4/2 c5/2 e5/4 | ./8 e5/2 d5/2 b4/4 | ./8 c5/2 e5/2 a4/4 | ./4 f#5/4 b5/8 |', 'r..r..r.r..r..r.')
    BU = s.part('build', [i, i], GO, ST('x-..x-..x-..x-..'), ('h.h.h.h.h.h.h.h.', 'hhhhhhhhhhhhhhhh')); B2 = s.part('B twin', [b, b], W, UN(), 'h.oh..o.h.oh..oh'); S.append(s.play(I, A, A2, BB, BR, BU, B2, loop=1))
    # ---- 2 station: machines that were never switched off. C minor, dry, an alarm in the distance
    s = Song('station', 29)
    i = s.stem(2, ['c3:d', 'db3:M'], ['k...k...k...k...', '....A.......A..A', '..R...R...R...R.'], ('reese', 'r-----r-----r-u-'), None, ('drone', ''), mix=(1., .5, .5, .4), lines=[('alarm', 'c5/4 f#4/4 c5/4 f#4/4 | db5/4 f4/4 db5/4 f4/4 |', .3)])
    a = s.stem(4, ['c3', 'c3', 'ab2:M', 'g2'], ['k...k...k...k...', '....q.......q...', ('..A..A........A.', '..A..A....A..A..')], ('acid', ('r.rrr.ro.rrr.rsf', 'r.rrr.ro.rrr.oso')), None, None, mix=(1., .55, .5, .3))
    b = s.stem(4, ['f2', 'c3', 'db3:M', 'g2:M'], [('x...............', X, X, X), ('k..k..k.k..k..k.', 'k..k..k.k..k..k.', 'k..k..k.k..k..k.', 'k..k..k.k.k.kkkk'), '....q.......q..Q'], ('dirt', 'r.rr.rr.r.rr.rr.'), 'x-------x-----m.', ('choir', 'u'), mix=(1., .52, .42, .36))
    c = s.stem(4, ['c3', 'eb3:M', 'f2', 'g2:M'], ['k.....k.........', '........g.......', ('A...A.....A.A...', 'A...A.....A..AA.')], ('reese', 'r--r--r-..r-r-u-'), None, ('pad', ''), mix=(1., .5, .5, .4))
    V = '@steel c5/2 c5/2 eb5/2 c5/2 ./2 g4/2 bb4/2 c5/2 | ./4 eb5/2 d5/2 c5/2 bb4/2 g4/4 | ab4/2 ab4/2 c5/2 ab4/2 ./2 eb5/2 d5/2 c5/2 | d5/6 bb4/2 g4/4 ./4 | c5/2 c5/2 g5/2 f5/2 ./2 eb5/2 d5/2 eb5/2 | g5/6 eb5/2 c5/4 g4/4 | ab5/6 g5/1 f5/1 eb5/4 c5/4 | g5/3 f5/3 d5/2 bb4/8 |'
    W = '@siren ./2 c6/6 ab5/4 f5/4 | ./2 eb5/6 g5/4 c5/4 | ./2 f5/6 ab5/4 db6/4 | c6/2 b5/6 g5/4 d5/4 | ./2 c6/4 bb5/2 ab5/4 c6/4 | eb6/6 d6/2 c6/4 g5/4 | ./2 ab5/2 db6/2 f6/6 db6/4 | d6/4 b5/4 g5/8 |'
    Y = '@riff g5/2 ./2 g5/2 ./2 eb5/2 c5/2 ./4 | bb5/2 ./2 bb5/2 ./2 g5/2 eb5/2 ./4 | ab5/2 ./2 ab5/2 ./2 f5/2 c5/2 ./4 | b5/2 ./2 b5/2 ./2 g5/8 | c6/2 ./2 c6/2 ./2 g5/2 eb5/2 ./4 | bb5/2 ./2 bb5/2 ./2 g5/2 bb5/2 ./4 | c6/2 ./2 ab5/2 ./2 f5/2 ab5/2 ./4 | g5/4 b5/4 d6/8 |'
    YA = '@blip ./12 g4/1 c5/1 eb5/1 g5/1 | ./12 g4/1 bb4/1 eb5/1 g5/1 | ./12 f4/1 ab4/1 c5/1 f5/1 | ./16 | ./12 eb5/1 c5/1 g4/1 c5/1 | ./12 g5/1 eb5/1 bb4/1 eb5/1 | ./12 c5/1 f5/1 ab5/1 c6/1 | ./16 |'
    I = s.part('intro', [i, i], None, AR('0.....1.....2...', 'tick', 24), 'h...h...h...h.h.'); A = s.part('A', [a, a], V, ST('....x-......x-..'), '..h...h...h...hh'); A2 = s.part('A echo', [a, a], V, SH(3, 'pluck'), 'h.hhh.hhh.hhh.hh')
    BB = s.part('B', [b, b], W, AR('0120120120120120', 'tick', 24), UPS); C = s.part('C', [c, c], Y, FI(YA), 'r.r.h.r.r.r.h.ro')
    BR = s.part('bridge', [i, i], '@icy c6/8 eb6/8 | f6/12 db6/4 | gb5/6 eb5/2 a5/8 | ab5/8 f5/4 db5/4 |', AR('0-..1-..2-..1-..', 'pluck', 12), 'r.......r.......'); B2 = s.part('B twin', [b, b], W, UN(), 'h.oh..o.h.oh..oh'); S.append(s.play(I, A, A2, BB, C, BR, B2, loop=1))
    # ---- 3 flue: the bass climbs a step every bar and never arrives; so does everybody else. B minor
    s = Song('flue', 24); RUN = 'hhohhhohhhohhhoh'
    a1 = s.stem(4, ['b2', 'c#3:d', 'd3:M', 'e3'], [('x...............', X, X, X), 'd..d..d.d..d..d.', '....s.......s...', '..W.....W.....W.'], ('oct', 'rrorrrorrrorrror'), None, None, mix=(1., .55, .4, .3), lines=[('str', 'f#4/16 | g4/16 | a4/16 | b4/16 |', .2)])
    a2 = s.stem(4, ['f#3', 'g3:M', 'a3:M', 'a#3:d'], ['d..d..d.d..d..d.', ('....s.......s...', '....s.......s...', '....s..s....s..s', '....s.s.s.s.ssss'), '..W.....W.....W.'], ('oct', 'rrorrrorrrorrror'), (X, X, X, 'x-------x-x-x-x-'), None, mix=(1., .55, .4, .3), lines=[('str', 'c#5/16 | d5/16 | e5/16 | g5/16 |', .2)])
    b = s.stem(4, ['g3:M', 'a3:M', 'b2', 'f#3:M'], [('x...............', X, X, X), 'd.d.d.d.d.d.d.d.', ('....g.......g...', '....g.......g...', '....g.......g...', '....g...g.s.ssss')], ('dirt', 'rrrrrrrrrrrrrrof'), 'x-------x-------', ('choir', 'a'), mix=(1., .5, .4, .4))
    d = s.stem(4, ['b2', 'g2:M', 'e3:M', 'f#3:M'], ['e..e....e..e....', ('..W....W....W...', '..W....W...W..W.'), ('t.u.v...t.u.v...', 't.u.v...t.u.v...', 't.u.v...t.u.v...', 't.t.t.t.ttttuuvv')], ('growl', 'r-------r-------'), None, ('choir', 'o'), mix=(1., .5, .4, .5))
    Z = ''; Zt = [('b4', 'f#4', 'c#5', 'd5', 'b4', 'd5'), ('c#5', 'g4', 'd5', 'e5', 'c#5', 'e5'), ('d5', 'a4', 'e5', 'f#5', 'd5', 'f#5'), ('e5', 'b4', 'f#5', 'g5', 'e5', 'g5'), ('f#5', 'c#5', 'g#5', 'a5', 'f#5', 'a5'), ('g5', 'd5', 'a5', 'b5', 'g5', 'b5'), ('a5', 'e5', 'b5', 'c#6', 'a5', 'c#6')]
    for x in Zt: Z += '%s/2 %s/1 %s/3 %s/2 %s/4 %s/2 %s/2 | ' % (x[0], x[1], x[0], x[2], x[3], x[4], x[5])
    V = '@lead '+Z+'a#5/2 g5/1 a#5/3 c#6/2 e6/4 c#6/2 a#5/2 |'
    V2 = '@hero f#5/3 d5/3 b4/2 d5/4 f#5/4 | g5/6 e5/2 c#5/2 e5/2 g5/4 | a5/3 f#5/3 d5/2 f#5/4 a5/4 | b5/6 g5/2 e5/2 g5/2 b5/4 | c#6/3 a5/3 f#5/2 a5/4 c#6/4 | d6/6 b5/2 g5/2 b5/2 d6/4 | e6/2 c#6/2 a5/2 c#6/2 e6/4 c#6/4 | e6/2 c#6/2 a#5/2 g5/2 e5/2 g5/2 a#5/2 c#6/2 |'
    W = '@hero d5/2 g5/4 a5/2 b5/2 g5/6 | e5/2 a5/4 b5/2 c#6/2 a5/6 | f#5/2 b5/4 c#6/2 d6/2 b5/6 | c#6/2 a#5/4 c#6/2 e6/2 c#6/6 | d6/2 b5/4 a5/2 g5/2 b5/6 | e6/2 c#6/4 b5/2 a5/2 c#6/6 | f#6/2 d6/4 c#6/2 b5/2 d6/6 | a#5/4 c#6/4 e6/4 c#6/4 |'
    BR = s.part('bridge', [d], '@siren f#5/12 d5/4 | g5/12 d5/4 | g#5/12 e5/4 | a#5/8 c#6/8 |', AR('0123450123450123', 'tick', 12), 'rrrrrrrrrrrrrrrr'); A = s.part('A', [a1, a2], V, AR('0120120120120120', 'pluck', 24), RUN); A2 = s.part('A two', [a1, a2], V2, AR('0123123423453456', 'pluck', 12), RUN)
    BB = s.part('B', [b, b], W, AR('0123012301230123', 'pluck', 24), 'hohohohohohohoho'); B2 = s.part('B twin', [b, b], W, UN(), RUN); A3 = s.part('A twin', [a1, a2], V, UN('under'), RUN); S.append(s.play(BR, A, A2, BB, BR, A3, B2, loop=1))
    # ---- 4 freight: wheels over joints, a gallop, a horn in the tunnel. G minor
    s = Song('freight', 22); TR = 'SSSSsSSSSSSSsSSS'
    a = s.stem(4, ['g2', 'g2', 'eb3:M', 'f3:M'], ['k...k...k...k...', TR, 'y.......y.......'], ('pick', ('r.rrr.rrr.rrr.rr', 'r.rrr.rrr.rrr.sd')), None, None, mix=(1., .7, .5, .3))
    a2 = s.stem(4, ['g2', 'bb2:M', 'c3', 'd3:M'], ['k...k...k...k...', (TR, TR, TR, 'S.sSs.sSsSsSssss'), 'y.......y.......'], ('pick', 'r.rrr.rrr.rrr.rr'), 'm.mmx-m.m.mmx-m.', None, mix=(1., .65, .4, .3))
    b = s.stem(4, ['eb3:M', 'f3:M', 'g2', 'g2'], [('x...............', X, X, X), 'k..kk..kk..kk..k', '....g.......g...'], ('dirt', 'r.rrr.rrr.rrr.of'), 'x-----x-x-----x-', None, mix=(1., .52, .48, .3), lines=[('brass', 'bb3/16 | c4/16 | d4/8 bb3/8 | g3/16 |', .3)])
    c = s.stem(4, ['c3', 'eb3:M', 'd3:M', 'd3:M'], [('k..kk..kk..kk..k', 'k..kk..kk..kk..k', 'k..k..k...k.....', 'k.k.k.k.k.k.k.k.'), ('....g.......g...', '....g.......g...', 'g..g..g...g.....', '....s.s.ssssssss')], ('dirt', ('r.rrr.rrr.rrr.of', 'r.rrr.rrr.rrr.of', 'r-.r-.r---r-....', 'rrrrrrrrrrrrrrrr')), ('x-----x-x-----x-', 'x-----x-x-----x-', 'x-.x-.x---x-....', 'x---------------'), None, mix=(1., .52, .48, .3))
    d = s.stem(2, ['g2', 'eb3:M'], ['y..Y..y.Y...y..Y', 'V.......V.......'], ('warm', 'r.r.r.r.r.r.r.r.'), None, ('drone', ''), mix=(1., .5, .5, .4), lines=[('horn', 'g3/6 ./2 g3/8 | ./16 |', .45)])
    V = '@lead g4/3 bb4/3 d5/3 g5/3 f5/2 d5/2 | d5/3 c5/3 bb4/3 g4/3 bb4/2 c5/2 | bb4/3 eb5/3 g5/3 bb5/3 a5/2 g5/2 | a5/3 g5/3 f5/3 c5/3 d5/2 f5/2 | g5/3 d5/3 bb4/3 d5/3 g5/2 a5/2 | bb5/3 f5/3 d5/3 f5/3 bb5/2 c6/2 | c6/3 g5/3 eb5/3 g5/3 c6/2 d6/2 | d6/3 a5/3 f#5/3 a5/3 d5/4 |'
    W = '@hero ./4 g5/4 bb5/6 g5/2 | a5/4 f5/4 c6/8 | ./4 bb5/4 d6/6 bb5/2 | bb5/4 a5/2 g5/2 d5/8 | eb6/2 d6/2 c6/8 g5/4 | bb5/2 c6/2 bb5/8 g5/4 | a5/3 a5/3 a5/4 d6/6 | a5/4 f#5/4 a5/4 d6/4 |'
    K = '@low g5/6 d5/2 f5/8 | eb5/6 f5/2 g5/8 | bb5/6 g5/2 a5/2 bb5/6 | g5/16 |'; K2 = '@riff d5/2 g5/2 d5/2 bb5/2 d5/2 g5/2 d5/2 bb5/2 | eb5/2 g5/2 eb5/2 bb5/2 eb5/2 g5/2 eb5/2 bb5/2 | d5/2 g5/2 bb5/2 d6/2 d5/2 g5/2 bb5/2 d6/2 | eb5/2 g5/2 bb5/2 eb6/2 eb6/8 |'
    HT = 'h.hoh.hoh.hoh.ho'; I = s.part('tunnel', [d, d], K, AR('0.1.2.1.0.1.2.1.', 'tick', 24), 'r.rrr.rrr.rrr.rr'); A = s.part('A', [a, a2], V, ST('..x-..x-..x-..x-'), HT); A2 = s.part('A run', [a, a2], V, AR('0123012301230123', 'pluck', 24), HT); BB = s.part('B', [b, c], W, AR('0231023102310231', 'pluck', 24), HT)
    A3 = s.part('A twin', [a, a2], V, UN(), HT); BU = s.part('build', [d, d], K2, AR('0.2.4.2.0.2.4.2.', 'pluck', 12), 'hhhhhhhhhhhhhhhh'); B2 = s.part('B twin', [b, c], W, UN(), HT); S.append(s.play(I, A, A2, BB, A3, I, BU, B2, A2, loop=1))
    # ---- 5 cold: glass and breath over a slow pulse. F# minor with ninths
    s = Song('cold', 31)
    a = s.stem(4, ['f#2:m9', 'd3:J', 'a2:M9', 'e3:M'], [('k.....k.........', 'k.....k...k.....'), '........r.......', ('....F.....F..F..', '..F...F.....F...')], ('warm', 'r...r...r...r.r.'), None, ('pad', ''), mix=(.85, .6, .5, .42), vol=.88, lines=[('ice', 'c#5/16 | f#5/16 | e5/16 | b4/16 |', .3)])
    b = s.stem(4, ['b2:m7', 'f#2', 'd3:M', 'c#3'], [('k.....k...k.....', 'k.....k...k...k.'), '........g.......', '..F...F...F...F.'], ('warm', 'r-r.r-r.r-r.r-f.'), None, ('choir', 'u'), mix=(.95, .6, .5, .45), vol=.94)
    c = s.stem(4, ['d3:J', 'e3:M', 'c#3', 'f#2'], ['k...k...k...k...', ('....s.......s...', '....s.......s...', '....s.......s...', '....s.....s.s.ss')], ('oct', 'r.r.r.r.r.r.r.o.'), None, ('pad', ''), mix=(1., .55, .5, .42))
    d = s.stem(2, ['g2:J', 'f#2:m9'], [('b...............', X)], ('warm', 'r---------------'), None, ('choir', 'o'), mix=(.7, .4, .5, .55), vol=.75, lines=[('gust', 'c4/16 | c4/16 |', .4), ('ice', 'b4/6 d5/6 f#5/4 | a4/6 c#5/6 f#5/4 |', .35)])
    V = '@icy c#6/6 a5/6 g#5/4 | f#5/12 ./4 | e5/4 a5/4 b5/2 c#6/6 | b5/10 ./2 g#5/4 | c#6/6 e6/6 c#6/4 | a5/6 f#5/2 a5/8 | e5/4 a5/4 c#6/8 | b5/6 g#5/2 e5/8 |'; VA = '@bell ./16 | ./6 a5/3 c#6/3 d6/4 | ./16 | ./10 e5/2 b4/4 | ./16 | ./8 d5/4 f#5/4 | ./8 e5/4 a5/4 | ./8 b4/4 g#4/4 |'
    W = '@soft d5/3 f#5/3 a5/10 | a5/3 g#5/3 f#5/2 c#5/8 | f#5/3 a5/3 d6/10 | c#6/3 b5/3 g#5/10 | d5/3 f#5/3 b5/10 | a5/3 g#5/3 f#5/2 c#6/8 | f#5/3 a5/3 f#6/6 e6/4 | e6/3 c#6/3 g#5/10 |'
    Y = '@hero f#5/2 a5/2 ./2 c#6/2 a5/2 f#5/2 a5/4 | g#5/2 b5/2 ./2 e6/2 b5/2 g#5/2 b5/4 | g#5/2 c#6/2 ./2 e6/2 c#6/2 g#5/2 c#6/4 | a5/6 g#5/2 f#5/8 | f#5/2 a5/2 ./2 d6/2 c#6/2 a5/2 f#5/4 | g#5/2 b5/2 ./2 e6/2 d6/2 b5/2 g#5/4 | e5/2 g#5/2 ./2 c#6/2 b5/2 g#5/2 e5/4 | f#5/4 c#6/4 f#6/8 |'
    A = s.part('A', [a, a], V, VA, 'r.......r...r...'); A2 = s.part('A flakes', [a, a], V, AR('0-.2-.4-.2-.6-3-', 'tick', 24), 'r...h...r...h...'); BB = s.part('B', [b, b], W, AR('0-.2-.1-.3-.4-2-', 'pluck', 24), 'h...h...h...h.h.'); BR = s.part('bridge', [d, d], '@icy d6/10 b5/6 | a5/16 | f#5/6 g5/4 b5/6 | c#6/6 b5/2 a5/8 |', AR('....1-......2-..', 'bell', 24), 'n...............')
    C = s.part('C', [c, c], Y, AR('0120120120120120', 'pluck', 24), 'h.o.h.o.h.o.h.oh'); B2 = s.part('B two', [b, b], W, UN('under'), 'h.r.h.r.h.r.h.r.'); C2 = s.part('C twin', [c, c], Y, UN(), 'h.o.h.o.h.o.h.oh'); S.append(s.play(BR, A, BB, A2, C, BR, B2, C2, loop=1))
    # ---- 6 second: a hive that listens. Bars of 5+5+6, tritones; it says the title's tune back, and gets it wrong
    s = Song('second', 28); SW = 'r....r....r.....'
    a = s.stem(4, ['f2:d', 'gb2:M', 'f2:d', 'b2:M'], ['b....v....v..u..', '........w....W..', '..E.E.....E.E...'], ('growl', 'r----r----r--u--'), None, ('drone', ''), mix=(1., .62, .5, .4))
    b = s.stem(4, ['f2:5', 'f2:d', 'ab2:5', 'ab2:d'], ['e..e......e..e..', (X, '..W..W....W.W.W.', X, '..W..W....W.W.W.')], ('growl', ('r---------------', 'r-------b-------')), None, ('choir', 'u'), mix=(1., .45, .5, .5))
    c = s.stem(4, ['f2:d', 'f2:d', 'gb2:M', 'a2:a'], [('x...............', X, X, X), ('k....k....k..k..', 'k....k....k..k.k'), ('.....g.......g..', '.....g.......g..', '.....g.......g..', '.....g....g.g.gg')], ('dirt', 'r.rr.r.rr.r.r.b.'), 'x-m.mx-m.mx--M--', None, mix=(1., .55, .5, .3))
    d = s.stem(4, ['db3', 'a2', 'f2', 'db3:a'], ['k.....v.....v...', '........g.......', '....W......W....'], ('growl', 'r-----r---r---r-'), None, ('choir', 'a'), mix=(1., .5, .5, .5))
    V = '@siren f4/5 b4/5 ab4/6 | bb4/5 gb4/5 db5/6 | f4/3 ab4/3 b4/3 d5/3 b4/4 | d#5/5 f#5/5 b4/6 | f5/5 b5/5 ab5/6 | bb5/5 gb5/5 db6/6 | b5/3 ab5/3 f5/3 d5/3 b4/4 | f#5/5 d#5/5 b4/6 |'
    M1 = '@lead f4/3 c5/3 bb4/2 c5/2 eb5/6 | ./16 | ab4/3 eb5/3 db5/2 eb5/2 gb5/6 | ./16 | f5/3 c6/3 bb5/2 c6/2 eb6/6 | ./16 | ab5/3 eb6/3 db6/2 eb6/6 ./2 | ./16 |'; M2 = '@wrong ./16 | f4/3 b4/3 bb4/2 b4/2 d5/6 | ./16 | ab4/3 d5/3 db5/2 d5/2 f5/6 | ./16 | f5/3 b5/3 bb5/2 b5/2 d6/6 | ./16 | ab5/3 d6/3 db6/2 d6/2 b5/6 |'
    Y = '@lead b5/3 ab5/3 f5/3 ab5/3 b5/4 | d6/3 b5/3 ab5/3 f5/3 ab5/4 | db6/3 bb5/3 gb5/3 bb5/3 db6/4 | a5/5 c#6/5 f5/6 | f5/3 ab5/3 b5/3 d6/3 b5/4 | ab5/3 f5/3 b4/3 f5/3 ab5/4 | bb5/3 gb5/3 db5/3 gb5/3 bb5/4 | c#6/5 a5/5 f6/6 |'
    G = '@hero ab5/10 e5/6 | e5/10 c5/6 | c5/10 ab4/6 | a4/5 db5/5 f5/6 | ab5/6 g5/2 e5/8 | a5/6 g#5/2 e5/8 | ab5/6 f5/2 c5/8 | f5/5 a5/5 db6/6 |'
    A = s.part('A', [a, a], V, AR('0....1....2.....', 'wrong', 12), SW); B_ = s.part('mimic', [b, b], M1, M2, ('r...............', 'r....r....r..r..')); C = s.part('C', [c, c], Y, AR('0120120120120123', 'pluck', 24), 'h.hh.h.hh.h.h.o.'); D = s.part('D', [d, d], G, AR('0-1-2-1-3-2-1-2-', 'bell', 24), 'r..r..r..r..r...')
    A2 = s.part('A two', [a, a], V, OV('under'), SW); C2 = s.part('C twin', [c, c], Y, UN(), 'h.hh.h.hh.h.h.o.'); S.append(s.play(A, B_, C, A2, D, C2, B_[:2], loop=0))
    # ---- 7 heart: the theme in D minor, over a pulse that isn't yours
    s = Song('heart', 23); PU = 'e.e.....e.e.....'
    d = s.stem(2, ['d3', 'bb2:M'], [PU, ('b...............', '........v...v...')], ('warm', 'r-------r-------'), None, ('choir', 'o'), mix=(1., .42, .5, .55), vol=.9)
    a1 = s.stem(4, ['d3', 'bb2:M', 'c3:M', 'a2:M'], [('x...............', X, X, X), 'd.ddd.ddd.ddd.dd', '....g.......g...'], ('dirt', ('r.rrr.rrr.rrr.of', 'r.rrr.rrr.rrr.rr')), ('x--x--x-x-x-----', 'x-----x-x-m.m.m.'), None, mix=(1., .5, .5, .3))
    a2 = s.stem(4, ['d3', 'f3:M', 'g3', 'a2:M'], [('d.ddd.ddd.ddd.dd', 'd.ddd.ddd.ddd.dd', 'd.ddd.ddd.ddd.dd', 'd.d.d.d.dddddddd'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...s.s.ssss')], ('dirt', ('r.rrr.rrr.rrr.of', 'r.rrr.rrr.rrr.rr')), ('x--x--x-x-x-----', 'x-----x-x-m.m.m.'), None, mix=(1., .5, .5, .3))
    b1 = s.stem(4, ['bb2:M', 'c3:M', 'd3', 'f3:M'], [('x...............', X, X, X), 'd...d...d...d.d.', '........g.......', PU], ('saw', 'rrorrrorrrorrror'), 'x---------------', ('choir', 'a'), mix=(1., .5, .4, .45))
    b2 = s.stem(4, ['bb2:M', 'g2', 'a2:M', 'a2:M'], [('d...d...d...d.d.', 'd...d...d...d.d.', 'd...d...d...d.d.', 'd.d.d.d.dddddddd'), ('........g.......', '........g.......', '........g.......', '..s...s.s.s.ssss'), PU], ('saw', 'rrorrrorrrorrror'), 'x---------------', ('choir', 'a'), mix=(1., .5, .4, .45))
    V = '@hero d5/3 a5/3 g5/2 a5/2 c6/6 | bb5/3 a5/3 f5/2 d5/8 | e5/3 g5/3 f5/2 g5/2 c6/6 | c#6/3 bb5/3 a5/2 e5/8 | d5/3 a5/3 g5/2 a5/2 d6/6 | c6/3 a5/3 f5/2 c5/8 | g5/3 bb5/3 d6/2 bb5/2 g5/6 | a5/4 c#6/4 e6/8 |'
    W = '@lead f5/3 f5/3 g5/2 f5/2 d5/2 bb4/4 | g5/3 g5/3 a5/2 g5/2 e5/2 c5/4 | a5/3 a5/3 bb5/2 a5/2 f5/2 d5/4 | c6/6 a5/2 f5/4 a5/4 | d6/3 d6/3 c6/2 bb5/2 f5/2 bb5/4 | bb5/3 bb5/3 a5/2 g5/2 d5/2 g5/4 | a5/4 c#6/4 e6/4 c#6/4 | a5/2 a5/2 ./2 a5/2 e5/2 g5/2 c#6/4 |'
    K = '@siren d5/3 a5/3 ./10 | bb5/3 f5/3 ./10 | d5/3 a5/3 g5/2 a5/2 c6/6 | bb5/6 a5/2 f5/8 |'; KA = '@answer ./8 d5/3 f5/3 a4/2 | ./8 d5/3 f5/3 bb4/2 | ./16 | ./8 bb4/4 d5/4 |'
    I = s.part('pulse', [d, d], None, AR('0---....1---....', 'bell', 24), 'n...............'); A = s.part('A', [a1, a2], V, AR('0123012301230123', 'pluck', 24), HT); A2 = s.part('A twin', [a1, a2], V, UN(), HT); BB = s.part('B', [b1, b2], W, AR('0321032103210321', 'pluck', 24), 'h.h.o.h.h.h.o.h.'); BR = s.part('bridge', [d, d], K, KA, 'r.r.....r.r.....')
    B2 = s.part('B twin', [b1, b2], W, UN(), 'h.h.o.h.h.h.o.hh'); A3 = s.part('A high', [a1, a2], V, OV('under'), RUN); S.append(s.play(I, A, A2, BB, BR, A3, B2, loop=1))
    # ---- the giants. One: A phrygian, a riff like a gate that shuts
    s = Song('boss1', 22); HB = RUN
    a = s.stem(4, ['a2', 'a2', 'bb2:M', 'a2'], [('k.k...k.k.k...k.', 'k.k...k.k.k.k.k.'), '....g.......g...'], ('dirt', ('rr.rr.rorr.rr.uu', 'rr.rr.rorr.rr.sf')), ('mm.mx-mmmm.mu-m.', 'mm.mx-mmmm.mx-m.'), None, mix=(1., .55, .5, .3))
    b = s.stem(4, ['d3', 'f3:M', 'g2:M', 'e3:M'], [('x...............', X, X, X), ('k.k.k.k.k.k.k.k.', 'k.k.k.k.k.k.k.k.', 'k.k.k.k.k.k.k.k.', 'k.k.k.k.kkkkkkkk'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...g.g.ssss')], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-------x-----x-', ('choir', 'a'), mix=(1., .52, .45, .32))
    c = s.stem(2, ['a2', 'bb2:M'], [('b.....b.....b...', 'b.....b.uuttuuvv'), '....A.......A...'], ('reese', 'r-----r-----r---'), ('x-----x-----x---',), None, mix=(1., .5, .5, .3))
    V = '@riff e4/2 a4/2 ./2 a4/2 a4/2 bb4/2 a4/4 | c5/2 a4/2 ./2 bb4/2 a4/2 g4/2 e4/4 | d4/2 f4/2 ./2 f4/2 bb4/2 a4/2 f4/4 | e5/3 eb5/3 d5/2 c5/2 bb4/2 a4/4 | e5/2 a5/2 ./2 a5/2 c6/2 bb5/2 a5/4 | e6/3 d6/3 bb5/2 c6/2 bb5/2 a5/4 | d6/3 bb5/3 f5/2 bb5/2 d6/2 bb5/4 | a5/2 a5/2 ./2 eb6/2 e6/8 |'
    W = '@hero d5/4 a5/4 f5/3 a5/3 d6/2 | c6/4 a5/4 f5/3 a5/3 c6/2 | b5/4 d6/4 g5/3 b5/3 d6/2 | e6/4 b5/4 g#5/8 | f5/4 d5/4 a5/3 f5/3 d5/2 | a5/4 f5/4 c6/3 a5/3 f5/2 | b5/4 g5/4 d6/3 b5/3 g5/2 | g#5/3 b5/3 d6/2 e6/8 |'
    K = '@siren a4/6 e5/6 c5/4 | bb4/6 f5/6 d5/4 | a5/6 e5/6 c5/4 | bb5/6 f5/2 bb5/8 |'
    I = s.part('riff', [a], None, ST('x-..x-......x-..'), HB); A = s.part('A', [a, a], V, ST('....x-......x-..'), HB); A2 = s.part('A twin', [a, a], V, UN(), HB); BB = s.part('B', [b, b], W, AR('0123012301230123', 'pluck', 24), HB); C = s.part('gate', [c, c], K, AR('0.0.1.0.0.1.2.1.', 'pluck', 24), 'h.....h.....h...'); B2 = s.part('B twin', [b, b], W, UN(), HB)
    S.append(s.play(I, A, BB, C, A2, B2, loop=1))
    # ---- two: B flat minor, half as fast, twice as heavy; chords a third apart that don't belong together
    s = Song('boss2', 27)
    a = s.stem(4, ['bb2', 'bb2', 'gb2', 'a2:d'], ['b.....k.k.......', '........q.......', ('....V.....V.V...', '....V.....V.VVUU')], ('reese', 'r--r--r-r-----u-'), 'x-----m.m.m---u-', None, mix=(1., .55, .52, .3))
    b = s.stem(4, ['gb2:M', 'ab2:M', 'bb2', 'f2:M'], [('x...............', X, X, X), ('k..k..k.k..k..k.', 'k..k..k.k..k..k.', 'k..k..k.k..k..k.', 'k..k..k.k.k.k.k.'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...u.u.ttss')], ('dirt', 'r.rrr.rrr.rrr.ro'), 'x-------x-------', ('choir', 'a'), mix=(1., .52, .42, .4))
    c = s.stem(2, ['e3:M', 'bb2'], ['v..v..v.u..u..t.', '....A..A....A...'], ('acid', 'r.rrr.r.r.rrr.r.'), None, ('drone', ''), mix=(1., .6, .5, .35))
    V = '@siren bb4/4 ./2 bb4/2 f4/2 db5/2 bb4/4 | ./4 c5/2 db5/2 f5/6 e5/2 | db5/4 ./2 db5/2 a4/2 gb5/2 db5/4 | eb5/6 c5/2 a4/8 | bb5/4 ./2 bb5/2 f5/2 db6/2 bb5/4 | ./4 c6/2 db6/2 f6/6 db6/2 | a5/4 ./2 a5/2 gb5/2 db6/2 a5/4 | c6/4 eb6/4 a5/8 |'
    W = '@hero db5/4 gb5/6 f5/2 gb5/4 | c5/4 ab5/6 gb5/2 ab5/4 | db5/4 bb5/6 ab5/2 bb5/4 | a5/8 c6/4 a5/4 | gb5/4 db6/6 b5/2 bb5/4 | ab5/4 eb6/6 db6/2 c6/4 | f6/6 db6/2 bb5/8 | a5/4 c6/4 f5/8 |'
    K = '@steel b4/2 e5/2 g#5/2 e5/2 b5/8 | bb4/2 db5/2 f5/2 db5/2 bb5/8 | g#5/2 b5/2 e6/2 b5/2 g#5/8 | f5/2 bb5/2 db6/2 bb5/2 f5/8 |'
    A = s.part('A', [a, a], V, AR('0.......1.......', 'low', 0), 'r...h...o...h...'); BB = s.part('B', [b, b], W, AR('0123210301232103', 'pluck', 24), H8); C = s.part('C', [c, c], K, SH(4, 'answer'), 'h.h.h.h.h.h.h.h.'); A2 = s.part('A twin', [a, a], V, UN(), 'h.r.h.r.o.r.h.rr'); B2 = s.part('B twin', [b, b], W, UN(), 'h.o.h.o.h.o.h.oh'); I = s.part('stomp', [a], None, ST('x-......x-......'), 'r...h...o...h...')
    S.append(s.play(I, A, BB, C, A2, B2, loop=1))
    # ---- the second queen: C minor, everything there is; at the end the theme steps up into D
    s = Song('final', 21)
    i = s.stem(2, ['ab2:M', 'g2:M'], [('x...........b...', 'b.....b.uuttssss'), 'd.......d.......'], ('dirt', 'r---------------'), 'x---------------', ('choir', 'a'), mix=(1., .42, .4, .62))
    a = s.stem(4, ['c3', 'c3', 'ab2:M', 'g2:M'], [('ddd.ddd.ddd.dddd', 'ddd.ddd.ddd.ddd.'), '....g.......g...'], ('dirt', ('rrrorrrorrrorrsf', 'rrrorrrorrrorrrr')), ('mmmmx-mmmmmmx-mm', 'mmmmx-mmx-x-x---'), None, mix=(1., .52, .5, .3))
    t = s.stem(4, ['c3', 'ab2:M', 'bb2:M', 'g2:M'], [('x...............', X, X, X), 'd.ddd.ddd.ddd.dd', '....g.......g...'], ('dirt', 'r.rrr.rrr.rrr.of'), ('x--x--x-x-x-----', 'x-----x-x-------'), ('choir', 'a'), mix=(1., .5, .44, .38))
    b1 = s.stem(4, ['f2', 'bb2:M', 'eb3:M', 'ab2:M'], [('x...............', X, X, X), 'd...d...d...d...', '....g.......g...'], ('saw', 'rrorrrorrrorrror'), 'x---------------', ('choir', 'a'), mix=(1., .5, .4, .5))
    b2 = s.stem(4, ['d3:d', 'g2:M', 'c3', 'g2:M'], [('d...d...d...d...', 'd...d...d...d...', 'd...d...d...d...', 'd.d.d.d.dddddddd'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...ssssssss')], ('saw', 'rrorrrorrrorrror'), 'x---------------', ('choir', 'a'), mix=(1., .5, .4, .5))
    m = s.stem(4, ['d3', 'bb2:M', 'c3:M', 'g2:M'], [('x...............', X, 'x...............', X), ('d.ddd.ddd.ddd.dd', 'd.ddd.ddd.ddd.dd', 'd.ddd.ddd.ddd.dd', 'd.ddd.dddddddddd'), ('....g.......g...', '....g.......g...', '....g.......g...', '....g...g.g.ssss')], ('dirt', 'r.rrr.rrr.rrr.of'), ('x--x--x-x-x-----', 'x-----x-x-------'), ('choir', 'a'), mix=(1., .5, .44, .4))
    V = '@steel c5/1 c5/1 g5/2 eb5/2 c5/2 g4/2 c5/2 eb5/2 d5/2 | ./2 ab5/2 g5/2 f5/2 eb5/2 f5/2 eb5/2 c5/2 | ab4/1 ab4/1 eb5/2 c5/2 ab4/2 eb5/2 ab5/2 eb5/2 c5/2 | d5/2 b4/2 d5/2 f5/2 g5/4 b5/4 | c5/1 c5/1 g5/2 eb5/2 c5/2 g5/2 c6/2 g5/2 eb5/2 | c6/3 bb5/3 g5/2 eb5/4 g5/4 | ab5/6 g5/1 f5/1 eb5/4 c5/4 | d5/2 g5/2 b5/2 d6/10 |'
    TH = '@hero c5/3 g5/3 f5/2 g5/2 bb5/6 | ab5/3 g5/3 eb5/2 c5/8 | d5/3 f5/3 eb5/2 f5/2 bb5/6 | b5/3 ab5/3 g5/2 d5/8 | c5/3 g5/3 f5/2 g5/2 c6/6 | c6/3 bb5/3 ab5/2 eb5/8 | f5/3 bb5/3 c6/2 d6/2 bb5/6 | b5/4 d6/4 g5/8 |'
    W = '@hero c6/6 ab5/2 f5/4 ab5/4 | bb5/6 f5/2 d5/8 | bb5/6 g5/2 eb5/4 g5/4 | ab5/6 eb5/2 c5/8 | ab5/4 f5/4 d5/4 f5/4 | g5/4 b5/4 d6/8 | eb6/6 d6/2 c6/4 g5/4 | b5/8 g5/4 d5/4 |'
    TM = '@hero d5/3 a5/3 g5/2 a5/2 c6/6 | bb5/3 a5/3 f5/2 d5/8 | e5/3 g5/3 f5/2 g5/2 c6/6 | b5/3 a5/3 g5/2 d5/8 | d5/3 a5/3 g5/2 a5/2 d6/6 | d6/3 c6/3 bb5/2 f5/8 | g5/3 c6/3 d6/2 e6/2 c6/6 | d6/8 b5/4 g5/4 |'
    I = s.part('intro', [i, i], '@siren c5/8 eb5/8 | d5/8 g5/8 | ab5/8 eb5/8 | b5/16 |', AR('0123123023013012', 'pluck', 24), 'c.......h.h.h.h.'); A = s.part('A', [a, a], V, ST('....x-......x-..'), HB); TT = s.part('theme', [t, t], TH, AR('0123012301230123', 'pluck', 24), HB); BB = s.part('B', [b1, b2], W, AR('0123210301232103', 'pluck', 24), HT)
    A2 = s.part('A twin', [a, a], V, UN(), HB); T3 = s.part('theme in D', [m, m], TM, UN(), HB); B2 = s.part('B twin', [b1, b2], W, UN(), HT); S.append(s.play(I, A, TT, BB, I, A2, T3, B2, loop=1))
    # ---- between fights: feet on a crate, ammunition in a box
    s = Song('rest', 32)
    a = s.stem(2, ['a2:m7', 'd3:D'], [('k..k......k.....', 'k..k......k..k..'), '....c.......c...', ('R.....R.R.....RR', '..R...R.R...R...')], ('warm', ('r--r..o.r..s.of.', 'r--r..o.r..x.fd.')), None, ('pad', ''), mix=(.8, .75, .5, .32), vol=.85)
    b = s.stem(4, ['f2:J', 'g2:M', 'e3:m7', 'a2:m7'], [('k.....k...k.....', 'k.....k...k..k..'), '....c.......c...', '..R...R...R...R.'], ('warm', ('r---r-..o-f-r-..', 'r---r-..o-f-..d.')), None, ('pad', ''), mix=(.8, .75, .5, .36), vol=.85)
    V = '@soft ./2 e5/2 g5/1 a5/3 ./2 g5/2 e5/4 | ./2 f#5/2 e5/1 d5/3 c5/2 a4/6 | ./2 e5/2 g5/1 a5/3 ./2 c6/2 b5/1 a5/3 | f#5/6 e5/2 d5/4 ./4 |'; W = '@soft ./2 c6/4 a5/2 e5/2 a5/6 | ./2 b5/4 g5/2 d5/8 | ./2 g5/2 b5/2 d6/4 b5/2 g5/4 | a5/6 g5/2 e5/4 ./4 |'
    A = s.part('A', [a, a], V, AR('....2-....1-..0-', 'tick', 12), 'r..rr..rr..rr..r'); A2 = s.part('A comp', [a, a], V, ST('...x-.....x-....'), 'h..rh..rh..rh..r'); B_ = s.part('B', [b], W, AR('0-2-1-3-2-1-0-1-', 'tick', 24), 'h..rh..rh..rh..o'); N_ = s.part('vamp', [a, a], None, AR('0..2..3.2..1..0.', 'bell', 24), 'r..rr..rr..rr..r'); S.append(s.play(N_, A, A2, B_, B_, A, loop=1))
    # ---- short ones
    s = Song('over', 32); a = s.stem(3, ['a2', 'f2:M', 'd3,a2'], [('b...............', 'b.......v.......', 'b.......b.......')], ('warm', 'r-------r-------'), None, ('choir', 'o'), mix=(.8, .45, .5, .7))
    A = s.part('fall', [a], '@siren a4/3 e5/3 d5/2 e5/2 c5/6 | c5/3 a4/3 g4/2 f4/8 | f4/4 d4/4 a4/8 |', '@under e4/8 c5/8 | a4/8 c4/8 | d4/8 e4/8 |'); S.append(s.play(A, loop=255))
    s = Song('clear', 24)
    a = s.stem(3, ['a2:M', 'f2:M,g2:M', 'a2:M'], [('x..k..k.k.k.k...', 'k..k..k.k..k..k.', 'x...............'), ('....s...s.s.s...', 's..s..s.s..s..s.', 'k...............')], ('dirt', ('r-.r-.r-r-r---..', 'r-.r-.r-r-.r-.r-', 'r---------------')), ('x-.x-.x-x-x---..', 'x-.x-.x-x-.x-.x-', 'x---------------'), None, mix=(1., .5, .5, .4), lines=[('brass', 'a3/3 e4/3 d4/2 e4/2 g4/6 | f4/3 c4/3 a3/2 g4/3 d4/3 b3/2 | a4/16 |', .35)])
    b = s.stem(4, ['a2:M', 'g2:M', 'd3:M', 'a2:M'], ['k.......k.....k.', '....R.......R...'], ('warm', 'r--r--r-r-----o-'), None, ('pad', ''), mix=(.7, .65, .5, .45), vol=.75)
    F = s.part('fanfare', [a], '@hero a4/3 e5/3 d5/2 e5/2 g5/6 | a5/3 f5/3 c5/2 b5/3 g5/3 d5/2 | c#6/2 c#6/1 c#6/1 e6/12 |', UN(), ('h.h.h.h.h.h.h.h.', 'h..h..h.h..h..h.', 'c...............')); L1 = s.part('after', [b], '@soft e5/6 c#5/2 a4/8 | d5/6 b4/2 g4/8 | a4/3 d5/3 f#5/2 a5/8 | e5/12 ./4 |', AR('0-2-4-2-3-2-4-2-', 'bell', 24), 'r...r...r...r...'); L2 = s.part('after two', [b], None, AR('0---2---4---3---', 'bell', 24), 'r...r...r...r...')
    S.append(s.play(F, L1, L2, loop=1))
    # ---- escape: a clock, an alarm, and the theme running for its life. E minor
    s = Song('escape', 21); CL = ('alarm', 'b4/4 e5/4 b4/4 e5/4 |', .2)
    a = s.stem(4, ['e3', 'e3', 'c3:M', 'b2:M'], ['d...d...d...d...', '....s.......s...', 'R.R.R.R.R.R.R.R.'], ('oct', ('rrrorrrorrrorrrs', 'rrrorrrorrrorrrf')), None, None, mix=(1., .6, .5, .3))
    b = s.stem(4, ['e3', 'c3:M', 'd3:M', 'b2:M'], [('x...............', X, X, X), 'd..dd..dd..dd..d', '....g.......g...'], ('dirt', 'r.rrr.rrr.rrr.of'), ('x--x--x-x-x-----', 'x-----x-x-------'), ('choir', 'a'), mix=(1., .52, .46, .34))
    c = s.stem(2, ['a2', 'b2:M'], [('d...d...d...d...', 'd.d.d.d.dddddddd'), ('s...s...s...s...', 's.s.s.s.ssssssss')], ('oct', 'rrrrrrrrrrrrrrrr'), 'x---------------', None, mix=(1., .5, .45, .3), lines=[('alarm', 'c5/4 e5/4 c5/4 e5/4 | b4/4 f#5/4 b4/4 f#5/4 |', .28)])
    V = '@riff b4/1 b4/1 e5/2 ./2 e5/2 g5/2 f#5/2 e5/4 | b4/1 b4/1 e5/2 ./2 g5/2 b5/2 a5/2 g5/4 | c5/1 c5/1 g5/2 ./2 g5/2 c6/2 a5/2 g5/4 | a5/2 f#5/2 d#5/2 f#5/2 b5/8 | b5/4 g5/2 e5/4 g5/2 b5/4 | d6/4 b5/2 g5/4 b5/2 e5/4 | e6/4 c6/2 g5/4 c6/2 e6/4 | d#6/4 b5/4 f#5/4 b5/4 |'
    W = '@hero e5/3 b5/3 a5/2 b5/2 d6/6 | c6/3 b5/3 g5/2 e5/8 | f#5/3 a5/3 g5/2 a5/2 d6/6 | d#6/3 c#6/3 b5/2 f#5/8 | e5/3 b5/3 a5/2 b5/2 e6/6 | e6/3 d6/3 c6/2 g5/8 | f#5/3 a5/3 d6/2 e6/2 f#6/6 | d#6/4 f#6/4 b5/8 |'
    K = '@siren c5/2 e5/2 a5/2 c6/10 | d#5/2 f#5/2 b5/2 d#6/10 | e5/2 a5/2 c6/2 e6/10 | f#5/2 b5/2 d#6/2 f#6/10 |'
    I = s.part('alarm', [c, c], None, AR('0101020201010202', 'tick', 24), 'h.h.h.h.h.h.h.h.'); A = s.part('A', [a, a], V, ST('..x-..x-..x-..x-'), HB); BB = s.part('B', [b, b], W, AR('0123012301230123', 'pluck', 24), HB); C = s.part('climb', [c, c], K, AR('0123012301230123', 'pluck', 12), 'hhhhhhhhhhhhhhhh'); A2 = s.part('A twin', [a, a], V, UN(), HB); B2 = s.part('B twin', [b, b], W, UN(), HB)
    S.append(s.play(I, A, BB, C, A2, B2, loop=1))
    # ---- ending: A again. 1 5 4 5 and up to 8: the answer
    s = Song('ending', 30)
    a = s.stem(4, ['a2:M', 'd3:M', 'f#2', 'e3:M'], [('k.....k...k.....', 'k.....k...k...k.'), '....R.......R...'], ('warm', 'r---r-r-r---r-f-'), None, ('choir', 'o'), mix=(.8, .6, .5, .5), vol=.9)
    b = s.stem(4, ['d3:M', 'e3:M', 'c#3', 'f#2'], [('x...............', X, X, X), ('k..k..k...k..k..', 'k..k..k...k...k.'), ('....s.......s...', '....s.......s...', '....s.......s...', '....s.......s.ss')], ('saw', 'r.r.r.r.r.r.r.o.'), None, ('choir', 'a'), mix=(1., .55, .5, .45))
    c = s.stem(2, ['d3:M,e3:M', 'a2:M'], [('k..k..k.k..k..k.', 'x...........ttuu'), ('....s.......s.ss', 'k.......k.......')], ('saw', ('r.r.r.r.r.r.r.r.', 'r-------o-------')), ('x-------x-------', 'x---------------'), ('choir', 'a'), mix=(1., .52, .42, .45))
    V = '@hero a4/3 e5/3 d5/2 e5/2 a5/6 | a5/3 f#5/3 e5/2 d5/8 | c#5/3 f#5/3 e5/2 f#5/2 a5/6 | g#5/3 a5/3 b5/2 e5/8 | a4/3 e5/3 d5/2 e5/2 c#6/6 | d6/3 b5/3 a5/2 f#5/8 | a5/3 g#5/3 f#5/2 c#5/8 | e5/4 g#5/4 b5/8 |'
    W = '@hero f#5/6 a5/2 d6/8 | b5/6 a5/2 g#5/4 e5/4 | g#5/6 b5/2 c#6/8 | a5/6 g#5/2 f#5/4 c#5/4 | a5/3 d6/3 c#6/2 b5/3 g#5/3 e5/2 | a4/3 e5/3 d5/2 e5/2 a5/6 | f#5/4 a5/4 g#5/4 b5/4 | a5/16 |'
    A = s.part('A', [a, a], V, AR('0-1-2-3-4-3-2-1-', 'bell', 24), 'r...r...r...r...'); A2 = s.part('A two', [a, a], V, UN('under'), 'h...h...h...h.h.'); BB = s.part('B', [b, c, c], W, AR('0123210301232103', 'pluck', 24), H8); B2 = s.part('B twin', [b, c, c], W, UN(), H8); S.append(s.play(A, BB, A2, B2))
    # ---- survive: three against four, one thing more every time around. C# minor
    s = Song('survive', 26); O3 = 'c#4/3 g#4/3 b4/3 g#4/3 c#4/2 e4/2 |'
    a = s.stem(2, ['c#3', 'c#3'], ['k...k...k...k...', ('..R...R...R..R..', '..R...R...R.R.R.')], ('oct', ('..r...r...r...r.', '..r...r...r.r.s.')), None, None, mix=(1., .65, .5, .3), lines=[('mar', O3, .5)])
    b = s.stem(4, ['c#3', 'a2:M', 'e3:M', 'b2:M'], ['k...k...k...k...', '....c.......c...', '..R...R...R..R..'], ('oct', 'r.r.r.r.r.r.r.o.'), None, ('pad', ''), mix=(1., .55, .5, .42), lines=[('mar', 'c#4/3 g#4/3 e4/3 g#4/3 c#4/4 | c#4/3 a4/3 e4/3 a4/3 c#4/4 | b3/3 g#4/3 e4/3 g#4/3 b3/4 | b3/3 f#4/3 d#4/3 f#4/3 b3/4 |', .4)])
    c = s.stem(4, ['f#2', 'a2:M', 'c#3', 'g#2:M'], [('x...............', X, X, X), ('k...k...k...k...', 'k...k...k...k...', 'k...k...k...k...', 'k...k...k.k.kkkk'), ('....s.......s...', '....s.......s...', '....s.......s...', '....s...s.s.ssss')], ('dirt', 'r.rrr.rrr.rrr.of'), 'x-------x-------', ('choir', 'a'), mix=(1., .52, .42, .36))
    P1 = '@pluck c#5/3 g#5/3 e5/3 g#5/3 c#5/2 b4/2 | c#5/3 g#5/3 e5/3 g#5/3 c#5/2 e5/2 | c#5/3 g#5/3 b5/3 g#5/3 c#5/2 b4/2 | c#5/3 g#5/3 e5/3 b5/3 g#5/2 e5/2 |'; P2 = '@steel g#5/3 e5/3 c#5/3 e5/3 g#5/4 | a5/3 e5/3 c#5/3 e5/3 a5/4 | b5/3 g#5/3 e5/3 g#5/3 b5/4 | b5/3 f#5/3 d#5/3 f#5/3 b4/4 | g#5/3 e5/3 c#5/3 e5/3 c#6/4 | c#6/3 a5/3 e5/3 a5/3 c#6/4 | e6/3 b5/3 g#5/3 b5/3 e6/4 | d#6/3 b5/3 f#5/3 b5/3 f#5/4 |'
    P3 = '@hero c#6/3 a5/3 f#5/4 a5/6 | e5/3 a5/3 c#6/4 e6/6 | d#6/3 c#6/3 g#5/4 e5/6 | d#5/3 g#5/3 c6/4 d#6/6 | c#6/3 a5/3 f#5/4 c#6/6 | e6/3 c#6/3 a5/4 c#6/6 | g#5/3 c#6/3 b5/2 c#6/2 e6/6 | d#6/4 c6/4 g#5/8 |'
    I = s.part('pulse', [a, a], P1, None, 'r.......r.......'); I2 = s.part('pulse two', [a, a], P1, AR('0..1..2..1..3...', 'tick', 24), 'r.h.r.h.r.h.r.h.'); A = s.part('A', [b, b], P2, None, '..h...h...h...h.'); A2 = s.part('A two', [b, b], P2, UN(), 'h.o.h.o.h.o.h.o.'); C = s.part('C', [c, c], P3, AR('0123012301230123', 'pluck', 24), 'h.o.h.o.h.o.h.oh'); BR = s.part('far', [a, a], '@siren g#5/16 | e5/8 b5/8 | g#5/12 e5/4 | c#5/16 |', AR('0..1..2..1..3...', 'tick', 24), 'r.......r.......'); C2 = s.part('C twin', [c, c], P3, UN(), 'h.ohh.ohh.ohh.oh')
    S.append(s.play(I, I2, A, A2, C, BR, I2, A2, C2, loop=1))
    return S
def render(R, bars, a, k): RNG.bit_generator.state = np.random.default_rng(13).bit_generator.state; synth._d.clear(); return stem(R, bars, *a, **k)      # the same noise every time
if __name__ == '__main__':
    t = 0
    for s in make(): n = sum(b*16*s.R*16 for b, _, _ in s.stems); t += n; print(f'{s.name:8} R {s.R} {3840/s.R:4.0f} bpm {len(s.stems)} stems {n//1024:4} KB {len(s.secs):2} sections {sum(s.stems[s.secs[i][0]][0]*16*s.R/256 for i in s.order):4.0f} s')
    print(t//1024, 'KB')
