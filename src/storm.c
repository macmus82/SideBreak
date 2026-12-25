#pragma bank 5
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* What flies at the soldiers, and what they get for daring it: near misses, gold, skyfire, storms, captains. */
u8 charge, gold_n, sky_t, sky_x, sky_y, sh_i, near_t, capt; static u8 sky_i, capt_t, full; storm_t sto;      /* full: no room for another shot in this step */
#define SXH(s) (((u8 *)&(s)->x)[1])
#define SYH(s) (((u8 *)&(s)->y)[1])
void shoot(u8 k, u8 sx, u8 sy, u8 ang, u8 v) BANKED {
  u8 i; shot *s; if (full) return; if (!hard) v -= v >> 2;
  for (i = NS; i; i--) { if (++sh_i == NS) sh_i = 0; s = sh+sh_i; if (!s->k) { s->k = k; s->x = (u16)sx << 8; s->y = (u16)sy << 8; s->vx = mul6(SX(ang), v); s->vy = mul6(SY(ang), v); s->t = 240; return; } }
  full = 1;
}
/* the shots round a point turn into gold; r 255: every one there is */
void gold(u8 x, u8 y, u8 r) BANKED {
  u8 i; shot *s = sh;
  for (i = NS; i; i--, s++) { if (!s->k || (s->k & 4)) continue; if (r != 255 && !(NEAR(SXH(s), x, r) && NEAR(SYH(s), y, r))) continue; s->k = SH_GOLD; s->t = 140; s->vx /= 4; s->vy /= 4; gold_n = 142; }
}
FN void gold_step(void) {
  u8 i = tick & 7, a, b, c, d; shot *s = sh+i; soldier *q = pl+lead;
  gold_n--; for (; i < NS; i += 8, s += 8) if ((s->k & 4) && s->t < 128) {
    if (co) { q = pl+(i & 1); if (q->act >= A_DOWN) q = pl+lead; } a = SXH(s); b = SYH(s); c = PXH(q); d = PYH(q)-13;
    if (NEAR(a, c, 12) && NEAR(b, d, 12)) { s->k = 0; gain(3); points(1); if (!(tick & 8)) sfx(S_GOLD); continue; }
    a = SCRX(a)+40; c = SCRX(c)+40; b += 40-camy; d += 40-camy;
    if (c > a) { c -= a; s->vx = c > 55 ? 110 : c << 1; } else { c = a-c; s->vx = c > 55 ? -110 : -(i8)(c << 1); }
    if (d > b) { d -= b; s->vy = d > 55 ? 110 : d << 1; } else { d = b-d; s->vy = d > 55 ? -110 : -(i8)(d << 1); }
  }
}
void shots_step(void) BANKED {
  u8 i, j, a, b, k; shot *s; soldier *q = pl;
  for (i = 0; i != 2; i++, q++) { box[i << 1] = PXH(q); box[(i << 1)+1] = q->act <= A_CUT && !q->inv ? chest(q) : (u8)(camy+190); if (q->act == A_OUT) box[i << 1] = camx+200; }
  if (near_t) near_t--; if (gold_n) gold_step(); full = 0;
  for (i = tick & 3, s = sh+i; i < NS; i += 4, s += 4) if ((s->k & 7) == SH_FALL && s->vy < 90) s->vy += 6;      /* the heavy ones come down */
  shots_fly();
  for (i = 0; i != sh_ev; i++) {
    a = shl[i]; s = (shot *)(((u16)(a & 1 ? 0xC5 : 0xC4) << 8) | (a & 0xF8)); k = s->k; a = SXH(s); b = SYH(s); s->k = k & 15;
    if (k & 0x80) { s->k = 0; if (!((u8)(u16)s & 8)) fx_new(X_SPARK, a, b, 5, 1); }
    else if (k & 0x60) { j = k & 0x40 ? 0 : 1; s->k = 0; soldier_hurt(j, 1, s->vx < 0); }
    else { near_t = 60; if (grazes < 255) grazes++; if (combo_t) combo_t = combo_t > 130 ? 160 : combo_t+30; gain(5); points(1); fx_new(X_SPARK, a, b, 4, 0); sfx(S_GRAZE); }      /* it came near for the first time: that keeps the chain alive */
  }
}

