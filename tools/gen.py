"""Makes everything that is not code. SB_SKIP=story,s2 leaves parts out while they are being worked on."""
import os
from pack import Pack, GEN
import gen_level, gen_soldiers, gen_hive, fxsheet, soldiers, hive, gen_ui, boom, beam, gore
def w555(c): c = [min(31, max(0, round(v*31/255))) for v in c]; return c[0] | c[1] << 5 | c[2] << 10
def main():
    pk = Pack(); pk.define('N_CELLS', 36); gen_level.build(pk); gen_soldiers.build(pk); gen_hive.build(pk); fxsheet.build(pk); gen_ui.build(pk); boom.build(pk); beam.build(pk); gore.build(pk)
    P = [soldiers.PAL['rusk'], soldiers.PAL['vey'], soldiers.PAL['over'], fxsheet.OBPAL[3], fxsheet.OBPAL[4]]
    pk.tabs.append('const u16 obj_pal[20] = {'+','.join(str(w555(c)) for p in P for c in [(0, 0, 0)]+list(p))+'};'); pk.head.append('extern const u16 obj_pal[20];')
    pk.tabs.append(f'const u16 hive_pal[{len(hive.COL)}][4] = {{'+','.join('{'+','.join(str(w555(c)) for c in [(0, 0, 0)]+list(p))+'}' for p in hive.COL.values())+'};'); pk.head.append(f'extern const u16 hive_pal[{len(hive.COL)}][4];')
    for i, k in enumerate(hive.COL): pk.define('AP_'+k.upper(), i)
    for n in ('gen_sound', 'gen_boss', 'gen_story'):
        if n[4:] in os.environ.get('SB_SKIP', '').split(','): continue
        try: m = __import__(n)
        except ModuleNotFoundError as e:
            if e.name != n: raise
            continue
        m.build(pk)
    t = open(os.path.join(GEN, 'texts.h')).read(); i = t.index('static const char *const arm_n')      # one half for each file of screens
    for n, v in (('story.h', t[:i]), ('arms.h', t[i:])):
        p = os.path.join(GEN, n)
        if not os.path.exists(p) or open(p).read() != v: open(p, 'w').write(v)
    pk.write()
if __name__ == '__main__': main()
