#pragma bank 9
#include "sb.h"
#include "snd.h"
#include "ui.h"
/* The giants. Each has its own place, one screen wide. Its picture lives on the background: the next one is loaded out of sight, then the
   map is exchanged in one go. Those that go about do so in front of darkness, in a part of the screen that is moved as a whole, between a
   ceiling and a floor that stand still. What can be hit are the first aliens of the list (K_PART). */
u8 bo_on, boss_bar, mk_n, mk_x[6], mk_y[6], mk_t[6]; i16 bo_hp, bo_max; static u8 mk_k[6];
static u8 who, bo_f, bo_sf, bo_m, bo_sm, fs, fk, fn, fbk, buf, parts_[16], lf_, np, arm[3]; static u16 fa, ta; static giant_t G;
static i16 X, Y, Vx, Vy; i16 bxs, bys;                       /* its picture's corner in sixteenths of a pixel; in pixels */
static u8 st, t, k_, rage, pain_f, px, py, cx, side, gone[2]; static i16 pain, ghp[2]; static soldier *prey;
enum { ENTER = 240, STUN, DIE, DEAD };
#define GO(s, n) { st = (s); t = (n); }

/* where tile n of the 512 lives; how many follow without a break */
FN void put_t(u8 bank, u16 src, u16 n, u8 c) { u8 id = (u8)n, k; while (c) { k = 128-(id & 127); if (k > c) k = c; if (k > 64) k = 64; vq(bank, src, ((id & 128 ? 0x8000 : 0x9000)+((u16)id << 4)) | (u8)(n >> 8), k); src += (u16)k << 4; n += k; id += k; c -= k; } }
/* where it can be hit follows the picture it should show, not the one that has arrived: the same on both consoles */
FN void parts(void) {
  u8 i, *p = parts_; i16 x, y; static u8 h[4];
  if (lf_ != bo_f) { lf_ = bo_f; copy_far(G.fb, G.f+((u16)(bo_f >= G.n ? bo_f % G.n : bo_f) << 2), h, 4); copy_far(h[0], (u8 *)(h[1] | (u16)h[2] << 8), parts_, 16); }
  for (i = 0; i != np; i++, p += 4) {
    x = bxs+(bo_m ? (G.w << 3)-p[0] : p[0]); y = bys+p[1]; if (!p[2] || st >= DIE || x < 2 || x > 166 || y < 2 || y > 130 || (i && i < 3 && who == 0 && gone[i-1])) { er[i] = 0; continue; }
    ex[i] = (u8)x; ey[i] = (u8)y; er[i] = p[2]; eh[i] = p[3];
  }
}
/* the next picture: its tiles bit by bit, then its rows of the map at once */
FN void film(void) {
  u8 c, r; static u8 h4[4]; static u16 mp;
  if (!fs) {
    if (bo_f == bo_sf && bo_m == bo_sm) return;
    copy_far(G.fb, G.f+((u16)(bo_f >= G.n ? bo_f % G.n : bo_f) << 2), h4, 4); fbk = h4[0]; fa = (h4[1] | (u16)h4[2] << 8)+16; fn = h4[3]; fk = 0; buf ^= 1; ta = 512-((u16)G.w*G.h << (buf ? 1 : 0)); fs = 1; h4[0] = bo_f; h4[1] = bo_m;
    c = buf << G.roam; if (G.roam) c += bo_m; mp = fa+((u16)fn << 4)+(((u16)G.h << 6)*c);
  }
  if (fk != fn) {
    c = vq_left > 36 ? vq_left-32 : 0; if (c > 48) c = 48; if (c > fn-fk) c = fn-fk; r = (u8)(ta+fk) & 127; if (c > (u8)(128-r)) c = 128-r;
    if (c) { put_t(fbk, fa+((u16)fk << 4), ta+fk, c); fk += c; } return;
  }
  c = G.h << 1; if (vq_left < (u8)(c << 1)+8) return;
  { u16 d = 0x9800+((u16)(G.roam ? 0 : G.row) << 5); vq(fbk, mp, d, c); vq(fbk, mp+((u16)G.h << 5), d | 1, c); }
  { u8 l = (u8)(152*2); c = (c << 1)+22; while (c > 14 && l > (u8)(145*2)) { c -= 14; l -= 2; } vqb[(u8)(vq_t-15)] = l; vqb[(u8)(vq_t-10)] |= 128; }      /* both or none: a flash of light may have taken the time for the second one */
  bo_sf = h4[0]; bo_sm = h4[1]; fs = 0;
}
void boss_show(void) BANKED {
  ly_first(); if (!G.roam) { ly_add(0, shx, shy); ly_last(); return; }
  ly_x = 8; ly_add(0, who == 3 ? (u8)(shx+(tick << 2)) : shx, 112); ly_x = 0; ly_add(16, shx-(u8)bxs, shy-(u8)bys); ly_x = 8; ly_add(104, shx, 128-104+shy); ly_last();
}

