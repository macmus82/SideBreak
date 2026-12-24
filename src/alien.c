#pragma bank 6
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* What the aliens do, and what is done to them; what lies about. */
u8 en_n, apal[3], it_n; item it[NP]; u16 cores, owned, kills; u32 score; u8 marks[N_WPN], logs, diff, hard;
extern u8 leech;
static alien __at(0xC440) E; static u8 ei, x, y, s, px, py, pd, right, died; static soldier *prey;         /* the alien being moved, where it is (s: on the screen), and its prey */
#define e (&E)
typedef struct { u8 hp, r, h, sp, flags, dmg, pal, pt; } kind_t;
static const kind_t kd[N_KINDS] = {                          /* health, half width, half height, speed, flags, bite, colours, tens of points */
  /* mite     */ { 6, 7, 6, 14, 0, 1, AP_RUST, 2 },          /* hound    */ { 18, 10, 7, 24, 0, 1, AP_VIOLET, 5 },
  /* spitter  */ { 18, 8, 7, 8, 0, 1, AP_MOSS, 6 },          /* ram      */ { 110, 13, 12, 10, F_PLATE | F_HEAVY, 2, AP_BONE, 20 },
  /* snapper  */ { 34, 9, 7, 12, F_PLATE, 1, AP_PINK, 8 },   /* eel      */ { 20, 7, 7, 0, F_FLY, 1, AP_ICE, 8 },
  /* wasp     */ { 9, 7, 6, 20, F_FLY, 1, AP_EMBER, 4 },     /* leaper   */ { 22, 10, 7, 10, 0, 1, AP_PINK, 6 },
  /* husk     */ { 26, 7, 13, 7, 0, 1, AP_BONE, 5 },         /* stalker  */ { 26, 9, 7, 22, 0, 1, AP_ICE, 8 },
  /* bloomer  */ { 60, 11, 12, 0, F_HEAVY | F_FIX, 1, AP_PINK, 12 }, /* puffer */ { 12, 7, 7, 6, F_FLY, 1, AP_MOSS, 5 },
  /* slag     */ { 34, 7, 6, 9, 0, 1, AP_EMBER, 7 },         /* borer    */ { 40, 7, 13, 0, F_FLY, 1, AP_RUST, 9 },
  /* guard    */ { 24, 7, 13, 17, 0, 0, AP_STEEL, 7 },       /* shielder */ { 40, 8, 13, 9, F_PLATE, 1, AP_STEEL, 10 },
  /* drone    */ { 18, 8, 6, 14, F_FLY | F_MACH, 0, AP_STEEL, 7 }, /* priest */ { 50, 7, 13, 9, F_FLY, 1, AP_VIOLET, 14 },
  /* brute    */ { 180, 14, 13, 9, F_HEAVY, 2, AP_RUST, 30 }, /* sapper  */ { 10, 7, 7, 25, 0, 0, AP_EMBER, 5 },
  /* nest     */ { 80, 11, 11, 0, F_HEAVY | F_FIX, 0, AP_VIOLET, 15 }, /* turret */ { 44, 8, 7, 0, F_HEAVY | F_FIX | F_MACH, 0, AP_STEEL, 10 },
  /* capsule  */ { 5, 8, 6, 18, F_FLY | F_MACH, 0, AP_EMBER, 10 }, /* eyebud */ { 26, 6, 8, 0, F_FLY | F_FIX, 0, AP_VIOLET, 8 } };
#define TX(c) (((u8 *)&(c)->x)[1])
#define TY(c) (((u8 *)&(c)->y)[1])

