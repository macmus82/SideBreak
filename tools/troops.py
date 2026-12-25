"""The soldiers of the other side: Halden's security and what the hive has made of the relief ship's crew. All stand on the same skeleton as
Rusk and Vey (soldiers.py), three colours each: dark gear, the uniform, skin. A model is fn(ph, act), like those in hive.py, facing south."""
import math
import numpy as np
from rt import Model, Mat
from soldiers import ik, stride
S, C, PI = math.sin, math.cos, math.pi
SKN, UNI, LEG, BOOT, HELM, GUN, PACK, LAMP, BAG, MASK = range(20, 30)
MATS = {SKN: Mat((2, 3, 3), .16, .40, 2.2), UNI: Mat((1, 2, 2), .20, .9, 1.1), LEG: Mat((1, 2, 2), .34, .9, 1.0), BOOT: Mat((1, 1, 2), .4, .86, 1.0), HELM: Mat((1, 2, 3), .24, .80, 1.3), GUN: Mat((1, 1, 3), .3, .66, 1.5),
        PACK: Mat((1, 1, 2), .3, .72, 1.1), LAMP: Mat((3, 3, 3), .1, .2, 3.0), BAG: Mat((1, 2, 3), .34, .78, 1.1), MASK: Mat((1, 2, 2), .30, .9, 1.3)}


def man(legs, aim=0., lean=6., dz=0., head=0., gun='rifle', arms=None, hat='helmet', pack=False, kick=0., b=1., wide=1., turn=None, bare=True, twist=0., lose=''):
    """legs: (forward, up, toe) for the far and the near one; aim: degrees above the horizon; arms: where the hands are when they hold no gun;
    twist: degrees the shoulders are turned; lose: h the head, a the near arm, b both, l the legs, t all above the belt"""
    m = Model(); hz = 9.4-dz; th, sh = 5.0, 5.0
    if turn is not None: a, z, up, y = turn if isinstance(turn, tuple) else (turn, 12., 12., 0); m.push((0, y, up), tilt=a); m.push((0, 0, -z))      # turned about a point z above the feet, which goes to (y, up)
    for s, (fy, fz, toe) in zip((1, -1), legs) if 'l' not in lose else ():
        x = s*2.0*b*wide; hip = (x*.9, 0, hz); foot = (x, fy, fz+1.5); kn = ik(hip, foot, th, sh, 1)
        m.cap(LEG, hip, kn, 2.2*b, 1.7*b); m.cap(LEG, kn, foot, 1.7*b, 1.3*b); m.push(foot, tilt=toe); m.ell(BOOT, (0, 1.1, -.4), (1.6*b, 2.7, 1.4)); m.cap(BOOT, (0, 0, 0), (0, -.3, 2.0), 1.5*b, 1.5*b); m.pop()
    m.push((0, 0, hz), yaw=twist, tilt=-lean); m.box(BOOT, (0, 0, 1.2), (2.8*b*wide, 2.2*b, .7), .3)
    if 't' in lose:
        m.ell(LAMP, (0, .2, 2.0), (1.8*b, 1.5*b, 1.0)); m.pop()
        if turn is not None: m.pop(); m.pop()
        return m
    m.box(UNI, (0, 0, 4.7), (3.3*b*wide, 2.5*b, 3.2), 1.5)
    if 'l' in lose: m.limb(LAMP, [(.6, .4, .8), (.2, .9, -1.6), (-.4, .2, -3.4)], 1.1, .6)
    if pack: m.box(PACK, (0, -3.4*b, 5.2), (2.6*b, 1.7, 3.0), .8)
    sz = 6.9; a = math.radians(aim); ty, tz = C(a), S(a); g0 = (-.6, 1.0*C(a)+.8-kick*ty, sz-1.5+1.4*S(a)-kick*tz)
    if gun:
        m.push(g0, tilt=aim); L = {'rifle': 11.4, 'mini': 13., 'stub': 8.4}[gun]
        if gun == 'mini': m.cyl(GUN, (0, 3.0, -.6), 2.3, 3.4, roll=90, tilt=90); m.cap(GUN, (0, 5, .4), (0, L, .4), 1.7, 1.6); m.cap(LAMP, (0, L-.6, .4), (0, L+.2, .4), 1.3, 1.3)
        else: m.box(GUN, (0, 3.6, .2), (1.0, 4.2, 1.4), .3); m.cap(GUN, (0, 7.6, .5), (0, L, .5), .95)
        m.pop(); q = lambda d, u: (g0[0], g0[1]+d*ty-u*tz, g0[2]+d*tz+u*ty); H = ((1, q(6.6, -.8)), (-1, q(2.8, -1.2)))
    else: H = zip((1, -1), arms)
    for s, hd in H:
        if (s < 0 and 'a' in lose) or 'b' in lose: m.ell(LAMP, (s*3.9*b*wide, 0, sz-.4), (1.1, 1.1, 1.1)); continue
        sd = (s*4.0*b*wide, .1, sz-.3); hd = (hd[0]+s*.7, hd[1], hd[2]); el = ik(sd, hd, 3.6, 3.8, -1); el = (el[0]+s*.9, el[1], el[2])
        m.cap(UNI, sd, el, 1.7*b, 1.45*b); m.cap(SKN if bare else UNI, el, hd, 1.35*b, 1.15*b); m.ell(SKN if bare else BOOT, hd, 1.25*b)
    if 'h' in lose:
        m.ell(LAMP, (0, .5, sz+1.7), (1.4, 1.4, .9)); m.pop()
        if turn is not None: m.pop(); m.pop()
        return m
    m.push((0, .5, sz+4.4), tilt=head+lean*.8); m.ell(SKN if hat != 'mask' else BOOT, (0, .6, -.5), (2.3, 2.7, 2.7))
    if hat == 'helmet': m.ell(HELM, (0, -.3, 1.1), (3.1, 3.5, 2.5)); m.box(HELM, (0, 2.4, .7), (2.2, 1.4, .45), .3)
    elif hat == 'band': m.ell(BOOT, (0, -.5, 1.0), (2.6, 2.9, 2.2)); m.tor(HELM, (0, .1, .8), 2.6, .7); m.limb(HELM, [(-.4, -2.6, .8), (-.4, -5.0, .4), (-.4, -6.6, -1.0)], .9, .5)
    elif hat == 'mask': m.ell(MASK, (0, -.1, .4), (2.8, 3.2, 3.1)); m.box(LAMP, (0, 2.5, .3), (2.0, 1.0, 1.0), .2); m.cap(BOOT, (0, 2.6, -1.7), (0, 3.6, -2.3), 1.1, .9)
    elif hat == 'cap': m.ell(HELM, (0, -.3, 1.3), (2.8, 3.1, 1.9)); m.box(BOOT, (0, 3.2, 1.0), (2.0, 1.6, .4), .2)
    elif hat == 'hood': m.ell(BOOT, (0, -.3, .4), (2.7, 3.0, 3.0)); m.box(SKN, (0, 2.4, .3), (1.8, .8, .8), .2)
    m.pop(); m.pop()
    if turn is not None: m.pop(); m.pop()
    return m


