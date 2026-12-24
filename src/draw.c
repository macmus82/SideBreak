#pragma bank 7
#include "sb.h"
#include "snd.h"
/* Puts everything on the screen: who is where, which picture they need, and the status bar. */
u8 mlist[2][32], mshown[2];
static const u8 pic_air[5] = { 0, 2, 4, 6, 8 };
FN void man(u8 i) {
  soldier *m = pl+i; u8 f, sx, sy, b; u16 src;
  if (m->act == A_OUT) return;
  switch (m->act) {
    case A_PRONE: f = PIC_PRONE+((tick >> 4) & 1); break;
    case A_SLIDE: f = PIC_SLIDE+((m->t >> 2) & 1); break;
    case A_CUT: f = PIC_CUT+(m->t < 4 ? 0 : m->t < 9 ? 1 : 2); break;
    case A_DASH: case A_LEAP: f = PIC_DASH+((m->t >> 2) & 1); break;
    case A_SLAM: f = PIC_SLAM+((m->t >> 1) & 1); break;
    case A_TAG: f = PIC_LAND; break;
    case A_HURT: f = PIC_HURT; break;
    case A_DOWN: f = PIC_DOWN+(m->t < 8 ? 0 : m->t < 16 ? 1 : m->t < 24 ? 2 : 3); break;
    default:
      if (gst == G_WIN && m->gnd) f = PIC_CHEER;
      else if (!m->gnd) f = m->fire > 24 && !m->trig && m->aim != 4 && m->vy < 0x180 ? PIC_FLIP+((m->an >> 2) & 7) : PIC_RISE+pic_air[m->aim]+(m->vy > 0);
      else if (m->vx && m->aim < 4) { u8 k = (m->an >> 2)+(i ? m->an >> 4 : 0); f = PIC_RUN+(m->aim << 3)+(k & 7); }
      else if (m->an < 6 && !m->vx && m->ground && !m->trig) f = PIC_LAND;
      else f = (tick & 32 ? PIC_BREATH : PIC_STAND)+m->aim;
  }
  if (f != mshown[i] && vq_left > 18) { b = (i ? B_MAN_VEY : B_MAN_RUSK)+(f >> 6); src = (u16)(0x40 | (f & 63)) << 8; copy_far(b, (u8 *)src, mlist[i], 32); vq(b, src+32, i ? 0x8100 : 0x8000, mlist[i][0] << 1); mshown[i] = f; }
  if ((m->inv & 2) && !stop_t && m->act < A_CUT) return;                /* flickers after a hit; never in the middle of a move */
  if (i && m->act == A_DASH && (tick & 1)) return;
  sx = PXH(m)-shx; sy = PYH(m)-shy; if (m->act == A_TAG && m->t < 6) sy -= (u8)(6-m->t) << 3;
  if (m->kick && m->act < A_CUT) sx += m->dir ? 1 : -1;
  fd_p = mlist[i]; fd_t = i << 4; fd_a = m->dir ? 0x20 : 0; fd_m = m->dir; fig_draw(sy, sx);
}
FN void pair(u8 y, u8 x, u8 t, u8 a) { if (a & 0x20) { spr(y, x, t+2, a); spr(y, x+8, t, a); } else { spr(y, x, t, a); spr(y, x+8, t+2, a); } }
u8 boom_c[2] = { 255, 255 };
FN void bullets_show(void) {                              /* the ones that change shape: a quarter of them each frame. 0x10: wide */
  u8 i = tick & 3; bullet *b = bu+i;
  for (; i < NB; i += 4, b += 4) switch (b->k) {
    case B_FLAME: b->tile = b->t > 12 ? T_FLAME0 : b->t > 8 ? T_FLAME1 : b->t > 3 ? T_FLAME2 : T_FLAME3; b->at = b->t > 8 ? 3 : 0x13; break;
    case B_FROST: b->tile = b->t > 9 ? T_FLAME0 : T_FLAME1; b->at = 4; break;
    case B_SAW: b->at ^= 0x60; break;
    case B_PATCH: b->tile = b->t & 4 ? T_FLAME1 : T_FLAME0; b->at = b->t & 16 ? 0x23 : 3; break;
  }
}
FN void fx_show(void) {                                   /* big blasts: their pictures come from the cartridge, two at a time; the others are puffs */
  u8 i, x, y, c, r, k; effect *f = fx;
  for (i = 0; i != NF; i++, f++) {
    if (f->k != X_BOOM) continue;
    x = f->x-shx+4; y = f->y-shy+8; c = f->t >> 2;
    if (c == 8) { if (f->a > 1) { cell_free(boom_c[f->a-2], 8); boom_c[f->a-2] = 255; } f->k = 0; big_n--; continue; }
    if (!f->t) { if (vq_left < 19) continue; f->a = 1; for (r = 0; r != 2; r++) if (boom_c[r] == 255) { boom_c[r] = cell_big(); if (boom_c[r] != 255) f->a = r+2; break; } }
    if (f->a == 1) { if (f->t < 14) { r = f->t < 7 ? T_FLAME2 : T_FLAME3; pair(y, x-4, r, 3); k = f->t >> 1; pair(y-k, x-10-k, r, 3); pair(y-3, x+3+k, r, 3); } f->t++; continue; }
    if (f->t & 3) f->t++; else if (vq_left > 18) { vq(ART(BOOM)+((u16)c << 8), 0x8001+((u16)boom_c[f->a-2] << 5), 16); f->t++; }      /* no room: it keeps the picture it has for a frame */
    if (x > 188 || y > 176) continue;
    c = boom_c[f->a-2] << 1; x -= 12; y -= 8; for (r = 0; r != 2; r++) { for (k = 0; k != 4; k++) { spr(y, x, c, 11); x += 8; c += 2; } x -= 32; y += 16; }
  }
}
u8 sky_up, sky_c;                                     /* the beam: 0 not there, 1 its pictures are on the way, 2 it can be shown */
void boom_reset(void) BANKED { boom_c[0] = boom_c[1] = 255; sky_up = 0; }
FN void sky_show(void) {
  u8 x, y, t, a, c;
  if (!sky_up) { if (vq_left < 19) return; sky_c = cell_big(); if (sky_c == 255) return; vq(ART(BEAM), 0x8001+((u16)sky_c << 5), 16); sky_up = 1; return; }
  sky_up = 2; x = sky_x-shx; y = sky_y-shy+20; if (x > 200) return; c = sky_c << 1; t = c+(tick & 4); a = tick & 2 ? 0x2C : 12;
  if (sky_t < 12 && (tick & 2)) return; if (sky_t > 126) y = (140-sky_t) << 3 < y ? (140-sky_t) << 3 : y;
  else { spr(y-8, x-8, c+8, 12); spr(y-8, x, c+10, 12); spr(y-8, x+8, c+12, 12); spr(y-8, x+16, c+14, 12); if (y < 16) return; y -= 16; }
  { u8 *o = oam+(on << 2), l = x+8, r = x; if (!(a & 0x20)) { l = x; r = x+8; }
    while (on < 39) { *o++ = y; *o++ = l; *o++ = t; *o++ = a; *o++ = y; *o++ = r; *o++ = t+2; *o++ = a; on += 2; if (y < 16) break; y -= 16; } }
}
static const u8 it_t[6] = { 0, T_MED, T_CORE, T_HEART, T_CORE, T_CORE }, it_a[6] = { 0, 3, 4, 3, 4, 4 };
FN void items_show(void) {
  u8 i, x, y, t, i_; item *q = it;
  for (i = 0; i != NP; i++, q++) if (q->k && (!q->t || q->t > 50 || (tick & 4))) {
    x = SCRX(q->x)+4; y = q->y-shy-((tick >> 4) & 1); if (x > 172 || y > 160) continue;
    if (q->cell != 255) { t = q->cell << 1; if (!q->sent) { if (vq_left < 9) continue; vq(ART(BADGES)+((u16)(q->k == I_LOG ? 8 : q->a) << 6), 0x8001+((u16)t << 4), 4); q->sent = 1; } y++; i_ = q->k == I_LOG || !(tick & 16) ? 12 : 11; spr(y, x-4, t, i_); spr(y, x+4, t+2, i_); if (q->k == I_LOG) spr(y-12-((tick >> 3) & 1), x, T_FLAKE, 3); continue; }
    spr(y, x, it_t[q->k], it_a[q->k]); if (q->k == I_CORES) { spr(y+2, x-7, T_CORE, 4); spr(y+2, x+7, T_CORE, 4); } if (q->k == I_LOG || q->k == I_HEART) spr(y-10-((tick >> 3) & 1), x, T_FLAKE, 3);
  }
}
/* where something will come down */
FN void marks_show(void) { u8 i, x, y; for (i = tick & 1; i < 6; i += 2) if (mk_t[i] && (mk_t[i] < 14 || (mk_t[i] & 8))) { x = mk_x[i]-shx+4; y = mk_y[i]-shy+8; if ((u8)(x+8) < 180 && y < 160) { spr(y, x-4, T_RING, 3); spr(y, x+4, T_RING, 0x23); } } }
/* rain, ash, sparks: they come last, so they give way when there is no room */
static const struct { u8 t, a; i8 vx, vy; } wk[8] = { { 0,0,0,0 }, { T_FLAKE,3,0,-1 }, { T_RAIN,4,-2,5 }, { T_FLAKE,4,-6,0 }, { T_FLAKE,4,-1,1 }, { T_FLAKE,7,0,-1 }, { T_FLAKE,3,-1,2 }, { T_FLAKE,2,-1,0 } };
FN void weather_show(void) { static u8 wcx, wcy; if (weather && on < 32) { wx_dx = wk[weather].vx-(u8)(camx-wcx); wx_dy = wk[weather].vy-(u8)(camy-wcy); wx_t = wk[weather].t; wx_a = wk[weather].a; wx_n = on < 26 ? 7 : 3; weather_draw(); } wcx = camx; wcy = camy; }
/* two players: an arrow at the edge points to the partner who is out of sight */
/* the reload: a bar over the head with a mark on it and something that runs along */
FN void reload_show(void) {
  soldier *m = pl+cur; u8 x, y, i, z = rl_at[m->wpn], p;
  if (!m->jam || m->act >= A_DOWN) return;
  x = PXH(m)-shx-8; y = PYH(m)-shy-24; if (y > 150) y = PYH(m)-shy+10; if (m->rl & 128 && (tick & 4)) return;
  p = m->rl & 127; p = p < RL_LAG ? 0 : (u8)(p-RL_LAG) >> 1; if (p < 32) spr(y-1, x+p-2, T_RMARK, 3);
  for (i = 0; i != 4; i++, x += 8) if (i == z) spr(y, x, T_RZONE, 4); else spr(y, x, T_RBAR, 3);
}
/* the one spot of a soldier a shot can hit: a light on the chest, shown while shots fly close. The blade; the way on */
FN void core_show(void) {
  soldier *m = pl+cur; u8 x = PXH(m)-shx+4, y = chest(m)-shy+8, i;
  if (m->act == A_CUT && m->t > 2 && m->t < 12) { i = m->t < 7 ? T_ARC0 : T_ARC1; if (m->dir) pair(y-3, x-20, i, 0x24); else pair(y-3, x+4, i, 4); }
  if (capt != 255 && er[capt]) { u8 u = ex[capt]-shx+4, v = ey[capt]-eh[capt]-shy-3-((tick >> 4) & 1); if (u < 172 && v < 150) spr(v, u, T_SKULL, 3); }      /* a captain wears its rank */
  if ((near_t || sto.on) && m->act <= A_PRONE && !m->inv) spr(y, x+(m->dir ? -1 : 1), T_FLAKE, tick & 2 ? 4 : 3);
  if (rip_at != 255 && (tick & 8)) { x = ex[rip_at]-shx+4; y = ey[rip_at]-eh[rip_at]-shy-2; if (y > 180) y = 10; if (x < 170 && y < 150) spr(y, x, T_BTN, 3); }      /* within reach: B */
  if (goal && (goal & 16) && gst == G_GO && !up_) { spr(72, 146, T_GO, 3); spr(72, 154, T_GO, 3); }
}
void draw(void) BANKED {
  u8 i;
  settle(); level_show(); on = 0; if (++rot == NE) rot = 0;
  reload_show(); core_show(); if (sky_t) sky_show(); else if (sky_up) { if (sky_up) cell_free(sky_c, 8); sky_up = 0; }
  i = co || pl[cur ^ 1].act == A_COVER; man(cur); if (i) man(cur ^ 1);
  { u8 *q = shot_look+2; *q++ = T_ACID0; *q++ = tick & 4 ? 7 : 0x67; *q++ = tick & 8 ? T_FLAME1 : T_FLAME0; *q++ = 3; *q++ = T_ACID0; *q++ = tick & 4 ? 4 : 0x64; *q++ = tick & 4 ? T_PELLET : T_FLAKE; *q = 3; } shots_draw();
  if (rot & 1) { aliens_draw(); bullets_show(); bullets_draw(); } else { bullets_show(); bullets_draw(); aliens_draw(); }
  if (it_n) items_show(); if (mk_n) marks_show(); fx_draw(); if (big_n) fx_show(); if (spent() < 120) weather_show();
}

