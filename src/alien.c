#pragma bank 6
#include "sb.h"
#include "snd.h"
#include "ui.h"
#include "alien.h"
/* What the aliens do, and what is done to them and to the soldiers on the other side (what those do: src/troop.c). */
u8 en_n, apal[3]; u16 kills; u32 score; u8 diff, hard;
extern u8 leech;
alien __at(0xC440) E; u8 ei, x, y, s, px, py, pd, right, died, look;
static u8 ch_[2];                                            /* how high the soldiers' chests are in this step */
typedef struct { u8 hp, r, h, sp, flags, dmg, pal, pt; } kind_t;
#define LT 5                                                 /* colours: those who run, those who shoot, the aliens; 3 is fire */
#define GN 6
#define AL 7
static const kind_t kd[N_KINDS] = {                          /* health (a rifle shot takes 8), half width, half height, speed, flags, bite, colours, tens of points */
  /* mite     */ { 4, 7, 6, 13, 0, 1, AL, 2 },               /* hound    */ { 8, 10, 7, 21, 0, 1, AL, 5 },
  /* spitter  */ { 12, 8, 7, 8, 0, 1, AL, 6 },               /* ram      */ { 80, 13, 12, 10, F_PLATE | F_HEAVY, 1, AL, 20 },
  /* snapper  */ { 20, 9, 7, 11, F_PLATE, 1, AL, 8 },        /* eel      */ { 8, 7, 7, 0, F_FLY, 1, AL, 8 },
  /* wasp     */ { 4, 7, 6, 17, F_FLY, 1, AL, 4 },           /* leaper   */ { 8, 10, 7, 10, 0, 1, AL, 6 },
  /* husk     */ { 12, 7, 13, 7, 0, 1, AL, 5 },              /* stalker  */ { 12, 9, 7, 19, 0, 1, AL, 8 },
  /* bloomer  */ { 40, 11, 12, 0, F_HEAVY | F_FIX, 1, AL, 12 }, /* puffer */ { 8, 7, 7, 6, F_FLY, 1, AL, 5 },
  /* slag     */ { 16, 7, 6, 9, 0, 1, AL, 7 },               /* borer    */ { 24, 7, 13, 0, F_FLY, 1, AL, 9 },
  /* guard    */ { 8, 7, 13, 17, 0, 0, GN, 6 },              /* shielder */ { 16, 8, 13, 9, F_PLATE, 1, GN, 10 },
  /* drone    */ { 10, 8, 6, 13, F_FLY | F_MACH, 0, GN, 7 }, /* priest   */ { 40, 7, 13, 9, F_FLY, 1, AL, 14 },
  /* brute    */ { 110, 14, 13, 9, F_HEAVY, 1, AL, 30 },     /* sapper   */ { 8, 7, 7, 22, 0, 0, AL, 5 },
  /* nest     */ { 50, 11, 11, 0, F_HEAVY | F_FIX, 0, AL, 15 }, /* turret */ { 40, 8, 7, 0, F_HEAVY | F_FIX | F_MACH, 0, GN, 10 },
  /* capsule  */ { 4, 8, 7, 17, F_FLY | F_MACH, 0, 3, 10 },  /* eyebud   */ { 12, 6, 8, 0, F_FLY | F_FIX, 0, AL, 8 },
  /* runner   */ { 4, 7, 13, 16, 0, 1, LT, 2 },              /* sniper   */ { 8, 8, 12, 0, 0, 0, GN, 8 },
  /* gren     */ { 8, 7, 13, 0, 0, 0, GN, 7 },               /* commando */ { 12, 8, 13, 19, 0, 1, LT, 9 },
  /* jet      */ { 16, 8, 13, 14, F_FLY, 0, LT, 10 },        /* heavy    */ { 100, 11, 14, 9, F_HEAVY, 1, GN, 25 } };
static const u8 dead_[N_KINDS+1] = { [K_GUARD] = 14, [K_SHIELDER] = 10, [K_RUNNER] = 9, [K_SNIPER] = 4, [K_GREN] = 4, [K_COMMANDO] = 17, [K_JET] = 8, [K_HEAVY] = 13 };      /* the soldiers, and the picture of each when he falls */
#define TX(c) (((u8 *)&(c)->x)[1])
#define TY(c) (((u8 *)&(c)->y)[1])