/* ---------------------------------------------------------------- skyfire: a gunship up there goes from alien to alien with its cannon */
void strike(u8 x, u8 y) BANKED { charge = 0; sky_t = 140; if (SCRX(x) < 16 || SCRX(x) > 230) x = camx+16; else if (SCRX(x) > 144) x = camx+144; sky_x = x; sky_y = y; sky_i = 255; gold(0, 0, 255); flash(2, 10); quake(14); sfx(S_SKY); say(Y_SKYFIRE, 80); }
FN void sky_step(void) {
  u8 i, d, b;
  sky_t--; if (sky_t > 126) return;                          /* it takes a moment to come down */
  if (sky_i == 255 || !er[sky_i] || !(sky_t & 31)) for (sky_i = 255, b = 255, i = 0; i != NE; i++) if (er[i] && !(en[i].flags & F_GHOST)) { d = dist8(sky_x, sky_y, ex[i], ey[i]); if (d < b) { b = d; sky_i = i; } }
  if (sky_i != 255) { d = ex[sky_i]-sky_x; if (d < 128 && d > 3) sky_x += 3; else if (d > 127 && d < 253) sky_x -= 3; d = ey[sky_i]-sky_y; if (d < 128 && d > 2) sky_y += 2; else if (d > 127 && d < 254) sky_y -= 2; }
  if (sky_t < 12) return;
  switch (sky_t & 7) { case 4: gold(sky_x, sky_y, 44); break; case 7: sfx(S_BEAM); quake(3); fx_new(X_SPARK, sky_x+(vrnd() & 31)-16, sky_y+(vrnd() & 15)-8, 8, 0); }
  if ((i = sky_t & 3) < 3) for (i <<= 2, b = i+4; i != b; i++) if (er[i] && NEAR(ex[i], sky_x, er[i]+18) && (NEAR(ey[i], sky_y, eh[i]+18) || SCRY(ey[i]) < SCRY(sky_y))) alien_hit(i, 8, SCRX(ex[i]) > SCRX(sky_x) ? 48 : 16, H_BLAST | H_ALL);
}

