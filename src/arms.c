#pragma bank 4
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* The weapons, and everything the soldiers have in the air. Real guns only: lead, steel and powder. What leaves one flies on to the edge of the screen;
   nothing runs hot. */
typedef struct { u8 dmg, cool, v, life, n, arc, k, hw; } gun_t;                           /* damage, steps between shots, speed, how long it flies, shots at once, how wide they lie; what flies; what it does to a body */
static const gun_t gt[N_WPN] = {
  { 8, 8, 100, 40, 1, 0, B_TRACE, HW_PISTOL }, { 7, 18, 84, 40, 5, 20, B_BALL, HW_PELLET }, { 15, 19, 58, 110, 1, 0, B_SAW, HW_SAW }, { 7, 4, 100, 40, 1, 0, B_TRACE, HW_MG },
  { 11, 22, 112, 40, 1, 0, B_TRACE, HW_RIFLE }, { 34, 30, 44, 90, 1, 0, B_ROCKET, 0 }, { 6, 3, 104, 40, 1, 0, B_TRACE, HW_ROTARY }, { 26, 24, 62, 60, 1, 0, B_GREN, 0 } };
static const u8 g_snd[N_WPN] = { S_RIFLE, S_BREACH, S_RIPPER, S_RIFLE2, S_BURST, S_ROCKET, S_ROTARY, S_LOB };
#define SPUN 40                                              /* m->ba: the barrels turn as fast as they can */
const u8 aim_a[2][5] = { { 48, 40, 32, 56, 0 }, { 16, 24, 32, 8, 0 } };
static const i8 mz_x[5] = { 14, 11, 2, 11, 1 }, mz_y[5] = { -14, -25, -31, -5, -1 };
static u8 mx_, my_;
FN void muzzle(soldier *m) { i8 a = mz_x[m->aim], b = mz_y[m->aim]; if (m->act == A_PRONE) { a = 17; b = -5; } mx_ = PXH(m)+(m->dir ? -a : a); my_ = PYH(m)+b; if (cell(mx_, my_) & C_WALL) mx_ = PXH(m); }
/* a bullet has five pictures, from upright to level; the others are those, turned over. Rockets have three */
FN void streak(bullet *b) {
  u8 a = b->a & 63, k, f; if (a < 16) { k = a; f = 0; } else if (a < 32) { k = 32-a; f = 0x40; } else if (a < 48) { k = a-32; f = 0x60; } else { k = 64-a; f = 0x20; }
  if (b->k == B_TRACE) { b->tile = T_TRACE0+(((k+2) >> 2) << 1); b->at = f | 3; return; }
  k = k < 5 ? 0 : k < 12 ? 1 : 2; b->tile = k == 0 ? T_ROCKET0 : k == 1 ? T_ROCKET1 : T_ROCKET2; b->at = f | (k ? 0x13 : 3);
}
FN bullet *fly(u8 k, u8 a, u8 v, u8 dmg, u8 own) {
  static u8 nx; u8 i; bullet *b;
  for (i = NB; i; i--) { nx = (nx+1) & 15; b = bu+nx; if (!b->k) break; }
  b->k = k; b->x = (u16)mx_ << 8; b->y = (u16)my_ << 8; b->a = a & 63; b->vx = mul6(SX(a), v); b->vy = mul6(SY(a), v); b->dmg = dmg; b->own = own; b->hits = 0; b->last = 255; b->ev = 0; b->t = 40; b->at = 3; return b;
}
FN void shell(u8 a, u8 dmg, u8 own) { bullet *b = fly(B_GREN, a, 62, dmg, own); b->t = 60; b->hits = 2; b->tile = T_GREN; if ((a & 31) == 16) b->vy = -26; }
FN void pellet(u8 a, u8 dmg, u8 own) { bullet *b = fly(B_BALL, a, 84, dmg, own | HW_PELLET << 4); b->tile = T_PELLET; if (LINK(own) == W_RIFLE) b->hits = 1; }
FN void blade(u8 a, u8 dmg, u8 own, u8 n) { bullet *b = fly(B_SAW, a, 58, dmg, own | HW_SAW << 4); b->t = 110; b->hits = n; b->tile = T_SAW; b->at = 0x1C; }      /* n: how often it may bite, into somebody or into a wall */
/* one soldier's gun does something for the other one's. Pistols, machine gun: quicker; shotgun: two pellets with every third shot; ripper, grenades: one of them with
   every eighth; army rifle: goes through one more; bazooka: every sixth hit bursts; rotary gun: an eighth harder */
