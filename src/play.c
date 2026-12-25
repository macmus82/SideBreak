#pragma bank 1
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* One stage after another. */
u8 gmode, depth, deaths, s_deaths, hurts, top_combo, s_logs, mission; u16 secs, skipped; u8 boon[N_BOON]; u8 dare; u16 med_was; u8 load; static u8 frac_, song_, kept_;
FN void mus_go(void) { song(song_); }
u8 dbg_stage, dbg_seg, dbg_boss, dbg_god;                    /* tests write here */
#ifdef PROF
u8 pg[4];
#define PG(i, v) pg[i] = v
#else
#define PG(i, v)
#endif
FN u16 lit(u16 c, u8 k) { u8 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31; r = (r*k) >> 3; g = (g*k) >> 3; b = (b*k) >> 3; return r | (u16)g << 5 | (u16)b << 10; }
static u16 __at(0xDC00) want_[64]; static u16 wbar[4];      /* the status bar goes with the ground */
FN void dim(u8 k) { u8 i; u16 *b = (u16 *)bgp; settle(); for (i = 0; i != 64; i++) b[i] = lit(want_[i], k); for (i = 0; i != 4; i++) barn[i] = lit(wbar[i], k); pal_new = P_BG | P_OB; }
void fade_out(void) BANKED { u8 k; memcpy(want_, bgp, 128); memcpy(wbar, barn, 8); for (k = 7; k != 255; k--) { on = 40; dim(k); frame(); on = 40; frame(); } on = 0; frame(); }
void fade_in(void) BANKED { u8 k; memcpy(want_, bgp, 128); memcpy(wbar, barn, 8); for (k = 1; k != 9; k++) { dim(k); draw(); hud_step(); frame(); frame(); } }
FN void game_step(void) {
  if (stop_t) { stop_t--; return; }                          /* everything holds its breath for a moment when something hits hard */
  if (slow_t) { slow_t--; if (slow_t & 1) { soldiers_step(); return; } }
  if (bo_on) boss_next(); else level_next(); soldiers_step(); bullets_step(); aliens_step(); shots_step(); storm_step(); items_step(); if (bo_on) boss_step(); level_step();
  deeds_step(); if (dbg_god) { pl[0].hp = pl[0].hpmax; pl[1].hp = pl[1].hpmax; }
}
FN void keep(void) { u8 i; for (i = 0; i != 2; i++) { sv.wpn[i] = pl[i].wpn; sv.hpmax[i] = pl[i].hpmax; } sv.cur = cur; memcpy(sv.marks, marks, 8); memcpy(sv.boon, boon, N_BOON); sv.cores = cores; sv.owned = owned; sv.secs = secs; sv.kills = kills; sv.score = score; sv.diff = diff; sv.deaths = deaths; rec.logs |= logs; }
/* One step of the game for each frame. While there is time to spare, a step begins at the blank, so that a press is seen as soon as
   possible. In a crowd (sc: lines a step takes, dc: drawing it) it begins as soon as the last picture is done and only the drawing waits
   for the blank: what one step leaves over helps the next. When that isn't enough either, the last picture stays for one frame more (two
   at most) and the game keeps its speed. */