REST = [(2.2, 0, 0), (-2.6, 0, 0)]
def run(p, k=1.): f = [stride(p+.5), stride(p)]; return [(y*k, z*k, -28*max(0, -y/6)-12*(z > 3)) for y, z in f]
def thrown(legs=((4.5, 3.5, 20), (-3.0, 4.5, -40)), **k): return man(legs, lean=-30, dz=-2.0, head=-24, gun=None, arms=[(4, 3.5, 10.5), (-4, -4.5, 9.0)], **k)


def runner(ph, act):
    """the one there is no end of: head down, arms going, straight at you"""
    a = ph*2*PI
    if act == 'walk': q = S(a)*4.2; return man(run(ph, .94), lean=15, dz=.5+.7*C(2*a), gun=None, arms=[(2.6, 2.2-q, 3.6+max(0, -q)*.7), (-2.6, 2.2+q, 3.6+max(0, q)*.7)], hat='helmet')
    if act == 'jump': return man([(3.6, 4.2, 0), (-3.0, 2.0, -40)], lean=10, gun=None, arms=[(3.4, 2.4, 9.5), (-3.4, -1.5, 8.5)], hat='helmet')
    return thrown(hat='helmet')
def guard(ph, act):
    """a rifleman: takes his place, aims where you are, shoots once"""
    if act == 'walk': return man(run(ph, .8), 4, 9, dz=.5+.6*C(4*PI*ph), hat='cap')
    if act == 'kneel': return man([(3.6, 0, 0), (-3.6, .2, -60)], 0, 4, dz=4.6, hat='cap')
    if act == 'dead': return thrown(hat='cap')
    a = {'a0': 0, 'a1': 45, 'a2': 86, 'a3': -42, 'a4': -80}[act]; return man(REST, a, 3 if a >= 0 else 12, dz=.3, head=a*.3, hat='cap')