FN u8 power(soldier *m, u8 d, u8 own) {
  u8 p = d; if (m->mk) p += d >> 2; if (m->mk > 1) p += d >> 2; if (m->hot) p += p >> 1; if (boon[BN_DMG]) p += (u8)((p+3) >> 2)*boon[BN_DMG]; if (LINK(own) == W_ROTARY) p += (d+7) >> 3; if (boon[BN_LAST] && m->hp == 1) p <<= 1; return p;
}
FN void round_(u8 a, u8 v, u8 dmg, u8 own, u8 hw) { bullet *b = fly(B_TRACE, a, v, dmg, own | hw << 4); streak(b); if (LINK(own) == W_RIFLE) b->hits = 1; if (hw == HW_RIFLE) b->hits++; if (pl[own].hot) b->at = (b->at & 0xF8) | 4; }
FN void gun_fire(soldier *m, u8 own) {
  const gun_t *g = gt+m->wpn; u8 a = aim_a[m->dir][m->aim], n = g->n, i, dmg = power(m, g->dmg, own), s, lw = LINK(own), k = g->k, w = m->wpn; bullet *b;
  muzzle(m); m->kick = 2; m->fire = 0;
  s = g->cool; if (w == W_ROTARY) s += (SPUN-m->ba) >> 3; if (m->rapid) s -= s >> 2; if (m->hot) s -= s >> 2; for (i = boon[BN_RATE]; i; i--) s -= s >> 3; if (lw == W_PISTOL || lw == W_MACHINE) s -= (s+3) >> 3; if (s < 2) s = 2; m->cool = s; m->shots++;
  sfx(g_snd[w]);
  if (lw == W_SAW && !(m->shots & 7)) blade(a, 12, own, 3); if (lw == W_GREN && !(m->shots & 7)) shell(a, 18, own);
  if (lw == W_SHOT && k != B_BALL && m->shots%3 == 0) { pellet(a-5, 7, own); pellet(a+5, 7, own); }
  fx_new(X_MUZ, mx_, my_, k == B_TRACE ? 2 : 4, 0); if (gore && k < B_SAW && (w < W_MACHINE || (m->shots & 1))) gore_brass(mx_, my_, m->dir, w == W_SHOT);
  if (w == W_PISTOL) my_ += m->shots & 1 ? 1 : -2;           /* left, right */
  if (w == W_RIFLE) m->beam = (2+m->mk) << 2; else if (k == B_BALL) n += m->mk; else if (k == B_TRACE && w != W_ROTARY && m->mk > 1) n = 2;
  for (i = 0; i != n; i++) {
    s = a; if (g->arc) s += (u8)((u8)(g->arc*i)/(u8)(n-1))-(g->arc >> 1); else if (n == 2) s += i ? 1 : -1; else if (w == W_MACHINE || w == W_ROTARY) { u8 r = rnd() & 7; if (r < 2) s++; else if (r == 7 && w == W_ROTARY) s--; }
    switch (k) {
      case B_TRACE: round_(s, g->v, dmg, own, g->hw); break;
      case B_BALL: pellet(s, dmg, own); break;
      case B_SAW: blade(s, dmg, own, 4+m->mk); break;
      case B_GREN: shell(s, dmg, own); break;
      default: b = fly(k, s, g->v, dmg, own); b->t = g->life; streak(b);
    }
  }
}
void shoot_gun(soldier *m, u8 own) BANKED {
  if (m->cool) m->cool--; if (m->hot) m->hot--;
  if (m->wpn == W_ROTARY) { if (m->trig) { if (!m->ba) { m->ba = 8; m->cool = 6; sfx(S_SPIN); } else if (m->ba < SPUN) m->ba++; } else if (m->ba) m->ba--; }
  else if (m->beam && !(--m->beam & 3)) { muzzle(m); m->kick = 2; fx_new(X_MUZ, mx_, my_, 2, 0); sfx(S_RIFLE2); round_(aim_a[m->dir][m->aim], gt[W_RIFLE].v, power(m, gt[W_RIFLE].dmg, own), own, HW_RIFLE); if (gore) gore_brass(mx_, my_, m->dir, 0); }
  if (m->trig && !m->cool) gun_fire(m, own);
}

/* ---------------------------------------------------------------- shots sent back with the blade: up to three fly at the nearest one, the rest is gold */
u8 reflect(u8 x, u8 y, u8 own) BANKED {
  u8 i, j = 255, d, b = 255, n = 0; shot *s = sh; bullet *q;
  for (i = NS; i; i--, s++) {
    if (!s->k || (s->k & 4) || !NEAR(((u8 *)&s->x)[1], x, 17) || !NEAR(((u8 *)&s->y)[1], y, 19)) continue;
    if (n < 3) {
      if (!n) for (j = 255, d = 0; d != NE; d++) if (er[d] && !(en[d].flags & (F_GHOST | F_HID))) { u8 v = dist8(x, y, ex[d], ey[d]); if (v < b) { b = v; j = d; } }
      mx_ = ((u8 *)&s->x)[1]; my_ = ((u8 *)&s->y)[1]; d = j == 255 ? ang_to(128+(s->vx >> 1), 128+(s->vy >> 1), 128, 128) : ang_to(mx_, my_, ex[j], ey[j]);
      q = fly(B_TRACE, d, 100, 10+(pl[own].mk << 2), own | HW_RIFLE << 4); q->t = 34; q->hits = 1; streak(q); q->at = (q->at & 0xF8) | 4; fx_new(X_SPARK, mx_, my_, 7, 0); s->k = 0;
    } n++;
  }
  if (n > 3) gold(x, y, 18); return n > 4 ? 4 : n;
}

