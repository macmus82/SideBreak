#pragma bank 3
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* Rusk and Vey: legs, jumps, what each of them can do in the air, and what happens when something hits. */
soldier pl[2]; u8 cur, lead, lives, combo, combo_t, fever, stag_t, rip_at, hand_, bo_open; static soldier *m; static u8 me_, p, h, safe_x[2];
static const i16 run_v[2] = { 0x138, 0x160 };
#define JUMP_V (-0x42A)
#define GRAV_UP 0x31                                         /* while A is held: a high jump */
#define GRAV 0x4A
#define FALL_MAX 0x400

u8 chest(soldier *q) BANKED { u8 y = PYH(q); return q->act == A_PRONE ? y-4 : q->act == A_SLIDE ? y-6 : q->act == A_CUT ? y-11 : y-14; }
void soldiers_init(void) BANKED {
  u8 i; for (i = 0; i != 2; i++) { u8 w = pl[i].wpn, hp = pl[i].hp, mx = pl[i].hpmax, k = pl[i].mk; memset(pl+i, 0, sizeof(soldier)); pl[i].wpn = w; pl[i].hp = hp; pl[i].hpmax = mx; pl[i].mk = k; pl[i].in = co ? i ^ sides : 0; pl[i].act = co || i == cur ? A_RUN : A_OUT; }
  if (co) cur = me ^ sides; lead = co ? 0 : cur; combo = combo_t = fever = stag_t = bo_open = 0; rip_at = 255; mshown[0] = mshown[1] = 255;
}
void soldiers_place(u8 x, u8 y) BANKED { u8 i; for (i = 0; i != 2; i++) { pl[i].x = (u16)(u8)(x-(co && i ? 14 : 0)) << 8; pl[i].y = (u16)y << 8; pl[i].vx = pl[i].vy = 0; pl[i].inv = 90; pl[i].dir = 0; pl[i].beam = 0; if (pl[i].act == A_DOWN && pl[i].hp) pl[i].act = A_RUN; safe_x[i] = x; } }

/* ---------------------------------------------------------------- bodies and walls */
FN u8 tall(void) { return m->act == A_PRONE || m->act == A_SLIDE ? 9 : 21; }
FN void move_x(void) {
  u16 nx = m->x+m->vx; u8 x = nx >> 8, y = PYH(m), s = SCRX(x), q, t = tall();
  if (!m->vx) return;
  if (m->vx < 0) { if (s < 8 || s > 208) { m->vx = 0; return; } q = x-4; } else { if (s > 152 && s < 208) { m->vx = 0; return; } q = x+4; }
  if ((cell(q, y-9) | cell(q, y-t)) & C_WALL) { m->vx = 0; return; }
  if (cell(q, y-1) & C_WALL) { if (!m->gnd || (cell(x, y-t-8) & C_WALL)) { m->vx = 0; return; } ((u8 *)&m->y)[1] = (y-1) & 0xF8; }      /* a step of eight pixels is taken in stride */
  m->x = nx;
}
FN void move_y(void) {
  u16 ny = m->y+m->vy; u8 y0 = PYH(m), y = ny >> 8, x = PXH(m), c;
  if (m->vy < 0) { if (cell(x-2, y-21) & C_WALL || cell(x+2, y-21) & C_WALL) { m->vy = 0; return; } m->y = ny; m->gnd = 0; return; }
  c = cell(x-3, y) | cell(x+3, y);
  if ((c & C_WALL) || ((c & C_LEDGE) && !m->drop && (u8)(y-y0) >= (y & 7))) {
    m->y = (u16)(y & 0xF8) << 8; m->ground = c; if (!m->gnd && m->vy > 0x200) { m->an = 0; fx_new(X_DUST, x, y-3, 7, 0); } m->vy = 0; m->gnd = 1; m->air = 1+boon[BN_AIR]; if (m->act == A_RUN && !(tick & 7) && (cell(x-9, y) & cell(x+9, y) & C_WALL)) safe_x[me_] = x; return;
  }
  m->y = ny; m->gnd = 0;
}
FN void gravity(void) { if (m->vy < FALL_MAX) m->vy += m->vy < 0 && (p & J_A) ? GRAV_UP : GRAV; if (m->vy > FALL_MAX) m->vy = FALL_MAX; if (m->vy < -0x180 && !(p & J_A) && m->act != A_CUT) m->vy += 0x60; }
FN void toward(i16 v, u8 by) { i16 d = v-m->vx; if (d > (i16)by) m->vx += by; else if (d < -(i16)by) m->vx -= by; else m->vx = v; }
/* what is underfoot when somebody comes down from above at column x: 255 nothing */
FN u8 footing(u8 x) { u8 y = 40, n; if (up_) y += camy & 0xF8; for (n = 0; n != 11 && !(up_ && SCRY(y) > tide); n++, y += 8) if ((cell(x-3, y) & cell(x+3, y)) & (C_WALL | C_LEDGE)) return y; return 255; }
FN void drop_in(void) {                                      /* back onto the screen, from above, where there is ground */
  u8 x = safe_x[me_], i; if (SCRX(x) < 20 || SCRX(x) > 150) x = camx+24;
  for (i = 0; i != 18; i++, x += 8) { if (SCRX(x) >= 150) x = camx+20; if (footing(x) != 255 && !(up_ && ((cell(x-3, camy+8) | cell(x+3, camy+8)) & C_WALL))) break; }
  m->x = (u16)x << 8; m->y = up_ ? (u16)(u8)(camy+8) << 8 : 0x0400; m->vx = 0; m->vy = 0x80; m->inv = 100; m->act = A_RUN; m->air = 1; m->gnd = 0; m->drop = 0;
}