/* ---------------------------------------------------------------- the status bar */
#define HT 72                                           /* its tiles */
static u8 face_now = 255, hud_ph, msg[12], msg_t, last_h, last_c, last_k;                   /* last_c: the charge that is shown */
FN u8 glyph(char c) { if (c >= 'A' && c <= 'Z') return HT+1+c-'A'; if (c >= '0' && c <= '9') return HT+27+c-'0'; switch (c) { case '.': return HT+37; case '!': return HT+38; case '-': return HT+39; case '/': return HT+40; case ':': return HT+41; case '\'': return HT+42; } return HT; }
#define PIP (HT+43)
#define BAR (HT+45)
#define FACE (HT+50)
#define ICON (HT+54)
static const char wname[N_WPN][8] = { "RIFLE", "BREACH", "DRAGON", "ARC", "LONG", "RIPSAW", "SWARM", "FROST" };
void hud_init(void) BANKED {
  u8 i; for (i = 0; i != 64; i++) hudb[i] = HT;
  while (vq_left < VQ_ROOM) frame(); vq(ART(HUD), 0x8481, 50); frame(); vq(ART(HUD)+50*16, 0x87A1, 6); vq(ART(HUDAT), 0x9C01, 4); frame();
  hud_go = 1; frame(); wy = 128; msg_t = 0; last_h = last_c = 255; hud_new = 1; face_now = 255;
}
static const char words[][12] = { "", "LANDFALL", "SITE 13", "THE FLUE", "NIGHT TRAIN", "COLD STORE", "SECOND HIVE", "THE HEART", "GATEKEEPER", "BULWARK", "BROODMOTHER", "RAILWORM", "PALE BRUTE", "THE CHOIR", "THE QUEEN", "HOLD OUT", "CLEAR!", "GO GO GO!", "CAPTAIN!", "CHECKPOINT", "PATCHED UP", "STRONGER!", "LOG FOUND", "HIVE CORES", "B ON BLUE!", "PERFECT!", "SKYFIRE!", "TAP SELECT", "LINK LOST", "RUN!",
  "RIFLE!", "BREACH GUN!", "DRAGON!", "ARC ROD!", "LONGBOLT!", "RIPSAW!", "SWARM!", "FROST GUN!", "HOLD B FIRE", "A JUMP", "A IN AIR", "DN-A SLIDE", "SEL PARTNER", "B UP CLOSE", "CUTS THEM", "NEAR MISSES", "FILL METER", "HOLD SEL", "ACID RISES!",
  "FAN FIRE", "IRON WHEEL", "TRACER RAIN", "FLAK CLOUD", "BROOD RING", "NEEDLES", "LAST TRAIN", "BLACK RAIL", "WHITEOUT", "ICEFALL", "OLD SONG", "ECHOES", "HER VOICE", "SILENCE",
  "RIP!", "PARRY!", "OVERDRIVE!", "CONTRACT:", "JOB DONE!", "RIP 6", "CHAIN 20", "PARRY 5", "GRAZE 20", "MAX 2 HITS", "BE QUICK",
  "NEW MEDAL!", "FIRST RIP", "BUTCHER", "OVERDRIVE", "CHAIN OF 40", "RETURNED", "UNTOUCHED", "GIANT RIP", "RANK S", "CONTRACTOR", "ARSENAL", "TOGETHER", "FIVE DEEP", "TEN DEEP", "ALL SEVEN", "THE WAY OUT", "HARD ENDING",
  "IT REELS:", "TAP B: RIP", "TAP B AT", "SHOTS CLOSE" };
