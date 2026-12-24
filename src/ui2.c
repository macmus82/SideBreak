#pragma bank 12
#include "ui_in.h"
#include "arms.h"
/* What comes between two stages: rank, upgrades, armoury; the ends; the pause. */
/* ---------------------------------------------------------------- after a stage: how well it went. t: its seconds */
static const u8 par[7] = { 120, 130, 130, 130, 140, 150, 160 };      /* two thirds of a point more or less */
void ui_rank(u16 t) BANKED {
  u8 g = 0, r, i, new_ = 0; u16 p = par[stage];
  if (hurts < 2) g += 3; else if (hurts < 5) g += 2; else if (hurts < 9) g++; if (t <= p) g += 2; else if (t <= p+(p >> 1)) g++; if (top_combo >= 25) g += 2; else if (top_combo >= 12) g++; if (!s_deaths) g++;
  r = g > 6 ? 4 : g > 4 ? 3 : g > 2 ? 2 : 1; if (r > rec.rank[diff][stage]) { rec.rank[diff][stage] = r; new_ = 1; } if (rec.open < stage+1) rec.open = stage+1; rec.logs |= logs; if (score > rec.best) rec.best = score; save_rec();
  if (r == 4) medal(MD_SRANK); save_med();
  plain(); song(M_CLEAR); bold(0, 0, place[stage], TXT); bold(15, 0, "CLEAR", TXT); rule(1); vq(B_RANKS, A_RANKS+((u16)(r-1) << 8), 0x8800, 16); now_(); lit_();
  for (i = 0; i != 6; i++) {
    u8 y = 3+i+(i > 3); for (p = 0; p != 12; p++) tick_(); sfx(S_MOVE);
    switch (i) { case 0: print(1, y, "Time", TXT); clock_(14, y, t, TXT); if (t <= par[stage]) put(12, y, '^', TXT); break; case 1: print(1, y, "Hits taken", TXT); numr(19, y, hurts, TXT); if (hurts < 2) put(12, y, '^', TXT); break;
      case 2: print(1, y, "Best chain", TXT); numr(19, y, top_combo, TXT); if (top_combo >= 25) put(12, y, '^', TXT); break; case 3: print(1, y, "Score", TXT); numr(19, y, score*10, TXT); break; case 4: print(1, y, "Hidden log", TXT); print(13, y, logs & (1 << stage) ? " found" : "missed", TXT); break; case 5: print(1, y, "Contract", TXT); if (deal_st == 1) print(12, y, "done +8", TXT); else print(13, y, "missed", TXT); }
  }
  for (i = 0; i != 24; i++) tick_(); print(1, 11, "Rank", TXT);
  for (r = 0; r != 4; r++) { for (i = 0; i != 4; i++) { u16 o = ((u16)(10+r) << 5)+8+i; tm_[o] = 128+(r << 2)+i; ta_[o] = 1; } dirty_[10+r] = 1; } sfx(S_SLAM); for (i = 0; i != 12; i++) { ly_first(); ly_add(0, i & 1 ? 2 : 254, 0); ly_last(); tick_(); } ly_first(); ly_add(0, 0, 0); ly_last();
  if (new_) { bold(13, 11, "BEST!", TXT); sfx(S_PERFECT); }
  if (med.got != med_was) { char w[12]; for (i = 0; (med.got ^ med_was) >> i & 1 ? 0 : 1; i++); med_was = med.got; word_(Y_M0+i, w); print(1, 15, "Medal", TXT); bold(8, 15, w, TXT); sfx(S_WIN); } print(5, 16, "A: go on", TXT); while (!(KEYS & OKAY)) tick_(); sfx(S_OK); dark_(); song(0);
}
/* ---------------------------------------------------------------- one of three */
static const char *const bn_n[N_BOON] = { "MEDKIT", "HOT LOADS", "RAPID FIRE", "LEECH ROUNDS", "BEACON", "THRUSTERS", "SCAVENGER", "DOG TAG", "GHOST STEP", "LAST BREATH" };
static const char *const bn_t[N_BOON] = { "+1 health", "Harder shots", "Faster guns", "Kills heal", "Skyfire sooner", "Extra air move", "More to find", "One more life", "Safe for longer", "At 1 health: x2" };
static const u8 bn_m[N_BOON] = { 3, 3, 3, 3, 3, 2, 2, 2, 2, 1 };
/* the endless run: three doors after every leg */
static const char *const dr_n[6] = { "FIELD LAB", "INFIRMARY", "VAULT", "WORKSHOP", "THE DARE", "THE LAIR" };
static const char *const dr_t[6] = { "One upgrade", "Both like new", "25 cores to use", "Better guns", "x2, for 2 gifts", "Giant, 2 gifts" };
static const u8 dr_i[6] = { 1, 0, 6, 7, 9, 3 };
/* cards to choose from: doors 0: upgrades. -> which one */
static u8 c[3], n;
FN u8 cards(u8 doors) {
  u8 i, k, s; static const u16 ic[4] = { 0x0C41, 0x3DA4, 0x1E9F, 0x6FBF };
  plain(); song(M_REST); bold(0, 0, doors ? "THREE DOORS" : "FIELD UPGRADE", TXT); rule(1); memcpy(want+4, ic, 8);
  for (i = 0; i != n; i++) {
    u8 y = 3+(i << 2); k = c[i]; vq(B_ICONS, A_ICONS+((u16)(doors ? dr_i[k] : k) << 6), 0x8800+((u16)i << 6), 4); now_(); { u16 o = ((u16)y << 5)+2; tm_[o] = 128+(i << 2); tm_[o+1] = 129+(i << 2); tm_[o+32] = 130+(i << 2); tm_[o+33] = 131+(i << 2); ta_[o] = ta_[o+1] = ta_[o+32] = ta_[o+33] = 1; dirty_[y] = dirty_[y+1] = 1; }
    if (doors) { bold(5, y, dr_n[k], TXT); print(5, y+1, dr_t[k], TXT); continue; }
    bold(5, y, bn_n[k], TXT); print(5, y+1, bn_t[k], TXT); for (k = 0; k != bn_m[c[i]]; k++) put(5+k, y+2, k < boon[c[i]] ? '|' : '~', TXT);
  }
  rule(15); if (doors) { print(0, 16, "Depth", TXT); num(6, 16, depth+1, TXT); print(10, 16, "Best", TXT); numr(20, 16, rec.run[diff], TXT); } print(5, 17, doors ? "A: go in" : "A: take it", TXT); s = 0; put(0, 3, '}', TXT); lit_();
  while (1) { tick_(); k = KEYS; if (k & (J_UP | J_DOWN)) { put(0, 3+(s << 2), ' ', TXT); if (k & J_UP) s = s ? s-1 : n-1; else s = s+1 == n ? 0 : s+1; put(0, 3+(s << 2), '}', TXT); sfx(S_MOVE); } if (k & OKAY) return s; }
}
u8 ui_doors(void) BANKED {
  u8 k, i; for (n = 0; n != 3; ) { k = rndn(6); if ((n && c[0] == k) || (n == 2 && c[1] == k)) continue; c[n++] = k; }
  i = cards(1); sfx(S_GATE); dark_(); song(0); return c[i];
}
void ui_boon(void) BANKED {
  u8 i, k, s; for (n = 0, i = 0; i != 60 && n != 3; i++) { k = rndn(N_BOON); if (boon[k] >= bn_m[k]) continue; if ((n && c[0] == k) || (n == 2 && c[1] == k)) continue; c[n++] = k; } if (!n) return;
  s = cards(0); k = c[s]; boon[k]++; if (k == BN_LIFE && lives < 9) lives++; if (k == BN_HP) for (i = 0; i != 2; i++) { if (pl[i].hpmax < 8) pl[i].hpmax++; pl[i].hp = pl[i].hpmax; } put(5+boon[k]-1, 5+(s << 2), '|', TXT); sfx(S_WEAPON); for (i = 0; i != 30; i++) tick_(); dark_(); song(0);
}