FN u8 run(void) {
  u8 g, e, t, sc = 60, dc = 40, held = 0, won = 0; static u8 pw;
  while (1) {
    if (sc+dc < 96) settle();
    if (lk_on) { t = lines(); pads(); t = lines()-t; pw += t > 60 ? 60 : t; pw -= pw >> 3; if (pw > 180) { pw = 0; due++; } } else pads();
    tick++; t = lines(); game_step(); g = lines()-t; if (g > sc) sc = g; else if (sc) sc--; load = sc+dc; PG(3, g);
    settle(); while ((u8)(due-frames-2) < 100) { __asm__("halt\nnop"); }
    g = spent(); PG(0, g); PG(1, dc);
    if (held < 2 && (g == 255 || g+dc > 150)) { held++; skipped++; if (vq_left < 40 && !cell_hot) { on = 40; post(); } }
    else { held = 0; if (g == 255) { due = frames+1; g = spent(); } draw(); cell_was = cell_hot = 0; e = spent(); PG(2, e); if (e == 255) { if (dc < 80) dc += 3; } else { e -= g; e = e > gore_t ? e-gore_t : 0; dc = (u8)((dc+e+1) >> 1); }      /* painting blood only takes what is left */ hud_step(); post(); }
    due++; if (++frac_ == 60) { frac_ = 0; secs++; }
    if ((hit[0] | (co ? hit[1] : 0)) & J_START) { if (gst != G_WIN && ui_pause()) return G_QUIT; hud_new = 1; }
    if (chk_seg != kept_) { kept_ = chk_seg; if (chk_seg && !mission && !depth && !bo_on) { sv.seg = chk_seg; keep(); save_game(); } }     /* a checkpoint counts even when the power goes a moment later */
    if (gst == G_DEAD || lk_why) return G_DEAD;
    if (gst == G_WIN) { if (!won) { won = 1; song(M_CLEAR); say(Y_CLEAR, 200); } if (++won == 170) return G_WIN; }
    if (gst == G_EXIT) { u8 v = up_ ? SCRY(PYH(pl+lead)) : SCRX(PXH(pl+lead)); if (up_ ? v < 48 : v > 142 && v < 200) return G_EXIT; }
  }
}
FN void ready_(void) { hud_init(); light(0); mus_go(); fade_in(); due = frames+1; }
FN void stage_in(u8 seg) { level_begin(seg); soldiers_init(); soldiers_place(camx+36, 96); ready_(); }
FN void heal(u8 n) { u8 i = (diff ? 2 : 4)+boon[BN_LIFE]; if (n == 9 && lives < i) lives = i;      /* a new stage, or once more: a full set of lives */ for (i = 0; i != 2; i++) { pl[i].hp = pl[i].hp+n > pl[i].hpmax ? pl[i].hpmax : pl[i].hp+n; pl[i].mk = marks[pl[i].wpn] > pl[i].mk ? marks[pl[i].wpn] : pl[i].mk; } }
FN u8 duel(u8 n) { u8 r; stage = n; song_ = n == 6 ? M_FINAL : n & 1 ? M_BOSS2 : M_BOSS1; boss_start(n); soldiers_init(); soldiers_place(30, 96); ready_(); r = run(); fade_out(); bo_on = 0; boss_bar = 0; song(0); return r; }
/* a stage and its giant, as often as it takes. 1: done, 0: given up */
FN u8 stage_go(u8 n, u8 seg) {
  u8 r;
  while (1) {
    sv.seg = seg; if (seg == DOOR && !mission) { keep(); save_game(); }
    if (seg != DOOR) {
      stage_load(n); song_ = stages[n].song; say(Y_STAGE1+n, 150); stage_in(seg); chk_seg = kept_ = seg; r = run(); fade_out(); song(0);
      if (r == G_EXIT) { seg = DOOR; heal(2); continue; } seg = chk_seg; sv.seg = seg;
    } else { r = duel(n); if (r == G_WIN) return 1; }
    if (r == G_QUIT) return 0;
    deaths++; s_deaths++; sv.deaths = deaths; if (lk_why) return 0; if (!mission) { keep(); save_game(); }
    if (!ui_over(seg)) return 0;
    heal(9);
  }
}
FN void fresh(void) {
  u8 i; memset(pl, 0, sizeof pl); memset(marks, 0, 8); memset(boon, 0, N_BOON); cores = 0; owned = 3; lives = 0; secs = 0; kills = 0; deaths = 0; charge = 60; depth = 0; cur = co ? 0 : first; hard = diff; logs = rec.logs; score_set(0);
  dare = 0; med_was = med.got;
  pl[0].hpmax = 5; pl[1].hpmax = 4; if (!diff) { pl[0].hpmax += 2; pl[1].hpmax += 2; } pl[1].wpn = W_SHOT; for (i = 0; i != 2; i++) pl[i].hp = pl[i].hpmax; lead = 0; sv.seg = 0; sv.deaths = 0;
}
FN void back(void) { u8 i, g = sv.seg, d = sv.deaths; fresh(); sv.seg = g; sv.deaths = d; for (i = 0; i != 2; i++) { pl[i].wpn = sv.wpn[i] & 7; pl[i].hpmax = pl[i].hp = sv.hpmax[i]; } cur = sv.cur & 1; memcpy(marks, sv.marks, 8); memcpy(boon, sv.boon, N_BOON); cores = sv.cores; owned = sv.owned | 3; secs = sv.secs; kills = sv.kills; deaths = sv.deaths; score_set(sv.score); for (i = 0; i != 2; i++) pl[i].mk = marks[pl[i].wpn]; }
FN void endings(void) {
  u8 good; good = (logs & 127) == 127; song(M_ENDING); if (good) { ui_story(PIC_BOTH, PIC_DAWN2); } else if (cur) { ui_story(PIC_HOLD2, PIC_HOLD2); ui_story(PIC_DAWN3, PIC_DAWN3); } else ui_story(PIC_HOLD, PIC_DAWN1);
  medal(MD_END); if (diff) medal(MD_HARD); save_med(); if (!mission) { sv.stage = 0; save_game(); } ui_result(0, good);
}
/* out of there before it all comes down: pieces of the second hive, and fire that comes from behind */
FN u8 escape(void) {
  u8 r; while (1) { stage_load(5); gmode = 4; song_ = M_ESCAPE; stage_in(0); say(Y_RUN, 160); r = run(); fade_out(); gmode = 0; song(0); if (r == G_EXIT) return 1; if (r == G_QUIT || lk_why) return 0; deaths++; if (!ui_over(1)) return 0; heal(9); }
}
FN void campaign(u8 cont) {
  u8 n, seg; u16 t0;
  if (cont) { back(); n = sv.stage-1; seg = sv.seg; } else { fresh(); n = 0; seg = 0; sv.stage = 1; if (!co) cores = medals() << 1; deeds_first(); keep(); save_game(); song(M_STORY); ui_story(PIC_FLEET, PIC_VERGE); }
  for (; n != 7; n++, seg = 0) {
    if (!seg) { song(M_STORY); ui_story(PIC_S1+n, PIC_S1+n); } if (rec.open < n+1) { rec.open = n+1; save_rec(); }
    hurts = top_combo = s_deaths = 0; t0 = secs; heal(9); deeds_new(); if (!stage_go(n, seg)) { keep(); save_game(); save_rec(); return; } if (lk_why) return;
    deeds_end(secs-t0); ui_rank(secs-t0); if (n == 6) break; ui_boon(); ui_armoury(); sv.stage = n+2; sv.seg = 0; keep(); save_game();
  }
  song(M_STORY); ui_story(PIC_CHARGE, PIC_CHARGE); if (!escape()) return; endings();
}
FN void single(void) {                                       /* a mission: one stage with what a soldier would have by then */
  u8 n = stage, i; u16 t0; mission = 1; fresh(); stage = n; owned = 255; cores = (u16)n*12; for (i = 0; i != n; i++) boon[(i*3+1)%9]++; ui_armoury(); song(M_STORY); hurts = top_combo = s_deaths = 0; t0 = secs;
  deeds_new(); if (stage_go(n, 0)) { deeds_end(secs-t0); ui_rank(secs-t0); if (n == 6 && (logs & 127) == 127) { ui_story(PIC_CHARGE, PIC_CHARGE); endings(); } } rec.logs |= logs; save_rec(); mission = 0;
}
FN void endless(void) {
  u8 r, n, k = 0, was = 255, foe = 255; fresh(); owned = 255; heal(9); n = 0; r = G_EXIT;
  for (depth = 1; ; depth++) {
    if (depth > 1) { do n = rndn(7); while (n == was || stages[n].up); } was = n; deeds_new(); hurts = top_combo = 0; stage_load(n); song_ = depth & 1 ? M_SURVIVE : stages[n].song; stage_in(0); say(Y_RUN, 100); r = run(); fade_out(); song(0); if (r != G_EXIT) break;
    if (depth%3 == 0 || k == 5) { do n = rndn(7); while (n == foe); foe = n; r = duel(n); if (r != G_WIN) break; heal(2); }
    points(250); if (!deal_st && deal == 4 && hurts < 3) cores += 8; if (depth == 5) medal(MD_DEPTH5); if (depth == 10) medal(MD_DEPTH10); save_med(); if (k > 3) { ui_boon(); ui_boon(); } if (lk_why) return;
    dare = 0; hard = diff; k = ui_doors(); if (lk_why) return;
    switch (k) { case 0: ui_boon(); break; case 1: heal(9); break; case 2: cores += 25; ui_armoury(); break; case 3: for (n = 0; n != 2; n++) { u8 w = pl[n].wpn; if (marks[w] < 2 && !(n && w == pl[0].wpn)) marks[w]++; } heal(0); break; case 4: dare = hard = 1; break; }
  }
  dare = 0; points(cores > 200 ? 200 : cores); depth--; ui_result(1, depth);
}
FN void rush(void) { u8 n; fresh(); owned = 255; heal(9); for (n = 0; n != 7; n++) { if (!n) ui_armoury(); if (duel(n) != G_WIN) break; if (lk_why) return; heal(2); cores += 12; if (n != 6) ui_boon(); } if (n == 7) { medal(MD_RUSH); save_med(); } ui_result(2, n); }
void play(void) BANKED {
  u8 m; wait(3); ui_boot(); wait(2);
  if (dbg_stage | dbg_boss) { fresh(); heal(9); while (1) { if (dbg_boss) duel(dbg_boss-1); else { stage_load(dbg_stage-1); song_ = stages[dbg_stage-1].song; stage_in(dbg_seg); run(); fade_out(); } heal(9); } }      /* tests start here */
  while (1) {
    if (lk_on) link_stop(); ui_home(); mission = 0; m = ui_title(); if (m == M_LINK) { m = ui_link(); if (m == 255) continue; } gmode = m == M_RUN ? 1 : m == M_RUSH ? 2 : 0;
    if (m == M_PICK) single(); else if (gmode == 1) endless(); else if (gmode == 2) rush(); else campaign(m == M_CONT); boss_bar = 0; bo_on = 0;
  }
}
