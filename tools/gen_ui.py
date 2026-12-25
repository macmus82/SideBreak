"""Letters, the status bar's pieces, the faces beside the health."""
import math, sys
import numpy as np
import quant
F57 = dict(A='7E1111117E', B='7F49494936', C='3E41414122', D='7F4141221C', E='7F49494941', F='7F09090901', G='3E4149497A', H='7F0808087F', I='00417F4100', J='2040413F01', K='7F08142241', L='7F40404040', M='7F020C027F', N='7F0408107F', O='3E4141413E', P='7F09090906', Q='3E4151215E', R='7F09192946', S='4649494931', T='01017F0101', U='3F4040403F', V='1F2040201F', W='3F4038403F', X='6314081463', Y='0708700807', Z='6151494543')
F57.update({'0': '3E5149453E', '1': '00427F4000', '2': '4261514946', '3': '2141454B31', '4': '1814127F10', '5': '2745454539', '6': '3C4A494930', '7': '0171090503', '8': '3649494936', '9': '064949291E', '.': '0060600000', '!': '00005F0000', '-': '0808080808', '/': '2010080402', ':': '0036360000', "'": '0005030000', ',': '0050300000', '?': '0201510906', '+': '08083E0808', '%': '2313086462', '"': '0007000700', '(': '001C224100', ')': '0041221C00', '*': '14083E0814', '>': '0041221408', '<': '0814224100', '=': '1414141414'})


def glyph(c):
    """8x8, bold"""
    a = np.zeros((8, 8), bool)
    if c in F57:
        for i in range(5):
            v = int(F57[c][i*2:i*2+2], 16)
            for y in range(7):
                if v >> y & 1: a[y, i+1] = a[y, i+2] = True
    return a


HUDC = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.!-/:"
def px(rows): return np.array([[int(c) for c in r] for r in rows], np.uint8)


FACE = dict(rusk=['1111100000001111', '1110000000000111', '1100000000000011', '1103333333333311', '3332222222222211', '2311211111111111', '1122211113111131', '1123233113311311', '1122233333233311', '1112223333223311', '1111222333333111', '1111222221111211', '1111122222222211', '1111112222222111', '1122221111111122', '2333332221122233'],
            vey=['1111122222211111', '1112233322222111', '1122332222222211', '1123322133322221', '1223221333333221', '1232213333333321', '1232213113311321', '1232213313331321', '1232213333333321', '2232211333233312', '2323211333333122', '2323221332231232', '2232221133311322', '1223211123111221', '1122201122100211', '0011000112000100'])
def face(who):
    """16x16, status bar colours: 0 steel, 1 dark, 2 amber, 3 cream; drawn by hand after the portraits"""
    return px(FACE[who])


def hud():
    t = []
    for c in HUDC: g = glyph(c); a = np.where(g, 3, 1).astype(np.uint8); t.append(a)
    t.append(px(['11122111', '11222211', '11133111', '11122111', '12222221', '12122121', '11122111', '11211211']))          # a man: how many lives are left
    t.append(px(['11111111', '12222211', '12333211', '12322211', '12322211', '12222211', '12222211', '11111111'])); t.append(px(['11111111', '10000011', '10111011', '10111011', '10111011', '10111011', '10000011', '11111111']))
    for i in range(5): a = np.ones((8, 8), np.uint8); a[2:6] = 0; a[3:5] = 1; a[2:6, :i*2] = 2; a[2, :i*2] = 3; t.append(a)
    t += [np.ones((8, 8), np.uint8)]*4
    t.append(px(['11111111', '11111111', '12222111', '12222111', '12222111', '11111111', '11111111', '11111111'])); t.append(px(['11111111', '11111111', '10000111', '10110111', '10000111', '11111111', '11111111', '11111111'])); return t


WINGS = ['................', '................', '11............11', '1311111111111131', '1331222222221331', '1333211111123331', '1333211111123331', '.13321111112331.', '.13321111112331.', '..133211112331..', '..133211112331..', '...1321111231...', '....12222221....', '.....111111.....', '................', '................']
BADGE = ['...1111111111...', '.11222222222211.', '1222233333322221', '1223311111133221', '1223111111113221', '1231111111111321', '1231111111111321', '1231111111111321', '1231111111111321', '1231111111111321', '1231111111111321', '1223111111113221', '1223311111133221', '1222233333322221', '.11222222222211.', '...1111111111...']
TAPE = ['................', '................', '..111111111111..', '.13333333333331.', '1322222222222231', '1321111111111231', '1321221111221231', '1312222112222131', '1312112112112131', '1312222112222131', '1321221111221231', '1321111111111231', '1322222222222231', '1322133333312231', '.11111111111111.', '................']      # a recorded log
def badge(c):
    """a weapon on the ground: its letter between two wings"""
    a = px([r.replace('.', '0') for r in WINGS]); g = glyph(c)[:, 1:7]
    for y in range(8):
        for x in range(6):
            if g[y, x]: a[y+4, x+5] = 3
    return a
