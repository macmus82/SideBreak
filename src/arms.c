#pragma bank 4
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* The weapons, and everything the soldiers have in the air. */
typedef struct { u8 dmg, cool, heat, v, life, n, arc, k; } gun_t;                        /* damage, steps between shots, heat, speed, how long it flies, shots at once, how wide they lie */
static const gun_t gt[N_WPN] = {
  { 7, 6, 7, 100, 30, 1, 0, B_TRACE }, { 8, 21, 34, 92, 13, 5, 14, B_PELLET }, { 4, 3, 6, 50, 17, 1, 0, B_FLAME }, { 12, 10, 14, 0, 0, 1, 0, 0 },
  { 46, 34, 46, 124, 26, 1, 0, B_SHARD }, { 15, 16, 20, 84, 34, 1, 0, B_SAW }, { 17, 27, 36, 40, 80, 2, 16, B_ROCKET }, { 3, 4, 7, 60, 15, 1, 0, B_FROST } };
static const u8 g_snd[N_WPN] = { S_RIFLE, S_BREACH, S_FLAME, S_ZAP, S_RAIL, S_SAW, S_ROCKET, S_FROST };
const u8 aim_a[2][5] = { { 48, 40, 32, 56, 0 }, { 16, 24, 32, 8, 0 } };
static const i8 mz_x[5] = { 14, 11, 2, 11, 1 }, mz_y[5] = { -14, -25, -31, -5, -1 };
static u8 mx_, my_, hud_help = 255, spark_n;
FN void muzzle(soldier *m) { i8 a = mz_x[m->aim], b = mz_y[m->aim]; if (m->act == A_PRONE) { a = 17; b = -5; } mx_ = PXH(m)+(m->dir ? -a : a); my_ = PYH(m)+b; }
/* a streak has five pictures, from upright to level; the others are those, turned over */
FN void streak(bullet *b) { u8 a = b->a & 63, k, f; if (a < 16) { k = a; f = 3; } else if (a < 32) { k = 32-a; f = 0x43; } else if (a < 48) { k = a-32; f = 0x63; } else { k = 64-a; f = 0x23; } b->tile = T_TRACE0+(((k+2) >> 2) << 1); b->at = f; }
FN bullet *fly(u8 k, u8 a, u8 v, u8 dmg, u8 own) {
  static u8 nx; u8 i; bullet *b;
  for (i = NB; i; i--) { nx = (nx+1) & 15; b = bu+nx; if (!b->k) break; } if (!i) { b = bu+nx; if (b->k == B_SAW) return 0; }
  b->k = k; b->x = (u16)mx_ << 8; b->y = (u16)my_ << 8; b->a = a & 63; b->vx = mul6(SX(a), v); b->vy = mul6(SY(a), v); b->dmg = dmg; b->own = own; b->hits = 0; b->last = 255; b->ev = 0; b->t = 30; b->at = 0; return b;
}
/* the partner's weapon leaves its mark on this soldier's shots: fire burns, frost chills, the arc jumps to somebody else now and then.
   (Rifle: quicker; breach: every third shot is wider; longbolt: goes through one; ripsaw: comes back from a wall; swarm: a rocket with every eighth) */