def sniper(ph, act):
    """behind sandbags: now you see him"""
    m = {'hide': None, 'peek': man([(1.6, 0, 0), (-1.6, 0, 0)], 0, 10, dz=7.2, hat='helmet', head=4), 'a0': man(REST, 0, 6, dz=2.2, hat='helmet'), 'a1': man(REST, 45, 3, dz=2.2, head=12, hat='helmet'), 'dead': thrown(hat='helmet')}[act] or Model()
    if act == 'dead': return m
    if act == 'hide': m.ell(HELM, (0, -1.5, 9.6), (3.0, 3.4, 2.4))
    return sacks(m)
def sacks(m):
    for y, z in ((-5.0, 1.8), (1.2, 1.8), (7.2, 1.8), (-2.0, 5.0), (4.2, 5.0), (1.0, 8.0)): m.ell(BAG, (-5.4, y, z), (2.2, 3.3, 1.9))
    return m
def gren(ph, act):
    """throws"""
    if act == 'walk': return man(REST, 0, 2+2*ph, dz=.2+.5*ph, gun=None, arms=[(3.4, 3.4, 3.2), (-3.2, 2.2, 2.4)], hat='band', pack=True)
    if act == 'wind': return man([(3.6, .6, 10), (-3.0, 0, 0)], 0, -14, dz=.8, head=-4, gun=None, arms=[(3.6, 5.5, 7.0), (-3.4, -5.6, 9.4)], hat='band', pack=True)
    if act == 'hit': return man([(4.0, 0, 0), (-4.0, 0, -20)], 0, 20, dz=1.4, gun=None, arms=[(3.4, -1.5, 4.0), (-3.0, 5.6, 10.4)], hat='band', pack=True)
    return thrown(hat='band', pack=True)
def commando(ph, act):
    """comes in somersaults"""
    if act == 'walk': a = ph*2*PI; return man(run(ph), 0, 16, dz=.7+.7*C(2*a), gun='stub', hat='hood', bare=False)
    if act == 'flip': return man([(2.6, 6.2, 0), (3.2, 5.6, 0)], 0, 40, dz=1.4, gun=None, arms=[(3.2, 4.2, 1.4), (-3.2, 4.2, 1.4)], hat='hood', bare=False, turn=-360*ph)
    if act == 'fire': return man([(3.4, 0, 0), (-3.4, 0, 0)], 0, 8, dz=2.4, gun='stub', hat='hood', bare=False)
    return thrown(hat='hood', bare=False)
def jet(ph, act):
    """a jetpack, and a gun that points down"""
    if act == 'dead': return thrown(hat='mask', pack=True, bare=False)
    a = {'walk': -30, 'a0': 0, 'a3': -45, 'a4': -80}[act]; m = man([(1.4, 1.6, -24), (-2.4, 2.4, -40)], a, 14, dz=-2, hat='mask', pack=True, bare=False); f = 1+(ph*4 % 2)*1.5
    for s in (1, -1): m.cap(LAMP, (s*1.6, -6.0, 13.4), (s*1.6, -7.2, 11.4-f*2), 1.5, .5)
    return m
def heavy(ph, act):
    """as wide as a door, with a gun that turns"""
    k = dict(gun='mini', hat='mask', pack=True, b=1.36, wide=1.12, bare=False)
    if act == 'walk': return man([(y*.72, z*.5, t*.4) for y, z, t in run(ph)], -4, 5, dz=.2+.5*C(4*PI*ph), **k)
    if act == 'dead': return thrown(hat='mask', pack=True, b=1.36, wide=1.12, bare=False)
    if act == 'wind': return man([(3.8, 0, 0), (-3.8, 0, 0)], 10, 0, dz=1.4, **k)
    if act == 'low': return man([(4.4, 0, 0), (-4.4, 0, 0)], -14, 10, dz=3.4, kick=1.4*ph, **k)
    return man([(4.0, 0, 0), (-4.0, 0, 0)], 0, 5, dz=1.8, kick=1.4*ph, **k)
def shielder(ph, act):
    """walks behind a shield; when he lowers it to shoot he is a man like any other"""
    if act == 'dead': return thrown(hat='mask', bare=False)
    m = man(run(ph, .6) if act == 'walk' else REST, 0 if act != 'hit' else 4, 4, dz=.6, gun='stub', hat='mask', bare=False); z = {'walk': 0, 'wind': -4.5, 'hit': -5.5}[act]
    m.push((0, 8.4, 9.6+z*.7), tilt=-5); m.box(HELM, (0, 0, 0), (4.6, .9, 8.6+z*.3), 1.1); m.box(LAMP, (0, 1.0, 5.2), (2.6, .4, .9), .2); m.pop(); return m