def sign(rows): a = px([r.replace('.', '0') for r in WINGS]); a[5:12, 5:11] = 1; b = px(rows); m = b > 0; a[4:12, 4:12][m] = b[m]; return a
SIGNS = [['00000000', '03003000', '03303300', '00330330', '00033033', '00330330', '03303300', '03003000'], ['00000000', '00333300', '03000030', '30033003', '30033003', '03000030', '00333300', '00000000'], ['00033000', '00033000', '00333300', '03033030', '00033000', '00033000', '00300300', '00300300']]      # rapid fire, a barrier, one more life
TEETH = ['00300300', '30222203', '02200220', '32000023', '32000023', '02200220', '30222203', '00300300']
def build(pk):
    import spr
    pk.add('BADGES', b''.join(spr.grid(a, 2, 1) for a in [sign(TEETH) if c == '*' else badge(c) for c in 'PS*MABRG']      # what lies in the capsules; the ripper shows its blade
        +[px([r.replace('.', '0') for r in TAPE])]+[sign(r) for r in SIGNS])); t = hud(); assert len(t) == 56, len(t); pk.add('HUD', quant.enc(np.array(t).reshape(-1, 64)))
    pk.add('HUDAT', bytes([0x8F]*64)); f = b''.join(quant.enc(quant_split(face(w))) for w in ('rusk', 'vey')); pk.add('FACES', f); pk.add('RANKS', b''.join(quant.enc(quant_split(big(c))) for c in 'CBAS')); pk.add('ICONS', b''.join(quant.enc(quant_split(icon(i))) for i in range(12)))
def big(c):
    """32 x 32: S, A, B or C, cast in metal: thick strokes without a gap, light from above on the left"""
    from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
    g = np.zeros((8, 8), bool); n = 4
    for i in range(5):
        v = int(F57[c][i*2:i*2+2], 16)
        for y in range(7): g[y, i+1] = v >> y & 1
    a = np.kron(g, np.ones((4*n, 4*n))); a = np.roll(a, (2*n, 2*n), (0, 1)); m = gaussian_filter(a.astype(float), 1.3*n) > .3; o = np.zeros((32*n, 32*n), int)
    y, x = np.mgrid[0:32*n, 0:32*n]/n; up = m & ~np.roll(m, (int(1.6*n), int(1.6*n)), (0, 1)); o[m] = 2; o[m & (y < 13.5+(np.floor(x) % 2))] = 3; o[m & (y < 13) & ~np.roll(m, (-int(1.5*n), -int(1.5*n)), (0, 1))] = 2; o[up] = 3
    return np.array([[np.bincount(o[j*n:j*n+n, i*n:i*n+n].ravel(), minlength=4).argmax() for i in range(32)] for j in range(32)], np.uint8)