/* ---------------------------------------------------------------- what becomes of them */
void blast(u8 bx, u8 by, u8 r, u8 dmg) BANKED {
  u8 i; fx_new(r > 18 ? X_BOOM : X_POP, bx, by, 0, 0); quake(r > 18 ? 4 : 2); sfx(S_BOOM);
  for (i = 0; i != NE; i++) if (er[i] && dist8(bx, by, ex[i], ey[i]) < r+er[i]) alien_hit(i, dmg, ang_to(bx, by, ex[i], ey[i]), H_BLAST | H_PUSH | H_ALL);
  gold(bx, by, r);
}
FN u8 spec_b(bullet *b) {
  u8 c, bx = b->x >> 8, by = b->y >> 8;
  switch (b->k) {
    case B_SAW: c = b->last != 255 && gore ? 0x1B : 0x1C; b->at = b->t & 2 ? c | 0x40 : c; return 0;      /* it turns; and once it has been through somebody one can see it */
    case B_ROCKET: if (b->t > 78) { c = 44+((90-b->t) << 2); b->vx = mul6(SX(b->a), c); b->vy = mul6(SY(b->a), c); } if (!(b->t & 3)) fx_new(X_SMOKE, bx-(b->vx >> 3), by-(b->vy >> 3), 8, 0); return 0;      /* it gathers speed */
    case B_GREN: if (b->vy < 90) b->vy += 3; b->at = b->t & 4 ? 3 : 0x63; if ((SCRX(bx) > 176 && SCRX(bx) < 240) || (SCRY(by) > 156 && SCRY(by) < 220)) { b->k = 0; return 1; } return 0;
  }
  return 0;
}
u8 hit_y;
FN void bul_one(bullet *b) {                             /* something special, or something happened to it */
  static u8 link_n; u8 j, bx, by, how, ev, own = b->own & 1, k = b->k, up;
  if (k >= B_SAW) { bu_sp = 1; if (spec_b(b)) return; }
  ev = b->ev; if (!ev) return;
  b->ev = 0; bx = b->x >> 8; by = b->y >> 8;
  if (ev == 1) { if (k >= B_ROCKET) blast(bx, by, 24, b->dmg); b->k = 0; return; }      /* its time is up */
  if (ev == 2) {                                        /* a wall */
    up = cell((u8)(bx-(b->vx >> 3)), by) & C_WALL;           /* a floor or a ceiling */
    if (k == B_SAW && b->hits) {                             /* the blade comes back, and may cut the same one again */
      b->hits--; b->last = 255; if (up) { b->y -= (i16)b->vy << 5; b->vy = -b->vy; b->a = 32-b->a & 63; } else { b->x -= (i16)b->vx << 5; b->vx = -b->vx; b->a = 64-b->a & 63; }
      sfx(S_CLINK); fx_new(X_SPARK, bx, by, 5, 0); return;
    }
    if (k == B_GREN) {                                  /* bounces, but not for long */
      if (--b->hits) { if (up) { b->y -= (i16)b->vy << 5; b->vy = b->vy > 0 ? -(b->vy >> 1)-6 : 8; } else { b->x -= (i16)b->vx << 5; b->vx = -b->vx/2; } sfx(S_CLINK); return; }
      b->k = 0; blast(bx, by-4, 24, b->dmg); return;
    }
    b->k = 0; if (k == B_ROCKET) blast(bx, by, 24, b->dmg); else fx_new(X_SPARK, bx-(b->vx >> 4), by-(b->vy >> 4), 5, 0); return;
  }
  j = ev & 15; if (k >= B_ROCKET) { b->k = 0; alien_hit(j, 8, b->a, H_ALL | H_BLAST); blast(bx, by, 24, b->dmg); return; }
  if (j == b->last) { if (!b->t) b->k = 0; return; }
  how = b->own >> 4; if (k == B_SAW || b->hits) how |= H_ALL;
  if (LINK(own) == W_BAZOOKA && ++link_n > 5) { link_n = 0; blast(bx, by, 16, 10); }
  hit_y = by; alien_hit(j, b->dmg, b->a, how); hit_y = 0; b->last = j; if (b->hits && b->t) b->hits--; else { fx_new(X_SPARK, bx, by, 4, 0); b->k = 0; }
}
void bullets_step(void) BANKED {
  u8 l = 0, k; const u8 *q = (const u8 *)bu;                  /* bu lies at the start of a page, 16 bytes each */
  bullets_fly(); if (!bu_ev && !bu_sp) return; bu_sp = 0;
  do { k = q[l]; if (k && (k >= B_SAW || q[(u8)(l | 15)])) bul_one(bu+(l >> 4)); l += 16; } while (l);
}