/* ---------------------------------------------------------------- hurt */
static u8 out_t;
void soldier_hurt(u8 i, u8 dmg, u8 right) BANKED {           /* right: it came from the right */
  soldier *q = pl+i; if (q->inv || q->act >= A_TAG) return;
  hurts++; combo = 0; hud_new = 1; sfx(S_HURT); quake(7); flash(4, 5); stop_t = 5; q->beam = 0; q->rapid = 0; if (gore) gore_hero(i, right, dmg >= q->hp);
  if (dmg >= q->hp) { q->hp = 0; q->act = A_DOWN; q->t = 0; q->vx = right ? -0x180 : 0x180; q->vy = -0x2C0; q->gnd = 0; sfx(S_DOWN); gold(0, 0, 255); slow_t = 40; return; }
  q->hp -= dmg; q->act = A_HURT; q->t = 0; q->inv = hard ? 100 : 130; q->vx = right ? -0x100 : 0x100; q->vy = -0x1C0; q->gnd = 0; if (q->hp == 1 && i == cur) sfx(S_VITALS);
}
FN void bottom(void) {                                       /* fell out of the world, or into something that burns */
  if (m->act == A_DOWN) { m->act = A_OUT; m->t = 0; return; }
  sfx(S_HURT); combo = 0; hud_new = 1; flash(4, 5);
  if (hard) { hurts++; if (m->hp <= 1) { m->hp = 0; m->act = A_OUT; m->t = 0; sfx(S_DOWN); return; } m->hp--; }      /* on Normal a fall only costs the chain */
  drop_in();
}

/* ---------------------------------------------------------------- the partner takes over */
FN void partner(u8 strike_) {
  soldier *q = pl+(cur ^ 1); if (!q->hp) return;
  q->x = m->x; q->y = m->y; q->vx = 0; q->vy = 0; q->dir = m->dir; q->act = A_TAG; q->t = 0; q->inv = 70; q->gnd = m->gnd; q->air = 1; q->drop = 0; q->swap = strike_ ? 120 : 60; q->fire = 60; q->beam = 0; q->sel = 255; safe_x[cur ^ 1] = safe_x[cur];
  if (m->act != A_DOWN) { m->act = strike_ && !co ? A_COVER : A_OUT; m->t = 0; m->vx = m->dir ? 0x240 : -0x240; m->beam = 0; m->sel = 0; } cur ^= 1; lead = cur; mshown[cur] = 255; hud_new = 1; sfx(S_TAG); if (!strike_) return;
}
FN void land_hard(u8 r, u8 dmg) {
  u8 i, x = PXH(m), y = PYH(m); quake(7); sfx(S_SLAM); fx_new(X_DUST, x-9, y-3, 12, 0); fx_new(X_DUST, x+9, y-3, 12, 0); gold(x, y-10, r+6);
  for (i = 0; i != NE; i++) if (er[i] && NEAR(ex[i], x, r+er[i]) && NEAR(ey[i], (u8)(y-8), 18+eh[i])) alien_hit(i, dmg, SCRX(ex[i]) > SCRX(x) ? 48 : 16, H_PUSH | H_ALL | H_HAND);
}

