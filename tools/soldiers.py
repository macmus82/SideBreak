"""Rusk and Vey, posed on a skeleton and photographed from the side. Models face south (y forward, z up); the camera stands to their left,
a little in front, so they run to the right of the screen."""
import math, sys
import numpy as np
from rt import Model, Mat, shoot, pixels
S, C, PI = math.sin, math.cos, math.pi
ARM, CLOTH, DARK, STEEL, SKIN, GLOW, HAIR, PLATE, BAND, FAIR = range(10)
MATS = {
    ARM:   Mat((1, 2, 3), .36, .78, 1.0),
    PLATE: Mat((2, 3, 3), .50, .80, 1.2),
    CLOTH: Mat((1, 1, 2), .20, .50, .9),
    DARK:  Mat((1, 1, 2), .40, .84, 1.0),
    STEEL: Mat((1, 5, 7), .26, .80, 1.5),
    SKIN:  Mat((6, 6, 7), .15, .86, 2.4),
    GLOW:  Mat((6, 7, 7), .10, .30, 3.0),
    BAND:  Mat((2, 3, 3), .48, .8, 1.6),
    HAIR:  Mat((1, 1, 2), .40, .96, 1.0),
    FAIR:  Mat((6, 7, 7), .34, .80, 2.0),                                          # her hair
}
PAL = {
    'rusk': [(34, 8, 26), (176, 30, 46), (250, 98, 78)],
    'vey':  [(10, 18, 46), (20, 112, 168), (104, 226, 232)],
    'over': [(112, 120, 146), (244, 170, 98), (255, 246, 210)],
}
W, H, AX, AY = 40, 40, 20, 33          # the feet stand at AX, AY


def ik(hip, foot, a, b, bend):
    """knee or elbow between two points; bend: +1 forward, -1 backward (in the y-z plane)"""
    dy, dz = foot[1]-hip[1], foot[2]-hip[2]; d = min(math.hypot(dy, dz), a+b-.01); d = max(d, abs(a-b)+.01)
    k = (a*a-b*b+d*d)/(2*d); h = math.sqrt(max(a*a-k*k, 0)); ux, uz = dy/math.hypot(dy, dz), dz/math.hypot(dy, dz)
    return ((hip[0]+foot[0])/2, hip[1]+ux*k-uz*h*bend, hip[2]+uz*k+ux*h*bend)


def stride(p):
    """where a foot is in a running step: forward, up"""
    p %= 1
    if p < .42: t = p/.42; return 6.2-12.0*t, 0.
    t = (p-.42)/.58; return -5.8+12.0*(t*t*(3-2*t)), 6.4*S(PI*t)**.8*(1.15-.5*t)


