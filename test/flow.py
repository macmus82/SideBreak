"""Hurries through the game: every stage and every giant is over after a moment, and all the screens in between are looked at.
flow.py out.png [new|run|rush|pick|book] [frames] [a picture every n frames] [logs found: bits] [open: all stages known to the service book]"""
import sys
from gb import *
def main(out, mode='new', n=9000, every=90, logs=0, opened=0):
    g = GB(boot=0); g.watch(); ims = []; k = 0; note = []; last = None
    def go(m, keys=()):
        nonlocal k, last
        for _ in range(m):
            g.run(1, set(keys)); k += 1
            if k % every == 0 and k > 330: ims.append(g.shot())
        now = (g.get('stage')+1, 'giant' if g.get('bo_on') else 'stage') if g.get('wy') == 128 else None
        if now and now != last: note.append((k,)+now); last = now
    go(330)
    if opened: g.set('rec', opened, 4); g.set('rec', logs, 5)
    go(4, 's'); go(20)
    for _ in range(dict(new=0, run=1, rush=2, pick=3, book=5 if opened else 4)[mode]): go(3, 'r'); go(10)
    go(3, 'a'); go(60)
    if mode == 'book': go(120); [(go(3, 'a'), go(100)) for _ in range(12)]; go(3, 'b'); go(60)
    elif mode == 'pick': go(3, 'r'); go(20); go(3, 'a'); go(20); go(3, 'a'); go(40)
    else: go(3, 'a'); go(30)
    paused = 0
    while k < n:
        if g.get('wy') == 128:                               # in a stage or in front of a giant
            g.set('dbg_god', 1)
            if not paused: go(60); go(3, 's'); go(50); go(3, 's'); go(40); paused = 1; continue
            if logs: g.set('logs', logs)
            if g.get('bo_on'):
                go(140); t = k
                while g.get('wy') == 128 and k-t < 900 and k < n:
                    if k-t > 420 and g.get('gst') < 4: g.set('gst', 4)
                    if g.get('gst') < 4: g.set('bo_hp', 1); g.set('bo_hp', 0, 1)
                    go(6, 'bu' if k % 120 < 60 else 'b')
                if k-t >= 900: note.append((k, 'the giant does not fall', g.get('gst'))); break
            else:
                go(50); g.set('gst', G_EXIT)
                if g.get('up_'): g.set('pl', (g.get('camy')+30 & 255) << 8, g.get('lead'), 'y')
                else: g.set('pl', (g.get('camx')+150 & 255) << 8, g.get('lead'), 'x')
                go(60)
        else: go(3, 's'); go(22)
    sheet(ims, 12, out, 1); print(mode, g.seen(), 'gst', g.get('gst'), 'stage', g.get('stage'), 'secs', g.get('secs')); print(note)
import re
G_EXIT = 0
t = open(os.path.join(ROOT, 'src', 'sb.h')).read()
for m in re.findall(r'enum \{([^}]*G_EXIT[^}]*)\}', t):
    G_EXIT = [x.split('=')[0].strip() for x in m.split(',')].index('G_EXIT')
if __name__ == '__main__': a = sys.argv; main(a[1], a[2] if len(a) > 2 else 'new', *map(int, a[3:]))
