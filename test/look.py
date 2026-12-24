"""Plays a list of steps and saves pictures. usage: look.py out.png "keys:frames keys:frames ..." [every] [stage] [seg]"""
import sys
from gb import *
def main(out, plan, every=20, stage=0, seg=0, z=2, sets=''):
    g = GB(boot=0); g.watch(); ims = []
    k = 0; w = [x.split('=') for x in sets.split(',') if x]
    for _ in range(230):                                     # the start clears the variables: say it again and again
        for n, v in w: g.set(n, int(v))
        g.run(1)
    for st in plan.split():
        keys, n = st.split(':')
        for i in range(int(n)):
            g.run(1, set(keys) & set(K)); k += 1
            if k % every == 0: ims.append(g.shot())
    if ims: sheet(ims, 6, out, z)
    print(g.seen(), 'gst', g.get('gst'), 'cam', g.get('cam')+256*g.get('cam', 1), 'x', g.get('pl', 0, 'x')/256, 'y', g.get('pl', 0, 'y')/256, 'hp', g.get('pl', 0, 'hp'), 'hurts', g.get('hurts'), 'kills', g.get('kills'), 'skipped', g.get('skipped'))
if __name__ == '__main__': a = sys.argv; main(a[1], a[2], *(int(v) for v in a[3:6]), sets=a[6] if len(a) > 6 else "")
