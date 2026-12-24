"""The whole game in one go: the bot starts a new game and plays it to an ending, with normal damage, taking upgrades and trying again when it falls.
camp.py out.png [hard: 0|1] [frames the bot reacts late] [seed] [most frames] [ROM]"""
import sys, time
from bot import *
def main(out, hard=0, skill=5, seed=1, most=400000, rom=ROM):
    t0 = time.time(); g = GB(rom=rom, boot=0); g.watch(); ims = []; note = []; W = lambda n: g.get(n)+256*g.get(n, 1); b = None; here = None; falls = 0; since = 0; skip0 = 0; ended = 0; mark = None; moved = 0
    def go(n, k=''): g.run(n, set(k))
    go(330+seed*7); go(4, 's'); go(20); go(3, 'a'); go(60)
    if hard: go(3, 'r'); go(12)
    go(3, 'a'); go(30); k = 0
    while g.n < most:
        if g.get('wy') == 128:
            now = (g.get('stage')+1, 'giant' if g.get('bo_on') else 'escape' if g.get('gmode') == 4 else 'stage')
            if b is None: b = Bot(g, skill)
            if now != here:
                if here: note.append((here, (g.n-since)//60, falls, W('skipped')-skip0))
                print(f'{g.n:7d}', *now, 'secs', W('secs'), 'health', [g.get('pl', i, 'hpmax') for i in (0, 1)], 'cores', g.get('cores'), 'logs', bin(g.get('logs')).count('1'), 'falls', g.get('deaths'), flush=True)
                here = now; falls = 0; since = g.n; skip0 = W('skipped')
            g.hold(b.think()); g.run(1)
            q = (now, W('cam') >> 4, W('kills'), g.get('deaths'), g.get('gst'), g.get('boss_bar'))
            if q != mark: mark = q; moved = g.n
            if g.n-moved > 9000: print('STUCK: nothing has changed for', g.n-moved, 'frames', q); ims.append(g.shot()); break
            if g.n % 1500 == 0: ims.append(g.shot())
            if g.get('gst') == 5 and b is not None and not getattr(b, 'dead', 0): b.dead = 1; falls += 1
        else:
            b = None; k += 1; go(3, 'aas'[k % 3]); go(27)
            if here and here[1] == 'escape' and g.get('song_now') == 1 and g.get('gst') == 7: ended = 1; break       # back at the title
    if here: note.append((here, (g.n-since)//60, falls, W('skipped')-skip0))
    s = g.seen(); print('ENDED' if ended else 'time is up', 'falls', g.get('deaths'), 'score', g.get('rec', 2), 'ends', g.get('rec', 3)); print(*(f'{a[0]}{a[1][0]}:{t}s/{f} falls/{k} skipped' for a, t, f, k in note)); print(s, round(time.time()-t0), 's')
    sheet(ims[:120], 12, out, 1); return ended
if __name__ == '__main__': a = sys.argv; sys.exit(not main(a[1], *(int(v) for v in a[2:6]), **({'rom': a[6]} if len(a) > 6 else {})))
