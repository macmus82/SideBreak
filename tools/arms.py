"""The eight weapons as they lie in the armoury."""
import math
from scenes import *
STL, DRK, LGT, ACC, HOT, WOOD = range(1, 7)
ORG, CYN, VIO, GRN, RED, YEL = (232, 120, 40), (90, 210, 236), (178, 110, 240), (110, 200, 90), (214, 60, 48), (240, 200, 80)
def tone_(acc, hot): d = lambda c, k: tuple(min(255, v*k) for v in c); s = ((44, 50, 72), (112, 120, 146), (226, 232, 240)); return {STL: s, DRK: ((26, 30, 46), (44, 50, 72), (112, 120, 146)), LGT: ((112, 120, 146), (226, 232, 240), (226, 232, 240)), ACC: (d(acc, .5), acc, tuple(v+(255-v)*.45 for v in acc)), HOT: (hot, hot, tuple(v+(255-v)*.6 for v in hot)), WOOD: (d(acc, .4), d(acc, .7), acc)}
def grip(m, x, stock=True):
    m.box(DRK, (x, 0, -5), (1.6, 1.2, 3.6), .5, roll=-14); m.tor(DRK, (x+3.4, 0, -3.4), 1.7, .45, tilt=90)
    if stock: m.box(DRK, (x-10, 0, -1.4), (6, 1.3, 2.), .6, roll=5); m.box(STL, (x-16, 0, -2.4), (1.1, 1.5, 3.6), .4)
def pistols(m):
    for x, z, r in ((-9, 2.4, 0), (9, -2.0, 0)):
        m.push((x, 0, z)); m.box(STL, (2, 0, 1.6), (7.4, 1.5, 1.9), .5); m.box(DRK, (1, 0, -.6), (6., 1.3, .9), .3); m.cap(LGT, (8, 0, 1.7), (11.4, 0, 1.7), 1.); m.box(ACC, (-3.4, 0, -4.4), (1.9, 1.4, 4.2), .6, roll=-16); m.tor(DRK, (.6, 0, -2.6), 1.9, .5, tilt=90)
        [m.box(DRK, (-4.6+i*1.3, -.6, 1.8), (.35, 1.3, 1.5), .1) for i in range(3)]; m.box(HOT, (8.4, 0, 3.9), (.7, .7, .6), .2); m.pop()
def rifle(m): m.box(STL, (0, 0, 0), (10, 1.6, 2.6), .5); grip(m, -5); m.box(ACC, (5, 0, .3), (7, 1.9, 1.7), .5); m.cap(STL, (12, 0, .6), (25, 0, .6), 1.); m.box(DRK, (24, 0, .6), (2.6, 1.3, 1.4), .3); m.box(DRK, (3, 0, -5.2), (1.9, 1.1, 4.2), .4, roll=10); m.box(DRK, (-2, 0, 4), (4.4, 1, 1.1), .4); m.box(HOT, (2.4, 0, 4), (.5, .8, .7), .2)
def breach(m): m.box(STL, (-2, 0, 0), (9, 1.8, 3), .6); grip(m, -7); [m.cap(LGT, (6, 0, z), (25, 0, z), 1.45) for z in (1.4, -1.7)]; m.box(WOOD, (14, 0, -2.4), (5.4, 2.2, 1.9), .8); m.box(ACC, (-2, 0, 3.4), (3, 1.2, .8), .3); [m.cyl(ACC, (-7+i*2.6, -1.9, .4), .9, 1.8) for i in range(4)]
def ripper(m):
    m.box(STL, (-6, 0, 0), (9, 1.9, 2.6), .6); grip(m, -11); m.box(DRK, (4, 0, 4.4), (4.4, 1.2, 1.2), .4); m.cap(DRK, (3, 0, -1), (15, 0, -1), 1.3); m.cyl(DRK, (14, 0, .6), 3.0, 3.2, tilt=90); m.cyl(LGT, (14, -1.2, .6), 7.2, .7, tilt=90, rnd=.1)
    [m.box(LGT, (14+C(i*PI/6)*7.4, -1.2, .6+S(i*PI/6)*7.4), (1.5, .5, 1.1), .1, roll=-math.degrees(i*PI/6)+38) for i in range(12)]; m.cyl(ACC, (14, -2.2, .6), 2.9, .8, tilt=90); m.cyl(HOT, (14, -3.0, .6), 1.2, .7, tilt=90); m.box(ACC, (-6, -1.6, .8), (5, .5, .8), .2)