/* ---------------------------------------------------------------- coming and going */
static u8 born_[NE];                                         /* which picture was the last one when it came: what it gets of the video memory may still be on the screen as somebody else's */
u8 alien_new(u8 kind, u8 ax, u8 ay, u8 arg) BANKED {
  u8 i, c, n; const kind_t *q = kd+kind-1; alien *a = en;
  do { for (i = 0, a = en; i != NE && a->kind; i++) a++; if (i != NE) break; if (!lc_n || !gore_evict()) return 255; } while (1);
  n = kg[(u16)kind*8+5]; c = cell_get(n); if (c == 255) return 255;
  memset(a, 0, sizeof(alien)); a->kind = kind; a->x = (u16)ax << 8; a->y = (u16)ay << 8; a->hp = q->hp; if (hard) a->hp += a->hp >> 2; if (co && q->hp > 39) a->hp += a->hp >> 1; if (gmode == 1) a->hp += (a->hp*depth) >> 3;
  a->cell = c; a->sz = n; a->pal = q->pal; a->r = q->r; a->h = q->h; a->flags = q->flags; a->shown = 255; a->tile = c << 1; a->st = 250; a->b = rnd(); a->c = ay; a->dir = 1; a->d = arg;
  if (kind == K_EEL || kind == K_BORER || kind == K_STALKER) a->flags |= F_HID; er[i] = 0; ex[i] = ax; ey[i] = ay-q->h; eh[i] = q->h; born_[i] = rot; en_n++; return i;
}
void alien_gone(u8 i) BANKED { alien *a = en+i; if (i == ei) died = 1; if (a->kind != K_PART) cell_free(a->cell, a->sz); a->kind = 0; a->at = 0; er[i] = 0; en_n--; if (cs_[i] > 127) lc_n--; cs_[i] = 0; if (i == capt) { capt = 255; sto.on = 0; } }
void aliens_clear(void) BANKED { u8 i; memset(en, 0, sizeof(alien)*NE); memset(er, 0, 16); memset(cells, 0, 40); memset(cs_, 0, NE); lc_n = 0; for (i = 0; i != NP; i++) it[i].k = 0; en_n = it_n = 0; storm_clear(); boom_reset(); memset(bu, 0, sizeof(bullet)*NB); }
static u8 bqx[6], bqy[6], bqk[6], bqn, bqt;                 /* bursts waiting their turn: one kills the next, never all in one frame */
FN void later(u8 bx, u8 by, u8 k) { if (bqn < 6) { bqx[bqn] = bx; bqy[bqn] = by; bqk[bqn] = k; bqn++; } }
static u8 how_;                                              /* what the last hit was */
/* a soldier who has been hit is thrown back as hard as that weapon hits, falls, and is gone with a puff */
FN void corpse(u8 i, u8 ang) {
  static const u8 far_[8] = { 14, 9, 22, 20, 12, 13, 8, 15 }, high[8] = { 36, 26, 34, 32, 28, 30, 26, 36 };
  alien *a = en+i; u8 g = how_ & H_GUN, f = far_[g], h = high[g]; i8 v;
  if (how_ & H_BLAST) { f = 26; h = 52; } else if (g == HW_PELLET && NEAR(ex[i], PXH(pl+lead), 44)) { f = 40; h = 38; }
  v = mul6(SX(ang), f); if ((u8)(v+2) < 5) v = a->dir ? f >> 1 : -(f >> 1); if (a->flags & F_HEAVY) { v /= 2; h = 30; }
  a->st = CORPSE; a->t = h > 44 ? 32 : 24; a->flags = F_GHOST; a->vx = v; a->vy = -(i8)h; a->dir = v > 0; a->gnd = a->flash = a->stun = a->jolt = 0; er[i] = 0; if (i == ei) died = 1;
}
FN void die(u8 i, u8 ang) {
  alien *a = en+i; u8 bx = ex[i], by = ey[i], n, k = a->kind, r, big = a->sz > 6, st = 0;
  if (gore && !(a->flags & F_MACH)) st = gore_die(i, ang, how_);      /* what comes off */
  if (dead_[k]) { if (big) { fx_new(X_BOOM, bx, by, 0, 0); quake(6); sfx(S_BOOM); } else { if (!st) fx_new(X_SPARK, bx, by, 6, 0); sfx(S_GORE); } }
  else if (a->flags & F_MACH) { fx_new(X_BOOM, bx, by, 0, 0); sfx(S_BOOM); }
  else { fx_new(X_GORE, bx, by, 13, a->pal); fx_new(X_GORE, bx+(SX(ang) >> 3), by-4, 9, a->pal); if (big) { fx_new(X_GORE, bx-9, by+5, 14, a->pal); fx_new(X_GORE, bx+9, by-5, 16, a->pal); quake(5); } sfx(big ? S_BIGGORE : S_GORE); }
  if (combo < 99) combo++; if (combo > top_combo) top_combo = combo; if (!(combo % 10)) { item_new(I_CORE, bx, by, 0); gain(20); } combo_t = 160; gain(3); gold(bx, by, big ? 40 : 20); kills++; hud_new = 1; points(kd[k-1].pt);
  if (boon[BN_LEECH] && ++leech >= 44-(boon[BN_LEECH] << 3)) { soldier *m = pl+lead; leech = 0; if (m->hp && m->hp < m->hpmax) { m->hp++; sfx(S_PICK); fx_new(X_RING, PXH(m), PYH(m)-12, 12, 0); } }
  r = a->d; n = i == capt; if (dead_[k] && st != 255) { corpse(i, ang); if (st) { cs_[i] = st; if (st > 1 && !co) a->vx = a->vy = 0; } } else alien_gone(i); if (n) { captain_dead(bx, by); return; }
  switch (k) {
    case K_SAPPER: later(bx, by, 0); return; case K_PUFFER: later(bx, by, 1); break; case K_HUSK: if (rnd() < 40) alien_new(K_MITE, bx, by+13, 0); break;
    case K_CAPSULE: if (r == 8) item_new(I_HEART, bx, by, 0); else if (r == 9) item_new(I_CORES, bx, by, 0); else item_new(I_GUN, bx, by, r > 9 ? r-1 : r); return;      /* 10, 11, 12: rapid fire, barrier, one more life */
  }
  r = rnd(); n = boon[BN_FIND]+(hard ? 0 : 1); if (big) n += 4; if (r < 5+n*6) item_new(I_MED, bx, by, 0); else if (r < 34+n*20) item_new(I_CORE, bx, by, 0);
}
/* ---------------------------------------------------------------- what a hit does to a body that lives: it bends where the shot went in, and goes the way the shot goes.
   The small ones do nothing else until they have their feet again; the big ones are only shaken */