FN u8 link_(u8 j, u8 own) {
  u8 i, b, c, d, k; alien *a = en+j;
  switch (LINK(own)) {
    case W_DRAGON: if (a->kind != K_PART && a->burn < 32 && !(a->flags & F_GHOST)) a->burn = 40; break;
    case W_FROST: if (++spark_n & 1) return H_COLD; break;
    case W_ARC: if (++spark_n & 3) break; k = 255; b = 54; for (i = 0; i != NE; i++) if (i != j && er[i] && !(en[i].flags & F_GHOST)) { d = dist8(ex[j], ey[j], ex[i], ey[i]); if (d < b) { b = d; k = i; } }
      if (k != 255) { c = ang_to(ex[j], ey[j], ex[k], ey[k]); for (i = 8; i < b; i += 13) fx_new(X_ZAP, ex[j]+(i8)(((i16)SX(c)*i) >> 6), ey[j]+(i8)(((i16)SY(c)*i) >> 6), 5, c & 31); alien_hit(k, 8, c, H_ZAP); } break;
  }
  return 0;
}
/* lightning looks for the closest one in front of the gun and jumps on from there */
FN void arc_(soldier *m, u8 a, u8 dmg) {
  u8 n = 1+m->mk+(m->hot ? 1 : 0), x = mx_, y = my_, i, j, d, b, c, r = 78; static u8 done[NE]; for (i = 0; i != NE; i++) done[i] = 0;
  for (; n; n--) {
    j = 255; b = r; for (i = 0; i != NE; i++) if (er[i] && !done[i] && !(en[i].flags & F_GHOST)) { d = dist8(x, y, ex[i], ey[i]); if (d >= b) continue; if (r == 78) { c = (ang_to(x, y, ex[i], ey[i])-a+9) & 63; if (c > 18 && d > 14) continue; } b = d; j = i; }
    if (j == 255) { if (r == 78) for (i = 1; i != 4; i++) fx_new(X_ZAP, x+(SX(a)*i >> 2), y+(SY(a)*i >> 2), 4, a & 31); return; }
    c = ang_to(x, y, ex[j], ey[j]); for (i = 8; i < b; i += 13) fx_new(X_ZAP, x+(i8)(((i16)SX(c)*i) >> 6), y+(i8)(((i16)SY(c)*i) >> 6), 5, c & 31);
    done[j] = 1; x = ex[j]; y = ey[j]; b = link_(j, (u8)(m-pl)); alien_hit(j, dmg, c, H_ZAP | b); r = 52;
  }
}
FN void gun_fire(soldier *m, u8 own) {
  const gun_t *g = gt+m->wpn; u8 a = aim_a[m->dir][m->aim], n = g->n, i, dmg = g->dmg, s, lw; bullet *b;
  if (m->mk) dmg += dmg >> 2; if (m->mk > 1) dmg += g->dmg >> 1; if (m->hot) dmg += dmg >> 1; if (boon[BN_DMG]) dmg += (u8)((dmg+3) >> 2)*boon[BN_DMG]; if (boon[BN_LAST] && m->hp == 1) dmg <<= 1; muzzle(m); m->kick = 2; m->fire = 0;
  if (cell(mx_, my_) & C_WALL) { mx_ = PXH(m); }
  m->cool = m->hot ? g->cool-(g->cool >> 2) : g->cool; i = g->heat-(m->mk << 1); for (s = boon[BN_COOL]; s; s--) i -= i >> 2; if (m->hot) i >>= 1; if (!i) i = 1; if (fever) i = 0; m->heat = m->heat > 255-i ? 255 : m->heat+i; m->shots++; lw = LINK(own); if (lw == W_RIFLE) m->cool -= (m->cool+1) >> 2;
  sfx(m->hot && m->wpn == W_RIFLE ? S_RIFLE2 : g_snd[m->wpn]);
  if (m->wpn == W_ARC) { arc_(m, a, dmg); goto hot; }
  if (m->wpn == W_BREACH || m->wpn == W_SWARM) n += m->mk;
  if (m->wpn == W_RIFLE && m->mk > 1) n = 2;
  if (lw == W_SWARM && !(m->shots & 7)) { b = fly(B_ROCKET, a+((m->shots & 8) ? 6 : -6), 40, 14, own); if (b) { b->t = 70; b->tile = T_ROCKET; b->at = 0x13; sfx(S_ROCKET); } }
  if (lw == W_BREACH && m->shots%3 == 0) for (i = 0; i != 2; i++) { b = fly(B_PELLET, i ? a+5 : a-5, 92, 7, own); if (b) { b->t = 13; streak(b); } }
  if (m->wpn != W_FROST && m->wpn != W_DRAGON) fx_new(X_MUZ, mx_, my_, m->wpn == W_RIFLE ? 2 : 4, 0);
  for (i = 0; i != n; i++) {
    s = a; if (g->arc) s += (u8)((u8)(g->arc*i)/(u8)(n-1))-(g->arc >> 1); else if (n == 2) s += i ? 1 : -1; else if (m->wpn == W_DRAGON || m->wpn == W_FROST) s += (rnd() & 7)-3; else if (m->wpn == W_RIFLE) s += (rnd() & 3) == 1 ? 1 : 0;
    b = fly(g->k, s, g->v, dmg, own); if (!b) continue; b->t = g->life+(g->k == B_PELLET ? rnd() & 3 : 0);
    switch (g->k) {
      case B_TRACE: case B_PELLET: streak(b); if (lw == W_RAIL) b->hits = 1; if (m->hot) b->at = (b->at & 0xF8) | 4; break;
      case B_SHARD: b->k = B_TRACE; streak(b); b->at = (b->at & 0xF8) | 4; b->hits = 7; break;
      case B_FLAME: b->hits = 2; break; case B_FROST: b->hits = 2; break;
      case B_SAW: b->tile = T_SAW; b->at = 4; b->hits = 5+(m->mk << 1); break;
      case B_ROCKET: b->tile = T_ROCKET; b->at = 0x13; b->last = 255; break;
    }
  }
hot:
  if (m->heat > 244) { m->jam = RL_JAM; m->rl = 0; m->trig = 0; sfx(S_JAM); hud_new = 1; if (hud_help & 1) { hud_help &= 254; say(Y_RELOAD, 160); } }
}
void shoot_gun(soldier *m, u8 own) BANKED {
  u8 h = hit[m->in] & J_B, k, s;
  if (m->cool) m->cool--; if (m->hot) m->hot--;
  if (m->jam) {                                              /* too hot: it cools by itself, or at once when B comes at the mark */
    m->trig = 0;
    if (h && !(m->rl & 128) && m->rl > 3) {
      k = m->rl < RL_LAG ? 0 : (m->rl-RL_LAG) >> 1; s = boon[BN_MARK] << 1; k = k-(rl_at[m->wpn] << 3)+1+s;
      if (k < (u8)(11+s+s)) { m->jam = 0; m->heat = 0; m->hot = 255; sfx(S_PERFECT); say(Y_PERFECT, 60); fx_new(X_RING, PXH(m), PYH(m)-14, 10, 0); gain(8); return; }
      m->rl |= 128; m->jam += 20; sfx(S_FUMBLE);
    }
    if ((m->rl & 127) < 126) m->rl++; if (!--m->jam) { m->heat = 0; sfx(S_LOADED); } return;
  }
  if (m->trig && !m->cool) gun_fire(m, own);
  else if (!m->trig && m->heat) { m->heat = m->heat > 3 ? m->heat-3 : 0; }
}