/* ---------------------------------------------------------------- the armoury: which weapon each soldier takes, and marks for the cores */
static u8 sel;
static const u8 mk_cost[3] = { 15, 35, 0 };
FN void small_(u8 n, u8 x, u8 y, u8 w, u8 h, u8 pal, u16 dst) {      /* a little picture: tiles to dst (first bank), colours into want */
  u8 b = smalls[n].bank, i, j, k = (dst-0x8800) >> 4; static u8 c[41]; u16 p = (u16)smalls[n].p; const u8 *q = c+16;
  copy_far(b, (u8 *)p, c, 16+w*h); memcpy(want+(pal << 2), c, n == 8 ? 8 : 16); p += (16+w*h+15) & 0xFFF0; vq(b, p, dst, w*h); k += 128;
  for (j = 0; j != h; j++) for (i = 0; i != w; i++) { u16 o = ((u16)(y+j) << 5)+x+i; tm_[o] = k++; ta_[o] = pal+*q++; } for (j = 0; j != h; j++) dirty_[y+j] = 1;
}
FN void gun_(u8 i) {
  u8 w = pl[i].wpn, y = i ? 8 : 2, m = marks[w], k; small_(w, 7, y, 8, 3, i ? 5 : 3, i ? 0x8CA0 : 0x8B20);
  for (k = 6; k != 20; k++) { put(k, y+3, ' ', TXT); put(k, y+4, ' ', TXT); } bold(7, y+3, arm_n[w], TXT); for (k = 0; k != 3; k++) put(17+k, y+1, k <= m ? '|' : '~', TXT);
  if (m < 2) { print(7, y+4, "A: better  `", TXT); num(18, y+4, mk_cost[m], TXT); } else print(7, y+4, "Best it gets", TXT);
}
/* what this soldier's weapon does for the other one's */
static const char *const ln_t[8] = { "speed", "width", "fire", "speed", "pierce", "blasts", "rockets", "grenade" };
FN void gives(u8 i) { clear(7, 1); print(0, 7, i ? "Gives Rusk:" : "Gives Vey:", TXT); print(i ? 12 : 11, 7, ln_t[pl[i].wpn], TXT); }
FN void hold_(void) { u8 i; if (sel < 2) gives(sel); else clear(7, 1); for (i = 0; i != 2; i++) { u8 y = i ? 8 : 2, n = len(arm_n[pl[i].wpn]); put(6, y+3, i == sel ? '{' : ' ', TXT); if (7+n < 20) put(7+n, y+3, i == sel ? '}' : ' ', TXT); } clear(14, 3); if (sel < 2) print(0, 14, arm_t[pl[sel].wpn], TXT); else print(3, 15, "Ready to move out", TXT); choice("MOVE OUT", 17); if (sel != 2) { put(4, 17, ' ', TXT); put(15, 17, ' ', TXT); } }
FN void bank_(void) { print(15, 0, "     ", TXT); put(15, 0, '`', TXT); num(16, 0, cores, TXT); }
FN u8 other(u8 w, u8 k) { do { if (k & J_RIGHT) w = w == 7 ? 0 : w+1; else w = w ? w-1 : 7; } while (!(owned & (1 << w))); return w; }
FN void buy(u8 w) { if (marks[w] < 2 && cores >= mk_cost[marks[w]]) { cores -= mk_cost[marks[w]]; marks[w]++; sfx(S_WEAPON); bank_(); } else sfx(S_NO); }
void ui_armoury(void) BANKED {
  u8 i, w; song(M_REST); plain();
  bold(0, 0, "ARMOURY", TXT); bank_(); rule(1); rule(13); small_(8, 0, 2, 5, 5, 0, 0x8800); now_(); small_(9, 0, 8, 5, 5, 1, 0x8990); now_();
  sel = 0; gun_(0); now_(); gun_(1); now_(); hold_(); tick_(); tick_(); lit_();
  if (co) {                                                    /* each player looks after one soldier; when both are ready, out they go */
    u8 rd = 0, p; sel = 2; hold_(); for (i = 0; i != 2; i++) { put(6, i ? 11 : 5, '{', TXT); put(7+len(arm_n[pl[i].wpn]), i ? 11 : 5, '}', TXT); } clear(17, 1); bold(3, 17, "START: READY", TXT);
    while (co && rd != 3) {
      tick_();
      for (i = 0; i != 2; i++) {
        p = pl[i].in; w = pl[i].wpn; if (!hit[p]) continue;
        if (hit[p] & (J_START | J_B)) { rd ^= 1 << i; sfx(S_OK); bold(18, i ? 11 : 5, rd & (1 << i) ? "OK" : "  ", TXT); continue; } if (rd & (1 << i)) continue;
        if (hit[p] & (J_LEFT | J_RIGHT)) { pl[i].wpn = w = other(w, hit[p]); sfx(S_MOVE); } else if (hit[p] & J_A) buy(w);
        frame(); gun_(0); now_(); gun_(1); now_(); for (p = 0; p != 2; p++) { put(6, p ? 11 : 5, '{', TXT); put(7+len(arm_n[pl[p].wpn]), p ? 11 : 5, '}', TXT); if (rd & (1 << p)) bold(18, p ? 11 : 5, "OK", TXT); }
        clear(14, 3); print(0, 14, arm_t[w], TXT); gives(i); light_(8);
      }
    }
    if (co) goto out; sel = 0; hold_();
  }
  while (1) {
    tick_(); if (!hit[0]) continue;
    if (hit[0] & J_START) break;
    if (hit[0] & J_UP) { if (sel) sel--; sfx(S_MOVE); hold_(); } if (hit[0] & (J_DOWN | J_B | J_SELECT)) { sel = sel == 2 ? (hit[0] & J_DOWN ? 2 : 0) : sel+1; sfx(S_MOVE); hold_(); }
    if (sel == 2) { if (hit[0] & J_A) break; continue; }
    w = pl[sel].wpn;
    if (hit[0] & (J_LEFT | J_RIGHT)) { pl[sel].wpn = other(w, hit[0]); sfx(S_MOVE); show(); now_(); gun_(sel); hold_(); light_(8); }
    if (hit[0] & J_A) { buy(w); gun_(0); now_(); gun_(1); hold_(); light_(8); }
  }
out:
  for (i = 0; i != 2; i++) pl[i].mk = marks[pl[i].wpn]; sfx(S_GO); dark_(); song(0);
}

