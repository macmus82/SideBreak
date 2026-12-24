#pragma bank 13
#include "sb.h"
#include "snd.h"
#include "alien.h"
/* The soldiers who guard the place for Halden. They run in from both sides, take aim in eight directions, sit behind sandbags, throw
   grenades, turn somersaults, fly. Each of them shows what comes next, shoots seldom and slowly, and falls to a shot or two. */
#define V_SHOT 30                                            /* how fast they shoot; on Normal a quarter is taken off, see shoot() */
static const u8 pose_a[2][5] = { { 48, 40, 32, 56, 0 }, { 16, 24, 32, 8, 0 } };      /* the angles of the five ways to hold a gun: level, up and ahead, up, down and ahead, down */
static const i8 gun_x[5] = { 15, 12, 2, 12, 2 }, gun_y[5] = { -17, -27, -33, -8, -2 };
/* which of the five comes nearest to where the soldier is */
FN u8 pose(u8 oy) { u8 a = ang_to(x, y-oy, px, py); if (a > 32) a = 64-a; return a < 4 ? 4 : a < 12 ? 3 : a < 20 ? 0 : a < 28 ? 1 : 2; }
FN void bang(i8 dx, i8 dy, u8 a, u8 v) { u8 gx = e->dir ? x-dx : x+dx, gy = y+dy; if (cell(gx, gy) & C_WALL) return; shoot(SH_DROP, gx, gy, a, v); fx_new(X_MUZ, gx, gy, 3, 0); sfx(S_RIFLE); }
FN u8 pause(u8 n) { return (hard ? n >> 1 : n)+(rnd() & 31); }
/* runs, hops over steps and gaps; never turns round */
FN void run_(u8 v) { go(v); if (e->wall) hop(50); else if (edge()) { if ((e->b & 3) || cell(e->dir ? x-20 : x+20, y+3)) hop(46); } }
FN u8 stride_(void) { e->an += ABS(e->vx) >> 1; return e->an >> 5; }