def icon(n):
    """16 x 16: what can be chosen after a stage. Colours: ground, teal, amber, cream"""
    S = 8; y, x = np.mgrid[0:16*S, 0:16*S]/S; o = np.zeros((16*S, 16*S), int); R = np.hypot(x-8, y-8)
    def box(c, a, b, e, f): o[(x >= a) & (x < e) & (y >= b) & (y < f)] = c
    def disc(c, a, b, r): o[np.hypot(x-a, y-b) < r] = c
    def line(c, a, b, e, f, w=1.): dx, dy = e-a, f-b; t = np.clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy+1e-6), 0, 1); o[np.hypot(x-a-t*dx, y-b-t*dy) < w] = c
    def ring(c, r, w): o[np.abs(R-r) < w] = c
    if n == 0: box(1, 1, 4, 15, 15); box(2, 2, 5, 14, 14); box(1, 5, 2, 11, 4); box(0, 6, 3, 10, 4); box(3, 7, 6, 9, 13); box(3, 4.6, 8.5, 11.4, 10.5)
    elif n == 1: [(box(2, a, 6, a+3, 14), disc(2, a+1.5, 6, 1.5), box(3, a, 7, a+1, 13), box(1, a, 12, a+3, 14)) for a in (2, 6.5, 11)]; [disc(3, a, 2.6, .8) for a in (3.5, 8, 12.5)]
    elif n == 2: [box(1 if i % 2 else 3, 2, 2+i*2, 14, 3+i*2) for i in range(6)]; box(2, 6.5, 1, 9.5, 15); box(3, 7, 2, 8, 14)
    elif n == 3: [line(2, 8+4.6*s, 5, 8, 13, 1.7) for s in (-1, 1)]; disc(2, 5, 5.3, 3.1); disc(2, 11, 5.3, 3.1); line(2, 5, 6, 8, 12, 2.4); line(2, 11, 6, 8, 12, 2.4); disc(3, 4.6, 4.6, 1.2); line(1, 8, 6, 8, 11, .8)
    elif n == 4: box(3, 6.8, 0, 9.2, 11); box(2, 5.6, 0, 6.8, 11); box(2, 9.2, 0, 10.4, 11); line(1, 2, 14, 14, 14, 1.); disc(2, 8, 12, 3); disc(3, 8, 12, 1.8)
    elif n == 5: [(box(1, a, 2, a+4, 9), box(3, a+.8, 2.8, a+1.8, 8), line(2, a+2, 10, a+2, 13.6, 1.5), line(3, a+2, 10, a+2, 12, .8)) for a in (2.5, 9.5)]; box(1, 6, 4, 10, 6)
    elif n == 6: ring(1, 6.4, 1.); disc(2, 8, 8, 4); disc(0, 8, 8, 2.6); line(3, 8, 8, 12, 4, .8); disc(3, 12, 4, 1.2)
    elif n == 7: box(1, 1, 6, 15, 10); box(2, 1.8, 6.8, 14.2, 9.2); box(3, 7, 4, 11, 12); box(1, 8, 5, 10, 11)
    elif n == 10: [line(c, a, 0, b, 6, 1.6) for c, a, b in ((1, 4, 7), (1, 12, 9))]; line(3, 5.2, 0, 7.6, 5, .5); disc(1, 8, 10, 5.8); disc(2, 8, 10, 5); disc(1, 8, 10, 3.7); [line(3, 8, 10, 8+3.2*math.sin(t*math.pi*.4), 10-3.2*math.cos(t*math.pi*.4), .75) for t in range(5)]; disc(3, 8, 10, 1.3); disc(3, 5, 7.4, .6)
    elif n == 11: [line(1, a, 1, b, 6, .5) for a, b in ((4, 7), (12, 9))]; disc(1, 8, 10, 5.6); disc(0, 8, 10, 4.7); disc(1, 8, 10, 1.)
    elif n == 8: disc(1, 8, 6.5, 5.6); box(1, 2.4, 6.5, 13.6, 13); [disc(1, 4.2+i*3.7, 13, 1.9) for i in range(3)]; disc(3, 6, 6.6, 1.5); disc(3, 10.4, 6.6, 1.5); disc(0, 6.4, 6.9, .7); disc(0, 10.8, 6.9, .7); line(2, 12.7, 4.5, 12.7, 11, .5)
    else: disc(3, 8, 6.5, 5.4); box(3, 5, 10, 11, 14); disc(0, 5.8, 6.8, 1.6); disc(0, 10.2, 6.8, 1.6); box(0, 6.4, 11.4, 7.2, 14); box(0, 8.6, 11.4, 9.4, 14); line(0, 8, 8.6, 8, 9.6, .5); disc(2, 5.8, 6.8, .7); disc(2, 10.2, 6.8, .7)
    return np.array([[np.bincount(o[j*S:j*S+S, i*S:i*S+S].ravel(), minlength=4).argmax() for i in range(16)] for j in range(16)], np.uint8)
def quant_split(a): h, w = a.shape; return a.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)


if __name__ == '__main__':
    from PIL import Image
    c = np.array([(56, 98, 98), (16, 24, 24), (255, 165, 58), (255, 238, 222)], np.uint8); a = np.hstack([np.pad(face('rusk'), ((0, 16), (0, 0))), np.pad(face('vey'), ((0, 16), (0, 0)))]+[big(c) for c in 'SABC']+[np.pad(icon(i), ((0, 16), (0, 0))) for i in range(10)]); b = np.hstack(hud()[:28]); w = max(a.shape[1], b.shape[1]); a = np.pad(a, ((0, 0), (0, w-a.shape[1]))); b = np.pad(b, ((0, 0), (0, w-b.shape[1]))); im = Image.fromarray(c[np.vstack([a, b])]); im.resize((im.width*5, im.height*5), 0).save(sys.argv[1])
