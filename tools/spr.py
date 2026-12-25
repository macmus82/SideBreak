"""Index pictures -> sprites. A figure is a short list of 8x16 pieces placed freely, so no piece is wasted on nothing."""
import numpy as np


def cover(mask):
    """fewest 8x16 boxes over the marked points: [(y, x)]"""
    ys, xs = np.where(mask)
    if not len(ys): return []
    best = None
    for off in range(8):
        boxes = []
        for x0 in range(xs.min()-off, xs.max()+1, 8):
            r = np.where(mask[:, max(x0, 0):x0+8].any(1))[0]
            while len(r): boxes.append((int(r[0]), int(x0))); r = r[r >= r[0]+16]
        if best is None or len(boxes) < len(best): best = boxes
    return best


def tiles816(px):
    """16 x 8 indices -> 32 bytes"""
    b = 1 << np.arange(7, -1, -1); p = px.astype(np.uint8)
    return np.stack([((p & 1)*b).sum(1), ((p >> 1 & 1)*b).sum(1)], 1).astype(np.uint8).tobytes()


def boxes(w, n):
    """where n 8x16 boxes cover the most weight (a beam search): (weight left out, [(y, x)])"""
    H, W = w.shape; beam = [(0., w, [])]
    for _ in range(n):
        o = []; seen = set()
        for g, b, L in beam:
            c = np.zeros((H+33, W+17)); c[17:17+H, 9:9+W] = b; c = c.cumsum(0).cumsum(1); G = c[16:, 8:]-c[:-16, 8:]-c[16:, :-8]+c[:-16, :-8]
            for k in np.argpartition(-G.ravel(), 60)[:60]:
                i, j = divmod(int(k), G.shape[1]); y, x = i-16, j-8; key = frozenset(L+[(y, x)])
                if key not in seen: seen.add(key); o.append((g+G[i, j], b, L+[(y, x)]))
        o.sort(key=lambda t: -t[0]); beam = []
        for g, b, L in o[:60]: b = b.copy(); y, x = L[-1]; b[max(y, 0):y+16, max(x, 0):x+8] = 0; beam.append((g, b, L))
    return w.sum()-beam[0][0], beam[0][2]


def pack(img, most=7, cost=1.5):
    """the two layers of a figure as at most so many pieces. Where that is too few, a dark point of the outline goes first (weight 1), a point inside
    last (3). cost: what one piece less is worth"""
    p = np.pad(img, 1); edge = (p[:-2, 1:-1] == 0) | (p[2:, 1:-1] == 0) | (p[1:-1, :-2] == 0) | (p[1:-1, 2:] == 0)
    a = np.where((img > 0) & (img < 5), np.where((img == 1) & edge, 1., 3.), 0.); b = np.where(img >= 5, 3., 0.); r = None
    L = [[boxes(w, n) if w.any() and n else (w.sum(), []) for n in range(most+1)] for w in (a, b)]
    for na in range(most+1):
        for nb in range(most+1-na):
            c = L[0][na][0]+L[1][nb][0]+cost*(na+nb)
            if r is None or c < r[0]: r = (c, L[0][na][1], L[1][nb][1])
    return r[1], r[2]


def figure(img, ax, ay, pal_a, pal_b, most=7, slot=256):
    """32 bytes: count, then y, x, palette of each piece; then the tiles. Second-layer pieces come first (in front)"""
    img = img.copy(); H, W = img.shape; A, B = pack(img, most); inb = np.zeros((H, W), bool)
    for y, x in B: inb[max(y, 0):y+16, max(x, 0):x+8] = 1
    lost = (img >= 5) & ~inb; img[lost] = 1                # what no front piece holds becomes a dark edge
    big = np.zeros((H+32, W+32), np.uint8); big[16:16+H, 16:16+W] = img; head = bytearray([len(A)+len(B)]); body = b''
    for lay, L, pal in ((1, B, pal_b), (0, A, pal_a)):
        done = np.zeros(big.shape, bool)
        for y, x in L:
            t = big[y+16:y+32, x+16:x+24]; t = np.where(done[y+16:y+32, x+16:x+24], 0, t); done[y+16:y+32, x+16:x+24] = 1; t = np.where(t >= 5, t-4, 0) if lay else np.where(t < 5, t, 0)
            head += bytes(((y-ay+16) & 255, (x-ax+8) & 255, pal)); body += tiles816(t)
    assert len(head) <= 32; r = bytes(head)+b'\0'*(32-len(head))+body; assert len(r) <= slot; return r


def shown(r, H, W, ax, ay):
    """a packed figure as the console puts it on the screen: colours 1-3 of the first palette, 5-7 of the second"""
    big = np.zeros((H+48, W+48), np.uint8); n = r[0]
    for i in range(n-1, -1, -1):
        y, x, p = r[1+i*3:4+i*3]; y = (y+128 & 255)-128+ay-16+24; x = (x+128 & 255)-128+ax-8+24; t = np.frombuffer(r[32+i*32:64+i*32], np.uint8).reshape(16, 2)
        px = np.unpackbits(t[:, :1], axis=1)+2*np.unpackbits(t[:, 1:], axis=1); q = big[y:y+16, x:x+8]; q[px > 0] = px[px > 0]+(4 if p == 2 else 0)
    return big[24:24+H, 24:24+W]


def grid(img, cols, rows):
    """plain block of cols x rows 8x16 pieces, column by column of each row"""
    return b''.join(tiles816(img[r*16:r*16+16, c*8:c*8+8]) for r in range(rows) for c in range(cols))