FN void runner(void) {
  if (e->wall && e->gnd && ++e->n > 40) { e->n = 0; e->dir ^= 1; }
  run_((hard ? 20 : 16)+(e->b & 3)); look = e->gnd ? stride_() : 8;
}
/* d: 0 stands where he is, 1 comes running first, 2 kneels */
FN void rifleman(void) {
  u8 k;
  if (e->st == 250) { if (e->d == 1) { run_(17); look = stride_(); } else { e->vx = 0; look = e->d == 2 ? 13 : 8; } return; }
  if (e->st == 2) {                                          /* on the move */
    run_(17); look = e->gnd ? stride_() : 0; if (e->wall) e->t = 0; if (e->gnd && (!e->t || (pd < 72+(e->b & 31) && s < 146 && s > 12))) { e->st = 0; e->t = 16; e->n = 0; } return;
  }
  if (e->d == 1 && !e->n && !e->a) { e->a = 1; e->st = 2; e->t = 200; return; }
  e->vx = 0; if (!e->st) { face(); if (e->d != 2 && (!e->t || e->c > 4 || !((tick ^ ei) & 7))) e->c = pose(17); }
  k = e->c; look = e->d == 2 ? 13 : 8+k; if (!e->st) { if (!e->t && s < 156) { e->st = 1; e->t = 18; } return; }      /* from now on he has made up his mind: whoever moves isn't there any more */
  if (e->t == 6 || (e->t == 1 && hard && stage > 2)) { if (e->d == 2) bang(16, -12, pose_a[e->dir][0], V_SHOT); else bang(gun_x[k], gun_y[k], pose_a[e->dir][k], V_SHOT); }
  if (!e->t) { e->st = 0; e->t = pause(84); if (++e->n > 2 && e->d == 1) { face(); e->st = 2; e->t = 50; } }
}
/* behind sandbags; only when he comes up can he shoot and be shot */
FN void sniper(void) {
  u8 k; e->vx = 0;
  if (e->st == 250 || !e->st) { e->flags |= F_GHOST; look = e->t < 14 && !e->st ? 1 : 0; face(); if (!e->st && (!e->t || (pd < 34 && e->t < 60)) && s < 154) { e->st = 1; e->t = 53; e->c = 0; e->flags &= ~F_GHOST; } return; }
  if (e->t > 30 && !(e->t & 3)) { face(); k = pose(17); e->c = k == 1 || k == 2; } look = 2+(e->c & 1);
  if (e->t == 26 || (hard && e->t == 16)) bang(e->c ? 13 : 17, e->c ? -26 : -17, pose_a[e->dir][e->c], V_SHOT+4);
  if (!e->t) { e->st = 0; e->t = pause(76)+14; }
}
FN void grenadier(void) {
  e->vx = 0; if (!e->st || e->st == 250) { face(); look = tick >> 4 & 1; if (!e->st && !e->t && s < 162) { e->st = 1; e->t = 20; } return; }
  if (e->st == 1) { look = 2; if (!e->t) { lob(e->dir ? x-6 : x+6, y-26, px, 50); if (hard) lob(e->dir ? x-6 : x+6, y-26, px+(right ? 28 : -28), 56); sfx(S_LOB); e->st = 2; e->t = 18; } return; }
  look = 3; if (!e->t) { e->st = 0; e->t = pause(90); }
}
/* runs, leaps over the shots, lands, shoots */
FN void commando(void) {
  if (e->st == 1) { look = 8+((e->an += 1) >> 2 & 7); if (e->gnd) { e->st = 2; e->t = 34; e->vx = 0; face(); } return; }
  if (e->st == 2) { e->vx = 0; look = 16; if (e->t == 18 || (e->t == 10 && hard)) bang(18, -17, pose_a[e->dir][0], V_SHOT); if (!e->t) { e->st = 0; e->t = 40+(rnd() & 31); } return; }
  if (!((tick+e->b) & 31) && pd > 30) face(); run_(19); look = e->gnd ? stride_() : 8+(tick >> 2 & 7);
  if (e->st != 250 && !e->t && e->gnd && s < 160 && pd > 26) { e->st = 1; e->an = 0; e->vy = -62; e->gnd = 0; go(24); sfx(S_JUMP); }
}
/* flies in, stays above, shoots down in one of four directions */
FN void jet(void) {
  u8 k, a = tick+e->b, h = SCRY(y); static const u8 ja[2][4] = { { 43, 48, 56, 0 }, { 21, 16, 8, 0 } }; static const i8 jx[4] = { 15, 16, 12, 2 }, jy[4] = { -22, -17, -7, -2 };
  e->vy = (SY(a) >> 4)+(h > 66+(e->b & 7) ? -8 : h < 52+(e->b & 7) ? 8 : 0); if (!(tick & 7)) fx_new(X_SMOKE, e->dir ? x+7 : x-7, y-8, 7, 0);
  if (e->st == 250) { go(14); look = 2; return; }
  if (!e->st) { face(); if (s > 140 && s < 200) e->vx = -14; else if (pd > 74) go(14); else if (pd < 36) { go(12); e->vx = -e->vx; } else if (!(tick & 31)) e->vx = rnd() & 1 ? 6 : -6; }
  if (!e->st && !(tick + ei & 3)) { k = pose(17); e->c = k == 4 ? 3 : k == 3 ? 2 : k == 0 ? 1 : 0; } k = e->c & 3;
  if (e->st) { e->vx = 0; if (e->t == 8) bang(jx[k], jy[k], ja[e->dir][k], V_SHOT); if (!e->t) { e->st = 0; e->t = pause(80); } } else if (!e->t && s < 150) { e->st = 1; e->t = 22; }
  look = (k << 1)+(tick >> 2 & 1);
}
/* the big one with the machine gun: a burst at the height of the chest (lie down), then one along the ground (stand or jump) */
FN void heavy(void) {
  u8 lo = e->n & 1;
  if (e->st == 1) { e->vx = 0; look = lo ? 11 : 8; if (!(tick & 7)) fx_new(X_SPARK, e->dir ? x-22 : x+22, lo ? y-6 : y-17, 4, 0); if (!e->t) { e->st = 2; e->t = hard ? 48 : 32; } return; }
  if (e->st == 2) { look = (lo ? 11 : 9)+(e->t >> 2 & 1); if (!(e->t & 7)) { if (lo) bang(24, -5, pose_a[e->dir][0], V_SHOT); else bang(24, -16, pose_a[e->dir][0], V_SHOT); sfx(S_RIFLE2); } if (!e->t) { e->st = 0; e->n++; e->t = pause(66); } return; }
  if (e->st == 250) { go(9); look = stride_(); return; }
  face(); if (pd > 60 && !edge()) go(9); else e->vx = 0; look = e->vx ? stride_() : 0; if (!e->t && s < 146) { e->st = 1; e->t = 26; sfx(S_CHARGE); }
}
/* nothing gets through the shield; he has to put it aside to shoot */
FN void shield(void) {
  if (e->st == 1) { e->vx = 0; look = e->t > 30 ? 8 : 9; if (e->t == 22) bang(16, -17, pose_a[e->dir][0], V_SHOT); if (!e->t) { e->st = 0; e->t = pause(70); e->flags |= F_PLATE; } return; }
  if (!((tick+e->b) & 31)) face(); go(edge() ? 0 : 9); if (e->wall) hop(50); look = e->vx ? stride_() : 0; if (e->st != 250 && !e->t && s < 150) { e->st = 1; e->t = hard ? 44 : 60; e->flags &= ~F_PLATE; }
}
void troop_think(void) BANKED {
  switch (e->kind) { case K_RUNNER: runner(); break; case K_GUARD: rifleman(); break; case K_SNIPER: sniper(); break; case K_GREN: grenadier(); break; case K_COMMANDO: commando(); break; case K_JET: jet(); break; case K_HEAVY: heavy(); break; case K_SHIELDER: shield(); break; }
}
