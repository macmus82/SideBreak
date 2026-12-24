#pragma bank 2
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* The place: columns that come in on the right while the screen moves on, what waits in them, the skies far behind. */
u16 cam, cam_end; u8 camx, camy, stage, stop_t, slow_t, shake, light_st, light_t, goal, tide, up_, weather, gst; static u16 band_o[3];
static u8 light_now, seg_n, seg_i, col, top, n_segs, seg0, eof; u16 cols;             /* col: next column of the piece seg_n; cols: columns laid since the start of the stage */
static seg_t sg; static stage_t st; static u8 sp[4], sp_have; static u16 sp_p; static u8 run_last;
#define RUN_LEG 4                                          /* pieces of one place before the endless run goes elsewhere */
static u8 wq_k[8], wq_a[8], wq_x[8], wq_y[8], wq_n;             /* those who found no room yet */
static u8 top_up, tide_w; u16 tide_h;                      /* a stage that goes up: rows instead of columns, and what rises from below: how high it is, counted like cam */
static u8 waves, hold_t, hold_n, run_t; static u16 hold_at; static u8 hold_k, hold_a;
u8 chk_seg; static u8 chk_on, chk_new; static u16 chk_at, seg_at;                      /* where the piece that comes in began, in pixels */

void colours(const u8 *c) BANKED { u8 i; for (i = 0; i != 3; i++) { apal[i] = c[i]; memcpy(obp+40+(i << 3), hive_pal[c[i]], 8); } pal_new |= P_OB; }
void light(u8 s) BANKED { light_now = s; copy_far(st.pb, st.p+((u16)s << 6), bgp, 64); bg_new(); }
static u8 __at(0xD800) big[1024]; static u8 __at(0xDE00) num_[128]; u8 __at(0xDE80) sn_[32]; u8 __at(0xDEA0) uk_[32]; static u8 sg_n;
static const u16 bar_pal[4] = { 0x2D87, 0x1062, 0x1E9F, 0x6FBF };      /* the status bar: steel, dark, amber, cream */