u8 zone_; static i8 jv_[NE]; static u8 jp_[NE];              /* the push that is still in it; how it is bent, see struck() in tools/troops.py */
FN void jolted(u8 i, u8 ang, u8 how) {
  static const u8 shove[8] = { 20, 12, 13, 20, 9, 9, 8, 30 };
  alien *a = en+i; u8 big = (a->flags & F_HEAVY) || i == capt, d = vrnd() & 15, back; i8 v = SX(ang), w;
  d += hit_y ? hit_y-ey[i]-7 : 249; zone_ = d < 128 ? d > 4 ? 2 : 1 : d < 253 ? 0 : 1; if (a->flags & F_MACH) return;
  back = v ? (v > 0) == !a->dir : 0;
  if (!(a->flags & F_FIX) && a->kind != K_SNIPER) { w = mul6(v, how & H_BLAST ? 40 : shove[how & H_GUN]); if (big) w /= 4; w += jv_[i]; jv_[i] = w > 52 ? 52 : w < -52 ? -52 : w; }
  if (big && a->jolt) return; a->jolt = 9; jp_[i] = back ? zone_ == 1 ? 2 : zone_ ? 0 : 1 : zone_ == 1 ? vrnd() & 1 ? 2 : 0 : zone_ ? 1 : 0;
}
FN u8 bent(void) { u8 k = e->kind, d = dead_[k]; return d ? d+1+P_STRUCK+jp_[ei] : kg[(u16)k*8+7]+3; }
void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 n, bx, by; if (!a->kind || (a->flags & F_GHOST)) return;
  if (a->kind == K_PART) { boss_hit(i, dmg, how); return; }
  if ((a->flags & F_PLATE) && !(how & H_ALL) && ang && ang != 32 && (ang < 32) == !a->dir) { if (!(tick & 3)) { sfx(S_CLINK); fx_new(X_SPARK, ex[i]+(a->dir ? -a->r : a->r), ey[i]+(vrnd() & 7)-4, 5, 0); } return; }
  jolted(i, ang, how);
  if ((how & H_PUSH) && !(a->flags & (F_HEAVY | F_FIX)) && i != capt) { u16 nx = a->x+(SX(ang) << 3); if (!(cell(nx >> 8, TY(a)-6) & C_WALL)) a->x = nx; }
  if (a->stun > STAGGER && (how & H_HAND)) { a->hp = 0; bx = ex[i]; by = ey[i]; how_ = how | H_BLAST; die(i, ang); how_ = 0; ripped(bx, by, 1); item_new(I_CORE, bx, by-4, 0); return; }
  a->hp -= dmg; a->flash = dead_[a->kind] ? 1 : 2; if (gore && dmg > 2 && !(a->flags & F_MACH)) gore_hit(i, ang); if (a->hp <= 0) { how_ = how; die(i, ang); how_ = 0; return; } if (!(tick & 3)) sfx(S_HIT);
  /* a big one that is nearly done for staggers, and whoever is quick finishes it by hand */
  if (a->hp < 90 && a->stun < STAGGER+1 && (n = kd[a->kind-1].hp) > 59) { n >>= 2; if (a->hp < n) { a->hp = n; a->stun = STAGGER+90; stag_t = 90; fx_new(X_SPARK, ex[i], ey[i]-eh[i], 8, 0); sfx(S_READY); } }
}

