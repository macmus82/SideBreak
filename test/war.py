"""The bot plays stages to their exit and giants until they fall, many games at once.
war.py [what: s1-7,g1-7] [hard: 0|1] [god: 0|1] [frames] [skill: frames the bot reacts late] [weapon of the first soldier] [seeds]"""
import sys, os, re
T = {}
from concurrent.futures import ProcessPoolExecutor as Pool
KIND = 'none mite hound spitter ram snapper eel wasp leaper husk stalker bloomer puffer slag borer guard shielder drone priest brute sapper nest turret capsule eyebud runner sniper gren commando jet heavy'.split()+['?']*230; KIND[200] = 'giant'
def one(a):
    from bot import start, Bot; import numpy as np
    kind, n, hard, god, frames, skill, wpn, seed = a; v = dict(diff=hard)
    g = start(n if kind == 's' else 0, n if kind == 'g' else 0, 0, god, **v)
    if wpn is not None: g.set('pl', wpn, 0, 'wpn')
    if not god:                                              # what a soldier has by then: health and a few upgrades
        k = n-1; hp = (7-2*hard+(k+1)//3, 6-2*hard+(k+1)//3); [(g.set('pl', hp[i], i, 'hpmax'), g.set('pl', hp[i], i, 'hp')) for i in (0, 1)]; [g.set('boon', 1, i) for i in (1, 2, 8)[:k//2]]
        for w in range(8): g.set('marks', min(2, k//3), w)
        for i in (0, 1): g.set('pl', min(2, k//3), i, 'mk')
    g.run(seed*7); [g.set('rs', (seed*77+13+i*31) & 255 or 1, i) for i in range(2)]; g.watch(); b = Bot(g, skill); cam = lambda: g.get('cam')+256*g.get('cam', 1); W = lambda n: g.get(n)+256*g.get(n, 1)
    sk = {}; last = W('skipped'); res = 'time out'; top = 0; dh = 0; hp0 = [g.get('pl', i, 'hp') for i in (0, 1)]; camseen = []; lost = 0; who = {}; h0 = g.get('hurts'); at = {}
    for f in range(frames):
        g.hold(b.think()); g.run(1); s = g.get('gst'); c = cam()
        if s == 5: res = 'dead at %d' % c; break
        if s == 4: res = 'won'; break
        if s == 7 and (g.get('fade_') if '_fade_' in g.sym else 0): pass
        if s == 7: top = 1
        if top and s != 7 and c < 300: res = 'through'; break
        if top and kind == 's':
            lead = g.get('lead'); v = (g.get('pl', lead, 'y' if g.get('up_') else 'x') >> 8)-(g.get('camy') if g.get('up_') else g.get('camx')) & 255
            if v < 48 if g.get('up_') else 142 < v < 200: res = 'through'; break
        if g.get('hurts') != h0:                             # what was it? the nearest shot or alien, or the ground
            h0 = g.get('hurts'); near = [(max(abs(q[0]-b.x), abs(q[1]-(b.y-14))), 'shot') for q in b.S]+[(max(abs(q[0]-b.x)-q[2], abs(q[1]-(b.y-14))-q[3]), KIND[int(q[7])] if len(q) > 7 else 'alien') for q in b.E]; q = min(near, default=(99, '')); q = q[1] if q[0] < 16 else 'fall'; who[q] = who.get(q, 0)+1; at[c >> 8] = at.get(c >> 8, 0)+1
        if f % 16 == 0:
            k = W('skipped'); q = k-last & 0xFFFF; last = k
            if q: sk[c >> 8] = sk.get(c >> 8, 0)+q
    if os.environ.get('PIC'):
        from gb import sheet; ims = [g.shot()]
        for _ in range(7): b.play(40); ims.append(g.shot())
        sheet(ims, 8, f'{os.environ["PIC"]}{kind}{n}_{seed}.png', 1)
        print([tuple(g.get('en', i, f) for f in ('kind', 'st', 'hp', 'flags'))+(g.get('en', i, 'x') >> 8, g.get('en', i, 'y') >> 8) for i in range(12) if g.get('en', i, 'kind')], 'me', b.x, b.y, 'camx', g.get('camx'), 'still', b.still, flush=True)
    x = g.seen(); bad = {k: x[k] for k in ('tiles', 'palettes', 'sprites', 'wild', 'over', 'torn') if x[k]}
    return f'{kind}{n} {"hard" if hard else "normal"} seed {seed}: {res:12} {f/60:5.0f} s, hurts {g.get("hurts"):3}, kills {W("kills"):3}, health {[g.get("pl", i, "hp") for i in (0, 1)]}, lives {g.get("lives")}, bar {g.get("boss_bar"):2}, skipped {sum(sk.values()):4} of {f} {dict(sorted(sk.items(), key=lambda q: -q[1])[:3])} by {who} in {at} at {cam()} gst {g.get("gst")} {bad or ""}'
def names(t):
    for p in t.split(','):
        a = p[1:].split('-')
        for n in range(int(a[0]), int(a[-1])+1): yield p[0], n
if __name__ == '__main__':
    a = sys.argv[1:]+[None]*8; hard, god, frames, skill = int(a[1] or 0), int(a[2] or 0), int(a[3] or 9000), int(a[4] or 0); w = [None] if a[5] in (None, '-') else [int(q) for q in a[5].split(',')]; seeds = int(a[6] or 1)
    with Pool(min(14, os.cpu_count()-2)) as p:
        for r in p.map(one, [(k, n, hard, god, frames, skill, w[s%len(w)], s) for k, n in names(a[0]) for s in range(seeds)]):
            if not os.environ.get('SUM'): print(r, flush=True)
            k = r.split(' seed')[0]; q = T.setdefault(k, [0, 0, 0, 0]); q[0] += 1; q[1] += 'won' in r or 'through' in r; q[2] += float(re.search(r'([\d.]+) s,', r).group(1)); q[3] += int(re.search(r'hurts +(\d+)', r).group(1))
    if seeds > 1: [print(f'{k}: {q[1]} of {q[0]}, {q[2]/q[0]:.0f} s, {q[3]/q[0]:.1f} hurts') for k, q in T.items()]