def body(who, legs, aim=0., lean=6., dz=0., head=0., gun=True, wind=0., twist=0., arms=None, kick=0., wide=0.):
    """legs: two (forward, up, toe angle) for the far and the near leg; aim: degrees above the horizon; dz: how much lower the hips are.
    Rusk: a chest like a barrel and bare arms as thick as other people's legs. Vey: slim, long legs, long fair hair that follows her (wind)"""
    r = who == 'rusk'; m = Model(); hz = (9.7 if r else 10.3)-dz; th, sh = (5.3, 5.2) if r else (5.6, 5.5); hx = 2.3 if r else 1.5
    for s, (fy, fz, toe) in zip((1, -1), legs):                                     # s = 1: far side (west), -1: near
        x = s*hx; hip = (x, 0, hz); foot = (s*wide if wide else x, fy, fz+1.5); kn = ik(hip, foot, th, sh, 1); x = kn[0]
        if r: m.cap(CLOTH, hip, kn, 2.5, 1.8); m.cap(ARM, kn, foot, 1.9, 1.5); m.ell(PLATE, (x, kn[1]+.7, kn[2]), (1.4, 1.1, 1.5)); m.push(foot, tilt=toe); m.ell(DARK, (0, 1.2, -.5), (1.6, 2.8, 1.3)); m.pop()
        else: m.cap(CLOTH, hip, kn, 1.95, 1.3); m.cap(ARM, kn, foot, 1.35, 1.0); m.ell(PLATE, (x, kn[1]+.5, kn[2]), (1.0, .8, 1.2)); m.push(foot, tilt=toe); m.ell(DARK, (0, .9, -.6), (1.1, 2.2, .95)); m.pop()
    m.push((0, 0, hz), tilt=-lean, yaw=twist); sz = 7.0; sx = 5.0 if r else 3.5
    if r:
        m.ell(CLOTH, (0, 0, .5), (3.0, 2.4, 1.9)); m.box(STEEL, (0, 0, 1.7), (3.1, 2.5, .55), .3); m.box(ARM, (0, 0, 3.6), (3.2, 2.5, 2.0), 1.2); m.ell(ARM, (0, .2, 6.0), (4.5, 3.5, 3.0)); m.ell(PLATE, (0, 2.4, 6.1), (3.6, 1.9, 2.1)); m.cap(PLATE, (-4.2, 1.6, 7.6), (-2.6, 3.2, 3.4), .75); m.box(DARK, (0, -3.4, 5.4), (2.6, 1.3, 2.6), .7); m.box(GLOW, (-1.6, -4.6, 6.5), (.9, .5, .8), .2)
    else:
        m.ell(CLOTH, (0, -.1, .3), (2.5, 2.15, 1.8)); m.box(STEEL, (0, 0, 1.6), (2.1, 1.75, .45), .3); m.cap(ARM, (0, 0, 2.0), (0, 0, 4.4), 1.6, 2.0); m.ell(ARM, (0, .1, 5.2), (2.5, 2.1, 2.5)); m.ell(PLATE, (0, 1.1, 5.5), (2.0, 1.4, 1.4)); m.box(DARK, (0, -2.3, 4.6), (1.5, .9, 2.0), .6)
    a = math.radians(aim); ty, tz = C(a), S(a); g0 = (-.6, 1.0*C(a)+.9-kick*ty, sz-1.6+1.4*S(a)-kick*tz)          # where the gun is held
    def limb(s, hd):
        sd = (s*sx, .1, sz+(.1 if r else -.2)); el = ik(sd, hd, 3.8, 4.0, -1); el = (el[0]+s*(hd[3] if len(hd) > 3 else 1.0), el[1], el[2]); hd = hd[:3]
        if r: m.ell(SKIN, sd, (2.3, 2.5, 2.4)); m.cap(SKIN, sd, el, 1.95, 1.65); m.cap(SKIN, el, hd, 1.65, 1.35); m.ell(DARK, hd, 1.45)
        else: m.ell(PLATE, sd, (1.45, 1.6, 1.4)); m.cap(ARM, sd, el, 1.15, 1.0); m.cap(ARM, el, hd, 1.05, .9); m.ell(DARK, hd, 1.1)
    if gun:
        m.push(g0, tilt=aim)
        m.box(STEEL, (0, 4.6, .3), (1.05, 4.6, 1.35), .3); m.cap(STEEL, (0, 8.6, .7), (0, 12.6 if r else 13.2, .7), .95 if r else .8); m.box(DARK, (0, 3.6, -1.6), (.7, .9, 1.5), .2); m.box(DARK, (0, 7.2, -.8), (.8, 1.6, .8), .3); m.box(GLOW, (-.9, 5.4, .8), (.4, .9, .4), .1)
        if r: m.cyl(DARK, (0, 5.6, -2.0), 1.7, .9, roll=90)
        m.pop(); q = lambda d, u: (g0[0], g0[1]+d*ty-u*tz, g0[2]+d*tz+u*ty)
        for s, hand in ((1, q(7.4, -.9)), (-1, q(3.2, -1.3))): limb(s, (hand[0]+s*.9, hand[1], hand[2]))
    elif arms:
        for s, hand in zip((1, -1), arms): limb(s, hand)
    m.push((0, .6, sz+4.7), tilt=head+lean*.8); w = wind
    if r:                                                                          # a neck like a bull, a square jaw, a red band with loose ends
        m.cap(SKIN, (0, -.6, -4.2), (0, -.1, -1.6), 2.0, 1.9); m.ell(SKIN, (0, .5, -.3), (2.4, 2.7, 2.8)); m.box(SKIN, (0, 1.6, -1.9), (2.0, 1.7, 1.2), .6); m.cap(DARK, (-1.6, 1.4, -3.3), (1.6, 1.4, -3.3), .7); m.ell(HAIR, (0, -.9, 1.2), (2.7, 2.7, 2.5)); m.tor(BAND, (0, .1, 1.0), 2.6, .72, tilt=6)
        m.box(DARK, (-1.1, 2.9, -.1), (.8, .6, .45), .1); m.ell(SKIN, (0, 3.1, -.7), (.6, .8, .7))
        m.limb(BAND, [(-.4, -2.6, .9), (-.4, -5.0, .6+w), (-.4, -7.6, -.4-w)], .95, .5); m.limb(BAND, [(-.4, -2.6, .7), (-.4, -4.4, -.8-w*.6), (-.4, -6.2, -2.6+w)], .85, .45)
    else:
        m.cap(SKIN, (0, -.6, -4.0), (0, 0, -1.6), .95, .95); m.ell(SKIN, (0, 1.0, -.5), (2.2, 2.4, 2.6)); m.box(DARK, (-1.1, 3.0, -.2), (.8, .5, .55), .1); m.ell(FAIR, (0, -.9, 1.1), (2.4, 2.6, 2.2)); m.cap(FAIR, (-.4, 1.9, 2.0), (-1.6, -.6, 1.4), .75, .8)
        m.limb(FAIR, [(-.5, -2.4, .4), (-.6, -4.4, -1.2+w*.5), (-.6, -6.4-w*.4, -3.2+w), (-.6, -8.2-w*.6, -5.2+w*1.8)], 1.5, .55); m.limb(FAIR, [(-1.3, -1.9, -.8), (-1.4, -3.4, -3.2+w*.4), (-1.3, -4.8-w*.5, -5.4+w*1.2)], 1.05, .5)
    m.pop(); m.pop(); return m