def machine(m): m.box(STL, (-2, 0, 0), (11, 2., 3), .6); grip(m, -8); [m.cap(LGT, (9, y, z), (26, y, z), .8) for y, z in ((0, 1.9), (1.2, .2), (-1.2, .2), (0, -1.4))]; m.cyl(DRK, (13, 0, .3), 3., 1.6, roll=90); m.cyl(DRK, (25, 0, .3), 3., 1.2, roll=90); m.cyl(ACC, (0, 0, -5.6), 4., 4., tilt=90); [m.box(HOT, (3+i*2.1, -.4, -3.6-i*.9), (.8, 1.2, .7), .2, roll=-20) for i in range(3)]; m.box(DRK, (-1, 0, 4.4), (5, .9, .7), .3); m.cap(DRK, (18, 0, -1), (14, 0, -8), .6); m.cap(DRK, (18, 0, -1), (22, 0, -8), .6)
def crusher(m): m.cap(ACC, (-18, 0, 1), (16, 0, 1), 3.4); m.cyl(DRK, (-19, 0, 1), 4.4, 3, roll=90); m.cyl(DRK, (15, 0, 1), 4.2, 2.4, roll=90); [m.cyl(STL, (x, 0, 1), 3.7, 1., roll=90) for x in (-10, 6)]; m.ell(HOT, (19, 0, 1), (6, 2.6, 2.6)); m.cap(LGT, (23, 0, 1), (26, 0, 1), 1., .3); m.box(DRK, (-3, 0, -4.4), (1.6, 1.1, 3.2), .4, roll=-14); m.box(DRK, (5, 0, -4), (1.4, 1.1, 2.6), .4); m.box(LGT, (-2, 0, 5.6), (3, .9, 1.), .3)
def rotary(m):
    m.box(STL, (-9, 0, 0), (8, 2.4, 3.6), .8); m.box(DRK, (-7, 0, 5.8), (4.6, .9, .8), .3); [m.box(DRK, (x, 0, 4.6), (.8, .9, 1.4), .2) for x in (-11, -3)]; m.box(DRK, (-15.4, 0, -4.4), (1.5, 1.2, 3.4), .5, roll=-12); m.cyl(DRK, (1, 0, 0), 4.6, 2.6, roll=90)
    [m.cap(LGT, (3, C(i*PI/3+.3)*3., S(i*PI/3+.3)*3.), (27, C(i*PI/3+.3)*3., S(i*PI/3+.3)*3.), 1.05) for i in range(6)]; [m.cyl(DRK, (x, 0, 0), 4.4, 1.3, roll=90) for x in (11, 22)]; m.cyl(ACC, (-8, 0, -6.4), 3.6, 6., roll=90, rnd=1.); m.limb(HOT, [(-3, -2, -5.4), (-.4, -2.6, -4), (0, -2.4, -1.6)], .9, .8)
def grenades(m): m.box(STL, (-6, 0, 0), (8, 1.8, 2.6), .6); grip(m, -9); m.cyl(ACC, (5, 0, -1.4), 5., 6., roll=90, rnd=.6); [m.cyl(DRK, (8.2, C(a)*3., -1.4+S(a)*3.), 1.2, .5, roll=90) for a in [i*PI/3 for i in range(6)]]; m.cap(LGT, (9, 0, 1.4), (22, 0, 1.4), 2.3); m.cyl(DRK, (22, 0, 1.4), 2.9, 1.6, roll=90); m.box(DRK, (15, 0, -3), (1.6, 1.1, 3.2), .4); m.box(HOT, (-5, 0, 3.4), (2, .9, .7), .3)
ARMS = [(pistols, (150, 90, 50), YEL), (breach, RED, YEL), (ripper, ORG, RED), (machine, (70, 110, 200), YEL), (rifle, (110, 140, 70), ORG), (crusher, (104, 132, 66), RED), (rotary, (196, 150, 50), YEL), (grenades, (96, 140, 70), YEL)]
def colours(i): _, a, h = ARMS[i]; return sorted({tuple(round(c*31/255)/31 for c in q) for t in tone_(a, h).values() for q in t})
def arm(i):
    """64 x 24"""
    fn, a, h = ARMS[i]; m = Model(); m.push((-3, 0, 1)); fn(m); m.pop(); p = Pic(64, 24, 3); p.I[:] = TXT0; p.cel(m, tone_(a, h), 32, 12.6, yaw=8, pitch=10, key=(-.35, .32, .9), wd=0, inner=2.2, t=(.34, .66)); return p.done(1., 1., 0., dit=.12)[0]
