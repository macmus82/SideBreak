#pragma bank 1
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* One stage after another. */
u8 gmode, depth, deaths, hurts, top_combo, s_logs; u16 secs, skipped; static u8 frac_, s0_secs; static u16 s_time, s_kills;
u8 dbg_stage, dbg_seg, dbg_boss, dbg_god;                    /* tests write here */
#ifdef PROF
u8 pg[4];
#define PG(i, v) pg[i] = v
#else
#define PG(i, v)
#endif
FN u16 lit(u16 c, u8 k) { u8 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31; r = (r*k) >> 3; g = (g*k) >> 3; b = (b*k) >> 3; return r | (u16)g << 5 | (u16)b << 10; }
static u16 __at(0xDC00) want_[64];
void fade_out(void) BANKED { u8 k, i; u16 *b = (u16 *)bgp; memcpy(want_, bgp, 128); for (k = 7; k != 255; k--) { on = 40; settle(); for (i = 0; i != 64; i++) b[i] = lit(want_[i], k); pal_new = P_BG | P_OB; frame(); on = 40; frame(); } on = 0; frame(); }
void fade_in(void) BANKED { u8 k, i; u16 *b = (u16 *)bgp; memcpy(want_, bgp, 128); for (k = 1; k != 9; k++) { settle(); for (i = 0; i != 64; i++) b[i] = lit(want_[i], k); pal_new = P_BG | P_OB; draw(); hud_step(); frame(); frame(); } }
FN void step(void) {
  if (stop_t) { stop_t--; return; }                          /* everything holds its breath for a moment when something hits hard */
  if (slow_t) { slow_t--; if (slow_t & 1) { soldiers_step(); return; } }
  soldiers_step(); bullets_step(); aliens_step(); shots_step(); storm_step(); items_step(); if (bo_on) boss_step(); level_step();
  if (dbg_god) { pl[0].hp = pl[0].hpmax; pl[1].hp = pl[1].hpmax; }
}
/* One step of the game for each frame. While there is time to spare, a step begins at the blank, so that a press is seen as soon as
   possible. In a crowd (sc: lines a step takes, dc: drawing it) it begins as soon as the last picture is done and only the drawing waits
   for the blank: what one step leaves over helps the next. When that isn't enough either, the last picture stays for one frame more (two
   at most) and the game keeps its speed. */
FN u8 run(void) {
  u8 g, e, t, sc = 60, dc = 40, held = 0; static u8 pw;
  while (1) {
    if (sc+dc < 96) settle();
    if (lk_on) { t = lines(); pads(); t = lines()-t; pw += t > 60 ? 60 : t; pw -= pw >> 3; if (pw > 180) { pw = 0; due++; } } else pads();
    tick++; t = lines(); step(); g = lines()-t; if (g > sc) sc = g; else if (sc) sc--; PG(3, g);
    settle(); while ((u8)(due-frames-2) < 100) { __asm__("halt\nnop"); }
    g = spent(); PG(0, g); PG(1, dc);
    if (held < 2 && (g == 255 || g+dc > 150)) { held++; skipped++; if (vq_left < 40) { on = 40; post(); } }
    else { held = 0; if (g == 255) { due = frames+1; g = spent(); } draw(); e = spent(); PG(2, e); if (e == 255) { if (dc < 80) dc += 3; } else { e -= g; dc = (u8)((dc+e+1) >> 1); } hud_step(); post(); }
    due++; if (++frac_ == 60) { frac_ = 0; secs++; }
    if ((hit[0] | (co ? hit[1] : 0)) & J_START) { if (ui_pause()) return G_QUIT; hud_new = 1; }
    if (gst == G_DEAD || gst == G_WIN) return gst;
    if (gst == G_EXIT && SCRX(PXH(pl+lead)) > 144 && SCRX(PXH(pl+lead)) < 200) return G_EXIT;
  }
}
FN void enter(u8 seg) { level_begin(seg); soldiers_init(); soldiers_place(camx+36, 96); hud_init(); light(0); fade_in(); due = frames+1; }
void play(void) BANKED {
  u8 r; wait(3); vq(ART(FX), 0x8200, 32); frame(); vq(ART(FX)+512, 0x8400-0, 64); frame(); wait(2);
  opt = 7; pl[0].hp = pl[0].hpmax = 5; pl[1].hp = pl[1].hpmax = 4; pl[1].wpn = W_BREACH;
  while (1) { stage_load(dbg_stage); enter(dbg_seg); do r = run(); while (r == G_QUIT); fade_out(); pl[0].hp = 5; pl[1].hp = 4; }
}