/* ---------------------------------------------------------------- things to pick up */
u8 item_new(u8 k, u8 ax, u8 ay, u8 a) BANKED {
  u8 i, c = 255; item *q = it; for (i = 0; i != NP && q->k; i++) q++;
  if (i == NP) { if (k < I_HEART) return 255; for (q = it, i = 0; i != NP && q->k > I_CORE; i++) q++; if (i == NP) return 255; it_n--; }
  if (k == I_GUN) { c = cell_get(2); if (c == 255) { k = I_CORES; } else vq(ART(BADGES)+((u16)a << 6), 0x8001+((u16)c << 5), 4); }
  q->k = k; q->x = ax; q->y = ay; q->t = k == I_LOG || k == I_HEART ? 0 : 255; q->a = a; q->vy = 224; q->cell = c; it_n++; return i;
}
FN void item_off(item *q) { if (q->cell != 255) cell_free(q->cell, 2); q->k = 0; it_n--; }
void items_step(void) BANKED {
  u8 i, j; item *q = it; soldier *m; if (!it_n) return;
  for (i = 0; i != NP; i++, q++) {
    if (!q->k) continue; if (SCRX(q->x) > 186 && SCRX(q->x) < 246) { item_off(q); continue; }
    if (q->t > 1 && !(tick & 1)) { if (!--q->t || q->t == 1) { item_off(q); continue; } }
    { i8 v = (i8)q->vy; if (v < 48) v += 3; q->vy = (u8)v; if (v > 0) { u8 y1 = q->y+(v >> 4)+((v & 15) > (tick & 15)); if (cell(q->x, y1) & (C_WALL | C_LEDGE) && (u8)(y1-q->y) >= (y1 & 7)) { y1 &= 0xF8; q->vy = 0; } q->y = y1; } else q->y += v >> 4; }
    if (q->y > 150 && q->y < 200 && !up_) { item_off(q); continue; }
    for (j = 0, m = pl; j != 2; j++, m++) {
      if (m->act >= A_TAG || !NEAR(q->x, PXH(m), 11) || !NEAR((u8)(q->y-7), (u8)(PYH(m)-11), 17)) continue;
      switch (q->k) {
        case I_MED: if (m->hp < m->hpmax) m->hp++; else points(50); sfx(S_PICK); say(Y_PATCHED, 60); break;
        case I_CORE: cores++; points(10); sfx(S_CORE); break;
        case I_CORES: cores += 5; points(30); sfx(S_CORE2); say(Y_CORES, 80); break;
        case I_HEART: if (m->hpmax < 8) m->hpmax++; m->hp = m->hpmax; sfx(S_CORE2); say(Y_STRONGER, 100); break;
        case I_LOG: logs |= 1 << q->a; s_logs = 1; points(100); sfx(S_EVID); say(Y_LOG, 120); break;
        case I_GUN: if (m->wpn == q->a) { if (m->mk < 2) m->mk++; else { charge = CH_FULL; } } else { m->wpn = q->a; m->mk = marks[q->a]; } m->jam = m->heat = m->cool = 0; owned |= (u16)1 << q->a; points(20); sfx(S_WEAPON); say(Y_G0+q->a, 100); break;
      }
      hud_new = 1; item_off(q); break;
    }
  }
}

