#pragma bank 10
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* What lies about, and what it does for whoever picks it up. */
u8 it_n, marks[N_WPN], logs; item it[NP]; u16 cores, owned;
u8 item_new(u8 k, u8 ax, u8 ay, u8 a) BANKED {
  u8 i, c = 255; item *q = it; for (i = 0; i != NP && q->k; i++) q++;
  if (i == NP) { if (k < I_HEART) return 255; for (q = it, i = 0; i != NP && q->k > I_CORE; i++) q++; if (i == NP) return 255; it_n--; }
  if (k == I_GUN) { c = cell_get(2); if (c == 255) k = I_CORES; }
  if (k == I_LOG) c = cell_get(2);
  q->k = k; q->x = ax; q->y = ay; q->t = k == I_LOG || k == I_HEART ? 0 : 255; q->a = a; q->vy = 224; q->cell = c; q->sent = 0; it_n++; return i;
}
FN void item_off(item *q) { if (q->cell != 255) cell_free(q->cell, 2); q->k = 0; it_n--; }
void items_step(void) BANKED {
  u8 i, j; item *q = it; soldier *m; if (!it_n) return;
  for (i = 0; i != NP; i++, q++) {
    if (!q->k) continue; if (SCRX(q->x) > 186 && SCRX(q->x) < 246) { item_off(q); continue; }
    if (q->t > 1 && !(tick & 1)) { if (!--q->t || q->t == 1) { item_off(q); continue; } }
    if (q->vy || !((tick ^ i) & 7)) { i8 v = (i8)q->vy;          /* what lies still looks for the ground only now and then */
      if (v < 48) v += 3; q->vy = (u8)v; if (v > 0) { u8 y1 = q->y+(v >> 4)+((v & 15) > (tick & 15)); if (cell(q->x, y1) & (C_WALL | C_LEDGE) && (u8)(y1-q->y) >= (y1 & 7)) { y1 &= 0xF8; q->vy = 0; } q->y = y1; } else q->y += v >> 4; }
    if (q->y > 150 && q->y < 200 && !up_) { item_off(q); continue; }
    for (j = 0, m = pl; j != 2; j++, m++) {
      if (m->act >= A_TAG || !NEAR(q->x, PXH(m), 11) || !NEAR((u8)(q->y-7), (u8)(PYH(m)-11), 17)) continue;
      switch (q->k) {
        case I_MED: if (m->hp < m->hpmax) m->hp++; else points(50); sfx(S_PICK); say(Y_PATCHED, 60); break;
        case I_CORE: cores++; points(10); sfx(S_CORE); break;
        case I_CORES: cores += 5; points(30); sfx(S_CORE2); say(Y_CORES, 80); break;
        case I_HEART: if (m->hpmax < 8) m->hpmax++; m->hp = m->hpmax; sfx(S_CORE2); say(Y_STRONGER, 100); break;
        case I_LOG: logs |= 1 << q->a; s_logs = 1; points(100); sfx(S_EVID); say(Y_LOG, 120); break;
        case I_GUN:
          sfx(S_WEAPON); points(20); if (q->a == G_ONEUP) { one_up(); break; } if (q->a == G_RAPID) { m->rapid = 1; say(Y_RAPID, 100); break; } if (q->a == G_BARRIER) { m->shield = hard ? 110 : 170; say(Y_BARRIER, 100); break; }
          if (m->wpn == q->a) { if (m->mk < 2) m->mk++; else charge = CH_FULL; } else { m->wpn = q->a; if (m->mk < marks[q->a]) m->mk = marks[q->a]; else if (m->mk) m->mk--; } m->beam = m->cool = m->ba = 0; owned |= (u16)1 << q->a; say(Y_G0+q->a, 100); break;
      }
      hud_new = 1; item_off(q); break;
    }
  }
}