/* ---------------------------------------------------------------- storms: two layers of volleys, each turning in its own way */
typedef struct { u8 every, n, arc; i8 spin, curl; u8 v, how; } layer_t;      /* steps between volleys, shots in one and how wide they lie (64: all round), what the angle gains, and what that gains; speed; L_ */
#define L_BLUE 1
#define L_AIM 2                                             /* the angle is measured from the prey */
#define L_SWAY 4                                            /* turns back every 16 volleys */
#define L_STEP 8                                            /* volleys at four speeds: they overtake each other */
#define L_ORB 16                                            /* the place it comes from goes round */
#define L_TOP 32                                            /* a row from the top with a hole that wanders */
#define L_HOLE 64                                           /* a ring with a hole near the prey */
#define L_FALL 128                                          /* heavy: they come down in curves */
static const layer_t sl[NSTORM][2] = {
  { { 46, 5, 18, 0, 0, 22, L_AIM }, { 0 } }, { { 14, 3, 64, 4, 0, 20, 0 }, { 60, 3, 10, 0, 0, 30, L_BLUE | L_AIM } },           /* Gatekeeper: fans, then a wheel */
  { { 10, 2, 14, 3, 0, 30, L_AIM | L_SWAY }, { 0 } }, { { 12, 2, 16, 3, 0, 30, L_AIM | L_SWAY }, { 44, 9, 64, 3, 0, 18, L_BLUE } },      /* Bulwark: streams that sweep */
  { { 32, 10, 64, 3, 0, 19, 0 }, { 0 } }, { { 38, 9, 64, 3, 0, 18, 0 }, { 30, 3, 16, 0, 0, 30, L_BLUE | L_AIM } },               /* Broodmother: rings */
  { { 34, 6, 0, 1, 0, 18, L_TOP }, { 0 } }, { { 40, 6, 0, 2, 0, 18, L_TOP }, { 34, 3, 10, 0, 0, 24, L_BLUE | L_AIM } },          /* Railworm: rows with a hole */
  { { 15, 5, 64, 5, 0, 16, L_STEP }, { 0 } }, { { 19, 5, 64, 5, 0, 16, L_STEP }, { 28, 3, 20, 0, 0, 28, L_BLUE | L_AIM } },      /* Pale Brute: four speeds */
  { { 34, 13, 64, 0, 0, 20, L_HOLE }, { 0 } }, { { 38, 12, 64, 0, 0, 20, L_HOLE }, { 24, 2, 8, 0, 0, 30, L_BLUE | L_AIM } },    /* the Choir: rings with a way through */
  { { 13, 4, 64, 2, 1, 19, L_SWAY }, { 44, 7, 64, 4, 0, 22, L_BLUE } }, { { 16, 3, 64, 3, 1, 19, L_SWAY | L_ORB }, { 16, 3, 64, -4, 0, 22, L_BLUE | L_STEP } },   /* the Queen: all of it */
  /* the captains, one for each stage */
  { { 17, 3, 64, 5, 0, 20, 0 }, { 0 } }, { { 9, 2, 20, 3, 0, 30, L_AIM | L_SWAY }, { 0 } }, { { 30, 9, 64, 3, 0, 18, 0 }, { 0 } }, { { 26, 8, 64, 3, 0, 20, L_BLUE }, { 0 } }, { { 17, 4, 64, 5, 0, 16, L_STEP }, { 0 } }, { { 15, 4, 64, 1, 1, 18, L_SWAY }, { 0 } }, { { 30, 11, 64, 0, 0, 20, L_HOLE }, { 0 } },
};
void storm_begin(u8 n, u16 t) BANKED { sto.on = n+1; sto.left = t; memset(sto.l, 0, sizeof sto.l); sto.l[0].a = rnd() & 63; sto.l[1].a = rnd() & 63; sto.l[1].c = 20; }
void storm_run(u8 x, u8 y) BANKED {
  const layer_t *q = sl[sto.on-1]; u8 i, j, n, a, v, k, ox, oy, h; u16 p, d; soldier *m = pl+lead;
  if (sto.left) sto.left--;
  for (j = 0; j != 2; j++, q++) {
    if (!q->every) continue; if (sto.l[j].c) { sto.l[j].c--; continue; }
    v = q->every; if (!hard) v += v >> 1; sto.l[j].c = v-1; if (sto.left && sto.left < 40) continue;      /* it dies down before it ends */
    k = q->how & L_BLUE ? SH_BLUE : q->how & L_FALL ? SH_FALL : SH_DROP; a = sto.l[j].a; h = sto.l[j].n++; v = q->v; if (q->how & L_STEP) v += (h & 3) << 2; ox = x; oy = y;
    if (q->how & L_TOP) { n = (h*3+(a & 7)) & 7; for (i = 0, ox = camx+(h & 1 ? 8 : 18); i != 8; i++, ox += 20) if (i != n && i != n+1) shoot(k, ox, camy+2, 0, v); sfx(S_SPIT); continue; }
    if (q->how & L_ORB) { i = h << 2; ox += SX(i) >> 1; oy += (SY(i) >> 2)+6; }
    if (q->how & (L_AIM | L_HOLE)) { i = ang_to(ox, oy, PXH(m), PYH(m)-13); a += i; }
    n = q->n;
    if (q->how & L_HOLE) { a = i+(h & 1 ? 5 : -5)+4; d = (u16)56*256/(n-1); p = (u16)a << 8; }
    else if (q->arc == 64) { d = 16384/n; p = (u16)a << 8; }
    else { d = n > 1 ? ((u16)q->arc << 8)/(n-1) : 0; p = (u16)(u8)(a-(q->arc >> 1)) << 8; }
    while (n) { shoot(k, ox, oy, p >> 8, v); p += d; n--; }
    if (!(h & 3) || q->every > 20) sfx(q->every > 20 ? S_BALL : S_SPIT);
    i = sto.l[j].s; if ((q->how & L_SWAY) && (h & 16)) sto.l[j].a = (sto.l[j].a-q->spin-i) & 63; else sto.l[j].a = (sto.l[j].a+q->spin+i) & 63; if (q->curl && !(h & 1)) sto.l[j].s = (i+q->curl) & 7;
  }
}

/* ---------------------------------------------------------------- a captain guards the way: he takes more than the others, and has a storm of his own */
void captain_new(u8 i) BANKED { alien *a = en+i; capt = i; capt_t = 150; a->hp += a->hp >> (hard ? 0 : 1); if (a->hp > 400) a->hp = 400; say(Y_CAPTAIN, 120); sfx(S_HUGE); quake(10); }
void captain_dead(u8 x, u8 y) BANKED { capt = 255; sto.on = 0; gold(0, 0, 255); slow_t = 50; flash(1, 8); quake(16); sfx(S_BIGBOOM); fx_new(X_BOOM, x, y, 0, 0); item_new(I_CORES, x-10, y, 0); item_new(I_MED, x+10, y, 0); points(200); }
FN void captain_step(void) {
  u8 i = capt; alien *a = en+i; if (!er[i] || a->stun) return;
  capt_t++; if (capt_t == 226) { fx_new(X_RING, ex[i], ey[i], 14, 0); sfx(S_WARN); } if (!capt_t) storm_begin(14+stage, 0); if (capt_t < 120 && sto.on) storm_run(ex[i], ey[i]);
}
void storm_step(void) BANKED { if (sky_t) sky_step(); if (capt != 255) captain_step(); }
void storm_clear(void) BANKED { sto.on = sky_t = gold_n = near_t = full = 0; capt = 255; sh_i = 0; memset(sh, 0, sizeof(shot)*NS); }