def proud(who, k):
    """nothing to shoot at: turned to the viewer, the gun upright in one hand, the other fist on the hip. He stands like a gate, she with her weight on one leg"""
    b = k*.35
    if who == 'rusk':
        m = body(who, [(.4, 0, 0), (-.4, 0, 0)], gun=False, lean=-5, dz=.3+b, head=6, wind=.8-k*1.3, wide=5.9, arms=[(4.1, 1.0, .9, 3.8), (-7.2, 3.0, 2.2)]); g = (-7.4, 3.4, 11.4-b); z = 9.4-b
        m.ell(SKIN, (1.6, 2.6, z+6.3), (1.9, 1.7, 1.7)); m.ell(SKIN, (-1.6, 2.6, z+6.3), (1.9, 1.7, 1.7)); m.ell(SKIN, (0, 2.3, z+3.3), (1.8, 1.3, 1.9)); m.cap(DARK, (-2.6, 4.3, z+7.4), (1.8, 4.0, z+2.6), .5)
    else:
        m = body(who, [(1.4, 0, 0), (-.4, 0, 0)], gun=False, lean=-3, dz=.2+b, head=3, wind=.4+k*.8, wide=2.6, arms=[(2.7, .6, .8, 3.2), (-5.8, 2.6, 1.8)]); g = (-6.0, 3.0, 11.4-b); z = 10.1-b
        m.limb(FAIR, [(1.9, 1.5, z+13.2), (2.8, 1.3, z+10.6), (2.7, 1.9, z+8.0), (2.2, 2.6, z+5.6-k*.4)], 1.05, .7); m.limb(FAIR, [(-1.9, 1.5, z+13.2), (-2.9, 1.3, z+10.6), (-2.9, 1.9, z+8.2), (-2.6, 2.6, z+6.2-k*.4)], 1.05, .7)
    m.push(g, tilt=80); m.box(STEEL, (0, 3.4, .3), (1.05, 4.4, 1.35), .3); m.cap(STEEL, (0, 7.4, .7), (0, 11.4, .7), .95 if who == 'rusk' else .8); m.box(DARK, (0, 2.4, -1.6), (.7, .9, 1.5), .2); m.box(GLOW, (-.9, 4.2, .8), (.4, .9, .4), .1); m.pop(); return m