/* ---------------------------------------------------------------- the place */
FN void arena(void) {
  u16 n, c = (u16)G.c+512; u8 k; u8 *b = (u8 *)0xD800;
  memset(bgp, 0, 56); pal_new = P_BG; frame(); arena_begin(G.pb, G.p); memset(b, 0, 1024); while (vq_left < VQ_ROOM) frame(); vq(1, (u16)b, 0x9800, 64); frame(); vq(1, (u16)b, 0x9801, 64); vq(1, (u16)b, 0x9000, 1); frame();
  copy_far(G.cb, G.c, cm, 512); memset(cm+512, 0, 512);
  for (n = 0; n < G.na; n += k) { k = G.na-n > 64 ? 64 : (u8)(G.na-n); put_t(G.ab, (u16)G.a+(n << 4), n+1, k); frame(); }
  if (G.roam) { vq(G.cb, c, 0x9DA0, 14); vq(G.cb, c+224, 0x9DA1, 14); }      /* rows 14, 15: the ceiling, 16 to 18: the floor; 19 for when the ground shakes */
  else { vq(G.cb, c, 0x9800, 32); vq(G.cb, c+512, 0x9801, 32); copy_far(G.cb, (u8 *)(c+480), b, 32); copy_far(G.cb, (u8 *)(c+992), b+32, 32); for (k = 32; k != 64; k++) b[k] ^= 0x40; vq(1, (u16)b, 0x9A00, 2); vq(1, (u16)b+32, 0x9A01, 2); }      /* the row below: the last one upside down */
  frame(); frame(); gore_room(&G);
}

/* ---------------------------------------------------------------- tools for all of them */
FN void mark(u8 x, u8 y, u8 tm, u8 k) { u8 i; if (x < 12) x = 12; if (x > 148) x = 148; for (i = 0; i != 6; i++) if (!mk_t[i]) { mk_x[i] = x; mk_y[i] = y; mk_t[i] = tm; mk_k[i] = k; mk_n++; return; } }
FN void marks_step(void) {                                   /* something comes down there: 0 a blast, 1 a heavy drop from the ceiling, 2 a jet from the ground */
  u8 i, j; if (!mk_n) return;
  for (i = 0; i != 6; i++) if (mk_t[i] && !--mk_t[i]) {
    mk_n--; if (mk_k[i] == 1) { shoot(SH_FALL, mk_x[i], 20, 0, 20); shoot(SH_FALL, mk_x[i], 20, 0, 8); sfx(S_LOB); continue; }
    if (mk_k[i] == 2) { for (j = 0; j != 3; j++) shoot(SH_BLUE, mk_x[i], 100, 32, 26+j*12); sfx(S_BALL); continue; }
    fx_new(X_BOOM, mk_x[i], mk_y[i], 0, 0); quake(5); sfx(S_BOOM); for (j = 0; j != 2; j++) if (pl[j].act < A_TAG && NEAR(PXH(pl+j), mk_x[i], 18) && NEAR(chest(pl+j), mk_y[i], 22)) soldier_hurt(j, 1, mk_x[i] > PXH(pl+j));
  }
}
FN void fan(u8 k, u8 x, u8 y, u8 n, u8 step, u8 v) { u8 a; if (!hard && n > 2) n--; a = ang_to(x, y, px, py)-((u8)((n-1)*step) >> 1); while (n) { shoot(k, x, y, a, v); a += step; n--; } }
FN void ring(u8 k, u8 x, u8 y, u8 n, u8 v) { u8 a = rnd() & 63, s; if (!hard) n -= n >> 2; s = 64/n; while (n) { shoot(k, x, y, a, v); a += s; n--; } }
FN void help(u8 k, u8 x, u8 y, u8 max) { u8 i; if ((u8)(en_n-lc_n) < np+max) { i = alien_new(k, x, y, 0); if (i != 255) { sfx(S_SPAWN); en[i].c = y; } } }
FN void boss_move(void) { X += Vx; Y += Vy; }
FN void near_x(u8 to, u8 v) { i16 d; u8 e = who == 4 ? 58 : 46; if (to < e) to = e; if (to > (u8)(160-e)) to = 160-e; d = (i16)to-(G.w << 2)-bxs; Vx = d > 3 ? v : d < -3 ? -(i16)v : 0; }     /* its middle goes to column `to` */
FN void shock(u8 x) { quake(14); sfx(S_STOMP); fx_new(X_DUST, x-20, 101, 12, 0); fx_new(X_DUST, x+20, 101, 12, 0); shoot(SH_DROP, x-16, 98, 16, 34); shoot(SH_DROP, x+16, 98, 48, 34); if (rage) { shoot(SH_DROP, x-16, 98, 16, 22); shoot(SH_DROP, x+16, 98, 48, 22); } }
#define PX_(i) (ex[i])
#define PY_(i) (ey[i])
static const u8 w6[8] = { 0, 1, 2, 3, 4, 5, 0, 1 };
FN u8 six(u8 sp) { static u8 a, b; if (++b >= sp) { b = 0; if (++a == 6) a = 0; } return a; }
FN void tempest(u8 n) { u8 k = (who << 1)+(rage ? 1 : 0); storm_begin(k, 0); say(Y_STORM+k, 70); GO(n, 170); }