void word_(u8 n, char *to) BANKED { memcpy(to, words[n], 12); }
void say(u8 n, u8 t) BANKED { u8 i; const char *s = words[n]; for (i = 0; i != 12; i++) msg[i] = *s ? glyph(*s++) : HT; msg_t = t; hud_new = 1; }
FN void num(u8 *p, u8 n) { u8 t = 0; while (n > 9) { n -= 10; t++; } if (t) *p++ = glyph('0')+t; *p = glyph('0')+n; }
/* points: tens, times the chain */
static u8 sc_[6] = { 0 }; static u16 owe;
void points(u8 n) BANKED { u8 k = 1+(combo >> 2); if (k > 8) k = 8; if (dare) k <<= 1; while (k) { owe += n; k--; } }
FN void count(void) { u8 n = owe > 60 ? owe > 2000 ? 250 : (u8)(owe >> 3) : (u8)owe, i, c, d; if (!owe) return; owe -= n; score += n; if (score > 999999UL) score = 999999UL; for (i = 5, c = 0; i != 255; i--) { for (d = 0; n > 99; n -= 100) d += 10; while (n > 9) { n -= 10; d++; } c += sc_[i]+n; n = d; if (c > 9) { sc_[i] = c-10; c = 1; } else { sc_[i] = c; c = 0; } } if (c) memset(sc_, 9, 6); hud_new = 1; }
void score_set(u32 v) BANKED { u8 i; score = v; owe = 0; for (i = 5; i != 255; i--) { sc_[i] = (u8)(v%10); v /= 10; } }
/* worked out over two frames, the top row and then the bottom row
   face | health  | weapon, heat
   face | partner | points or a message, charge */
