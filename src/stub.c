#pragma bank 8
#include "sb.h"
#include "snd.h"
#include "ui.h"
save_t __at(0xD600) sv; rec_t __at(0xD680) rec; u8 opt; u8 bo_on, boss_bar, mk_n, mk_x[6], mk_y[6], mk_t[6]; i16 bo_hp, bo_max;
u8 ui_pause(void) BANKED { return 0; } void boss_step(void) BANKED {} void boss_hit(u8 a, u8 b, u8 c) BANKED { a; b; c; }
