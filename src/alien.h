#pragma once
/* The alien being moved: a copy of it at a fixed place, where it is, and its prey. src/alien.c and src/troop.c (each in a bank of its own) share it. */
extern alien __at(0xC440) E;
#define e (&E)
extern u8 ei, x, y, s;                                       /* its number; its feet; how far from the left edge of the screen */
extern u8 px, py, pd, right;                                 /* the nearest soldier's chest, how far that is, and whether it lies to the right */
extern u8 died, look;                                        /* it is gone; which picture it shows */
extern u8 sh_i;
static void go(u8 v) { e->vx = e->dir ? -(i8)v : (i8)v; }
static void face(void) { e->dir = !right; }
static void hop(u8 v) { if (e->gnd) { e->vy = -(i8)v; e->gnd = 0; } }
static u8 edge(void) { u8 a = e->dir ? x-e->r-3 : x+e->r+3; return e->gnd && !((cell(a, y+3) | cell(a, y+11) | cell(a, y+19)) & (C_WALL | C_LEDGE)); }
static void lob(u8 ox, u8 oy, u8 tx, u8 T) {                     /* thrown so that it comes down at tx after T steps */
  i16 a = (i16)(u8)(SCRX(tx)+40)-(i16)(u8)(SCRX(ox)+40), b = (i16)(u8)(py-camy+40)-(i16)(u8)(oy-camy+40); shot *q;
  shoot(SH_FALL, ox, oy, 0, 0); q = sh+sh_i; if (q->k != SH_FALL) return; a = (a << 4)/T; b = (b << 4)/T-(i16)(T-(T >> 2)); if (a > 100) a = 100; if (a < -100) a = -100; if (b < -110) b = -110; q->vx = (i8)a; q->vy = (i8)b;
}