/* ---------------------------------------------------------------- when it is over */
u8 ui_over(u8 seg) BANKED {                                   /* 1: again */
  u8 i = 0; const char *w = seg == DOOR ? "at the giant's door" : seg ? "at the checkpoint" : "from the start"; picture(PIC_OVER); song(M_OVER); clear(12, 6); bold(5, 13, "BOTH DOWN", TXT); choice("TRY AGAIN", 15); under(w, 16); lit_();
  while (1) { tick_(); if (KEYS & (J_LEFT | J_RIGHT)) { i ^= 1; sfx(S_MOVE); choice(i ? "GIVE UP" : "TRY AGAIN", 15); under(i ? mission ? "back to the title" : "the game is saved" : w, 16); } if (KEYS & OKAY) break; }
  sfx(S_OK); dark_(); song(0); return !i;
}
/* what it came to: mode 0 campaign, 1 endless run, 2 boss rush */
void ui_result(u8 mode, u16 n) BANKED {
  u8 best = 0, i, k = 0; picture(mode ? n == 7 && mode == 2 ? PIC_DAWN2 : PIC_OVER : n ? PIC_DAWN2 : cur ? PIC_DAWN3 : PIC_DAWN1); song(mode ? mode == 1 ? M_OVER : M_CLEAR : M_ENDING); clear(12, 6);
  bold(0, 12, mode == 1 ? "ENDLESS RUN" : mode ? "BOSS RUSH" : "SITE THIRTEEN", TXT); if (diff) bold(16, 12, "HARD", TXT);
  if (score > rec.best) { rec.best = score; best = 1; } print(0, 14, "Time", TXT); clock_(5, 14, secs, TXT); print(0, 15, "Kills", TXT); num(6, 15, kills, TXT); print(0, 16, "Score", TXT); num(6, 16, score*10, TXT);
  if (mode == 1) { print(12, 14, "Depth", TXT); numr(20, 14, n, TXT); if (n > rec.run[diff]) { rec.run[diff] = n; best = 1; } print(12, 15, "Best", TXT); numr(20, 15, rec.run[diff], TXT); }
  else if (mode == 2) { print(12, 14, "Giants", TXT); numr(20, 14, n, TXT); if (n == 7 && (!rec.rush[diff] || secs < rec.rush[diff])) { rec.rush[diff] = secs; best = 1; } if (rec.rush[diff]) { print(10, 15, "Best", TXT); clock_(15, 15, rec.rush[diff], TXT); } }
  else { for (i = 0; i != 7; i++) if (logs & (1 << i)) k++; print(12, 14, "Falls", TXT); numr(20, 14, deaths, TXT); print(12, 15, "Logs", TXT); put(17, 15, '0'+k, TXT); print(18, 15, "/7", TXT); rec.ends |= n ? 2 : 1; best = 0; under(n ? "Both of them." : "The logs know a way.", 17); }
  if (best) bold(5, 17, "NEW RECORD", TXT); save_rec(); lit_(); if (best) sfx(S_WIN); for (i = 0; i != 40; i++) tick_(); while (!(KEYS & OKAY)) tick_(); sfx(S_OK); dark_(); song(0);
}

