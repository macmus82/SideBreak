"""What stands where. A piece is 32 x 16 cells of 8 pixels (in a stage that goes up: 20 wide, 32 high, the first piece at the bottom). Commands, separated by ';':
  G a b r    ground from column a to b, its top at row r          B a b r q  a block, rows r to q          P a b r   a ledge you can jump through
  W a b [r]  a pit with the place's liquid from row r (14)        X a b      a pit with nothing in it      I ...     like G, but slippery
  E kind column row [arg]    something that waits there: it wakes when the edge of the screen comes near. arg L: comes from behind; a number: see alien_new()
(The aliens and soldiers in these lines are the first draft and count no more: crews.py says who really waits.)
Specials: HOLD n (the camera stops, waves come), CHECK (a place to come back to), LOG, CAPT kind (a captain guards the way)."""
import os
import numpy as np
import crews
from crews import KIND
SPEC = {'HOLD': 0x80, 'CHECK': 0x81, 'LOG': 0x82, 'CAPT': 0x83, 'HEART': 0x84, 'CORE': 0x85, 'CRATE': 0x86}


def size(up): return (32, 20) if up else (16, 32)              # rows, columns of a piece
def grid(txt, up=False, who=None):
    """cells, and what waits there: (column, height, kind, argument). who: (theme, piece) also asks crews.py"""
    rows, cols = size(up); q = 28 if up else 12
    g = np.zeros((rows, cols), int); E = []
    for c in txt.replace('\n', ';').split(';'):
        w = c.split()
        if not w: continue
        k = w[0]
        if k == 'E':
            n = w[1]
            if n not in SPEC: continue
            a = w[4] if len(w) > 4 else 0; E.append((int(w[2]), int(w[3])*8, SPEC[n], KIND.index(a)+1 if a in KIND else 0)); continue
        a = [int(v) for v in w[1:]]
        if k == 'G': g[a[2]:, a[0]:a[1]+1] = 1
        elif k == 'I': g[a[2]:, a[0]:a[1]+1] = 4
        elif k == 'B': g[a[2]:a[3]+1, a[0]:a[1]+1] = 1
        elif k == 'P': g[a[2], a[0]:a[1]+1] = 2
        elif k == 'W': r = a[2] if len(a) > 2 else rows-2; g[q:, a[0]:a[1]+1] = 0; g[r:, a[0]:a[1]+1] = 3
        elif k == 'X': g[q:, a[0]:a[1]+1] = 0
        else: raise ValueError(c)
    if who:
        E = [(x, y, k, KIND.index(crews.CAPT[who[0]])+1) if k == SPEC['CAPT'] else (x, y, k, a) for x, y, k, a in E]+crews.crew(*who, g)
    return g, sorted((31-y//8, x*8+4, k, a) for x, y, k, a in E) if up else sorted(E)      # upwards: from the bottom row on


class Stage:
    def __init__(s, name, theme, bands=(), gain=1.5, pals=('rust', 'violet', 'moss'), song='jungle', weather=0, auto=0, up=False, boss=None): s.name, s.theme, s.bands, s.gain, s.pals, s.song, s.weather, s.auto, s.up, s.boss = name, theme, bands, gain, pals, song, weather, auto, up, boss; s.segs = []
    def seg(s, txt, **deco): s.segs.append((txt, deco)); return s
STAGES = []
def stage(*a, **k): S = Stage(*a, **k); STAGES.append(S); return S


# Stages 2 to 7 live in s2.py .. s7.py: their plan, and paint() and sky() for how they look (see the end of this file).
# ================================================================ 1: LANDFALL
# bands: (rows, scroll: camera / 2^n, own speed in sixteenths of a pixel)
S = stage('LANDFALL', 'jungle', bands=((3, 4, 0), (3, 2, 0)), pals=('rust', 'violet', 'moss'), song='jungle')
S.seg('''G 0 31 13; P 21 27 10
E mite 24 12; E mite 28 12; E husk 31 12''', fire=[(40, 104), (74, 104)], wreck=1, stone=[(232, 100, 9)])
S.seg('''G 0 31 13; P 4 10 10; P 13 20 7; G 24 29 11
E husk 6 12; E hound 12 12; E capsule 16 5 breach; E spitter 26 10; E mite 30 12; E wasp 31 7''', shroom=[(96, 104)], stone=[(180, 100, 10)])
S.seg('''G 0 31 13; W 8 13; P 9 12 10; W 20 25; P 19 26 10; P 12 18 7
E hound 7 12; E eel 11 15; E husk 17 12; E wasp 20 6; E wasp 24 5; E eel 23 15; E spitter 29 12''', shroom=[(224, 104)])
S.seg('''G 0 31 13; P 6 12 10; P 18 24 10; P 11 19 7
E HOLD 0 0 0; E CHECK 30 12''', stone=[(20, 100, 8), (236, 100, 9)], shroom=[(128, 104)])
S.seg('''G 0 31 13; G 6 11 11; G 12 18 9; G 19 23 11; P 26 31 9
E leaper 8 10; E guard 14 8; E hound 20 10; E capsule 22 4 frost; E leaper 27 8; E husk 28 12; E husk 30 12''', shroom=[(212, 88)])
S.seg('''G 0 31 13; X 9 13; X 17 21; P 8 11 10; P 14 17 10; P 20 24 8; P 5 9 7
E LOG 6 6; E wasp 10 6; E wasp 15 5; E leaper 16 9; E spitter 23 7; E bloomer 28 12''', stone=[(40, 100, 9)])
S.seg('''G 0 31 13; B 10 13 11 12; P 15 21 9; B 24 27 11 12; P 2 7 9
E ram 18 12; E hound 20 12 L; E spitter 17 8; E mite 22 12; E mite 23 12; E hound 29 12; E guard 31 12''', fire=[(148, 104)], shroom=[(18, 104)])
S.seg('''G 0 31 13; P 7 13 10; P 17 23 7; P 24 29 10
E CAPT 0 0 hound; E CHECK 30 12''', stone=[(20, 100, 8)], shroom=[(180, 104)])
S.seg('''G 0 31 13; W 6 11; P 5 8 10; P 10 13 8; W 17 25; P 16 19 10; P 21 24 8; G 28 31 11
E eel 9 15; E guard 13 7; E eel 20 15; E wasp 18 5; E wasp 21 4; E capsule 24 5 swarm; E eel 24 15; E bloomer 29 10''', shroom=[(110, 104)])
S.seg('''G 0 31 13; P 8 13 10; P 18 24 9
E husk 6 12; E husk 9 12; E leaper 14 12; E hound 18 12; E leaper 20 8; E husk 24 12; E hound 28 12; E CHECK 24 12; E HEART 21 7''', fire=[(216, 104)], stone=[(150, 100, 9)])

for _n in range(2, 8):
    if f's{_n}' in os.environ.get('SB_SKIP', '').split(','): continue
    try: __import__(f's{_n}')
    except ModuleNotFoundError as e:
        if e.name != f's{_n}': raise