/* ---------------------------------------------------------------- hands */
FN void jump(void);
FN void cut(void) {                                          /* the blade: close, and it means it */
  u8 i, x = PXH(m)+(m->dir ? -13 : 13), y = PYH(m)-12;
  for (i = 0; i != NE; i++) if (er[i] && NEAR(ex[i], x, 13+er[i]) && NEAR(ey[i], y, 15+eh[i])) { alien_hit(i, 34+(m->mk << 3), m->dir ? 16 : 48, H_HAND | H_ALL | H_PUSH | HW_BLADE); gain(4); stop_t = 3; }
  gold(x, y, 20);
}
FN u8 close_by(void) { u8 i, x = PXH(m)+(m->dir ? -11 : 11), y = PYH(m)-11; for (i = 0; i != NE; i++) if (er[i] && !(en[i].flags & (F_BOSS | F_HID)) && NEAR(ex[i], x, 9+er[i]) && NEAR(ey[i], y, 9+eh[i])) return 1; return 0; }
FN void ram_(u8 dmg) { u8 i, x = PXH(m), y = PYH(m)-11; for (i = tick & 1; i < NE; i += 2) if (er[i] && NEAR(ex[i], x, 11+er[i]) && NEAR(ey[i], y, 12+eh[i])) { alien_hit(i, dmg, m->vx < 0 ? 16 : 48, H_PUSH | H_ALL | H_HAND); stop_t = 2; } }

/* somebody who staggers can be finished by hand: a leap, and that was that. 255: nobody is near enough */
FN u8 victim(void) {
  u8 i, d, b = 58, j = 255, x = PXH(m), y = PYH(m)-12; if (m->miss) return 255;
  for (i = 0; i != NE; i++) if (er[i] && (en[i].kind == K_PART ? bo_open && i < 3 : en[i].stun > STAGGER)) { d = dist8(x, y, ex[i], ey[i]); d = d > er[i] ? d-er[i] : 0; if (en[i].kind == K_PART) d >>= 1; if (d < b) { b = d; j = i; } }
  return j;
}
FN void leap(u8 j) { m->act = A_LEAP; m->t = 0; m->mark = j; m->inv = m->inv < 20 ? 20 : m->inv; m->gnd = 0; m->beam = 0; m->trig = 0; sfx(S_PHASE); }
FN void leaping(void) {
  u8 j = m->mark, x = PXH(m), y = PYH(m)-12; i8 a, b;
  if (!er[j] || m->t > 24) { m->miss = 40; m->act = A_RUN; m->vx /= 4; m->vy = 0; return; }
  a = ex[j]-x; b = ey[j]-y; if (a) m->dir = a < 0;
  if (NEAR(ex[j], x, er[j]+9) && NEAR(ey[j], y, eh[j]+13)) {
    m->act = A_CUT; m->t = 5; m->vx = a < 0 ? 0x80 : -0x80; m->vy = -0x300; m->air = 1+boon[BN_AIR]; m->inv = 30;      /* it throws the soldier back up: on to the next one */
    if (en[j].kind == K_PART) boss_rip(); else { if (en[j].stun <= STAGGER) en[j].stun = STAGGER+2; alien_hit(j, 250, m->dir ? 16 : 48, H_HAND | H_ALL); } gold(x, y, 34); return;
  }
  m->vx = (u8)(a+7) < 15 ? 0 : a < 0 ? -0x700 : 0x700; m->vy = (u8)(b+7) < 15 ? 0 : b < 0 ? -0x500 : 0x500; if (b > 7) m->drop = 2;
  x = PXH(m); a = m->vx != 0; move_x(); if (a && !m->vx) m->vy = -0x500; move_y(); if (PXH(m) == x && !m->vy) m->t += 4;      /* over a step in the way */ if (!(m->t & 1)) fx_new(X_RING, PXH(m), PYH(m)-11, 5, 0);
}
/* what it is worth; for whoever did it (hand_) */
void ripped(u8 x, u8 y, u8 big) BANKED {
  soldier *q = pl+hand_; if (rips < 255) rips++; if (q->hot < 100) q->hot = 100; gain(big ? 40 : 20); stop_t = big ? 12 : 7; quake(big ? 14 : 8); flash(1, 3); sfx(S_CUT); points(big ? 100 : 25);
  fx_new(X_RING, x, y, 10, 0); fx_new(X_SPARK, x-7, y-6, 9, 0); fx_new(X_SPARK, x+7, y+4, 9, 0); if (combo < 98) combo += 2; combo_t = 200; medal(MD_RIP); if (rips == 5) medal(MD_BUTCHER);
  if (big && q->hp && q->hp < q->hpmax) { q->hp++; sfx(S_PICK); say(Y_PATCHED, 50); } else say(Y_RIP, 40); hud_new = 1;
}
/* a shot in front that can be sent back */
FN u8 incoming(void) { u8 i, x = PXH(m)+(m->dir ? -13 : 13), y = PYH(m)-13; shot *s = sh; for (i = NS; i; i--, s++) if (s->k && !(s->k & 4) && NEAR(((u8 *)&s->x)[1], x, 15) && NEAR(((u8 *)&s->y)[1], y, 17)) return 1; return 0; }
FN void parry(void) {
  u8 n = reflect(PXH(m)+(m->dir ? -12 : 12), PYH(m)-13, me_); if (!n) return;
  if (parries < 255) parries++; if (parries == 10) medal(MD_PARRY); if (m->inv < 14) m->inv = 14; gain(n << 3); stop_t = 4; if (combo_t && combo < 99) combo++; combo_t = 160; hud_new = 1; sfx(S_PERFECT); say(Y_PARRY, 40);
}

