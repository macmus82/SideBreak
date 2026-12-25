#pragma once
/* What src/gore.c (blood, and those who lose it) and src/shred.c (what comes off whom) share. */
enum { C_NONE, C_FALL, C_STAND, C_LEGS, C_CRAWL, C_DANCE, C_LIE, C_GONE };
enum { V_ALL, V_NOHEAD, V_NOARM, V_UPPER, V_LEGS, V_TRUNK };      /* what there still is of him: as in lying() in tools/gore.py */
enum { W_HEAD = 1, W_ARM = 2, W_ARMS = 4, W_LEGS = 8, W_RIBS = 16, W_GUTS = 32, W_EVERY = 61 };
typedef struct { u8 s, x, y, ang, pal, w, n, j, b, p; i8 vx; } fate;      /* the next thing to do (0: all is done); what comes off, how many lumps, drops and blots, how big a pool */
extern u8 cv_[NE], ct_[NE], cb_[NE], cp_[NE], soak, redder; fate *gore_fate(u8 x, u8 y, u8 ang) BANKED;