void hud_step(void) BANKED {
  u8 i, h, f; soldier *m = pl+cur, *o = pl+(cur^1); u8 *p; const char *c;
  h = m->jam ? 16+((tick >> 3) & 1) : m->heat >> 4; if (h != last_h) { last_h = h; hud_new = 1; }
  if (msg_t && !--msg_t) hud_new = 1; if (!(tick & 1)) count();
  h = charge == CH_FULL ? 16+((tick >> 4) & 1) : charge >> 4; if (h != last_c) { last_c = h; hud_new = 1; }
  h = combo_t < 20 ? 0 : combo_t < 56 ? 1 : combo_t < 92 ? 2 : combo_t < 128 ? 3 : 4; if (h != last_k || (fever && !(tick & 7))) { last_k = h; hud_new = 1; }      /* how much time is left for the chain */
  if (hud_new && !hud_ph) hud_ph = 2;
  hud_new = 0; if (!hud_ph) return;
  hud_ph--;
  if (hud_ph) {
    if (face_now != cur && vq_left > 24) { face_now = cur; vq(ART(FACES)+((u16)cur << 6), 0x87A1, 4); } if (face_now != cur) { hud_ph = 2; hud_new = 1; return; }
    p = hudb; *p++ = FACE; *p++ = FACE+1; h = m->hp; f = m->hpmax; for (i = 0; i != 8; i++) *p++ = i < h ? PIP : i < f ? PIP+1 : HT;
    for (i = 6, c = wname[m->wpn]; i; i--) *p++ = *c ? glyph(*c++) : HT;
    if (m->jam) { f = last_h & 1; *p++ = HT; *p++ = f ? glyph('H') : HT; *p++ = f ? glyph('O') : HT; *p++ = f ? glyph('T') : HT; }
    else { f = m->heat >> 3; for (i = 4; i; i--) { *p++ = f > 7 ? BAR+4 : BAR+(f >> 1); f = f > 8 ? f-8 : 0; } }
    return;
  }
  p = hudb+32; *p++ = FACE+2; *p++ = FACE+3; h = o->hp; f = o->hp ? o->hpmax : 0; for (i = 0; i != 5; i++) *p++ = i >= f ? HT : i < h ? ICON : ICON+1;
  if (msg_t) { for (i = 0; i != 11; i++) *p++ = msg[i]; }
  else if (boss_bar) { h = boss_bar; for (i = 11; i; i--) { *p++ = h > 3 ? BAR+4 : BAR+h; h = h > 4 ? h-4 : 0; } }
  else {                                          /* the score, the time left for the chain, the chain; a space before the last two, unless it's a million */
    h = 0; for (i = 0; i != 6; i++) { if (sc_[i]) h = 1; if (i || h) *p++ = h ? glyph('0')+sc_[i] : HT; } *p++ = glyph('0'); h = sc_[0];
    if (combo > 1) { *p++ = BAR+last_k; *p++ = fever && (tick & 8) ? HT : glyph('X'); p[0] = p[1] = HT; num(p, combo); p += 2; } else { *p++ = HT; *p++ = HT; *p++ = HT; *p++ = HT; } if (!h) *p++ = HT;
  }
  if (last_c == 17 && !(msg_t && msg[10] != HT)) { *p++ = glyph('S'); *p = glyph('!'); } else { h = last_c > 15 ? 8 : last_c >> 1; *p++ = h > 3 ? BAR+4 : BAR+h; h = h > 4 ? h-4 : 0; *p = BAR+h; }
  hud_go = 1;
}