def lie(who, k):
    """thrown on the back in four pictures"""
    t = (28, 58, 84, 90)[k]; m = Model(); q = body(who, [(3.5, .4*k, 10), (-1.0-k*.4, 0, 0)], gun=False, lean=-6, arms=[(5, 2+k, 9), (-5, 3, 6-k)], wind=1); P = q.arr(); a = math.radians(t); y0 = -3.5+k*2.2; z0 = (0, 1.0, 1.6, 1.8)[k]
    for p in P:                                                                    # turn everything backwards about the heels
        R = np.array([[1, 0, 0], [0, C(a), -S(a)], [0, S(a), C(a)]])
        for c in ((5, 8), (8, 11)):
            if c == (8, 11) and p[0] != 1: continue
            p[c[0]:c[1]] = R@p[c[0]:c[1]]+np.array((0, y0+4.5, z0))
        if p[0] != 1: p[11:20] = (R@p[11:20].reshape(3, 3).T).T.ravel()
    return P


def ball(who, k, n=8):
    """a somersault: folded up and turning"""
    P = body(who, [(2.6, 5.2, 0), (3.4, 4.4, 0)], gun=True, aim=-20, lean=34, dz=1.0, wind=.6).arr(); a = -2*PI*k/n; c0 = np.array((0, 1.2, 12.0)); R = np.array([[1, 0, 0], [0, C(a), -S(a)], [0, S(a), C(a)]])
    for p in P:
        p[5:8] = R@(p[5:8]-c0)+c0
        if p[0] == 1: p[8:11] = R@(p[8:11]-c0)+c0
        else: p[11:20] = (R@p[11:20].reshape(3, 3).T).T.ravel()
    return P