FN u16 col_dst(u8 c, u8 r) { u8 k = c & 15; return (k < 8 ? 0x9000+((u16)k << 8) : 0x8000+((u16)k << 8))+((u16)r << 4)+(c >> 4); }      /* where the tiles of column c begin at row r */
/* one more column: tiles, colours, walls, and who waits there */
FN void next_seg(void) {
  u8 n;
  if (gmode & 5) { if (seg_i == (gmode == 4 ? 5 : RUN_LEG)) { eof = 1; return; } do n = rndn(n_segs); while (n == run_last); run_last = n; sg_n = seg0+n; seg_i++; }      /* the endless run: pieces in any order */
  else { seg_n++; if (seg_n >= n_segs) { eof = 1; return; } sg_n = seg0+seg_n; }
  sg = segs[sg_n];  col = 0; sp_p = (u16)sg.a+(up_ ? 2048 : 1024); sp_have = 0; seg_at = cols << 3;
}
FN void queue(u8 k, u8 x, u8 y, u8 a) { if (wq_n == 8) return; wq_k[wq_n] = k; wq_x[wq_n] = x; wq_y[wq_n] = y; wq_a[wq_n] = a; wq_n++; }
FN void special(u8 k, u8 x, u8 y, u8 a) {
  switch (k) {
    case 0x80: case 0x83: if (gmode == 4) break; hold_at = seg_at; hold_k = k == 0x80 ? G_HOLD : G_CAPT; hold_a = a; if (cam_end > seg_at) cam_end = seg_at; break;
    case 0x81: if (!(gmode & 5)) { chk_on = 1; chk_new = seg_n+(col > 16); chk_at = cols << 3; } break;                    /* a place to come back to: taken when the soldiers reach it, see level_step */
    case 0x82: if (!(gmode & 5) && !(logs & (1 << stage))) item_new(I_LOG, x, y, stage); break;
    case 0x84: if (!(gmode & 5)) item_new(I_HEART, x, y, 0); break;
    case 0x85: item_new(I_CORE, x, y, 0); break;
  }
}
FN void lay(void) {
  u8 c = (u8)cols & 31, r; static u8 b[16]; u8 *p, *q; u16 a;
  if (col == 32) next_seg();
  if (eof) return;
  vq(sg.tb, (u16)sg.t+((u16)col << 8)+((u16)top << 4), col_dst(c, top), 16-top);
  a = (u16)sg.a+((u16)col << 4); copy_far(sg.ab, (u8 *)(a+top), ca+((u16)c << 4)+top, 16-top);      /* pieces are as wide as the map: col and c are the same */
  cq(c); sn_[c] = sg_n; copy_far(sg.ab, (u8 *)(a+512), b, 16); p = cm+c; q = b; for (r = 16; r; r--) { *p = *q++; p += 32; }
  for (;;) {                                                 /* the list is in the order of the columns */
    if (!sp_have) { copy_far(sg.ab, (u8 *)sp_p, sp, 4); sp_have = 1; }
    if (sp[0] != col) break;
    if (sp[2] & 0x80) special(sp[2], (u8)(cols << 3)+4, sp[1]+8, sp[3]); else queue(sp[2], sp[3] & 0x80 ? 0 : (u8)(cols << 3)+4, sp[1]+8, sp[3]);
    sp_p += 4; sp_have = 0;
  }
  col++; cols++;
}
/* the same for a stage that goes up: one more row at the top. 24 rows of tiles take turns, 20 in each */
#define ROWS_UP 22
FN u16 up_dst(u8 k) { u8 b = k > 11, r = b ? k-12 : k; return (r < 6 ? 0x9000 : 0x8800)+(u16)(r < 6 ? r : r-6)*320+b; }
FN void lay_up(void) {
  u8 r = (15-(u8)cols) & 31, i, y; u8 *p, *q = num_+((r & 3) << 5), *w = big+((u16)r << 5); u16 a;      /* the colours of all 32 rows are kept: blood changes them */
  if (col == 32) next_seg(); if (eof) return;
  y = 31-col; vq(sg.tb, (u16)sg.t+(u16)y*320, up_dst(top_up), 20); a = (u16)sg.a+((u16)y << 5); copy_far(sg.ab, (u8 *)a, w, 32); sn_[r] = sg_n; uk_[r] = top_up;
  i = top_up > 11 ? top_up-12 : top_up; i = i < 6 ? i*20 : 128+(i-6)*20; p = q; for (y = 0; y != 32; y++) *p++ = y < 20 ? i++ : 0; if (top_up > 11) for (p = w, y = 0; y != 20; y++) *p++ |= 8;
  vq(1, (u16)q, 0x9800+((u16)r << 5), 2); vq(1, (u16)w, 0x9801+((u16)r << 5), 2); copy_far(sg.ab, (u8 *)(a+1024), cm+((u16)r << 5), 32); if (++top_up == 24) top_up = 0;
  for (;;) {
    if (!sp_have) { copy_far(sg.ab, (u8 *)sp_p, sp, 4); sp_have = 1; } if (sp[0] != col) break;
    y = (r << 3)+8; if (sp[2] & 0x80) special(sp[2], sp[1], y, sp[3]); else queue(sp[2], sp[1], y, sp[3]); sp_p += 4; sp_have = 0;
  }
  col++; cols++;
}
FN void who_waits(void) {
  u8 i, x; if (!wq_n) return;
  x = wq_a[0] & 0x80 ? camx-12 : wq_x[0];
  i = alien_new(wq_k[0], x, wq_y[0], wq_a[0] & 0x7F); if (i == 255) { if (up_) { if (SCRY(wq_y[0]) < 100) goto off; return; } if (SCRX(wq_x[0]) > 200 && !(wq_a[0] & 0x80)) goto off; return; }
  if (wq_a[0] & 0x80) en[i].dir = 0;
off: wq_n--; for (i = 0; i != wq_n; i++) { wq_k[i] = wq_k[i+1]; wq_x[i] = wq_x[i+1]; wq_y[i] = wq_y[i+1]; wq_a[i] = wq_a[i+1]; }
}