WEAR = {'runner': dict(hat='helmet'), 'guard': dict(hat='cap'), 'sniper': dict(hat='helmet'), 'gren': dict(hat='band', pack=True), 'commando': dict(hat='hood', bare=False), 'jet': dict(hat='mask', pack=True, bare=False),
        'heavy': dict(hat='mask', pack=True, b=1.36, wide=1.12, bare=False), 'shielder': dict(hat='mask', bare=False)}
ARMED = {'guard': 'rifle', 'sniper': 'rifle', 'commando': 'stub', 'jet': 'stub', 'heavy': 'mini', 'shielder': 'stub'}
SLIM = ('runner', 'gren')                                    # only 16 wide
def struck(kind, how, lose, k):
    """what a bullet does to a body that is still on its feet: 0 the head snaps back and the arms go up, 1 doubled over what hit the belly or the
    legs, 2 spun round by the shoulder. Whoever is whole keeps his gun"""
    g = ARMED.get(kind) if not lose else None; k = {**k, 'lose': lose}; k['gun'] = g; slim = kind in SLIM
    if how == 0: return man([(3.2, 0, 0), (-3.6, .3, -24)], 52, -27, dz=.9, head=-36, arms=[(5.4, 3.6, 12.2), (-5.4, -3.4, 10.6)], **k)
    if how == 1: return man([(.6, .9, -14), (-3.2, 0, 0)], -58, 36 if slim else 50, dz=2.9, head=34, arms=[(2.0, 3.0, 2.0), (-2.2, 2.8, 1.4)], turn=(0, 0, 0, -1.8) if slim else None, **k)
    return man([(3.8, .8, 14), (-2.6, 0, -8)], 24, -9, dz=1.2, head=-18, twist=62, arms=[(5.6, -4.0, 9.4), (-4.8, 4.8, 8.0)], **k)