/* ---------------------------------------------------------------- legs and wings */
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
FN void aimed(u8 k, u8 ox, u8 oy, u8 v, i8 off) { shoot(k, ox, oy, ang_to(ox, oy, px, py)+off, v); }
#define W_WIND 60
#define W_HIT 61
#define W_HIT2 62
#define W_HURT 63
FN void think(void) {
  u8 k = e->kind, sp = kd[k-1].sp, t, i, a; const u8 *g = kg+(u16)k*8;
  if (e->t) e->t--; t = e->t; look = 255; if (e->st == 250) { if (k != K_RUNNER && k != K_CAPSULE && (ei == capt || (k != K_EEL && k != K_BORER))) face(); if (up_ ? SCRY(y) < 132 : s < 158 || s > 200) { e->st = 0; e->t = 20+(e->b & 31); } }
  if (dead_[k]) { troop_think(); return; }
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
    case K_HUSK: if (!((tick+e->b) & 63)) face(); go(sp+(e->hp < 5 ? 6 : 0)); if (pd < 20) look = tick & 8 ? W_HIT : W_HIT2; if (e->wall) hop(46); break;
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
    case K_NEST: if (t == 12) look = W_WIND; if (!t && s < 170) { e->t = 110; if ((u8)(en_n-lc_n) < 9) { i = alien_new(stage > 4 ? K_HOUND : K_MITE, x, y-8, 0); if (i != 255) { en[i].vy = -40; } sfx(S_SPAWN); } } if (t > 98) look = W_HIT; e->an += 5; break;
    case K_TURRET:
      a = ang_to(x, y-9, px, py); if (!(tick & 7) && !e->st) e->a = a > 56 || a < 8 ? a > 32 ? 0 : 5 : a > 44 ? 0 : a > 38 ? 1 : a > 32 ? 2 : a > 26 ? 3 : a > 19 ? 4 : 5;
      if (e->st == 1) { if (t == 24 || t == 14 || t == 4) { static const u8 ta[6] = { 48, 41, 35, 29, 22, 16 }; i = ta[e->a]; shoot(SH_DROP, x+(SX(i) >> 3)+(SX(i) >> 4), y-9+(SY(i) >> 3), i, 32); sfx(S_RIFLE); } if (!t) { e->st = 0; e->t = 74; } } else if (!t && s < 160) { e->st = 1; e->t = 30; }
      look = e->a+(e->st == 1 && (t & 7) > 3 ? 6 : 0); e->dir = 0; return;
    case K_CAPSULE: go(sp); e->vy = SY((tick << 1)+e->b) >> 2; break;
    case K_EYEBUD: face(); if (!t && s < 164) { e->t = 90; if (pd < 26) lob(x, y, px, 28); else aimed(SH_BLUE, x, y-3, 24, 0); sfx(S_SPIT); } if (t < 16) look = W_WIND; if (t > 78) look = W_HIT; e->an += 6; break;
  }
  if (e->vx) e->an += ABS(e->vx) >> 1;
  if (look == 255) { a = e->an >> 5; look = g[7] == 8 ? a : g[7] == 6 ? (a+a+a) >> 2 : a >> 1; }      /* eight, six or four steps */
  else { a = g[7]; look = look == W_WIND ? a : look == W_HIT ? a+1 : look == W_HIT2 ? a+2 : a+3; if (k == K_WASP || k == K_DRONE || k == K_CAPSULE || k == K_EYEBUD) if (look > 7) look = 7; }
}
FN void bite(void) {
  u8 i; soldier *m = pl;
  for (i = 0; i != 2; i++, m++) if (m->act < A_TAG && (!m->inv || m->shield) && m->act != A_CUT && NEAR(PXH(m), x, e->r+2) && NEAR(ch_[i], (u8)(y-e->h), e->h+6)) {
    if (m->shield && !(e->flags & F_HEAVY) && ei != capt) { ex[ei] = x; ey[ei] = y-e->h; die(ei, right ? 16 : 48); return; }      /* the barrier throws them back */
    if (!m->inv) soldier_hurt(i, 1, SCRX(x+40) > SCRX(PXH(m)+40));
  }
}