/* ---------------------------------------------------------------- the skies */
FN void sky_in(void) { u8 c, r, i; u16 p = (u16)st.k; static u8 b[8]; top = st.top; if (!top) return; for (c = 0; c != 32; c++) { while (vq_left < 24) frame(); vq(st.kb, p+((u16)c*top << 4), col_dst(c, 0), top); copy_far(st.kb, (u8 *)(p+((u16)top << 9)+(u16)c*top), b, top); for (i = 0; i != top; i++) ca[((u16)c << 4)+i] = b[i]; } }
/* the list of lines for a stage: each band of the sky at its own speed, then the ground */
static u16 band_c = 0xFFFF; static u8 band_n[3];             /* worked out only when the camera has moved */
FN void bands(void) {
  u8 i, k, y = 0, *p; u16 c; band_t *b;
  if (cam != band_c) { band_c = c = cam; k = 0; for (i = 2, b = st.band+2; i != 255; i--, b--) { if (b->shift < k) { c = cam; k = 0; } while (k != b->shift) { c >>= 1; k++; } band_n[i] = (u8)c; } }
  ly_first(); p = (u8 *)(0xC200 | ly_n);
  for (i = 0, b = st.band; i != 3 && b->rows; i++, b++) { k = band_n[i]; if (b->own) { band_o[i] += b->own; k += (u8)(band_o[i] >> 4); } *p++ = k; *p++ = 0; *p++ = LC_GAME; y += b->rows << 3; *p++ = y-1; }
  *p++ = shx; *p++ = shy; *p++ = LC_GAME; *p++ = 255; ly_n = (u8)(u16)p;
  if (up_ && tide < 128) { ly_x = 8; ly_add(tide < 2 ? 2 : tide, (SX(tick >> 1) >> 4)+(tick >> 2), 96-(tide < 2 ? 2 : tide)); }
  ly_last();
}

/* ---------------------------------------------------------------- beginning */
void stage_load(u8 n) BANKED {
  u16 i; stage = n; st = stages[n]; seg0 = st.seg0; n_segs = st.segs; weather = st.weather; up_ = st.up; memset(cm, 0, 1024); memset(band_o, 0, 6); band_c = 0xFFFF; chk_on = chk_seg = 0;
  memset(bgp, 0, 64); pal_new = P_BG; frame();
  for (i = 0; i != 512; i++) ((u8 *)0xD400)[i] = 0;
  { u8 r, c, *p = big; for (r = 0; r != 32; r++) for (c = 0; c != 32; c++) *p++ = (c << 4) | (r & 16 ? 15 : r); while (vq_left < VQ_ROOM) frame(); vq(1, (u16)big, 0x9800, 64); frame(); }      /* each place of the map has its own tile, for good. Row 16 is 15 once more, see the blank */
  if (up_) { u8 r, *p = big; for (r = 0; r != 32; r++) *p++ = 120+(r & 7); for (r = 0; r != 32; r++) *p++ = 248+(r & 7); memset(p, 6, 32); while (vq_left < VQ_ROOM) frame(); vq(ART(TIDE), 0x9780, 8); vq(B_TIDE, A_TIDE+128, 0x8F80, 8); for (r = 12; r != 32; r++) { vq(1, (u16)big+(r == 12 ? 0 : 32), 0x9C00+((u16)r << 5), 2); vq(1, (u16)big+64, 0x9C01+((u16)r << 5), 2); if ((r & 3) == 3) frame(); } frame(); }
  sky_in(); if (!up_) { u8 c; for (c = 0; c != 32; c++) { while (vq_left < 12) frame(); cq(c); if ((c & 7) == 7) frame(); } } colours(st.ap); memcpy(barn, bar_pal, 8); memcpy(obp, obj_pal, 40); frame(); aliens_clear(); fx_clear(); gore_new(st.pb, st.p+320, up_, st.top);
}
void level_begin(u8 seg) BANKED {                            /* the first screenful from a piece on */
  u8 i; cam = 0; camx = camy = 0; cols = 0; eof = 0; seg_n = seg-1; col = 32; cam_end = 0xFFFF; wq_n = 0; hold_at = 0xFFFF; hold_n = 0; run_t = 100; gst = G_GO; run_last = 255; seg_i = 0; stop_t = slow_t = shake = light_t = 0; tide = 0; goal = 0;
  tide_h = 0; tide = 255; tide_w = 0; top_up = 0;
  if (up_) for (i = 0; i != ROWS_UP; i++) { while (vq_left < 60) frame(); lay_up(); } else for (i = 0; i != 24; i++) { while (vq_left < 40) frame(); lay(); } frame(); frame();
}

static const u8 wave_k[7][6] = {
  { K_RUNNER, K_RUNNER, K_GUARD, K_RUNNER, K_HOUND, K_RUNNER }, { K_RUNNER, K_GUARD, K_SHIELDER, K_RUNNER, K_GUARD, K_DRONE }, { K_RUNNER, K_GUARD, K_WASP, K_RUNNER, K_JET, K_RUNNER },
  { K_RUNNER, K_GUARD, K_JET, K_COMMANDO, K_RUNNER, K_DRONE }, { K_RUNNER, K_HUSK, K_COMMANDO, K_GUARD, K_RUNNER, K_JET }, { K_RUNNER, K_LEAPER, K_GUARD, K_COMMANDO, K_HOUND, K_RUNNER }, { K_COMMANDO, K_RUNNER, K_GUARD, K_HOUND, K_JET, K_RUNNER } };