/* ---------------------------------------------------------------- shots sent back with the blade: up to three fly at the nearest one, the rest is gold */
u8 reflect(u8 x, u8 y, u8 own) BANKED {
  u8 i, j = 255, d, b = 255, n = 0; shot *s = sh; bullet *q;
  for (i = NS; i; i--, s++) {
    if (!s->k || (s->k & 4) || !NEAR(((u8 *)&s->x)[1], x, 17) || !NEAR(((u8 *)&s->y)[1], y, 19)) continue;
    if (n < 3) {
      if (!n) for (j = 255, d = 0; d != NE; d++) if (er[d] && !(en[d].flags & (F_GHOST | F_HID))) { u8 v = dist8(x, y, ex[d], ey[d]); if (v < b) { b = v; j = d; } }
      mx_ = ((u8 *)&s->x)[1]; my_ = ((u8 *)&s->y)[1]; d = j == 255 ? ang_to(128+(s->vx >> 1), 128+(s->vy >> 1), 128, 128) : ang_to(mx_, my_, ex[j], ey[j]);
      q = fly(B_TRACE, d, 112, 10+(pl[own].mk << 2), own); if (q) { q->t = 34; q->hits = 1; streak(q); q->at = (q->at & 0xF8) | 4; } fx_new(X_SPARK, mx_, my_, 7, 0); s->k = 0;
    } n++;
  }
  if (n > 3) gold(x, y, 18); return n > 4 ? 4 : n;
}