def gory(kind, ph, act):
    """what the blood of src/gore.c needs, and what a bullet does to a body: see GORY"""
    k = dict(gun=None, **WEAR[kind]); w = {x: v for x, v in k.items() if x != 'gun'}; L = ['', 'h', 'a', 'hb']
    if act == 'nohead': return man(REST, lean=4, dz=.5, arms=[(4.4, 1.2, 1.6), (-4.4, .6, 1.8)], lose='h', **k)
    if act == 'knee': return man([(3.4, 0, 0), (-3.4, .2, -60)], lean=[24, 9, 20, 12][ph], dz=4.6, head=26, arms=[(2.6, 3.0, 2.2), (-2.6, 2.8, 1.8)] if ph != 1 else [(4.4, 2.0, 1.4), (-4.4, 1.6, 1.6)], lose=L[ph], **k)
    if act == 'legs': return man([(2.8, 0, 0), (-2.8, 0, 0)], dz=.6, arms=[], lose='t', **k)
    if act == 'crawl': return man([], dz=0, head=52, arms=[(4.4, 1.6, 11.6-5*ph), (-4.4, 1.6, 6.6+5*ph)], lose='l', turn=(-76, 9.4, 3.0, -5.0), **k)
    if act == 'lie': return man([(1.6, .4, 0), (-1.0, 0, 0)], lean=0, head=0, arms=[(5.6, 1.2, 9.6), (-4.6, -1.0, 2.0)], lose=['', 'h', 'a', 'l', 't', 'hb'][ph], turn=(90, 9.4, 2.4, 0), **k)
    if act == 'down': return man([(5.2, 8.2, 40), (4.2, 6.8, 30)] if kind in SLIM else [(1.6, .4, 0), (-1.0, 0, 0)], lean=0, head=0, arms=[(5.6, 1.2, 9.6), (-4.6, -1.0, 2.0)], lose=['', 'h', 'a', 'l', 't', 'hb'][ph], turn=(90, 16. if kind in SLIM else 13., 1.2, 0), **k)
    if act == 'struck':
        m = struck(kind, ph % 3, L[ph//3], k)
        if kind == 'sniper' and ph < 3: sacks(m)
        return m
    if act == 'blown': n = kind in SLIM; return man([(4.4 if n else 6.6, 7.6, 40), (4.0 if n else 6.0, 5.2, 24)], lean=30 if n else 44, dz=-1.0, head=30, arms=[(4.0, 4.4 if n else 6.2, 5.4), (-4.2, 4.6 if n else 6.6, 3.6)], lose=L[ph], turn=(-14, 9.4, 11.0, -4.0 if n else -1.0), **k)      # folded in the middle, arms and legs come after
    if act == 'upper': return man([], lean=-16, head=-20, arms=[(4.6, 3.0, 12.0), (-4.6, -3.6, 9.6)], lose='l', turn=(38, 14., 15., 0), **k)
    return thrown(lose=L[ph], **w)
#        on his feet without a head, the legs alone, the upper half on its hands (2), thrown back without head / near arm / both and head, the upper half in the air,
#        struck (3 ways: whole, no head, no near arm, neither head nor arms), blown away (whole, no head, no near arm), on his knees (the same four),
#        on the ground, before he becomes a part of it (as in lying() in gore.py)
GORY = [(0, 'nohead'), (0, 'legs'), (0, 'crawl'), (1, 'crawl'), (1, 'torn'), (2, 'torn'), (3, 'torn'), (0, 'upper')]+[(i, 'struck') for i in range(12)]+[(i, 'blown') for i in range(3)]+[(i, 'knee') for i in range(4)]+[(i, 'down') for i in range(6)]


R8 = [(k/8, 'walk') for k in range(8)]
#        model, columns and rows of 8x16, anchor x, y (feet), steps, scale, turned towards us; then every picture in order
KINDS = {'runner': (runner, 2, 2, 8, 30, 8, .98, 22), 'guard': (guard, 3, 2, 9, 30, 8, .98, 24), 'sniper': (sniper, 3, 2, 11, 30, 1, .98, 24), 'gren': (gren, 2, 2, 8, 30, 2, .96, 24), 'commando': (commando, 3, 2, 12, 30, 8, .96, 24),
         'jet': (jet, 3, 2, 11, 30, 2, .94, 24), 'heavy': (heavy, 4, 2, 13, 31, 8, 1.06, 22), 'shielder': (shielder, 3, 2, 9, 30, 8, .98, 26)}
POSES = {'runner': R8+[(0, 'jump'), (0, 'dead')], 'guard': R8+[(0, 'a0'), (0, 'a1'), (0, 'a2'), (0, 'a3'), (0, 'a4'), (0, 'kneel'), (0, 'dead')], 'sniper': [(0, 'hide'), (0, 'peek'), (0, 'a0'), (0, 'a1'), (0, 'dead')], 'gren': [(0, 'walk'), (1, 'walk'), (0, 'wind'), (0, 'hit'), (0, 'dead')],
         'commando': R8+[(k/8, 'flip') for k in range(8)]+[(0, 'fire'), (0, 'dead')], 'jet': [(0, 'walk'), (.25, 'walk'), (0, 'a0'), (.25, 'a0'), (0, 'a3'), (.25, 'a3'), (0, 'a4'), (.25, 'a4'), (0, 'dead')], 'heavy': R8+[(0, 'wind'), (0, 'hit'), (1, 'hit'), (0, 'low'), (1, 'low'), (0, 'dead')], 'shielder': R8+[(0, 'wind'), (0, 'hit'), (0, 'dead')]}
POSES = {k: v+GORY for k, v in POSES.items()}; OURS = {a for _, a in GORY}
for _k in WEAR: KINDS[_k] = (lambda f, k: lambda ph, act: gory(k, ph, act) if act in OURS or act == 'lie' else f(ph, act))(KINDS[_k][0], _k), *KINDS[_k][1:]
COL = {'khaki': [(40, 20, 14), (206, 132, 40), (255, 226, 176)], 'plum': [(34, 10, 44), (156, 62, 176), (255, 212, 184)], 'grey': [(14, 16, 28), (122, 134, 160), (255, 224, 196)], 'crimson': [(44, 6, 18), (206, 40, 60), (255, 214, 180)], 'leaf': [(10, 30, 22), (84, 156, 56), (255, 226, 176)], 'chalk': [(40, 34, 60), (196, 196, 214), (255, 236, 214)]}
if __name__ == '__main__':
    import sys
    from PIL import Image
    import hive as A
    show = dict(zip(KINDS, ('khaki', 'plum', 'grey', 'leaf', 'crimson', 'chalk', 'crimson', 'grey'))); rows = []
    for k in KINDS: rows.append(np.hstack([np.pad(A.rgb(A.shot(k, *q), show[k]), ((1, 1), (1, 1), (0, 0)), constant_values=74) for q in POSES[k]]))
    w = max(r.shape[1] for r in rows); a = np.vstack([np.pad(r, ((0, 0), (0, w-r.shape[1]), (0, 0)), constant_values=50) for r in rows]); im = Image.fromarray(a); im.resize((im.width*3, im.height*3), 0).save(sys.argv[1])
