"""Pulls the plug at every single byte of a save, and looks what a new or an old cartridge gives. usage: save.py [part parts]"""
import sys, time
from gb import *
t0 = time.time(); part, parts = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
L.m_saves.argtypes = (C.POINTER(C.c_uint32), C.c_int)
def cart(g): n = C.c_int(); p = L.m_dir(g.m, 2, C.byref(n)); return p, n.value
def boot(mem):
    g = GB(boot=0); p, n = cart(g); C.memmove(p, bytes(mem), n); g.run(330); return g
def until(g, f, n=2400, keys='s'):
    for _ in range(n//24):
        if f(): return
        g.run(3, set(keys)); g.run(21, set())
    raise SystemExit('stuck')
playing = lambda g: g.get('wy') == 128 and g.get('gst') == 0
state = lambda g: (g.get("sv", 2), g.get("sv", 3))
g = GB(boot=0); g.watch(); g.run(330); g.tap('s'); g.run(20); g.tap('a'); g.run(60); g.tap('a'); g.run(30); until(g, lambda: playing(g))      # a new game, past the story
g.run(60); g.set('chk_seg', 2); g.run(4); p, n = cart(g); before = bytes(p[:n]); old = state(g)      # the first checkpoint
buf = (C.c_uint32*4000)(); L.m_saves(buf, 4000); g.set('chk_seg', 4); g.run(4); new = state(g)       # the second one, every write noted
W = [(buf[i] >> 8, buf[i] & 255) for i in range(L.m_savesn())]; after = bytes(p[:n])
print('one save is', len(W), 'writes; (stage, piece)', old, '->', new); res = {}; bad = []
if old == new or not W: raise SystemExit('BAD: nothing was saved')
for cut in range(part, len(W)+1, parts):
    m = bytearray(before)
    for a, v in W[:cut]: m[a-0xA000] = v
    if cut < len(W): m[W[cut][0]-0xA000] = 0xE7                   # the byte that was being written: anything
    d = state(boot(m)); res[d] = res.get(d, 0)+1
    if d not in (old, new): bad.append((cut, d))
print('found after the cut (stage, piece): times', res, 'BAD' if bad else 'all good', bad[:5]); fail = bool(bad)
if part == 0:
    for seed in (1, 77, 4242):                                 # rubbish in a new cartridge must not look like a game
        h = GB(dirty=seed, boot=0); h.run(330); ok = h.get('sv', 2) == 0 and h.get('opt') == 23; fail |= not ok; print('new cartridge, rubbish', seed, ': stage', h.get('sv', 2), 'options', h.get('opt'), 'ok' if ok else 'BAD')
    h = boot(after); h.tap('s'); h.run(20); h.tap('a'); h.run(200); until(h, lambda: playing(h)); ok = (h.get('stage')+1, h.get('chk_seg')) == new; fail |= not ok
    print('continue: stage', h.get('stage')+1, 'piece', h.get('chk_seg'), 'ok' if ok else 'BAD'); h.run(60)
    for i in range(3):                                         # falling again and again must not lose the checkpoint
        h.set('gst', 5); h.run(100); until(h, lambda: playing(h), keys='a'); h.run(40); ok = (h.get('stage')+1, h.get('chk_seg')) == new and state(h) == new; fail |= not ok
        print('fell', i+1, 'times: piece', h.get('chk_seg'), 'saved', state(h), 'camera', h.get('cam')+256*h.get('cam', 1), 'ok' if ok else 'BAD')
    h = boot(bytes(cart(h)[0][:n])); print('switched off and on:', state(h), 'ok' if state(h) == new else 'BAD'); fail |= state(h) != new
print(round(time.time()-t0, 1), 's'); sys.exit(fail)