/* ---------------------------------------------------------------- the pause: the status bar slides up with a panel under it. 1: back to the title.
   Its letters are those of the status bar: numbers 72 and up */
#define PR ((u8 *)0xDD00)
FN void still(void) { level_show(); on = 40; frame(); }
FN void wput(u8 x, u8 y, const char *s) { u8 *p = PR+((u16)(y-2) << 5)+x; while (*s) *p++ = heavy(*s++)-128; }
FN void wrow(u8 y) { while (vq_left < 8) still(); vq(1, (u16)PR+((u16)(y-2) << 5), 0x9C00+((u16)y << 5), 2); }
FN void wnum(u8 x, u8 y, u16 n) { char b[6]; u8 i = 5; b[5] = 0; do { b[--i] = '0'+n%10; n /= 10; } while (n); wput(x, y, b+i); }
static const char *const gore_n[3] = { "OFF   ", "BLOODY", "BRUTAL" };
u8 ui_pause(void) BANKED {
  u8 i, x, y, sure = 0, w0 = wy; char c[6];
  settle(); shake = 0; memset(PR, 72, 256); memset(PR+0xE0, 0x8F, 32); still(); for (y = 2; y != 9; y++) { while (vq_left < 8) still(); vq(1, (u16)PR+0xE0, 0x9C01+((u16)y << 5), 2); }
  if (gmode == 1) { wput(1, 2, "DEPTH"); wnum(7, 2, depth); } else wput(1, 2, place[stage]); c[0] = '0'+(u8)(secs/60)/10; c[1] = '0'+(u8)(secs/60)%10; c[2] = ':'; c[3] = '0'+(u8)(secs%60)/10; c[4] = '0'+(u8)(secs%60)%10; c[5] = 0; wput(14, 2, c);
  wput(1, 4, "CORES"); wnum(7, 4, cores); for (i = x = 0; i != 7; i++) if (logs & (1 << i)) x++; wput(11, 4, "LOGS"); wnum(16, 4, x); wput(17, 4, "/7");
  if (gst < G_BOSS && !bo_on && !(gmode & 6)) { char w[12]; word_(Y_D0+deal, w); wput(1, 5, "JOB:"); wput(6, 5, w); if (deal_st == 1) wput(17, 5, "OK"); else if (deal != 5) { i = deal_now(); wnum(i > 9 ? 17 : 18, 5, i > 99 ? 99 : i); } }
  wput(1, 3, "A GORE:"); wput(9, 3, gore_n[gore]); wput(1, 6, "START  GO ON"); wput(1, 7, "SELECT GIVE UP"); for (y = 2; y != 9; y++) wrow(y); still(); sfx(S_OK); for (; wy > 74; wy -= 9) still();
  while (1) { still(); if (KEYS & J_START) { i = 0; break; } if (hit[me] & J_A) { opt = gore_next(); rec.opt = opt; gore_set(); wput(9, 3, gore_n[gore]); wrow(3); sfx(gore ? S_BIGGORE : S_OK); save_rec(); } if (KEYS & J_SELECT) { if (sure) { i = 1; break; } sure = 1; sfx(S_WARN); wput(1, 7, "SELECT AGAIN: QUIT"); wrow(7); } }
  sfx(S_BACK); for (; wy < w0; wy += 9) still(); wy = w0; still(); return i;
}
