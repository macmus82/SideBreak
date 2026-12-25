"""Who waits where: for each stage one line for each piece of it. kind column [height] [what it carries], separated by commas.
Height: nothing = on the lowest ground of that column, ^ = on the highest ledge, a number = the row (for those who fly, swim, and in the stage that
goes up). A trailing L: comes from behind. guard: +1 comes running and then takes his stand, +2 kneels. The rest (places to hold out, captains,
logs, hearts) stands in the plans. This lives apart from them so that moving a soldier paints no picture again."""
PALS = {'jungle': ('khaki', 'plum', 'pink'), 's2': ('khaki', 'leaf', 'pink'), 's3': ('leaf', 'chalk', 'hot'), 's4': ('khaki', 'chalk', 'pink'), 's5': ('khaki', 'plum', 'hot'), 's6': ('khaki', 'chalk', 'hot'), 's7': ('chalk', 'leaf', 'hot')}      # those who run, those who shoot, the aliens and all shots; none is red or blue: that's the two heroes
CAPT = {'jungle': 'heavy', 's2': 'heavy', 's4': 'heavy', 's5': 'brute', 's6': 'priest', 's7': 'brute'}
CREW = {
'jungle': '''runner 19, runner 23, guard 25 ^, capsule 26 5 machine, runner 29
guard 8 ^, runner 12, guard 16 ^, capsule 21 5 shotgun, runner 22, sniper 27, hound 31
guard 11 ^, runner 15, gren 15 ^, eel 11 15, guard 22 ^, runner 28, sniper 30

guard 9, runner 11, sniper 15, capsule 22 4 saw, runner 21, guard 28 ^, runner 30
guard 10 ^, wasp 12 6, gren 15 ^, runner 16, guard 22 ^, runner 26, sniper 29
guard 5 ^, sniper 12, runner 16, gren 19 ^, capsule 22 4 barrier, runner 23, guard 26, runner 30

guard 7 ^, eel 9 15, guard 12 ^, jet 16 5, guard 18 ^, capsule 20 4 rotary, gren 23 ^, sniper 30
runner 6, gren 11 ^, sniper 14, runner 17, guard 21 ^, commando 26, runner 28, runner 31''',
's2': '''runner 14, guard 18 ^, runner 22, guard 26 ^, capsule 24 3 machine, drone 29 4, runner 30
guard 10 +2, guard 13 ^, runner 16, capsule 18 4 rifle, turret 22, guard 29 ^, shielder 28
guard 8 ^, runner 13, gren 15 ^, runner 16, drone 20 5, guard 24 ^, turret 28

runner 8, sniper 12, guard 14 ^, capsule 13 3 rapid, shielder 18, runner 22, guard 29 ^, runner 28
jet 10 5, turret 14 ^, runner 18, commando 21, shielder 27, runner 29, sapper 31
guard 5 ^, runner 7, runner 10 L, sniper 13, gren 18 ^, runner 22, capsule 23 4 shotgun, guard 27 ^, runner 30

drone 8 5, shielder 13, guard 17 ^, capsule 16 4 bazooka, jet 19 4, guard 21 ^, turret 28, sniper 30
sniper 8, guard 14 ^, runner 16, commando 18, gren 22 ^, runner 24, shielder 28, runner 30''',
's3': '''guard 12 19, sniper 17 16, wasp 5 13, gren 10 13, guard 4 10, runner 10 7, guard 16 4, wasp 3 5
guard 9 20, capsule 18 16 shotgun, sniper 3 17, guard 17 17, drone 10 14, gren 7 8, runner 11 8, guard 16 5
guard 7 26, wasp 12 21, sniper 2 21, guard 13 17, sniper 17 15, gren 8 14, commando 13 11, turret 17 7, drone 8 5, guard 7 1
runner 5 22, guard 10 22, capsule 18 18 rotary, gren 4 14, guard 12 12, turret 17 12, sniper 11 6, wasp 13 5, guard 5 3, gren 12 0
guard 15 25, capsule 18 22 barrier, gren 15 19, runner 9 16, sniper 16 13, puffer 6 14, guard 9 10, guard 3 7, wasp 10 8, commando 9 4, guard 16 1
guard 15 26, runner 9 23, sniper 16 20, gren 10 17, capsule 18 13 oneup, guard 10 11, jet 6 10, guard 16 8, commando 9 5, runner 12 2, guard 4 2''',
's4': '''guard 13 ^, runner 17, jet 22 5, guard 28, runner 31
jet 10 5, sniper 15, guard 18 ^, capsule 16 4 machine, runner 21, shielder 24, runner 31
drone 7 5, runner 13, sniper 17, commando 20, runner 22, guard 25 ^, runner 30

drone 11 5, guard 15, turret 20, runner 24, capsule 26 4 rapid, shielder 27, jet 30 5
jet 8 5, runner 12, guard 14 ^, gren 21 ^, drone 18 5, guard 24 +2, runner 28
runner 4 L, drone 7 5, commando 12, runner 14 L, capsule 17 5 rotary, guard 22 ^, jet 24 5, sniper 29

jet 9 4, shielder 13, turret 15, guard 19 ^, capsule 18 3 barrier, drone 20 5, guard 24 ^, sniper 29, runner 31
runner 10, drone 13 4, gren 16 ^, sniper 18, commando 21, guard 25 +2, jet 26 5, runner 28, runner 31''',
's5': '''runner 10, guard 12 ^, husk 18, sniper 22, gren 24 ^, runner 29
guard 9 ^, eel 9 15, runner 14, guard 17 ^, capsule 18 4 saw, jet 22 5, snapper 28, guard 28 ^
runner 8, sniper 13, guard 18 ^, stalker 17, runner 20, gren 26 ^, husk 29

husk 8, runner 11, shielder 14, guard 17 ^, capsule 20 4 bazooka, commando 23, guard 29 ^, runner 30
eel 8 15, guard 9 ^, stalker 13, guard 17 ^, jet 18 4, guard 22 ^, sniper 27, runner 30
guard 5 ^, runner 8, sniper 11, gren 16 ^, husk 17, commando 20, capsule 21 4 oneup, turret 23, guard 28 ^, runner 31

guard 8 ^, eel 8 15, shielder 13, guard 17 ^, capsule 19 4 rapid, eel 24 15, guard 26 ^, sniper 30
runner 7, sniper 9, gren 14 ^, husk 13, runner 18, stalker 24, commando 26, heavy 29''',
's6': '''runner 10, guard 12 ^, hound 14, gren 21 ^, runner 24, leaper 28, runner 31
sniper 9, leaper 12, guard 17 ^, capsule 20 5 rifle, eel 24 15, jet 25 5, spitter 29, runner 31
guard 8 ^, eel 7 15, runner 13, gren 14 ^, jet 18 5, runner 22, bloomer 26, commando 30
runner 27, runner 29
runner 12, sniper 17, priest 19 5, guard 23, hound 25, guard 28 ^, bloomer 30
guard 10 ^, runner 12, guard 16 ^, commando 21, jet 25 5, guard 26 ^, hound 30, runner 31
sniper 8, guard 13 ^, stalker 14, capsule 18 5 saw, gren 22 ^, runner 21, runner 25, turret 28, leaper 30
runner 27, runner 29
eel 9 15, guard 9 ^, runner 13, capsule 15 5 barrier, guard 16 ^, jet 18 4, guard 21 ^, sniper 27, leaper 30
guard 7 ^, runner 11, gren 16 ^, runner 17, sniper 21, hound 22 L, commando 24, heavy 28''',
's7': '''runner 12, guard 13 ^, hound 17, sniper 19, capsule 24 4 machine, guard 25 ^, runner 27, commando 30
eel 7 15, sniper 14, runner 16, runner 18, guard 22 ^, jet 21 4, shielder 28, runner 31
guard 9 ^, borer 10, gren 16 ^, runner 17, guard 23 ^, hound 24 L, commando 26, runner 29, runner 31
runner 26, runner 29
guard 10 ^, runner 13, sniper 15, capsule 20 5 rotary, gren 21 ^, stalker 22, commando 25, turret 28, runner 31
jet 7 5, guard 12, guard 15 ^, jet 18 4, runner 21, gren 25 ^, commando 29, runner 31
sniper 10, runner 14, guard 17 ^, hound 19, shielder 22, capsule 25 5 oneup, runner 27, leaper 28, runner 30
runner 27, runner 29
eel 8 15, guard 8 ^, jet 12 4, runner 18, guard 21 ^, capsule 19 4 rifle, gren 26 ^, runner 29, commando 31
guard 5 ^, runner 10, gren 12 ^, stalker 15, heavy 20, sniper 24, priest 27 5, guard 28 ^, runner 31'''}
KIND = 'mite hound spitter ram snapper eel wasp leaper husk stalker bloomer puffer slag borer guard shielder drone priest brute sapper nest turret capsule eyebud runner sniper gren commando jet heavy'.split()
LOAD = {k: i for i, k in enumerate('pistol shotgun saw machine rifle bazooka rotary gren heart cores rapid barrier oneup'.split())}


def crew(theme, n, g):
    """-> [(column, height, kind, argument)] for piece n, whose cells are g (1 ground, 2 ledge, 3 bad, 4 ice)"""
    o = []
    for t in filter(None, map(str.strip, CREW[theme].split('\n')[n].split(','))):
        w = t.split(); k = w.pop(0); x = int(w.pop(0)); f = 0; a = 0; up = False; row = None
        for q in w:
            if q == 'L': f = 0x80
            elif q == '^': up = True
            elif q[0] == '+': a = int(q)
            elif q in LOAD: a = LOAD[q]
            else: row = int(q)
        if row is None:
            R = [r for r in range(1, 16) if g[r, x] in (1, 2, 4) and g[r-1, x] in (0, 2, 3)]; assert R, (theme, n, t); row = (R[0] if up else R[-1])-1; assert g[row, x] != 3, (theme, n, t)
        else: assert g[row, x] == 0 or k == 'eel', (theme, n, t, 'inside a wall')
        o.append((x, row*8, KIND.index(k)+1, a | f))
    return o