/* ---------------------------------------------------------------- coming and going */
u8 alien_new(u8 kind, u8 ax, u8 ay, u8 arg) BANKED {
  u8 i, c, n; const kind_t *q = kd+kind-1; alien *a = en;
  for (i = 0; i != NE && a->kind; i++) a++; if (i == NE) return 255;
  n = kg[(u16)kind*8+5]; c = cell_get(n); if (c == 255) return 255;
  memset(a, 0, sizeof(alien)); a->kind = kind; a->x = (u16)ax << 8; a->y = (u16)ay << 8; a->hp = q->hp; if (hard) a->hp += a->hp >> 2; if (co) a->hp += a->hp >> 1; if (gmode == 1) a->hp += (a->hp*depth) >> 3;
  a->cell = c; a->sz = n; a->pal = apal[0] == q->pal ? 5 : apal[1] == q->pal ? 6 : apal[2] == q->pal ? 7 : 5+kind%3; a->r = q->r; a->h = q->h; a->flags = q->flags; a->shown = 255; a->tile = c << 1; a->st = 250; a->b = rnd(); a->c = ay; a->dir = 1; a->d = arg;
  if (kind == K_EEL || kind == K_BORER || kind == K_STALKER) a->flags |= F_HID; er[i] = 0; ex[i] = ax; ey[i] = ay-q->h; eh[i] = q->h; en_n++; return i;
}
void alien_gone(u8 i) BANKED { alien *a = en+i; if (i == ei) died = 1; if (a->kind != K_PART) cell_free(a->cell, a->sz); a->kind = 0; a->at = 0; er[i] = 0; en_n--; if (i == capt) { capt = 255; sto.on = 0; } }
void aliens_clear(void) BANKED { u8 i; memset(en, 0, sizeof(alien)*NE); memset(er, 0, 16); memset(cells, 0, 40); for (i = 0; i != NP; i++) it[i].k = 0; en_n = it_n = 0; storm_clear(); boom_reset(); memset(bu, 0, sizeof(bullet)*NB); }
static u8 bqx[6], bqy[6], bqk[6], bqn, bqt;                 /* bursts waiting their turn: one kills the next, never all in one frame */
FN void later(u8 bx, u8 by, u8 k) { if (bqn < 6) { bqx[bqn] = bx; bqy[bqn] = by; bqk[bqn] = k; bqn++; } }
FN void die(u8 i, u8 ang) {
  alien *a = en+i; u8 bx = ex[i], by = ey[i], n, k = a->kind, r, big = a->sz > 4;
  if (a->flags & F_MACH) { fx_new(X_BOOM, bx, by, 0, 0); sfx(S_BOOM); }
  else { fx_new(X_GORE, bx, by, 13, a->pal); fx_new(X_GORE, bx+(SX(ang) >> 3), by-4, 9, a->pal); if (big) { fx_new(X_GORE, bx-9, by+5, 14, a->pal); fx_new(X_GORE, bx+9, by-5, 16, a->pal); quake(5); } sfx(big ? S_BIGGORE : S_GORE); }
  if (a->cold > 90) { bullet *b = bu; sfx(S_SHATTER); for (n = 0, r = 0; n != NB && r < 6; n++, b++) if (!b->k) { b->k = B_SHARD; b->x = (u16)bx << 8; b->y = (u16)by << 8; b->vx = SX(r*11+5); b->vy = SY(r*11+5); b->t = 14; b->dmg = 14; b->own = lead; b->hits = 1; b->last = i; b->a = r*11+5; b->tile = T_SHARD; b->at = 4; b->ev = 0; r++; } }
  if (combo < 99) combo++; if (combo > top_combo) top_combo = combo; if (!(combo % 10)) { item_new(I_CORE, bx, by, 0); gain(20); } combo_t = 160; gain(4); gold(bx, by, 30); kills++; hud_new = 1; points(kd[k-1].pt);
  if (boon[BN_LEECH] && ++leech >= 44-(boon[BN_LEECH] << 3)) { soldier *m = pl+lead; leech = 0; if (m->hp && m->hp < m->hpmax) { m->hp++; sfx(S_PICK); fx_new(X_RING, PXH(m), PYH(m)-12, 12, 0); } }
  r = a->d; n = i == capt; alien_gone(i); if (n) { captain_dead(bx, by); return; }
  switch (k) {
    case K_SAPPER: later(bx, by, 0); return; case K_PUFFER: later(bx, by, 1); break; case K_HUSK: if (rnd() < 60) alien_new(K_MITE, bx, by+13, 0); break;
    case K_CAPSULE: if (r == 8) item_new(I_HEART, bx, by, 0); else if (r == 9) item_new(I_CORES, bx, by, 0); else item_new(I_GUN, bx, by, r); return;
  }
  r = rnd(); n = boon[BN_FIND]; if (big) { n += 4; } if (r < 9+n*8) item_new(I_MED, bx, by, 0); else if (r < 52+n*26) item_new(I_CORE, bx, by, 0);
}
void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED {
  alien *a = en+i; u16 d; if (!a->kind || (a->flags & F_GHOST)) return;
  if (a->kind == K_PART) { boss_hit(i, dmg, how); return; }
  if ((a->flags & F_PLATE) && !(how & H_ALL) && ang && ang != 32 && (ang < 32) == !a->dir && a->cold < 91) { if (!(tick & 3)) { sfx(S_CLINK); fx_new(X_SPARK, ex[i]+(a->dir ? -a->r : a->r), ey[i]+(vrnd() & 7)-4, 5, 0); } return; }
  d = dmg; if (a->cold > 90) { d += dmg >> 1; if ((how & (H_BLAST | H_HAND)) && !(a->flags & F_HEAVY) && i != capt) d = 999; }
  if (how & H_FIRE) a->burn = 90; if ((how & H_ZAP) && !(a->flags & F_HEAVY)) a->stun = 8; if (how & H_COLD) { if (a->cold < 200) a->cold += a->flags & F_HEAVY ? 7 : 16; if (a->cold > 90 && a->cold < 130) { a->cold = i == capt ? 130 : 220; sfx(S_FREEZE); } }
  if ((how & H_PUSH) && !(a->flags & (F_HEAVY | F_FIX)) && i != capt) { u16 nx = a->x+(SX(ang) << 3); if (!(cell(nx >> 8, TY(a)-6) & C_WALL)) a->x = nx; }
  a->hp -= d; a->flash = 3; if (a->hp <= 0) die(i, ang); else if (!(tick & 3)) sfx(S_HIT);
}