/* ---------------------------------------------------------------- 1 the Gatekeeper: a gate with an eye and two guns */
FN void b1(void) {
  u8 b = rage ? B1_SHUTB-B1_SHUT : 0, i;
  for (i = 0; i != 2; i++) if (!gone[i] && er[i+1] && !((tick+i*40+k_) & (rage ? 63 : 95))) { fan(i ? SH_DROP : SH_BLUE, PX_(i+1)-14, PY_(i+1), 1+rage+hard, 5, 28); sfx(S_RIFLE); }
  switch (st) {
    case 0: bo_f = B1_SHUT+b+((tick >> 5) & 1); if (!t) { GO(1, 22); sfx(S_GATE); } break;
    case 1: bo_f = B1_OPEN+b; if (!t) GO(2, 34); break;
    case 2: bo_f = B1_OPEN+b+1; if (!t) { k_++; if (k_ & 1) { GO(3, 80); } else tempest(4); } break;
    case 3: bo_f = B1_FIRE+b+((t >> 3) & 1); if (!(t & 15)) { fan(SH_DROP, PX_(0)-12, PY_(0), 3+rage, 6, 30); sfx(S_SPIT); } if (!t) GO(5, 60); break;
    case 4: bo_f = B1_FIRE+b+((t >> 3) & 1); storm_run(PX_(0)-10, PY_(0)); if (!t) { sto.on = 0; GO(5, 70); } break;
    case 5: bo_f = B1_OPEN+b+1; if (!t) { GO(0, rage ? 60 : 100); help(rage ? K_HOUND : K_MITE, 4, 104, 3); if (rage) help(K_WASP, 4, 50, 3); } break;
  }
  arm[0] = st == 0 ? 0 : st == 1 ? 4 : 8;
}
/* ---------------------------------------------------------------- 2 the Bulwark walks, aims, jumps */
FN void b2(void) {
  u8 m = cx;
  switch (st) {
    case 0: bo_m = px > m; near_x(px, 12+(rage << 2)); bo_f = B2_WALK+six(6); if (!(tick & 31)) { quake(3); sfx(S_STEP); } if (!t || (NEAR(px, m, 30) && t < 40)) { k_++; Vx = 0; switch (k_ & 3) { case 1: case 3: GO(1, 26); break; case 2: GO(3, 24); break; default: tempest(6); } } break;
    case 1: bo_f = B2_AIM; bo_m = px > m; if (!(t & 7)) sfx(S_LOCK); if (!t) { GO(2, 50+(rage << 3)); side = ang_to(PX_(1), PY_(1), px, py)-6; } break;
    case 2: bo_f = B2_FIRE+((t >> 2) & 1); if (!(t & 3)) { shoot(SH_DROP, PX_(1)+(bo_m ? 10 : -10), PY_(1), side, 40); side++; sfx(S_RIFLE2); } if (!t) GO(0, 70); break;
    case 3: bo_f = B2_CROUCH; if (!t) { i16 d; bo_f = B2_JUMP; Vy = -72; d = ((i16)px-m); Vx = d/3; GO(4, 255); sfx(S_CHARGE); } break;
    case 4: bo_f = B2_JUMP; Vy += 3; if (Vy > 0 && Y >= 16*16) { Y = 16*16; Vy = Vx = 0; bo_f = B2_LAND; shock(m); GO(5, 34); if (rage > 1) ring(SH_BLUE, m, 80, 12, 20); } break;
    case 5: bo_f = t > 14 ? B2_LAND : B2_IDLE; if (!t) { if (rage && (k_ & 4)) { k_ &= 3; GO(3, 14); } else GO(0, 60); } break;
    case 6: bo_f = B2_IDLE+((tick >> 4) & 1); storm_run(m, PY_(0)); if (!t) { sto.on = 0; GO(0, 60); } break;
  }
}
/* ---------------------------------------------------------------- 3 the Broodmother hangs above, drops her young, drops herself */
FN void b3(void) {
  u8 m = cx;
  switch (st) {
    case 0: bo_f = B3_IDLE+((tick >> 3) & 3); near_x(px, 11+(rage << 2)); Y = -10*16+(SY(tick) >> 1); if (!t) { k_++; Vx = 0; switch (k_ & 3) { case 0: case 2: GO(3, 34); mark(px, 96, 34, 9); sfx(S_SHRIEK); break; case 1: GO(rage ? 2 : 1, 40); break; default: if (k_ & 4) tempest(5); else GO(2, 44); } } break;
    case 1: bo_f = B3_SPIT+(t < 24); if (t == 22 || (rage && t == 8)) { fan(SH_DROP, PX_(0), PY_(0)+6, 5+rage, 5, 26); sfx(S_SPIT); } if (!t) GO(0, 70); break;
    case 2: bo_f = B3_LAY+((t >> 3) & 1); if (t == 30 || t == 16 || (rage && t == 4)) { help(rage > 1 ? K_LEAPER : K_MITE, PX_(1)+(t == 16 ? -14 : 14), 44, 4); shoot(SH_FALL, PX_(1), 40, t+16, 24); } if (!t) GO(0, 70); break;
    case 3: bo_f = B3_POUNCE; if (t > 12) near_x(px, 26); else Vx = 0; Vy = t < 10 ? -16 : 0; if (!t) { GO(4, 255); Vy = 40; } break;
    case 4: bo_f = B3_POUNCE+1; Vy += 6; if (Y >= 14*16) { Y = 14*16; Vy = 0; shock(m); if (rage) ring(SH_BLUE, m, 84, 10+rage+rage, 20); GO(6, 46-(rage << 3)); } break;
    case 5: bo_f = B3_SPIT+((t >> 4) & 1); Y = -10*16+(SY(tick) >> 1); storm_run(PX_(0), PY_(0)); if (!t) { sto.on = 0; GO(0, 60); } break;
    case 6: bo_f = B3_POUNCE+1; if (!t) GO(7, 255); break;
    case 7: bo_f = B3_IDLE+((tick >> 3) & 3); Vy = -28; if (Y <= -10*16) { Vy = 0; GO(0, 50); } break;
  }
}
/* ---------------------------------------------------------------- 4 the Railworm rises beside the train */
FN void b4(void) {
  static u8 n; i16 rest = (i16)(104-(G.h << 3)) << 4;
  switch (st) {
    case 0: Y = 112*16; bo_f = B4_IDLE; if (t == 39) { side = rnd() & 1; bo_m = side; X = side ? -10*16 : (i16)(170-(G.w << 3)) << 4; } if (t < 38 && !(t & 3)) { fx_new(X_DUST, (side ? 34 : 126)+(vrnd() & 31)-16, 100, 10, 0); quake(2); } if (!t) { GO(1, 255); sfx(S_HUGE); n = 0; } break;
    case 1: Vy = -46; if (Y+Vy <= rest) { Y = rest; Vy = 0; GO(2, 30); quake(8); } break;
    case 2: bo_f = B4_IDLE+((tick >> 3) & 3); if (!t) { n++; k_++; if (n > 3) GO(6, 255) else switch (k_ & 3) { case 0: tempest(5); break; case 1: case 3: GO(3, 50); break; default: GO(4, 26); sfx(S_ROAR); } } break;
    case 3: bo_f = B4_SPIT+((t >> 3) & 1); if (!(t & 7) && t > 6) { side = side; fan(t & 8 ? SH_DROP : SH_BLUE, PX_(0)+(bo_m ? 14 : -14), PY_(0)+4, 2+(t & 8 ? 1 : 0)+(rage > 1), 7, 30); sfx(S_SPIT); } if (!t) GO(2, 36); break;
    case 4: bo_f = B4_WIND; Vx = bo_m ? -6 : 6; if (!t) { GO(7, 26); } break;
    case 7: bo_f = B4_BITE+(t < 18); Vx = t > 12 ? 58 : t > 8 ? 0 : -58; if (!bo_m) Vx = -Vx; if (t == 14) { quake(10); sfx(S_STOMP); if (rage) fan(SH_BLUE, PX_(0), PY_(0), 5, 8, 24); } if (!t) { Vx = 0; X = bo_m ? -10*16 : (i16)(170-(G.w << 3)) << 4; GO(2, 40-(rage << 3)); } break;
    case 5: bo_f = B4_SPIT+((t >> 4) & 1); storm_run(80, 20); if (!t) { sto.on = 0; GO(2, 40); } break;
    case 6: bo_f = B4_IDLE; Vy = 52; if (Y > 110*16) { Vy = 0; GO(0, 44); } break;
  }
}
/* ---------------------------------------------------------------- 5 the Pale Brute: fists, jumps, ice */
FN void b5(void) {
  u8 m = cx, i;
  switch (st) {
    case 0: bo_m = px > m; near_x(px, 11+(rage << 1)+hard+hard); bo_f = B5_WALK+six(7); if (NEAR(px, m, 50) && t < 38 && py > 60) { Vx = 0; GO(1, 30); sfx(S_ROAR); break; } if (!t) { k_++; Vx = 0; switch (k_ & 3) { case 1: GO(3, 22); break; case 2: GO(6, 46); break; case 3: GO(3, 18); break; default: tempest(7); } } break;
    case 1: bo_f = B5_WIND; if (!t) { GO(2, 22); sfx(S_CHARGE); } break;
    case 2: bo_f = B5_PUNCH+(t < 16); Vx = t > 14 ? (bo_m ? 44 : -44) : 0; if (t == 14) { quake(12); sfx(S_STOMP); i = PX_(2); fx_new(X_DUST, i, 100, 12, 0); shoot(SH_DROP, i, 98, bo_m ? 48 : 16, 38); shoot(SH_DROP, i, 98, bo_m ? 44 : 20, 32); } if (!t) GO(0, 80); break;
    case 3: bo_f = B5_CROUCH; if (!t) { Vy = -80; Vx = ((i16)px-m)/3; GO(4, 255); sfx(S_POUNCE); } break;
    case 4: bo_f = B5_JUMP; Vy += 3; if (Vy > 0 && Y >= 16*16) { Y = 16*16; Vy = Vx = 0; shock(m); GO(5, 40); for (i = 0; i != 3+rage; i++) mark(px+(i << 5)-(rage ? 48 : 32), 24, 20+(i << 3), 1); } break;
    case 5: bo_f = t > 16 ? B5_LAND : B5_IDLE; if (!t) GO(0, 70); break;
    case 6: bo_f = B5_THROW+(t < 20); if (t == 19) { u8 a = ang_to(m, 34, px, py); for (i = 0; i != 3; i++) shoot(SH_FALL, m, 34, a+(i << 2)-4, 34); if (rage) ring(SH_BLUE, m, 34, 10, 20); sfx(S_LOB); } if (!t) GO(0, 60); break;
    case 7: bo_f = B5_IDLE+((tick >> 4) & 1); storm_run(m, 40); if (!t) { sto.on = 0; GO(0, 60); } break;
  }
}
/* ---------------------------------------------------------------- 6 the Choir: three mouths that take turns */
FN void b6(void) {
  u8 i, h; static const u8 seq[8] = { 0, 2, 1, 3, 2, 0, 1, 3 };
  arm[0] = arm[1] = arm[2] = 2;
  switch (st) {
    case 0: { static const u8 iw[4] = { 0, 1, 2, 1 }; bo_f = B6_IDLE+iw[(tick >> 4) & 3]; } if (!t) { side = seq[k_ & 7]; k_++; if (side == 3) { tempest(2); sfx(S_CHOIR); } else { GO(1, 84-(rage << 3)); sfx(S_CHOIR); } } break;
    case 1: h = side; bo_f = B6_LEFT+h; arm[h] = 9; if (t < 66 && !(t & 15)) { if (t & 16) fan(SH_DROP, PX_(h), PY_(h)+10, 3+rage, 6, 28); else ring(SH_BLUE, PX_(h), PY_(h)+8, 8+(rage << 1), 20); sfx(S_BALL); } if (!t) { GO(0, 30); if (rage) help(rage > 1 ? K_LEAPER : K_MITE, rnd() & 1 ? 6 : 154, 104, 2); } break;
    case 2: bo_f = B6_ALL+((t >> 4) & 1); for (i = 0; i != 3; i++) arm[i] = 8; storm_run(PX_(1), PY_(1)+6); if (!t) { sto.on = 0; GO(3, 50); } break;
    case 3: bo_f = B6_HURT; for (i = 0; i != 3; i++) arm[i] = 10; if (!t) GO(0, 40); break;
  }
}
/* ---------------------------------------------------------------- 7 the second Queen */
FN void b7(void) {
  u8 m = cx, i; i16 rest = 4*16;
  switch (st) {
    case 0: bo_f = B7_IDLE+((tick >> 4) & 3); near_x(80+(SX(tick >> 1) >> 1), 12); Y = rest+(SY(tick) >> 1); if (!t) { k_++; Vx = 0; switch (k_ % 5) { case 0: GO(4, 60); sfx(S_HUGE); break; case 1: GO(1, 70); break; case 2: case 4: bo_m = px > m; GO(2, 30); sfx(S_SHRIEK); break; case 3: tempest(5); } } break;
    case 1: bo_f = B7_RAISE+(t < 58); if (t < 56 && !(t & 15)) { for (i = 0; i != 2+rage; i++) mark(20+(rnd() & 127), 98, 26, 2); if (rage) fan(SH_DROP, PX_(1), PY_(1), 3+rage, 7, 26); sfx(S_BALL); } if (!t) GO(0, 60); break;
    case 2: bo_f = B7_RAISE; Vy = -10; if (!t) { i16 d = (i16)px-m; Vx = d > 60 ? 60 : d < -60 ? -60 : d; Vy = 46; GO(3, 40); sfx(S_CHARGE); } break;
    case 3: bo_f = B7_SWOOP+(t < 32); if (Vy > 0 && Y > 14*16) { Vy = 0; shock(m); } if (t < 18) { Vx = 0; if (Y > rest) Vy = -18; else Vy = 0; } if (!t) { Vy = 0; if (Y > rest+32) t = 6; else GO(0, 50); } break;
    case 4: bo_f = B7_SCREAM+(t < 50); if (t == 48) { flash(3, 150); quake(14); help(rage > 1 ? K_STALKER : K_HOUND, 6, 104, 3); help(K_HOUND, 154, 104, 3); if (rage) help(K_LEAPER, 80, 60, 4); gold_n = 0; } if (!t) GO(0, 60); break;
    case 5: bo_f = B7_CAST+((t >> 3) & 1); Y = rest+(SY(tick) >> 1); near_x(80, 10); storm_run(PX_(1), PY_(1)); if (!t) { sto.on = 0; GO(0, 70); } break;
  }
}