/* ---------------------------------------------------------------- waves: the way on is shut until they are dead */
static u16 idle;                                             /* how long nobody has been seen */
FN u8 top_of(u8 x) { u8 y = 104; while (y > 40 && cell(x, y-1) & C_WALL) y -= 8; return y; }      /* never inside a step of the ground */
FN void wave(void) {                                         /* from both sides */
  u8 n = 3+(stage > 3)+hard+co, k, l; const u8 *w = wave_k[stage]; idle = 0;
  if (hold_k == G_CAPT) n = waves == 1 ? 1 : 2+hard; if (n > 5) n = 5;
  while (n) {
    k = w[rndn(6)]; if (hold_k == G_CAPT && waves == 1) { queue(hold_a, camx+170, top_of(camx+170), 0); hold_n = 1; return; }
    l = (n & 1) && k != K_GUARD && k != K_SHIELDER && k != K_JET ? 0x80 : k == K_GUARD ? 1 : 0; queue(k, camx+168+(n << 2), k == K_WASP || k == K_DRONE || k == K_JET ? 40+rndn(30) : top_of(l & 0x80 ? camx-12 : camx+168+(n << 2)), l); n--;
  }
}
/* there is always somebody running in: mostly from the right, sometimes from behind, on the ground or along a ledge */
FN void runners(void) {
  u8 i, r, c = 0, l, n = 0, at[4], k; if (run_t) { run_t--; return; } run_t = (hard ? 40 : 74)+(rnd() & 63); if ((u8)(en_n-lc_n) > (hard ? 7 : 5) || cam == cam_end) return;
  l = (rnd() & 7) < 2 && cam > 80; k = l ? camx-10 : camx+174;
  for (r = 24; r != 128; r += 8) { i = cell(k, r); if ((i & (C_WALL | C_LEDGE | C_BAD)) && !(i & C_BAD) && !((c | cell(k, r-16)) & C_WALL) && n != 4) at[n++] = r; c = i; } if (!n) return;
  r = at[rnd() & 1 ? n-1 : rndn(n)]; c = rnd(); i = alien_new(c < 40 ? K_GUARD : c < 60 && stage > 2 ? K_COMMANDO : K_RUNNER, k, r, c < 40 ? 1 : 0); if (i != 255 && l) en[i].dir = 0;
}
FN void hold(void) {
  u8 i, n, s; alien *a;
  if (gst == G_GO) { if (cam != hold_at) return; gst = hold_k; waves = 2; hold_t = 40; say(Y_HOLD, 120); sfx(S_WARN); return; }
  if (hold_t) { hold_t--; if (!hold_t) { waves--; wave(); } return; }
  if (hold_n && !wq_n) { for (i = 0; i != NE; i++) if (en[i].kind == hold_a && en[i].st == 250) { captain_new(i); hold_n = 0; break; } }
  if (wq_n || (tick & 1)) return; idle += 2;
  for (i = n = 0, a = en; i != NE; i++, a++) if (a->kind && cs_[i] < 128) { s = SCRX(((u8 *)&a->x)[1]); if (s < 158) { n++; if (!(a->flags & F_HID)) idle = 0; } else if (!(a->flags & F_FIX) && a->kind != K_CAPSULE) n++; }      /* what grows beyond the edge doesn't count */
  if (n && idle < 300) return;                              /* whoever can't get here is not waited for */
  if (waves) { hold_t = 30; return; }
  gst = G_GO; hold_at = 0xFFFF; cam_end = 0xFFFF; goal = 180; sfx(S_CLEAR); say(Y_GO, 100); gain(30);
}