/* ---------------------------------------------------------------- legs and wings */
FN void go(u8 v) { e->vx = e->dir ? -(i8)v : (i8)v; }
FN void face(void) { e->dir = !right; }
FN void move_(void) {
  u8 q, y1, c; u16 n;
  e->wall = 0;
  if (e->vx) {
    n = e->x+((i16)e->vx << 4); q = n >> 8;
    if (!(e->flags & F_FLY)) { u8 a = e->vx < 0 ? q-e->r+2 : q+e->r-2; if (cell(a, y-9) & C_WALL) e->wall = 1; else if (cell(a, y-1) & C_WALL) { if (e->gnd) { y -= 8; TY(e) = (y+7) & 0xF8; y = TY(e); } else e->wall = 1; } }
    if (!e->wall) e->x = n;
  }
  if (e->flags & F_FLY) { e->y += (i16)e->vy << 4; return; }
  if (e->flags & F_FIX) return;
  if (e->vy < 64) e->vy += 3;
  n = e->y+((i16)e->vy << 4); y1 = n >> 8;
  if (e->vy >= 0) { c = cell(TX(e), y1); if ((c & C_WALL) || ((c & C_LEDGE) && (u8)(y1-y) >= (y1 & 7))) { e->y = (u16)(y1 & 0xF8) << 8; e->gnd = 1; e->vy = 0; return; } }
  e->y = n; e->gnd = 0;
}
FN void hop(u8 v) { if (e->gnd) { e->vy = -(i8)v; e->gnd = 0; } }
FN u8 edge(void) { u8 a = e->dir ? x-e->r-3 : x+e->r+3; return e->gnd && !((cell(a, y+3) | cell(a, y+11) | cell(a, y+19)) & (C_WALL | C_LEDGE)); }
FN void aimed(u8 k, u8 ox, u8 oy, u8 v, i8 off) { shoot(k, ox, oy, ang_to(ox, oy, px, py)+off, v); }
extern u8 sh_i;
FN void lob(u8 ox, u8 oy, u8 tx, u8 T) {                     /* thrown so that it comes down at tx after T steps */
  i16 a = (i16)(u8)(SCRX(tx)+40)-(i16)(u8)(SCRX(ox)+40), b = (i16)(u8)(py-camy+40)-(i16)(u8)(oy-camy+40); shot *q;
  shoot(SH_FALL, ox, oy, 0, 0); q = sh+sh_i; if (q->k != SH_FALL) return; a = (a << 4)/T; b = (b << 4)/T-(i16)(T-(T >> 2)); if (a > 100) a = 100; if (a < -100) a = -100; if (b < -110) b = -110; q->vx = (i8)a; q->vy = (i8)b;
}
#define W_WIND 60
#define W_HIT 61
#define W_HIT2 62
#define W_HURT 63
static u8 look;                                              /* which picture: W_, or the step */
FN void think(void) {
  u8 k = e->kind, sp = kd[k-1].sp, t, i, a; const u8 *g = kg+(u16)k*8;
  if (e->t) e->t--; t = e->t; look = 255; if (e->st == 250) { if (ei == capt || (k != K_EEL && k != K_BORER)) face(); if (up_ ? SCRY(y) < 132 : s < 158 || s > 200) { e->st = 0; e->t = 20+(e->b & 31); } }
  switch (k) {
    case K_MITE: if (!((tick+e->b) & 31)) face(); go(sp+(e->b & 3)); if (e->wall || edge() || (pd < 34 && !((tick+e->b) & 63))) hop(42); break;
    case K_HOUND:
      if (e->st == 1) { e->vx = 0; look = W_WIND; if (!t) { e->st = 2; hop(44); go(46); e->t = 14; sfx(S_POUNCE); } }
      else if (e->st == 2) { look = W_HIT; if (e->gnd && !t) { e->st = 0; e->t = 50; } }
      else { if (!((tick+e->b) & 31) && pd > 24) face(); go(sp); if (e->wall || edge()) hop(48); if (!t && pd < 54 && pd > 18 && e->gnd && (right == !e->dir) && s < 156) { e->st = 1; e->t = 13; } } break;
    case K_SPITTER:
      if (e->st == 1) { e->vx = 0; look = t > 6 ? W_WIND : W_HIT; if (t == 6) { lob(x, y-14, px, 44); if (stage > 2 || hard) lob(x, y-14, px+(right ? -26 : 26), 36); sfx(S_SPIT); } if (!t) { e->st = 0; e->t = 70+(rnd() & 31); } }
      else { face(); if (pd > 74 && !edge()) go(sp); else e->vx = 0; if (!t && s < 156) { e->st = 1; e->t = 26; } } break;
    case K_RAM:
      if (e->st == 1) { e->vx = 0; look = W_WIND; if (!t) { e->st = 2; e->t = 70; sfx(S_ROAR); } }
      else if (e->st == 2) { look = tick & 4 ? W_HIT : W_HIT2; go(50); if (!(tick & 7)) fx_new(X_DUST, x, y-3, 8, 0); if (e->wall) { quake(10); sfx(S_STOMP); t = 0; } else if (edge()) t = 0; if (!t) { e->st = 3; e->t = 54; e->vx = 0; e->flags &= ~F_PLATE; } }
      else if (e->st == 3) { look = W_HURT; e->vx = 0; if (!t) { e->st = 0; e->t = 40; e->flags |= F_PLATE; } }
      else { face(); go(edge() ? 0 : sp); if (!t && pd < 116 && s < 150) { e->st = 1; e->t = 28; sfx(S_CHARGE); } } break;
    case K_SNAPPER:
      if (e->st == 1) { e->vx = 0; look = W_WIND; if (!t) { e->st = 2; e->t = 14; go(48); sfx(S_POUNCE); } }
      else if (e->st == 2) { look = W_HIT; if (!t || edge()) { e->st = 3; e->t = 40; e->vx = 0; e->flags &= ~F_PLATE; } }
      else if (e->st == 3) { look = W_HURT; if (!t) { e->st = 0; e->t = 20; e->flags |= F_PLATE; } }
      else { face(); go(edge() ? 0 : sp); if (e->wall) hop(44); if (!t && pd < 46) { e->st = 1; e->t = 15; } } break;
    case K_EEL:                                               /* in the water; c: how deep it lives */
      if (e->st < 2) { e->vy = 0; TY(e) = e->c; e->flags |= F_HID; if (!e->st) { if (!t && pd < 62 && s < 160) { e->st = 1; e->t = 24; } } else { if (!(tick & 3)) fx_new(X_BIT, x+(vrnd() & 7)-4, 110, 8, 0); if (!t) { e->st = 2; e->vy = -74; e->flags &= ~F_HID; e->a = 0; face(); sfx(S_POUNCE); } } }
      else { if (!(tick & 1)) e->vy += 5; look = e->vy < 0 ? W_HIT : W_HIT2; if (e->vy >= 0 && !e->a) { e->a = 1; aimed(SH_BLUE, x, y-10, 32, -4); aimed(SH_BLUE, x, y-10, 32, 4); sfx(S_SPIT); } if (e->vy > 0 && y > e->c) { e->st = 0; e->t = 50; } } break;
    case K_WASP:
      if (e->st == 1) { look = W_HIT; if (!t) { e->st = 2; e->t = 40; } }
      else { a = tick+e->b; e->vy = SY(a) >> 2; if (e->st == 2) { e->vy = -14; if (!t || y < camy+22) { e->st = 0; e->t = 60; } } if (!(a & 31) && pd > 30) face(); go(sp); if (!e->st && !t && pd < 56 && s < 150) { a = ang_to(x, y-6, px, py); e->vx = mul6(SX(a), 40); e->vy = mul6(SY(a), 40); e->dir = e->vx < 0; e->st = 1; e->t = 28; sfx(S_BUZZ); } } break;
    case K_LEAPER:
      if (e->gnd) { e->vx = 0; if (e->st == 2) { e->st = 0; e->t = 22+(rnd() & 15); } face(); if (t < 10) look = W_WIND; if (!t && s < 170) { a = pd > 66 ? 34 : (pd >> 1)+2; hop(y > py+20 ? 66 : 54); go(a); e->st = 2; sfx(S_POUNCE); } } else look = e->vy < 0 ? W_HIT : W_HIT2; break;
    case K_HUSK: if (!((tick+e->b) & 63)) face(); go(sp+(e->hp < 12 ? 6 : 0)); if (pd < 20) look = tick & 8 ? W_HIT : W_HIT2; if (e->wall) hop(46); break;
    case K_STALKER:
      if (e->st == 1) { e->vx = 0; look = W_WIND; e->flags &= ~F_HID; if (!t) { e->st = 2; hop(40); go(54); e->t = 16; sfx(S_POUNCE); } }
      else if (e->st == 2) { look = W_HIT; if (e->gnd && !t) { e->st = 3; e->t = 46; } }
      else if (e->st == 3) { e->vx = 0; if (!t) { e->st = 0; e->t = 40; e->flags |= F_HID; } }
      else { if (!((tick+e->b) & 15) && pd > 30) face(); go(sp); if (e->wall || edge()) hop(50); if (!t && pd < 50) { e->st = 1; e->t = 16; sfx(S_SHRIEK); } } break;
    case K_BLOOMER: face(); if (!t && s < 170) { if (e->st == 1) { for (i = 0; i != 5; i++) shoot(i & 1 ? SH_BLUE : SH_DROP, x, y-20, 16+(i << 3), 22); if (hard) aimed(SH_DROP, x, y-20, 30, 0); sfx(S_BALL); e->st = 2; e->t = 24; } else if (e->st == 2) { e->st = 0; e->t = 80; } else { e->st = 1; e->t = 26; } } if (e->st == 1) look = W_WIND; if (e->st == 2) look = W_HIT; break;
    case K_PUFFER: a = (tick >> 1)+e->b; face(); go(sp); e->vy = (SY(a) >> 3)+(SCRY(y) < SCRY(py) ? 3 : -3); if (pd < 26 && NEAR(y, py, 22)) { look = W_WIND; if (++e->a > 34) { die(ei, 0); return; } } break;
    case K_SLAG: if (!((tick+e->b) & 31)) face(); go(edge() ? 0 : sp); if (e->wall) hop(44); if (!t && s < 156) { e->t = 96; lob(x, y-10, px, 40); lob(x, y-10, x+(right ? 24 : -24), 30); sfx(S_LOB); } if (t > 84) look = W_HIT; break;
    case K_BORER:
      if (e->st == 250) e->st = 0;
      if (!e->st) { e->flags |= F_HID; if (s < 156 || s > 230) { face(); go(26); if (cell(e->dir ? x-6 : x+6, y+3) == 0) e->vx = 0; if (!(tick & 7)) fx_new(X_DUST, x, y-2, 6, 0); if (!t && pd < 26) { e->st = 1; e->t = 26; e->vx = 0; sfx(S_SPAWN); } } else e->vx = 0; }
      else if (e->st == 1) { if (!(tick & 3)) fx_new(X_BIT, x+(vrnd() & 15)-8, y-3, 8, 0); if (!t) { e->st = 2; e->t = 70; e->flags &= ~F_HID; face(); sfx(S_ROAR); } }
      else { look = t > 58 ? W_HIT : t < 8 ? W_WIND : 255; e->an += 9; if (t == 40) { for (i = 0; i != 3; i++) aimed(SH_DROP, x, y-20, 28, (i8)(i << 2)-4); sfx(S_SPIT); } if (!t) { e->st = 0; e->t = 60; } } break;
    case K_GUARD:
      if (e->st == 1) { e->vx = 0; look = W_WIND; face(); if (!t) { e->st = 2; e->t = 31; } }
      else if (e->st == 2) { look = t & 4 ? W_HIT : W_WIND; if (t == 30 || t == 20 || t == 10) { aimed(SH_DROP, e->dir ? x-13 : x+13, y-17, 36, 0); sfx(S_RIFLE); } if (!t) { e->st = 0; e->t = 60+(rnd() & 31); e->a = rnd() & 1; } }
      else { face(); if (pd < 44) e->dir ^= 1; if (pd > 92 || pd < 44) go(sp); else go(e->a ? sp >> 1 : 0); if (edge()) { if (pd > 60 && !(e->b & 3)) hop(56); else e->vx = 0; } if (e->wall) hop(56); if (!t && s < 150) { e->st = 1; e->t = 14; } if (!e->vx) face(); } break;
    case K_SHIELDER:
      if (e->st == 1) { e->vx = 0; look = t > 30 ? W_WIND : W_HIT; if (t == 24) { aimed(SH_BLUE, e->dir ? x-10 : x+10, y-17, 34, -3); aimed(SH_BLUE, e->dir ? x-10 : x+10, y-17, 34, 3); sfx(S_RIFLE); } if (!t) { e->st = 0; e->t = 90; e->flags |= F_PLATE; } }
      else { if (!((tick+e->b) & 31)) face(); go(edge() ? 0 : sp); if (e->wall) hop(52); if (!t && s < 150 && pd > 30) { e->st = 1; e->t = 44; e->flags &= ~F_PLATE; } } break;
    case K_DRONE: a = tick+e->b; e->vy = (SY(a) >> 3)+(SCRY(y) > 58 ? -6 : SCRY(y) < 34 ? 6 : 0); face(); if (pd > 60) go(sp); else if (pd < 34) go(sp), e->vx = -e->vx; else e->vx = 0; if (!t && s < 156) { e->t = 76; aimed(SH_DROP, x, y-2, 32, 0); if (hard || stage > 3) aimed(SH_DROP, x, y-2, 26, 0); sfx(S_RIFLE); } if (t > 66) look = W_HIT; break;
    case K_PRIEST:
      face(); e->vy = (SY(tick+e->b) >> 4)+(TY(e) > e->c ? -3 : 3); if (pd < 60) go(sp), e->vx = -e->vx; else if (pd > 100) go(sp); else e->vx = 0; if (s > 150 && s < 200) e->vx = -10;
      if (e->st == 1) { look = W_WIND; e->vx = 0; if (!t) { e->st = 2; e->t = 20; a = rnd(); for (i = 0; i != 9; i++) shoot(SH_BLUE, x, y-18, a+i*7, 20); for (i = 0; i != NE; i++) if (er[i] && i != ei && en[i].hp < 100) { en[i].hp += 12; fx_new(X_RING, ex[i], ey[i], 8, 0); } sfx(S_CHOIR); } } else if (e->st == 2) { look = W_HIT; if (!t) { e->st = 0; e->t = 90; } } else if (!t && s < 150) { e->st = 1; e->t = 30; } break;
    case K_BRUTE:
      if (e->st == 1) { e->vx = 0; look = W_WIND; if (!t) { if (pd < 74) { e->st = 2; hop(62); go((pd >> 1)+6); sfx(S_ROAR); } else { e->st = 4; e->t = 20; lob(x+(right ? 10 : -10), y-26, px, 48); lob(x+(right ? 10 : -10), y-26, px+20, 40); lob(x, y-26, px-20, 44); sfx(S_LOB); } } }
      else if (e->st == 2) { look = e->vy < 0 ? W_HIT : W_HIT2; if (e->gnd) { e->st = 3; e->t = 40; e->vx = 0; quake(12); sfx(S_STOMP); for (i = 0; i != 4; i++) shoot(SH_DROP, x+(i & 1 ? 12 : -12), y-5, i & 1 ? 48 : 16, i & 2 ? 34 : 22); fx_new(X_DUST, x-12, y-3, 12, 0); fx_new(X_DUST, x+12, y-3, 12, 0); } }
      else if (e->st > 2) { look = e->st == 4 ? W_HIT : W_HURT; if (!t) { e->st = 0; e->t = 50; } }
      else { face(); go(edge() ? 0 : sp); if (!t && s < 144) { e->st = 1; e->t = 30; } } break;
    case K_SAPPER: if (e->st == 1) { e->vx = 0; look = tick & 4 ? W_HIT : W_WIND; if (!t) { die(ei, 0); return; } } else { face(); go(sp); if (e->wall || edge()) hop(52); if (pd < 20 && NEAR(y, (u8)(py+14), 26)) { e->st = 1; e->t = 26; sfx(S_WARN2); } } break;
    case K_NEST: if (t == 12) look = W_WIND; if (!t && s < 170) { e->t = 110; if (en_n < 9) { i = alien_new(stage > 4 ? K_HOUND : K_MITE, x, y-8, 0); if (i != 255) { en[i].vy = -40; } sfx(S_SPAWN); } } if (t > 98) look = W_HIT; e->an += 5; break;
    case K_TURRET:
      a = ang_to(x, y-9, px, py); if (!(tick & 7) && !e->st) e->a = a > 56 || a < 8 ? a > 32 ? 0 : 5 : a > 44 ? 0 : a > 38 ? 1 : a > 32 ? 2 : a > 26 ? 3 : a > 19 ? 4 : 5;
      if (e->st == 1) { if (t == 24 || t == 14 || t == 4) { static const u8 ta[6] = { 48, 41, 35, 29, 22, 16 }; i = ta[e->a]; shoot(SH_DROP, x+(SX(i) >> 3)+(SX(i) >> 4), y-9+(SY(i) >> 3), i, 32); sfx(S_RIFLE); } if (!t) { e->st = 0; e->t = 74; } } else if (!t && s < 160) { e->st = 1; e->t = 30; }
      look = e->a+(e->st == 1 && (t & 7) > 3 ? 6 : 0); e->dir = 0; return;
    case K_CAPSULE: e->vx = -(i8)sp; e->dir = 1; e->vy = SY((tick << 1)+e->b) >> 2; break;
    case K_EYEBUD: face(); if (!t && s < 164) { e->t = 90; if (pd < 26) lob(x, y, px, 28); else aimed(SH_BLUE, x, y-3, 24, 0); sfx(S_SPIT); } if (t < 16) look = W_WIND; if (t > 78) look = W_HIT; e->an += 6; break;
  }
  if (e->vx) e->an += ABS(e->vx) >> 1;
  if (look == 255) { a = e->an >> 5; look = g[7] == 8 ? a : g[7] == 6 ? (a+a+a) >> 2 : a >> 1; }      /* eight, six or four steps */
  else { a = g[7]; look = look == W_WIND ? a : look == W_HIT ? a+1 : look == W_HIT2 ? a+2 : a+3; if (k == K_WASP || k == K_DRONE || k == K_CAPSULE || k == K_EYEBUD) if (look > 7) look = 7; }
}
FN void bite(void) { u8 i; soldier *m = pl; for (i = 0; i != 2; i++, m++) if (m->act < A_TAG && !m->inv && m->act != A_CUT && NEAR(PXH(m), x, e->r+3) && NEAR(chest(m), (u8)(y-e->h), e->h+7)) soldier_hurt(i, kd[e->kind-1].dmg > 1 && hard ? 2 : 1, SCRX(x+40) > SCRX(PXH(m)+40)); }