/* bursts that waited for their turn */
FN void burst(void) {
  u8 i, a, bx, by; soldier *m = pl; bqn--; bqt = 4; bx = bqx[bqn]; by = bqy[bqn];
  if (bqk[bqn]) { a = rnd(); for (i = 0; i != 6+hard+hard; i++) shoot(SH_BLUE, bx, by, a+i*(hard ? 8 : 11), 20); fx_new(X_RING, bx, by, 12, 0); sfx(S_BALL); return; }
  blast(bx, by, 24, 40); for (i = 0; i != 2; i++, m++) if (NEAR(PXH(m), bx, 24) && NEAR(ch_[i], by, 24) && m->act < A_TAG) soldier_hurt(i, 1, SCRX(bx+40) > SCRX(PXH(m)+40));
}
/* 1: it does nothing else in this step */
FN u8 shoved(void) {
  i8 v = jv_[ei]; u8 big = (e->flags & F_HEAVY) || ei == capt, a; e->jolt--;
  if (v) {
    a = v > 0 ? x+e->r+1 : x-e->r-1; if (e->gnd && !(e->flags & F_FLY) && !((cell(a, y+3) | cell(a, y+11)) & (C_WALL | C_LEDGE))) v = 0;      /* nobody is pushed over the edge */
    if (big && v) { if (!(cell(a, y-9) & C_WALL) && ei != capt) e->x += (i16)v << 4; }
    jv_[ei] = (u8)(v+4) < 9 ? 0 : v-v/4;
  }
  if (big) return 0; e->vx = v; move_(); look = bent(); if (!e->jolt) { e->vx = 0; jv_[ei] = 0; } return 1;
}
/* one alien: ei, its copy is E. 0: it is gone. Small pieces and nothing on the stack: with twelve of them this is half of all the work there is */
static alien *q_; static u8 px_[2], held;                    /* held: it keeps the picture it has */
FN u8 state(void) {
  if (e->flash) e->flash--; held = 0;
  if (e->st == CORPSE && cs_[ei]) { if (!gore_body()) { alien_gone(ei); return 0; } if (co || e->vx || !e->gnd || !(tick & 14)) move_(); return 1; }
  if (e->st == CORPSE) { if (!--e->t) { fx_new(X_POP, x, y-7, 0, 0); alien_gone(ei); return 0; } if (e->gnd) e->vx = 0; move_(); look = dead_[e->kind]; if (e->gnd && look) look += 1+P_DOWN; return 1; }
  if (e->stun) { if (--e->stun == STAGGER) { e->stun = 0; e->hp += kd[e->kind-1].hp >> 2; } held = 1; if (e->jolt && --e->jolt > 3) { look = bent(); held = 0; } if (e->stun > STAGGER && !(e->flags & (F_FLY | F_FIX))) { e->vx = 0; move_(); } return 1; }
  if (e->jolt && shoved()) return 1;
  think(); if (died) return 0; if (e->jolt > 4) look = bent();
  if (s > 148 && (u8)(gst-G_HOLD) < 2 && !(e->flags & F_FIX) && e->kind != K_CAPSULE) { if (s < 206) { if (e->vx > -12) e->vx = -12; } else if (s > 226 && e->vx < 12) e->vx = 12; }
  move_(); if (((tick ^ ei) & 1) && !(e->flags & F_HID) && kd[e->kind-1].dmg) bite(); return !died;
}
FN void picture(void) {
  u8 k = e->kind-1; const far_t *h; if (vq_left < (u8)((e->sz << 1)+23)) return;      /* what is left must do for a soldier */
  if (e->shown == 255 && born_[ei] == rot) return;           /* the last picture was skipped: wait for a new one */
  h = hive_art+k;
  vq(h->bank, (u16)h->p+((u16)look*kg[(u16)(u8)(k+1)*8+6] << 5), 0x8001+((u16)e->cell << 5), e->sz << 1); e->shown = look;
}
FN void one(void) {
  u8 a, u;
  x = TX(e); y = TY(e); s = SCRX(x); died = 0;
  if ((u8)(s-207) < 19 || (up_ ? (u8)(SCRY(y)-171) < 39 : (u8)(y-157) < 33)) { alien_gone(ei); return; }
  a = lead; if (co && pl[a ^ 1].act < A_DOWN && dist8(x, y, px_[a ^ 1], ch_[a ^ 1]+14) < dist8(x, y, px_[a], ch_[a]+14)) a ^= 1;
  px = px_[a]; py = ch_[a]; a = SCRX(px)+48; u = s+48; if (a >= u) { right = 1; pd = a-u; } else { right = 0; pd = u-a; }
  if (!state()) return;
  x = TX(e); y = TY(e); s = SCRX(x); u = e->kind; ex[ei] = x; ey[ei] = u == K_EYEBUD ? y-8 : y-e->h; a = e->flags;
  er[ei] = (u8)(s-167) < 83 || (a & F_GHOST) || ((a & F_HID) && u != K_STALKER) ? 0 : e->r;
  if (held) look = e->shown;
  if ((u8)(s-176) > 56) {                                    /* its picture */
    if (look != e->shown && look != 255) picture();
    if (e->shown == 255 || ((a & F_HID) && (u != K_STALKER || (tick & 7)))) a = 0;
    else { a = e->pal; if (e->flash || (e->stun > STAGGER && (tick & 4)) || (ei == capt && (tick & 16))) a = a == 3 ? 4 : 3; a |= e->dir ? 0x28 : 8; if (e->st == CORPSE && (cs_[ei] == 7 || (!cs_[ei] && e->t < 9 && (tick & 2)))) a = 0; }      /* 7: torn to pieces, seen from two consoles */
  } else a = 0;
  e->at = a; copy32(e, q_);
}
/* everything that happens between here and the end of the step to the alien ei goes past the copy: so nobody is one outside */
void aliens_step(void) BANKED {
  px_[0] = PXH(pl); px_[1] = PXH(pl+1); ch_[0] = chest(pl); ch_[1] = chest(pl+1);
  if (bqt) bqt--; else if (bqn) burst();
  for (ei = 0, q_ = en; ei != NE; ei++, q_++) if (q_->kind && q_->kind != K_PART) { u8 c = cs_[ei]; if (c > 1 && !co && q_->gnd && ((tick ^ ei) & ((u8)((c & 15)-2) < 2 || c == 134 ? 3 : 1))) continue;      /* the dead have time */ copy32(q_, e); one(); }
  ei = 255;
}