/* ---------------------------------------------------------------- what becomes of them */
void blast(u8 bx, u8 by, u8 r, u8 dmg) BANKED {
  u8 i; fx_new(X_BOOM, bx, by, 0, 0); flash(1, 3); quake(5); sfx(S_BOOM);
  for (i = 0; i != NE; i++) if (er[i] && dist8(bx, by, ex[i], ey[i]) < r+er[i]) alien_hit(i, dmg, ang_to(bx, by, ex[i], ey[i]), H_BLAST | H_PUSH | H_ALL);
  gold(bx, by, r);
}
FN void saw_home(bullet *b) { soldier *q = pl+b->own; u8 a = ang_to(b->x >> 8, b->y >> 8, PXH(q), PYH(q)-13); b->vx = mul6(SX(a), 96); b->vy = mul6(SY(a), 96); if (q->act >= A_DOWN) b->k = 0; }
FN u8 spec_b(bullet *b, u8 i) {
  u8 j, c, f, bx = b->x >> 8, by = b->y >> 8, own = b->own;
  switch (b->k) {
    case B_PATCH:
      if (!--b->t || SCRX(bx) > 176) { b->k = 0; return 1; }
      if (!((b->t+i) & 7)) for (j = 0; j != NE; j++) if (er[j] && NEAR(ex[j], bx, 11) && NEAR(ey[j], by, 15) && !(en[j].flags & F_FLY)) alien_hit(j, 2, 0, H_FIRE | H_ALL);
      return 1;
    case B_ROCKET:
      j = b->last; if (j != 255 && !er[j]) j = b->last = 255;
      if (j == 255) { if (!(b->t & 3)) { c = 255; for (f = 0; f != NE; f++) if (er[f] && !(en[f].flags & (F_GHOST | F_HID))) { u8 d = dist8(bx, by, ex[f], ey[f]); if (d < c) { c = d; b->last = f; } } } }
      else if (!(b->t & 1)) { f = ang_to(bx, by, ex[j], ey[j]); c = (f-b->a) & 63; if (c) b->a = (c < 32 ? b->a+(c < 6 ? c : 6) : b->a-(64-c < 6 ? 64-c : 6)) & 63; b->vx = mul6(SX(b->a), 66); b->vy = mul6(SY(b->a), 66); }
      if (!(b->t & 3)) fx_new(X_SMOKE, bx, by, 8, 0); return 0;
    case B_SAW:
      if (b->t < 24) { soldier *q = pl+own; if (NEAR(PXH(q), bx, 11) && NEAR((u8)(PYH(q)-13), by, 13)) { b->k = 0; q->cool = 3; if (q->heat > 24) q->heat -= 24; sfx(S_CATCH); return 1; } if (b->t < 3) { b->t = 3; saw_home(b); } }
      return 0;
  }
  return 0;
}
FN void bul_one(bullet *b, u8 i) {                             /* something special, or something happened to it */
  u8 j, bx, by, how, ev, own = b->own;
  if (b->k > B_FROST) { bu_sp = 1; if (spec_b(b, i)) return; }
  ev = b->ev; if (!ev) { if (b->k == B_SAW && !(b->t & 7)) b->last = 255; return; }
  b->ev = 0; bx = b->x >> 8; by = b->y >> 8;
  if (ev == 1) {                                        /* its time is up */
    if (b->k == B_SAW) { b->t = 3; saw_home(b); return; } if (b->k == B_ROCKET) blast(bx, by, 16, b->dmg); b->k = 0; return;
  }
  if (ev == 2) {                                        /* a wall */
    if (b->k == B_SAW) { if (b->t > 3) { if (cell((u8)(bx-(b->vx >> 3)), by) & C_WALL) { b->vy = -b->vy; b->y += (i16)b->vy << 5; } else { b->vx = -b->vx; b->x += (i16)b->vx << 5; } sfx(S_CLINK); if (!--b->hits) b->t = 4; } return; }
    if (b->k == B_ROCKET) blast(bx, by, 16, b->dmg);
    else if (b->k == B_FLAME) { if (b->vy > 20 && !(rnd() & 3)) { b->k = B_PATCH; bu_sp = 1; b->tile = T_FLAME0; b->at = 3; b->t = 110; b->y = ((u16)((by & 0xF8)-6)) << 8; return; } }
    else if (b->last != 254 && b->t > 3 && (b->k == B_TRACE || b->k == B_PELLET) && LINK(b->own) == W_SAW) {      /* once, off a wall */
      if (cell((u8)(bx-(b->vx >> 3)), by) & C_WALL) { b->vy = -b->vy; b->y += (i16)b->vy << 5; b->a = 32-b->a; } else { b->vx = -b->vx; b->x += (i16)b->vx << 5; b->a = 64-b->a; }
      b->a &= 63; streak(b); b->last = 254; if (b->t < 14) b->t = 14; return;
    }
    else fx_new(X_SPARK, bx-(b->vx >> 4), by-(b->vy >> 4), 5, 0);
    b->k = 0; return;
  }
  j = ev & 15; if (j == b->last && b->k != B_ROCKET) { if (!b->t) b->k = 0; return; }
  if (b->k == B_ROCKET) { b->k = 0; blast(bx, by, 16, b->dmg); return; }
  how = b->k == B_FLAME ? H_FIRE : b->k == B_FROST ? H_COLD : b->k == B_SAW ? H_ALL : b->k == B_PELLET ? H_PUSH : b->hits && b->k == B_TRACE ? H_ALL : 0;
  if (b->k != B_SHARD) how |= link_(j, own); alien_hit(j, b->dmg, b->a, how); b->last = j; if (b->hits && b->t) { if (b->k != B_SAW) b->hits--; } else b->k = 0;
}
void bullets_step(void) BANKED {
  u8 l = 0, k; const u8 *q = (const u8 *)bu;                  /* bu lies at the start of a page, 16 bytes each */
  bullets_fly(); if (!bu_ev && !bu_sp) return; bu_sp = 0;
  do { k = q[l]; if (k && (k > B_FROST || q[(u8)(l | 15)])) bul_one(bu+(l >> 4), l >> 4); l += 16; } while (l);
}