/* everything that happens between here and the end of the step to the alien ei goes past the copy: so nobody is one outside */
void aliens_step(void) BANKED {
  u8 i, f, a; alien *q = en;
  if (bqt) bqt--; else if (bqn) { bqn--; bqt = 4; if (bqk[bqn]) { a = rnd(); for (i = 0; i != 6+hard+hard; i++) shoot(SH_BLUE, bqx[bqn], bqy[bqn], a+i*(hard ? 8 : 11), 20); fx_new(X_RING, bqx[bqn], bqy[bqn], 12, 0); sfx(S_BALL); } else { u8 bx = bqx[bqn], by = bqy[bqn]; blast(bx, by, 24, 40); for (i = 0; i != 2; i++) if (NEAR(PXH(pl+i), bx, 24) && NEAR(chest(pl+i), by, 24) && pl[i].act < A_TAG) soldier_hurt(i, 1, SCRX(bx+40) > SCRX(PXH(pl+i)+40)); } }
  for (i = 0; i != NE; i++, q++) {
    if (!q->kind || q->kind == K_PART) continue;
    copy32(q, e); ei = i; died = 0; x = TX(e); y = TY(e); s = SCRX(x);
    if ((s > 206 && s < 226) || (!up_ && y > 156 && y < 190) || (up_ && SCRY(y) > 170 && SCRY(y) < 210)) { alien_gone(i); continue; }
    prey = pl+lead; if (co) { soldier *o = pl+(lead ^ 1); if (o->act < A_DOWN && dist8(x, y, PXH(o), PYH(o)) < dist8(x, y, PXH(prey), PYH(prey))) prey = o; }
    px = PXH(prey); py = chest(prey); { u8 u = SCRX(px)+48, v = s+48; right = u >= v; pd = right ? u-v : v-u; }
    if (e->flash) e->flash--; f = 0;
    if (e->burn) { e->burn--; if (!(e->burn & 7)) { q->burn = e->burn; alien_hit(i, 2, 0, H_ALL); if (died) continue; e->hp = q->hp; e->flash = q->flash; if (!(e->burn & 15)) fx_new(X_SMOKE, x, y-e->h, 8, 0); } }
    if (e->cold && (tick & 1)) e->cold--;
    if (e->cold > 90) { if (e->cold < 94) e->cold = 0; f = 1; if (!(e->flags & F_FLY)) { e->vx = 0; move_(); } }
    else if (e->stun) { e->stun--; f = 1; }
    else if (!e->cold || (tick & 1)) { think(); if (died) continue; if ((u8)(gst-G_HOLD) < 2 && s > 148 && !(e->flags & F_FIX) && e->kind != K_CAPSULE) { if (s < 206) { if (e->vx > -12) e->vx = -12; } else if (s > 226 && e->vx < 12) e->vx = 12; } move_(); if (kd[e->kind-1].dmg && !(e->flags & F_HID) && ((tick ^ i) & 1)) bite(); }
    else f = 1;
    x = TX(e); y = TY(e); s = SCRX(x); ex[i] = x; ey[i] = e->kind == K_EYEBUD ? y-8 : y-e->h; eh[i] = e->h; er[i] = (e->flags & F_GHOST) || ((e->flags & F_HID) && e->kind != K_STALKER) || (s > 166 && s < 250) ? 0 : e->r;
    if (f) look = e->shown;
    /* its picture */
    if (s < 176 || s > 232) {
      if (look != 255 && look != e->shown && vq_left > (u8)((e->sz << 1)+3)) { const u8 *g = kg+(u16)e->kind*8; vq(hive_art[e->kind-1].bank, (u16)hive_art[e->kind-1].p+((u16)look*g[6] << 5), 0x8001+((u16)e->cell << 5), e->sz << 1); e->shown = look; }
      if (e->shown == 255 || ((e->flags & F_HID) && (e->kind != K_STALKER || (tick & 7)))) a = 0; else { a = e->flash ? 3 : e->cold > 20 ? 4 : e->pal; if (i == capt && (tick & 16)) a = 3; a |= e->dir ? 0x28 : 8; }
    } else a = 0;
    e->at = a; copy32(e, q);
  }
  ei = 255;
}