FN void aim(void) {
  u8 u = p & J_UP, d = p & J_DOWN, s = p & (J_LEFT | J_RIGHT);
  if (s == J_LEFT) m->dir = 1; else if (s == J_RIGHT) m->dir = 0;
  m->aim = u ? s ? 1 : 2 : d ? s ? 3 : m->gnd ? 0 : 4 : 0;
}
FN void jump(void) { m->vy = JUMP_V; m->gnd = 0; m->coy = m->jb = 0; m->act = A_RUN; m->an = 0; m->ground = 0; sfx(S_JUMP); }

FN void man_one(void) {
  u8 x, y, c, fr; i16 v;
  if (m->shield) { if (!(m->t2 & 3)) m->shield--; if (m->inv < 2) m->inv = 2; if (!m->shield) hud_new = 1; } m->t2++; if (m->inv) m->inv--; if (m->swap) m->swap--; if (m->miss) m->miss--; if (m->fire < 250) m->fire++; if (m->drop) m->drop--; if (m->jb) m->jb--; if (m->t < 255) m->t++; m->an++; if (m->kick) m->kick--;
  p = pad[m->in]; h = hit[m->in]; if (gst == G_WIN || m->act == A_COVER) p = h = 0; if (h & J_A) m->jb = 7;
  if (m->gnd) m->coy = 6; else if (m->coy) m->coy--;
  switch (m->act) {
    case A_DOWN: gravity(); if (m->gnd) toward(0, 0x14); move_x(); move_y(); if (PYH(m) > 134 && PYH(m) < 200 && !up_) { m->act = A_OUT; m->t = 0; } if (m->t > 50) { m->act = A_OUT; m->t = 0; } return;
    case A_HURT: gravity(); move_x(); move_y(); if (m->t > 16) m->act = A_RUN; goto places;
    case A_TAG: if (m->t == 2) { land_hard(34, 26+(m->mk << 3)); fx_new(X_RING, PXH(m), PYH(m)-10, 12, 0); } if (m->t > 9) m->act = A_RUN; goto places;
    case A_CUT:                                              /* the blade doesn't stop the legs */
      if (m->t == 3) cut(); if (m->t < 5) parry(); if ((h & J_B) && m->t > 6 && (c = victim()) != 255) { leap(c); return; }
      c = p & (J_LEFT | J_RIGHT); toward(c == J_LEFT ? -run_v[me_] : c == J_RIGHT ? run_v[me_] : 0, 0x30); if (m->jb && m->coy) { jump(); m->act = A_CUT; } gravity(); move_x(); move_y(); if (m->t > 9) m->act = A_RUN; goto places;
    case A_LEAP: leaping(); goto places;
    case A_COVER:                                            /* the one who has been relieved holds the line a moment longer */
      toward(0, 0x18); gravity(); move_x(); move_y(); if (m->t > 90 || (PYH(m) > 150 && !up_) || gst == G_WIN) { m->act = A_OUT; m->t = 0; fx_new(X_RING, PXH(m), PYH(m)-10, 10, 0); return; }
      if (!(m->t & 7)) { u8 i, b = 120, d; c = 255; for (i = 0; i != NE; i++) if (er[i] && !(en[i].flags & (F_GHOST | F_HID))) { d = dist8(PXH(m), PYH(m)-14, ex[i], ey[i]); if (d < b) { b = d; c = i; } } if (c != 255) { m->dir = (u8)(ex[c]-PXH(m)) > 127; d = PYH(m)-14-ey[c]; m->aim = d < 128 && d > 18 ? (NEAR(ex[c], PXH(m), er[c]+3) ? 2 : 1) : 0; } }
      m->trig = m->t > 8; shoot_gun(m, me_); return;
    case A_DASH:
      if (me_ == RUSK) { ram_(24); if (m->t & 1) fx_new(X_SMOKE, PXH(m), PYH(m)-10, 7, 0); } else if (!(m->t & 1)) fx_new(X_RING, PXH(m), PYH(m)-11, 5, 0);
      c = (u8)(m->vx >> 8); move_x(); if (m->vy) move_y(); if (m->t > (me_ == RUSK ? 15 : 10) || (!m->vx && c)) { m->act = A_RUN; m->vx = m->vx/2; m->vy = m->vy/2; if (m->inv < 8) m->inv = 8; } goto places;
    case A_SLAM: m->vy = 0x5C0; m->vx = 0; y = PYH(m); move_y(); if (m->gnd) { land_hard(30, 40+(m->mk << 3)); m->act = A_RUN; m->inv = 14; m->an = 0; } goto places;
    case A_SLIDE: v = 0x2C0-((u16)m->t << 4); m->vx = m->dir ? -v : v; gravity(); move_x(); move_y(); if (!(m->t & 3)) fx_new(X_DUST, PXH(m), PYH(m)-3, 7, 0); if (!m->gnd) m->act = A_RUN; if (m->t > 24 && !(cell(PXH(m), PYH(m)-20) & C_WALL)) m->act = A_RUN; if (m->jb && !(p & J_DOWN)) jump(); goto places;
  }
  /* SELECT: a tap calls the partner (or the skyfire when it is ready), holding it keeps the feet still */
  if (p & J_SELECT) { if (m->sel < 254) m->sel++; }
  else { if (m->sel && m->sel < 14) { if (charge == CH_FULL) strike(PXH(m)+(m->dir ? -40 : 40), PYH(m)-8); else if (!co && !m->swap && pl[cur ^ 1].hp) { partner(1); return; } else sfx(S_NO); } m->sel = 0; }
  aim(); c = p & (J_LEFT | J_RIGHT); v = c == J_LEFT ? -run_v[me_] : c == J_RIGHT ? run_v[me_] : 0; if (m->sel > 13 && m->gnd) { v = 0; if ((p & J_DOWN) && !c) m->aim = 3; }
  if (m->act == A_PRONE && (!(p & J_DOWN) || c || !m->gnd)) m->act = A_RUN;
  if (m->gnd) {
    fr = m->ground & C_ICE; toward(v, fr ? 9 : 0x48);
    if ((p & J_DOWN) && !c && m->sel < 14) { m->act = A_PRONE; m->vx = 0; m->aim = 0; }
    if (m->jb && (p & J_DOWN)) { m->jb = 0; if ((m->ground & (C_WALL | C_LEDGE)) == C_LEDGE) { m->drop = 9; m->gnd = 0; m->coy = 0; m->act = A_RUN; } else { m->act = A_SLIDE; m->t = 0; if (m->inv < 16) m->inv = 16+(boon[BN_SAFE] << 3); if (c) m->dir = c == J_LEFT; sfx(S_PHASE); } }
  } else toward(v, 0x20);
  if (m->jb && m->coy && m->act <= A_PRONE) jump();
  else if ((h & J_A) && !m->gnd && !m->coy && m->air) {        /* once in the air: Rusk rams or slams, Vey phases */
    m->air--; m->jb = 0; m->t = 0;
    if (me_ == RUSK) { if ((p & J_DOWN) && !c) { m->act = A_SLAM; m->inv = 20; sfx(S_CHARGE); } else { m->act = A_DASH; m->inv = 18; m->vx = m->dir ? -0x340 : 0x340; m->vy = 0; sfx(S_CHARGE); } }
    else { u8 k = (p & J_UP) ? c ? 1 : 2 : (p & J_DOWN) ? c ? 3 : 4 : 0; static const i16 dx[5] = { 0x420, 0x2F0, 0, 0x2F0, 0 }, dy[5] = { 0, -0x2F0, -0x3E0, 0x2F0, 0x420 }; m->act = A_DASH; m->inv = 16; m->vx = m->dir ? -dx[k] : dx[k]; m->vy = dy[k]; sfx(S_PHASE); if (near_t > 44) { slow_t = 24; gain(8); } }
    m->inv += boon[BN_SAFE] << 3; return;
  }
  gravity(); move_x(); move_y();
  /* hands */
  m->trig = p & J_B ? 1 : 0;
  if ((h & J_B) && (stag_t || bo_open) && (c = victim()) != 255) { leap(c); return; }
  if ((h & J_B) && m->act == A_RUN && (close_by() || incoming())) { m->act = A_CUT; m->t = 0; sfx(S_CUT); m->fire = 0; }
  else shoot_gun(m, me_);
places:
  x = PXH(m); y = PYH(m);
  if (SCRX(x) < 8 || SCRX(x) > 224) { m->x = (u16)(u8)(camx+8) << 8; if (cell(camx+11, y-9) & C_WALL) { m->inv = 0; soldier_hurt(me_, 1, 0); drop_in(); } }      /* the screen pushes */
  if (tide != 255 && up_ && SCRY(y) > (u8)(tide+4) && SCRY(y) < 210) { fx_new(X_SMOKE, x, y-6, 14, 0); bottom(); return; }
  if (!up_ && y > 150 && y < 210) { bottom(); return; }
  if (up_ && SCRY(y) > 150 && SCRY(y) < 210) { bottom(); return; }
  if (cell(x, y-2) & C_BAD) { fx_new(X_SMOKE, x, y-6, 14, 0); fx_new(X_SPARK, x, y-10, 8, 0); bottom(); return; }
  if (m->act == A_RUN && m->gnd) { if (m->vx && !(m->an & 15)) sfx(S_STEP); }
}
/* both are down: while there are lives left they get up again on the spot, and nothing that flew at them is left */
FN void again(void) {
  u8 i; lives--; for (i = 0; i != 2; i++) { m = pl+i; me_ = i; m->hp = m->hpmax; if (co || i == cur) { drop_in(); m->inv = 200; } } m = pl+cur; me_ = cur; gold(0, 0, 255); if (charge < CH_FULL/2) charge = CH_FULL/2; hud_new = 1; sfx(S_TAG); say(Y_GETUP, 90);
}
void one_up(void) BANKED { if (lives < 9) lives++; sfx(S_WIN); say(Y_ONEUP, 100); hud_new = 1; }
void soldiers_step(void) BANKED {
  u8 i; soldier *q;
  if (combo_t && !--combo_t) { combo = 0; hud_new = 1; }
  if (combo >= FEVER) { if (!fever) { fever = 1; say(Y_FEVER, 90); sfx(S_FULL); flash(1, 6); medal(MD_FEVER); } } else if (fever) { fever = 0; sfx(S_FUMBLE); }
  if (stag_t) stag_t--;
  for (i = 0, q = pl; i != 2; i++, q++) { m = q; me_ = hand_ = i; if (fever && m->hot < 6) m->hot = 6; if (m->act != A_OUT) man_one(); else if (m->t < 255) m->t++; }
  m = pl+cur; if (!(tick & 3)) rip_at = (stag_t || bo_open) && m->act < A_DOWN ? victim() : 255;
  if (fever && !(tick & 7) && m->act < A_DOWN) fx_new(X_SPARK, PXH(m)-4+(vrnd() & 7), PYH(m)-3-(vrnd() & 15), 4, 0);
  if (!co) {                                                 /* the one who waits gets a little better; the one who falls is relieved */
    q = pl+(cur ^ 1); if (q->hp && q->hp < q->hpmax && !(tick & 7) && ++q->rest > 180) { q->rest = 0; q->hp++; hud_new = 1; }
    m = pl+cur; me_ = cur;
    if (m->act == A_OUT) { if (!q->hp) { if (m->t > 50) { if (lives) again(); else gst = G_DEAD; } } else if (m->t > 20) { partner(0); m = pl+cur; me_ = cur; drop_in(); m->act = A_RUN; } }
    lead = cur;
  } else {                                                   /* two players: whoever stands over the other one for a moment brings them back */
    if (pl[0].act == A_OUT && pl[1].act == A_OUT) { if (pl[0].t > 60 && pl[1].t > 60) { if (lives) again(); else gst = G_DEAD; } }
    lead = pl[0].act < A_DOWN ? 0 : 1;
    for (i = 0; i != 2; i++) { m = pl+i; me_ = i; if (m->act == A_OUT && !m->hp && m->t > 240 && pl[i ^ 1].act < A_TAG && pl[i ^ 1].hp > 1) { pl[i ^ 1].hp--; m->hp = 1; safe_x[i] = PXH(pl+(i ^ 1)); drop_in(); sfx(S_TAG); hud_new = 1; } }
  }
}
