#pragma bank 4
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* The weapons, and everything the soldiers have in the air. What leaves a gun flies on to the edge of the screen; nothing runs hot. */
typedef struct { u8 dmg, cool, v, life, n, arc, k; } gun_t;                               /* damage, steps between shots, speed, how long it flies, shots at once, how wide they lie */
static const gun_t gt[N_WPN] = {
  { 8, 8, 100, 40, 1, 0, B_TRACE }, { 7, 18, 84, 40, 5, 20, B_BALL }, { 15, 17, 40, 76, 1, 0, B_FIRE }, { 7, 4, 100, 40, 1, 0, B_TRACE },
  { 10, 28, 120, 40, 4, 0, B_LASER }, { 34, 30, 44, 90, 1, 0, B_ROCKET }, { 9, 17, 60, 90, 2, 20, B_MINI }, { 26, 24, 62, 60, 1, 0, B_GREN } };
static const u8 g_snd[N_WPN] = { S_RIFLE, S_BREACH, S_FLAME, S_RIFLE2, S_RAIL, S_ROCKET, S_EDGE, S_LOB };
const u8 aim_a[2][5] = { { 48, 40, 32, 56, 0 }, { 16, 24, 32, 8, 0 } };
static const i8 mz_x[5] = { 14, 11, 2, 11, 1 }, mz_y[5] = { -14, -25, -31, -5, -1 };
static u8 mx_, my_;
FN void muzzle(soldier *m) { i8 a = mz_x[m->aim], b = mz_y[m->aim]; if (m->act == A_PRONE) { a = 17; b = -5; } mx_ = PXH(m)+(m->dir ? -a : a); my_ = PYH(m)+b; if (cell(mx_, my_) & C_WALL) mx_ = PXH(m); }
/* a streak has five pictures, from upright to level; the others are those, turned over. Beams and rockets have three */
FN void streak(bullet *b) {
  u8 a = b->a & 63, k, f, c; if (a < 16) { k = a; f = 0; } else if (a < 32) { k = 32-a; f = 0x40; } else if (a < 48) { k = a-32; f = 0x60; } else { k = 64-a; f = 0x20; }
  c = b->k;
  if (c == B_TRACE || c == B_MINI) { b->tile = T_TRACE0+(((k+2) >> 2) << 1); b->at = f | (c == B_MINI ? 4 : 3); return; }
  k = k < 5 ? 0 : k < 12 ? 1 : 2;
  if (c == B_LASER) { b->tile = T_LASER0+(k << 1); b->at = f | 4; } else { b->tile = k == 0 ? T_ROCKET0 : k == 1 ? T_ROCKET1 : T_ROCKET2; b->at = f | (k ? 0x13 : 3); }
}
FN bullet *fly(u8 k, u8 a, u8 v, u8 dmg, u8 own) {
  static u8 nx; u8 i; bullet *b;
  for (i = NB; i; i--) { nx = (nx+1) & 15; b = bu+nx; if (!b->k) break; }
  b->k = k; b->x = (u16)mx_ << 8; b->y = (u16)my_ << 8; b->a = a & 63; b->vx = mul6(SX(a), v); b->vy = mul6(SY(a), v); b->dmg = dmg; b->own = own; b->hits = 0; b->last = 255; b->ev = 0; b->t = 40; b->at = 3; return b;
}
FN void mini(u8 a, u8 dmg, u8 own) { bullet *b = fly(B_MINI, a, 60, dmg, own); b->t = 90; streak(b); }
FN void shell(u8 a, u8 dmg, u8 own) { bullet *b = fly(B_GREN, a, 62, dmg, own); b->t = 60; b->hits = 2; b->tile = T_GREN; if ((a & 31) == 16) b->vy = -26; }
/* one soldier's gun does something for the other one's: fire burns; crusher: every sixth hit bursts.
   (Rifle and machine gun: quicker; spread: every third shot is wider; laser: goes through one; homing, grenades: one of them with every eighth shot) */
