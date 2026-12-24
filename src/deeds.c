#pragma bank 8
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* What the soldiers are asked to do on the side (one contract for each stage), what the cartridge remembers of them (medals), and the
   first lessons. */
u8 rips, parries, grazes, deal, deal_st, medal_q; static u8 clock_, les_, les_t;
static const u8 goal_[6] = { 2, 20, 5, 20, 2, 0 };
#define PAY 8                                                /* cores */
static const u8 par[7] = { 120, 130, 130, 130, 140, 150, 160 };
FN void paid(void) { deal_st = 1; cores += PAY; points(200); sfx(S_WIN); say(Y_DEALOK, 90); medal(MD_DEAL); hud_new = 1; }
void deeds_new(void) BANKED { rips = parries = grazes = 0; clock_ = 0; deal_st = 0; deal = rndn(6); if (deal == 2 && stage < 1) deal = 0; if (!deal && depth) deal = 1; }      /* in Endless Run a stage may come without anybody big enough, or a giant */
/* how far it has come */
u8 deal_now(void) BANKED { switch (deal) { case 0: return rips; case 1: return top_combo; case 2: return parries; case 3: return grazes; case 4: return hurts; } return 0; }
void medal(u8 n) BANKED { u16 b = (u16)1 << n; if (dbg_god || (med.got & b)) return; med.got |= b; medal_q = n+1; }
static const u8 lesson[] = { Y_H1, Y_H2, Y_H3, Y_H4, Y_H5, Y_H11, Y_H12, Y_H13, Y_H14, Y_H8, Y_H9 };
void deeds_step(void) BANKED {                               /* once in every frame of a stage */
  static u8 mt, last;
  if (medal_q && medal_q < 128) { mt = 150; last = medal_q-1; medal_q = 128; say(Y_MEDAL, 70); sfx(S_WIN); save_med(); }
  else if (mt) { if (--mt == 80) say(Y_M0+last, 90); if (!mt) medal_q = 0; return; }
  if (top_combo >= 40) medal(MD_CHAIN);
  if (bo_on || (gmode & 6) || gst != G_GO) return;
  if (clock_ < 250) { clock_++; if (clock_ == 170) { say(Y_DEAL, 60); sfx(S_MOVE); } else if (clock_ == 230) say(Y_D0+deal, 120); return; }
  if (!deal_st && deal < 4 && deal_now() >= goal_[deal]) { paid(); return; }
  /* the first stage of a new game says what the buttons do */
  if (!stage && !gmode && !mission && !deaths && les_ < sizeof lesson && !++les_t) say(lesson[les_], 110), les_++;
}
void deeds_first(void) BANKED { les_ = 0; les_t = 90; }
/* the stage is over; t: its seconds */
void deeds_end(u16 t) BANKED { if (!deal_st) { if (deal == 4 ? hurts <= 2 : deal == 5 ? t <= par[stage] : deal_now() >= goal_[deal]) paid(); else deal_st = 2; } if (!hurts) medal(MD_CLEAN); if (owned == 255) medal(MD_ARMS); if (co) medal(MD_LINK); }