/* ---------------------------------------------------------------- what they share */
typedef struct { u16 hp; u8 np, a0, a1, a2, stun, die, nd, wx; } gi_t;      /* health; parts and what each lets through (eighths); pictures; what is in the air */
static const gi_t gi[7] = {
  { 1500, 3, 0, 8, 8, B1_OPENB+1, B1_DIE, 3, 1 }, { 2000, 2, 8, 6, 0, B2_STUN, B2_DIE, 3, 5 }, { 2100, 2, 8, 6, 0, B3_STUN, B3_DIE, 3, 7 }, { 2300, 2, 9, 5, 0, B4_STUN, B4_DIE, 3, 3 },
  { 2300, 3, 10, 6, 4, B5_STUN, B5_DIE, 3, 4 }, { 2700, 3, 2, 2, 2, B6_HURT, B6_DIE, 3, 7 }, { 3000, 3, 8, 10, 4, B7_STUN, B7_DIE, 4, 6 } };
static const gi_t *I;
void boss_start(u8 n) BANKED {
  u8 i; who = n; G = giants[n]; I = gi+n; bo_on = 1; aliens_clear(); fx_clear(); arena(); memset(mk_t, 0, 6); mk_n = 0; weather = I->wx;
  np = I->np; bo_hp = I->hp; if (!hard) bo_hp -= (bo_hp >> 2)+(bo_hp >> 4); if (co) bo_hp += bo_hp >> 1; if (gmode == 1) bo_hp += (bo_hp >> 3)*(depth >> 1); if (bo_hp > 9000) bo_hp = 9000; bo_max = bo_hp; pain = 0; rage = 0; k_ = 0; gone[0] = gone[1] = 0; ghp[0] = ghp[1] = 260; boss_bar = 44;
  arm[0] = I->a0; arm[1] = I->a1; arm[2] = I->a2; for (i = 0; i != np; i++) { en[i].kind = K_PART; en[i].flags = F_BOSS | F_HEAVY; en[i].hp = 999; er[i] = 0; } en_n = np;
  fs = 0; bo_sf = lf_ = 255; bo_m = bo_sm = 0; bo_f = 0; Vx = Vy = 0; X = (i16)G.col << 7; Y = (i16)G.row << 7; GO(ENTER, 200);
  if (!G.roam) { bxs = G.col << 3; bys = G.row << 3; GO(ENTER, 90); } else { Y = n == 3 ? 112*16 : -100*16; X = (i16)(144-(G.w << 3)) << 4; bxs = X >> 4; bys = Y >> 4; }
  for (i = 0; i != 40 && bo_sf == 255; i++) { film(); frame(); } colours(stages[stage].ap); memcpy(obp, obj_pal, 40); gore_pal();
}
FN void boss_in(void) {
  prey->inv = 20;
  if (!G.roam) { if (t == 80) { say(Y_BOSS1+who, 120); sfx(S_HUGE); } if (!(t & 15)) quake(4); if (!t) GO(0, 40); return; }
  if (who == 3) { if (t == 196) say(Y_BOSS1+who, 140); if (t == 150) GO(0, 44); return; }
  if (t == 190) { say(Y_BOSS1+who, 140); sfx(S_WARN); }
  if (t < 150) { i16 g = who == 1 || who == 4 ? 16*16 : who == 2 ? -10*16 : 4*16; if (Y < g) { Vy = who == 1 || who == 4 ? 70 : 30; bo_f = who == 1 ? B2_JUMP : who == 4 ? B5_JUMP : bo_f; } else { Y = g; Vy = 0; if (who == 1 || who == 4) { quake(18); sfx(S_BIGBOOM); fx_new(X_DUST, cx-24, 100, 14, 0); fx_new(X_DUST, cx+24, 100, 14, 0); bo_f = who == 1 ? B2_LAND : B5_LAND; } else quake(6); sfx(S_HUGE); GO(0, 50); } }
}
FN void dying(void) {
  u8 i;
  Vx = 0; if (who == 2 || who == 6) { Vy = Y < 12*16 ? 6 : 0; } else if (who == 3) Vy = (st == DEAD || t < 60) && Y < 112*16 ? 12 : 0; else Vy = Y < 16*16 && G.roam ? 40 : 0; if (who != 3 && Vy > 6 && Y+Vy > 16*16) { Y = 16*16; Vy = 0; }
  if (st == DEAD) { if (!t) gst = G_WIN; return; }                /* it goes on falling or sinking until it lies there */
  i = I->nd-1-(u8)(t >> 6); if (t >> 6 >= I->nd) i = 0; bo_f = I->die+i;
  if (!(t & 7)) { fx_new(X_BOOM, cx+(vrnd() & 63)-32, bys+(G.h << 2)+(vrnd() & 63)-32, 0, 0); quake(6); sfx(t & 8 ? S_BOOM : S_BIGGORE); if (gore && who > 1) gore_burst(cx+(vrnd() & 31)-16, bys+(G.h << 2), t & 8 ? 3 : 1); }
  if (!t) { flash(2, 14); quake(30); sfx(S_BIGBOOM); for (i = 0; i != 6; i++) fx_new(X_BOOM, cx+(SX(i*11) >> 1), bys+(G.h << 2)+(SY(i*11) >> 1), 0, 0); GO(DEAD, 110); }
}
void boss_hit(u8 i, u8 dmg, u8 how) BANKED {
  u16 d; if (st >= DIE || st == ENTER || i > 2) return; d = arm[i]; if (st == STUN) d += d < 4 ? 6 : d >> 1;
  if (!d) { if (!(tick & 3)) { sfx(S_CLINK); fx_new(X_SPARK, ex[i]-er[i], ey[i]+(vrnd() & 15)-8, 5, 0); } return; }
  d = (dmg*d) >> 3; if (!d) d = 1;
  if (who == 0 && i) { ghp[i-1] -= d; if (ghp[i-1] <= 0 && !gone[i-1]) { gone[i-1] = 1; fx_new(X_BOOM, ex[i], ey[i], 0, 0); fx_new(X_SMOKE, ex[i], ey[i]-8, 20, 0); sfx(S_BIGBOOM); quake(10); points(50); item_new(i == 1 ? I_CORES : I_MED, ex[i]-24, 60, 0); gold(0, 0, 255); } d >>= 1; }
  if (gore && who > 1 && !(tick & 1)) gore_hit(i, bo_m ? 16 : 48);
  bo_hp -= d; pain += d; points(1); if (!(tick & 3)) sfx(S_HIT); if (!pain_f) pain_f = 8;
  d = bo_hp < 0 ? 0 : (u16)bo_hp; { u16 m = bo_max/44; u8 b = m ? d/m : 0; if (b > 44) b = 44; if (d && !b) b = 1; if (b != boss_bar) { boss_bar = b; hud_new = 1; } }
  if (bo_hp <= 0) { bo_hp = 0; bo_open = 0; st = DIE; t = (u8)(I->nd << 6)-1; if (I->nd > 3) t = 255; sto.on = 0; gold(0, 0, 255); slow_t = 60; flash(1, 14); sfx(S_BIGBOOM); song(0); for (i = np; i != NE; i++) if (en[i].kind) alien_hit(i, 250, 0, H_ALL); mk_n = 0; memset(mk_t, 0, 6); points(250); return; }
  if (st == STUN) return;
  if (rage < 2 && bo_hp < (rage ? bo_max/3 : bo_max/3*2)) { rage++; pain = bo_max; sfx(S_ROAR); }
  if (pain > bo_max/5) { pain = 0; Vx = 0; sto.on = 0; GO(STUN, 130); bo_open = 1; gold(0, 0, 255); stop_t = 6; quake(16); flash(1, 5); sfx(S_BIGGORE); if (gore && who > 1) gore_burst(ex[i], ey[i], 5); points(100); if (hard && !(rnd() & 3)) item_new(I_CORE, cx, 60, 0); else item_new(I_MED, cx, 60, 0); }
}
/* while it is stunned a soldier can get at it by hand, once */
void boss_rip(void) BANKED {
  u16 d = bo_max/14; if (!bo_open || st != STUN) return; bo_open = 0; if (d > (u16)bo_hp) d = bo_hp; bo_hp -= d-1; pain = 0; ripped(cx, bys+(G.h << 2), 1); if (gore && who > 1) gore_burst(ex[pl[hand_].mark], ey[pl[hand_].mark], 9); gold(0, 0, 255); fx_new(X_BOOM, ex[pl[hand_].mark], ey[pl[hand_].mark], 0, 0); medal(MD_GIANT);
  { u8 i = 0; while (arm[i] == 0 && i < 2) i++; boss_hit(i, 1, H_HAND | H_ALL); } if (t > 50) t = 50;
}
void boss_next(void) BANKED { film(); }                      /* first in a step: the others take what it leaves of the blank */
void boss_step(void) BANKED {
  u8 i, r; soldier *q;
  if (t) t--;
  prey = pl+lead; if (co && (k_ & 1) && pl[lead ^ 1].act < A_DOWN) prey = pl+(lead ^ 1); px = PXH(prey); py = chest(prey); cx = (u8)(bxs+(G.w << 2));
  if (st == ENTER) boss_in(); else if (st >= DIE) dying();
  else if (st == STUN) {
    bo_f = I->stun+(who == 0 || who == 5 ? 0 : (tick >> 4) & 1); if (G.roam) { i16 g = who == 1 || who == 4 ? 16*16 : who == 3 ? (i16)(104-(G.h << 3)) << 4 : 8*16; Vy = Y < g-40 ? 36 : Y > g+60 ? -40 : 0; }
    if (!t) { bo_open = 0; Vy = 0; if (who == 2) GO(7, 255) else if (who == 3) GO(6, 255) else if (who == 6) { Vy = 0; GO(8, 255); } else GO(0, 40); }
  }
  else if (st == 8) { bo_f = B7_IDLE; Vy = -20; if (Y <= 4*16) { Vy = 0; GO(0, 40); } }
  else switch (who) { case 0: b1(); break; case 1: b2(); break; case 2: b3(); break; case 3: b4(); break; case 4: b5(); break; case 5: b6(); break; case 6: b7(); break; }
  if (G.roam) { boss_move(); if (who != 3) { if (X < -24*16) { X = -24*16; Vx = 0; } i = 184-(G.w << 3); if (X > (i16)i << 4) { X = (i16)i << 4; Vx = 0; } } bxs = X >> 4; bys = Y >> 4; }
  marks_step(); parts();
  if (pain_f && !PAL_BUSY) { pain_f--; if (G.roam && !light_t) { if (pain_f == 7) { copy_far(G.pb, G.p+64, bgp, 32); bg_new(); } else if (pain_f == 4) { copy_far(G.pb, G.p, bgp, 32); bg_new(); } } }
  if (st < STUN) for (i = 0, q = pl; i != 2; i++, q++) if (q->act < A_TAG && !q->inv && q->act != A_DASH) for (r = 0; r != np; r++) if (er[r] > 5 && !(who == 4 && r == 2 && st != 2 && st != 4) && NEAR(PXH(q), ex[r], er[r]-4) && NEAR(chest(q), ey[r], eh[r]-1)) { soldier_hurt(i, 1, ex[r] > PXH(q)); break; }
}