FN u8 link_(u8 own) { static u8 n; u8 w = LINK(own); if (w == W_FIRE) return H_FIRE; if (w == W_CRUSH && ++n > 5) { n = 0; return H_BLAST; } return 0; }
FN void gun_fire(soldier *m, u8 own) {
  const gun_t *g = gt+m->wpn; u8 a = aim_a[m->dir][m->aim], n = g->n, i, dmg = g->dmg, s, lw, k = g->k; bullet *b;
  if (m->mk) dmg += dmg >> 2; if (m->mk > 1) dmg += g->dmg >> 2; if (m->hot) dmg += dmg >> 1; if (boon[BN_DMG]) dmg += (u8)((dmg+3) >> 2)*boon[BN_DMG]; if (boon[BN_LAST] && m->hp == 1) dmg <<= 1; muzzle(m); m->kick = 2; m->fire = 0;
  s = g->cool; if (m->rapid) s -= s >> 2; if (m->hot) s -= s >> 2; for (i = boon[BN_RATE]; i; i--) s -= s >> 3; lw = LINK(own); if (lw == W_RIFLE || lw == W_MACHINE) s -= (s+3) >> 3; m->cool = s; m->shots++;
  sfx(m->hot && m->wpn == W_RIFLE ? S_RIFLE2 : g_snd[m->wpn]);
  if (lw == W_HOMING && !(m->shots & 7)) mini(a+((m->shots & 8) ? 6 : -6), 9, own); if (lw == W_GREN && !(m->shots & 7)) shell(a, 18, own);
  if (lw == W_SPREAD && k != B_BALL && m->shots%3 == 0) for (i = 0; i != 2; i++) { b = fly(B_BALL, i ? a+5 : a-5, 84, 7, own); b->tile = T_BALL; }
  fx_new(X_MUZ, mx_, my_, k == B_TRACE ? 2 : 4, 0);
  if (k == B_LASER) { m->beam = n+m->mk; m->ba = a; return; }                     /* it comes out piece by piece, see shoot_gun */
  if (k == B_BALL) n += m->mk; else if (k == B_MINI) n += m->mk > 1; else if (k == B_TRACE && m->mk > 1) n = 2;
  for (i = 0; i != n; i++) {
    s = a; if (g->arc) s += (u8)((u8)(g->arc*i)/(u8)(n-1))-(g->arc >> 1); else if (n == 2) s += i ? 1 : -1; else if (m->wpn == W_MACHINE) s += (rnd() & 3) == 1 ? 1 : 0;
    if (k == B_MINI) { mini(s, dmg, own); continue; } if (k == B_GREN) { shell(s, dmg, own); continue; }
    b = fly(k, s, g->v, dmg, own); b->t = g->life;
    switch (k) {
      case B_BALL: b->tile = T_BALL; if (lw == W_LASER) b->hits = 1; break;
      case B_TRACE: streak(b); if (lw == W_LASER) b->hits = 1; if (m->hot) b->at = (b->at & 0xF8) | 4; break;
      case B_FIRE: b->hits = 3+m->mk; b->tile = T_FLAME1; break;
      case B_ROCKET: streak(b); break;
    }
  }
}
void shoot_gun(soldier *m, u8 own) BANKED {
  bullet *b; u8 d;
  if (m->cool) m->cool--; if (m->hot) m->hot--;
  if (m->beam) { m->beam--; muzzle(m); d = gt[W_LASER].dmg+(m->mk << 1); if (m->hot) d += d >> 1; if (boon[BN_DMG]) d += (u8)((d+3) >> 2)*boon[BN_DMG]; b = fly(B_LASER, m->ba, 120, d, own); b->hits = 200; streak(b); return; }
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
      q = fly(B_TRACE, d, 100, 10+(pl[own].mk << 2), own); q->t = 34; q->hits = 1; streak(q); q->at = (q->at & 0xF8) | 4; fx_new(X_SPARK, mx_, my_, 7, 0); s->k = 0;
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
FN u8 spec_b(bullet *b, u8 i) {
  u8 j, c, f, bx = b->x >> 8, by = b->y >> 8; i8 u, v;
  switch (b->k) {
    case B_FIRE: c = b->t << 2; u = mul6(SX(b->a), 44); v = mul6(SY(b->a), 44); f = SX(c); b->vx = u+(i8)f-((i8)f >> 2); f = SY(c); b->vy = v+(i8)f-((i8)f >> 2); b->at = c & 16 ? 0x63 : 3; return 0;      /* a corkscrew */
    case B_ROCKET: if (b->t > 78) { c = 44+((90-b->t) << 2); b->vx = mul6(SX(b->a), c); b->vy = mul6(SY(b->a), c); } if (!(b->t & 3)) fx_new(X_SMOKE, bx-(b->vx >> 3), by-(b->vy >> 3), 8, 0); return 0;      /* it gathers speed */
    case B_GREN: if (b->vy < 90) b->vy += 3; b->at = b->t & 4 ? 3 : 0x63; if ((SCRX(bx) > 176 && SCRX(bx) < 240) || (SCRY(by) > 156 && SCRY(by) < 220)) { b->k = 0; return 1; } return 0;
    case B_MINI:
      j = b->last; if (j != 255 && !er[j]) j = b->last = 255;
      if (j == 255) { if (!((b->t ^ i) & 3)) { c = 255; for (f = 0; f != NE; f++) if (er[f] && !(en[f].flags & (F_GHOST | F_HID))) { u8 d = dist8(bx, by, ex[f], ey[f]); if (d < c) { c = d; b->last = f; } } } }
      else if ((b->t ^ i) & 1) { f = ang_to(bx, by, ex[j], ey[j]); c = (f-b->a) & 63; if (c) { b->a = (c < 32 ? b->a+(c < 6 ? c : 6) : b->a-(64-c < 6 ? 64-c : 6)) & 63; b->vx = mul6(SX(b->a), 62); b->vy = mul6(SY(b->a), 62); streak(b); } }
      if (!(b->t & 7)) fx_new(X_SMOKE, bx, by, 6, 0); return 0;
  }
  return 0;
}
FN void bul_one(bullet *b, u8 i) {                             /* something special, or something happened to it */
  u8 j, bx, by, how, ev, own = b->own, k = b->k;
  if (k >= B_FIRE) { bu_sp = 1; if (spec_b(b, i)) return; }
  ev = b->ev; if (!ev) return;
  b->ev = 0; bx = b->x >> 8; by = b->y >> 8;
  if (ev == 1) { if (k == B_GREN || k == B_ROCKET) blast(bx, by, 24, b->dmg); b->k = 0; return; }      /* its time is up */
  if (ev == 2) {                                        /* a wall */
    if (k == B_GREN) {                                  /* bounces, but not for long */
      if (--b->hits) { if (cell((u8)(bx-(b->vx >> 3)), by) & C_WALL) { b->y -= (i16)b->vy << 5; b->vy = b->vy > 0 ? -(b->vy >> 1)-6 : 8; } else { b->x -= (i16)b->vx << 5; b->vx = -b->vx/2; } sfx(S_CLINK); return; }
      b->k = 0; blast(bx, by-4, 24, b->dmg); return;
    }
    b->k = 0; if (k == B_ROCKET) blast(bx, by, 24, b->dmg); else if (k != B_LASER || (tick & 1)) fx_new(X_SPARK, bx-(b->vx >> 4), by-(b->vy >> 4), 5, 0); return;
  }
  j = ev & 15; if (k == B_ROCKET || k == B_GREN) { b->k = 0; alien_hit(j, 8, b->a, H_ALL); blast(bx, by, 24, b->dmg); return; }
  if (j == b->last && k != B_MINI) { if (!b->t) b->k = 0; return; }
  how = k == B_FIRE ? H_FIRE | H_ALL : k == B_LASER || b->hits ? H_ALL : 0; how |= link_(own); how |= k == B_LASER ? H_CUT : k == B_BALL ? H_BALL : k == B_MINI ? H_MINI : pl[own].wpn == W_MACHINE ? H_CUT | H_BALL : 0;
  if (how & H_BLAST) blast(bx, by, 16, 10); alien_hit(j, b->dmg, b->a, how & ~H_BLAST); b->last = j; if (b->hits && b->t) b->hits--; else { if (k != B_LASER) fx_new(X_SPARK, bx, by, 4, 0); b->k = 0; }
}
void bullets_step(void) BANKED {
  u8 l = 0, k; const u8 *q = (const u8 *)bu;                  /* bu lies at the start of a page, 16 bytes each */
  bullets_fly(); if (!bu_ev && !bu_sp) return; bu_sp = 0;
  do { k = q[l]; if (k && (k >= B_FIRE || q[(u8)(l | 15)])) bul_one(bu+(l >> 4), l >> 4); l += 16; } while (l);
}