/* ---------------------------------------------------------------- once a frame */
void level_next(void) BANKED {                               /* new ground comes first in a step: the pictures of the others take what it leaves of the blank */
  u8 n = (u8)cols-(u8)(cam >> 3); if (up_) { if (n < ROWS_UP) lay_up(); } else if (n < 24) lay();
}
void level_step(void) BANKED {
  soldier *m = pl+lead; u8 x = SCRX(PXH(m)), w, n;
  if (light_t) { if (!--light_t) light_st = 0; } if (light_st != light_now && !PAL_BUSY) light(light_st);
  if (goal) goal--; if (bo_on) return;
  if (up_) {
    n = SCRY(PYH(m)); if (co && pl[lead ^ 1].act < A_DOWN) { w = SCRY(PYH(pl+(lead ^ 1))); if ((u8)(w+60) > (u8)(n+60)) n = w; }
    n = n > 200 || n < 40 ? 3 : n < 58 ? 2 : n < 68 && (tick & 1) ? 1 : 0;
    while (n && cam != cam_end) { cam++; n--; if (eof && cam == (cols << 3)-128) { cam_end = cam; gst = G_EXIT; } }
    camy = -(u8)cam;
    who_waits(); if (tide_w < 200) { tide_w++; if (tide_w == 160) { say(Y_TIDE, 120); sfx(S_TIDE); } } else { if (!(tick & 7) || (hard && (tick & 15) == 4)) tide_h++; if (cam > 56 && tide_h < cam-56) tide_h = cam-56; }
    tide = tide_h <= cam ? 255 : tide_h-cam > 126 ? 2 : 128-(u8)(tide_h-cam); if (tide < 134 && !(tick & 127)) sfx(S_TIDE);
    if (chk_on && (u16)(cam+80) > chk_at) { chk_on = 0; chk_seg = chk_new; say(Y_CHECK, 90); sfx(S_CORE2); }
    return;
  }
  /* the screen goes on, never back. It hurries when the soldier runs away from it */
  if (co && pl[me ^ 1].act < A_DOWN && pl[me].act < A_DOWN) { w = SCRX(PXH(pl)); n = SCRX(PXH(pl+1)); x = (w >> 1)+(n >> 1); if (w > 150 || n > 150) x = 80; if (w < 24 || n < 24) x = 0; }
  if (gmode == 4) {                                          /* fire comes from behind */
    n = tick & 3 ? 1 : 0; if (x > 100) n++; if (x > 130) n++; if (!(tick & 7)) { fx_new(X_BOOM, camx+(vrnd() & 7), 30+(tick & 63)+(vrnd() & 15), 0, 0); if (!(tick & 31)) { quake(6); sfx(S_BOOM); } }
    if (x < 16 && m->act < A_TAG && !m->inv) soldier_hurt(lead, 1, 0);
  }
  else if (st.own && gst == G_GO) { n = tick & 1 ? st.own : st.own >> 1; if (x > 100) n++; }
  else { w = m->dir ? 92 : 54; n = 0; if (x > w && x < 180) { x -= w; n = x > 40 ? 3 : x > 14 ? 2 : (x > 4 || (tick & 1)) ? 1 : 0; } }
  while (n && cam != cam_end) { cam++; n--; if (eof && cam == (cols << 3)-256+96) { cam_end = cam; gst = G_EXIT; } }
  camx = (u8)cam; camy = 0;
  who_waits();
  if (hold_at != 0xFFFF) hold(); if (gst == G_GO && gmode != 4) runners();
  if (chk_on && gst == G_GO && (u16)(cam+x) > chk_at) { chk_on = 0; chk_seg = chk_new; { say(Y_CHECK, 90); sfx(S_CORE2); for (n = 0; n != 2; n++) if (!pl[n].hp) { pl[n].hp = 1; if (co) pl[n].act = A_RUN; } } }
}
/* where the picture is, right before it is drawn */
void level_show(void) BANKED {
  shx = camx; shy = camy; if (shake && !(opt & O_SHAKE)) shake = 0; if (shake) { shake--; if (up_) { if (!eof) shy -= (vrnd() & 1)+(vrnd() & 1); } else { shx += (vrnd() & 3)-(eof || bo_on ? 3 : 1); if (!cam && !bo_on && shx == 255) shx = 0; shy += vrnd() & 1; } }      /* never beyond what is laid out: at the end of a stage and in a giant's room only to the left */
  if (bo_on) boss_show(); else bands();
}
/* a giant's arena: one screen that stands still. Its colours follow the light like those of the stage */
void arena_begin(u8 bank, const u8 *pal) BANKED { st.pb = bank; st.p = pal; st.own = 0; up_ = 0; cam = cam_end = 0; camx = camy = 0; wq_n = 0; hold_at = 0xFFFF; chk_on = 0; tide = 255; goal = 0; stop_t = slow_t = shake = light_t = light_st = 0; gst = G_BOSS; memcpy(barn, bar_pal, 8); memcpy(obp, obj_pal, 40); }