REST = dict(rusk=[(4.3, 0, 0), (-4.5, 0, 0)], vey=[(2.0, 0, 0), (-2.8, 0, -6)])          # he: feet well apart, planted; she: light on her feet
AIMS = [0, 45, 90, -45, -90]           # forward, up and forward, up, down and forward, down
def poses(who):
    """every picture of a soldier: (name, model)"""
    o = []; A = lambda n, m: o.append((n, m))
    for i, a in enumerate(AIMS): A(f'stand{i}', body(who, REST[who], a, 3 if a >= 0 else 14, dz=.3, head=a*.25))
    for i, a in enumerate(AIMS): A(f'breath{i}', body(who, REST[who], a, 4 if a >= 0 else 15, dz=.9, head=a*.25, wind=.8))
    for i, a in enumerate((0, 45, 90, -45)):
        for k in range(8):
            p = k/8; f = [stride(p+.5), stride(p)]; f = [(y, z, -28*max(0, -y/6)-12*(z > 3)) for y, z in f]; A(f'run{i}{k}', body(who, f, a, 13 if i != 2 else 6, dz=.55+.75*C(4*PI*p), head=a*.2, wind=1.0*S(2*PI*p)))
    for i, a in enumerate(AIMS):
        A(f'rise{i}', body(who, [(3.6, 3.6, 10), (-3.2, 1.2, -36)], a, 8, head=a*.25, wind=-1.0)); A(f'fall{i}', body(who, [(2.8, 1.4, -16), (-2.0, 2.6, -30)], a, 4, head=a*.25, wind=1.7))
    for k in range(8): A(f'flip{k}', ball(who, k))
    for k in range(2): A(f'prone{k}', ('prone', k))
    for k in range(2): A(f'dash{k}', body(who, [(6.4, .4, 18), (-7.0, 3.0+k, -50)], 8, 40, dz=3.0, head=-14, wind=1.4-k*2.4, twist=8))
    for k in range(2): A(f'slide{k}', body(who, [(8.2, .2, 26), (2.6, .4, 10)], 14, -26, dz=6.3, head=6, wind=1.2-k*2))
    for k in range(2): A(f'slam{k}', body(who, [(3.4, 4.8-k, 0), (1.0, 5.4-k, 0)], -90, 16, dz=0, head=-20, wind=-2.2+k))
    A('land', body(who, [(4.0, 0, 0), (-4.2, 0, 0)], -8, 22, dz=4.4, head=6, wind=-1))
    for k in range(3): A(f'cut{k}', body(who, [(5.4, 0, 0), (-5.0, 0, -20)], (54, 8, -34)[k], (2, 16, 24)[k], dz=1.9, kick=(-1, -4.2, -3.4)[k], wind=.8*(k-1)))
    A('hurt', body(who, [(4.4, 1.4, 20), (-1.6, 0, -10)], 24, -16, dz=1., head=-16, wind=-1.4))
    for k in range(4): A(f'down{k}', lie(who, k))
    for k in range(2): A(f'proud{k}', ('proud', k))
    A('cheer', body(who, REST[who], 82, 0, head=14, dz=.2, wind=.8))
    return o


def prone(who, k):
    P = body(who, [(-1.2, 0, 0), (0.2, 0, 0)], 84, 0, wind=.6 if k else -.4).arr(); a = math.radians(-84); R = np.array([[1, 0, 0], [0, C(a), -S(a)], [0, S(a), C(a)]])
    for p in P:
        p[5:8] = R@p[5:8]+np.array((0, -9.5-k*.6, 2.6))
        if p[0] == 1: p[8:11] = R@p[8:11]+np.array((0, -9.5-k*.6, 2.6))
        else: p[11:20] = (R@p[11:20].reshape(3, 3).T).T.ravel()
    return P


LIGHT = np.array([.10, .62, .78]); LIGHT = LIGHT/np.linalg.norm(LIGHT); FRONT = np.array([-.35, .78, .52]); FRONT = FRONT/np.linalg.norm(FRONT)
def photo(who, m, ss=5):
    yaw = 270+24; light = LIGHT
    if isinstance(m, tuple):
        if m[0] == 'proud': yaw += 56; light = FRONT
        m = (proud if m[0] == 'proud' else prone)(who, m[1])
    P = m if isinstance(m, np.ndarray) else m.arr()
    pr, o = shoot(P, W, H, AX, AY, yaw=yaw, ss=ss, pitch=math.radians(7), light=light); return pixels(pr, o, MATS, P, W, H, ss, edge=2.6, both=2.2)


def rgb(img, who, bg=(70, 74, 92)):
    lut = np.zeros((8, 3), np.uint8); lut[0] = bg
    for i in range(3): lut[1+i] = PAL[who][i]; lut[5+i] = PAL['over'][i]
    return lut[img]


if __name__ == '__main__':
    from PIL import Image
    rows = []; cols = 16
    for who in ('rusk', 'vey'):
        L = [rgb(photo(who, m), who) for n, m in poses(who)]
        while len(L) % cols: L.append(np.full((H, W, 3), 60, np.uint8))
        rows += [np.hstack(L[i:i+cols]) for i in range(0, len(L), cols)]
    im = Image.fromarray(np.vstack(rows)); im.resize((im.width*3, im.height*3), 0).save(sys.argv[1]); print(len(poses('rusk')))
