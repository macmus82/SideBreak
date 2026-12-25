#pragma once
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include <gb/isr.h>
#include <string.h>
typedef uint8_t u8; typedef int8_t i8; typedef uint16_t u16; typedef int16_t i16; typedef uint32_t u32;
typedef struct { u8 bank; const u8 *p; } far_t;
#include "assets.h"
#define ART(n) B_##n, A_##n              /* bank and address of a piece of art, always together */
#ifdef PROF
#define FN
#else
#define FN static
#endif

/* ---------------------------------------------------------------- fixed pages (the interrupts and the asm loops like them)
   Places are pixels of a ring of 256 x 256: the screen's corner is at camx, camy, and what lies more than a screen behind is
   what comes next. So all comparing is done with differences. */
extern u8 __at(0xC000) oam[160];
extern u8 __at(0xC100) vqb[256];      /* picture copies: bank, last line and vram bank, src hi lo, dst hi lo, work ram bank, blocks-1 */
extern u8 __at(0xC200) bgp[64];
extern u8 __at(0xC240) obp[64];
extern u8 __at(0xC280) hudb[64];      /* two rows of the status bar, 32 apart */
extern u8 __at(0xC2C0) cqb[16];       /* columns that get new colours */
extern u8 __at(0xC2D0) lyt[48];       /* two lists of what changes on the way down the screen: scx, scy, lcdc, next line */
extern u8 __at(0xC400) ex[16];        /* aliens as the bullets see them: middle x, middle y, half as wide (0: not there), half as high */
extern u8 __at(0xC410) ey[16];
extern u8 __at(0xC420) er[16];
extern u8 __at(0xC430) eh[16];
extern u8 __at(0xD000) cm[1024];      /* what each 8x8 cell of the ring is */
extern u8 __at(0xD400) ca[512];       /* the colours of the ring, column by column (16 rows) */
#define C_WALL 1
#define C_LEDGE 2                     /* from above only */
#define C_BAD 4                       /* burns, drowns */
#define C_ICE 8

/* ---------------------------------------------------------------- video */
void bg_new(void);
#define VQ_ROOM (co ? 62 : 80)                           /* what surely fits into one blank, in tiles, four more for each piece. The cable takes up to two and a half lines of it */
#define PAL_BUSY (ready && pal_g)                        /* the blank hasn't copied the last colours yet: hands off */
#define LC_GAME 0xE7                                      /* window map at 9C00, tiles at 8800, tall sprites */
extern volatile u8 ready, frames, pal_g; extern u8 tick, vq_t, vq_e, vq_h, vq_left, cq_t, cq_e, cq_h, pal_new, hud_new, hud_go, wy, due, ly_new, ly_n;
void settle(void); void post(void); u8 lines(void); u8 spent(void); extern u8 vq_b; extern u16 __at(0xC0A0) barn[4];      /* vq_b: the bank of work RAM the next pieces come from (1); barn: colours of the status bar */
#define P_BG 1
#define P_OB 2
void vq(u8 bank, u16 src, u16 dst, u8 n);          /* dst: bit 0 set = vram bank 1 */
void cq(u8 col);                                   /* column col of the map takes its colours from ca */
void ly_first(void); void ly_add(u8 line, u8 sx, u8 sy); void ly_last(void); extern u8 ly_x;      /* from this line on the picture is moved by sx, sy */
void frame(void);                                  /* show what was prepared, wait for the next frame */
void wait(u8 n);
void copy_far(u8 bank, const void *src, void *dst, u16 n); u8 peek_far(u8 bank, u16 src);
extern u8 on; void spr(u8 y, u8 x, u8 t, u8 a); void fig_draw(u8 y, u8 x); extern u8 *fd_p; extern u8 fd_t, fd_m, fd_a;

/* ---------------------------------------------------------------- numbers */
extern u16 rs, vrs; u8 rnd(void); u8 vrnd(void); u8 rndn(u8 n);
u8 ang_to(u8 x0, u8 y0, u8 x1, u8 y1);             /* 0-63, 0 down, clockwise: 16 left, 32 up, 48 right */
extern const i8 sn64[80];
#define SX(a) (-sn64[(a) & 63])
#define SY(a) (sn64[((a) & 63)+16])
u8 dist8(u8 x0, u8 y0, u8 x1, u8 y1); i8 mul6(i8 s, u8 k);
#define ABS(a) ((a) < 0 ? -(a) : (a))
#define NEAR(a, b, r) ((u8)((a)-(b)+(r)) < (u8)((r) << 1))
#define SCRX(x) ((u8)((x)-camx))                   /* where on the screen */
#define SCRY(y) ((u8)((y)-camy))
u8 cell(u8 x, u8 y);                               /* flags of the cell at a point */

/* ---------------------------------------------------------------- pads */
extern u8 pad[2], pad0[2], hit[2], let[2], lead, co, me, sides; extern u8 lk_on, lk_clock, lk_why; void pads(void); void link_stop(void); u8 link_try(void);

/* ---------------------------------------------------------------- soldiers */
enum { RUSK, VEY };
enum { A_RUN, A_PRONE, A_SLIDE, A_CUT, A_DASH, A_SLAM, A_LEAP, A_TAG, A_HURT, A_DOWN, A_OUT, A_COVER };      /* leap: at somebody who staggers; cover: has just been relieved and still shoots for a moment */
enum { W_PISTOL, W_SHOT, W_SAW, W_MACHINE, W_RIFLE, W_BAZOOKA, W_ROTARY, W_GREN, N_WPN };      /* on the badges: P S (a blade) M A B R G */
typedef struct {
  u16 x, y; i16 vx, vy;                                      /* feet, 8.8; speed in 1/256 of a pixel */
  u8 in, act, t, hp, hpmax, inv;                             /* pad; what they are doing, for how long; health; blinking */
  u8 dir, aim, gnd, coy, jb, an, mark;                       /* looks left; 0 ahead, 1 up and ahead, 2 up, 3 down and ahead, 4 down; on something; just left it; A pressed a moment ago; steps; whom the leap is for */
  u8 air, fire, sel, drop, ground;                           /* air moves left; steps since the last shot; SELECT held; falls through a ledge; what is underfoot */
  u8 wpn, mk, cool, rapid, beam, shield, kick, ba, hot, trig;    /* the weapon and how good it is; steps to the next shot; rapid fire; rounds of the army rifle still to come, in fours of steps; how fast the rotary gun turns (ba); a barrier, in fours of steps; steps the shots stay strong */
  u8 rest, shots, swap, miss, t2;                                    /* shots: counts them, for the weapon links */
} soldier;
extern u8 lives; void one_up(void) BANKED;                    /* how often both may fall and get up again on the spot */
extern u8 combo, combo_t; extern u8 mlist[2][32]; extern u8 mshown[2];
extern soldier pl[2]; extern u8 cur;
#define PXH(m) (((u8 *)&(m)->x)[1])
#define PYH(m) (((u8 *)&(m)->y)[1])
u8 chest(soldier *m) BANKED;                                      /* y of the one spot that can be hit */
#define FEVER 15                                             /* a chain this long makes the guns faster and stronger until it breaks */
#define STAGGER 8                                            /* alien.stun above this: it staggers, and can be finished by hand (only the big ones do) */
extern u8 fever, stag_t, rip_at, hand_, bo_open; void ripped(u8 x, u8 y, u8 big) BANKED; u8 reflect(u8 x, u8 y, u8 own) BANKED; void boss_rip(void) BANKED;
#define LINK(own) (pl[(own) ^ 1].hp ? pl[(own) ^ 1].wpn : 255)      /* what the partner carries gives something to this soldier's gun */
/* ---------------------------------------------------------------- contracts and medals: src/deeds.c */
extern u8 dare; extern u16 med_was; extern u8 rips, parries, grazes, deal, deal_st, medal_q; void deeds_new(void) BANKED; void deeds_step(void) BANKED; void deeds_end(u16 t) BANKED; void deeds_first(void) BANKED; void medal(u8 n) BANKED; u8 deal_now(void) BANKED; extern u8 dbg_god; void word_(u8 n, char *to) BANKED;
enum { MD_RIP, MD_BUTCHER, MD_FEVER, MD_CHAIN, MD_PARRY, MD_CLEAN, MD_GIANT, MD_SRANK, MD_DEAL, MD_ARMS, MD_LINK, MD_DEPTH5, MD_DEPTH10, MD_RUSH, MD_END, MD_HARD, N_MEDAL };

/* ---------------------------------------------------------------- aliens */
#define NE 12
typedef struct {                                             /* 32 bytes; src/fast.c knows these places. x, y: feet; speed in sixteenths of a pixel */
  u8 kind, st, t, dir; u16 x, y; i8 vx, vy; i16 hp;
  u8 an, shown, r, flags, at, tile, sz, pal;                 /* at: colours, 0 = not drawn; sz: pieces */
  u8 flash, stun, jolt, n, wall, a, b, c, gnd, cell, h, d; /* cell 255: it has no picture yet; jolt: steps until it has got over the last shot */
} alien;
extern alien __at(0xC700) en[NE]; extern u8 en_n, apal[3];
#define F_PLATE 1                                            /* nothing gets through the front */
#define F_FLY   2
#define F_HEAVY 4
#define F_GHOST 8                                            /* can't be hit now */
#define F_BOSS  16
#define F_MACH  32
#define F_HID   64
#define F_FIX   128                                          /* stays where it is */
#define K_PART 200                                           /* a part of a giant: only a place to hit */
#define CORPSE 249                                           /* alien.st: a soldier who has been hit flies backwards and is gone a moment later */

/* ---------------------------------------------------------------- shots */
#define NB 16
enum { B_NONE, B_TRACE, B_BALL, B_SAW = 4, B_ROCKET = 6, B_GREN };      /* a bullet, a pellet; from B_SAW on something happens to them in every step; the grenade alone may leave the screen and come back */
typedef struct { u8 k; u16 x, y; i8 vx, vy; u8 t, dmg, own /* whose (bit 0), and in the upper half which gun: HW_ */, hits, a, last, tile, at, ev; } bullet;
extern bullet __at(0xC600) bu[NB];
#define NS 32
enum { SH_NONE, SH_DROP, SH_FALL, SH_BLUE, SH_GOLD };         /* fall: heavy, comes down in a curve; gold: called off, it flies to the soldiers and charges the skyfire. +8: it has been near a soldier */
typedef struct { u8 k, t; i8 vx; u16 x; i8 vy; u16 y; } shot;
extern shot __at(0xC480) sh[NS]; extern u8 __at(0xC580) box[4]; extern u8 __at(0xC590) shl[NS];
#define NF 14
enum { X_NONE, X_MUZ, X_SPARK, X_GORE, X_BIT, X_SMOKE, X_RING, X_POP, X_BOOM, X_DUST };      /* pop: a small burst without a piece of video memory of its own */
typedef struct { u8 k, x, y, t, a, p, q, m; } effect;
extern effect __at(0xC300) fx[NF];
#define NP 6
enum { I_NONE, I_MED, I_CORE, I_HEART, I_LOG, I_CORES, I_GUN };
typedef struct { u8 k, x, y, t, a, vy, cell, sent; } item;     /* a: which weapon, or which log. sent: its badge is in video memory */
#define G_RAPID 9                                            /* badges that are no weapons: faster fire, a barrier, one more life */
#define G_BARRIER 10
#define G_ONEUP 11
extern item it[NP];
extern u16 cores, owned, kills, secs; extern u32 score; extern u8 logs, marks[N_WPN], diff, hard;

extern u8 wx_dx, wx_dy, wx_t, wx_a, wx_n, weather; void weather_draw(void);
extern u8 it_n, big_n, bu_sp; void fx_draw(void); void fx_clear(void); u8 fx_new(u8 k, u8 x, u8 y, u8 t, u8 a);
void soldiers_init(void) BANKED; void soldiers_step(void) BANKED; void soldier_hurt(u8 i, u8 dmg, u8 right) BANKED; void soldiers_place(u8 x, u8 y) BANKED;
void bullets_step(void) BANKED; void shoot_gun(soldier *m, u8 i) BANKED; void blast(u8 x, u8 y, u8 r, u8 dmg) BANKED;
void aliens_step(void) BANKED; void aliens_clear(void) BANKED; u8 alien_new(u8 kind, u8 x, u8 y, u8 arg) BANKED; void alien_hit(u8 i, u8 dmg, u8 ang, u8 how) BANKED; void alien_gone(u8 i) BANKED; void troop_think(void) BANKED;
#define H_GUN 7                                              /* what it was: how hard the body is pushed, and what comes off */
enum { HW_NONE, HW_PISTOL, HW_PELLET, HW_RIFLE, HW_MG, HW_ROTARY, HW_SAW, HW_BLADE };
#define H_PUSH 8
#define H_HAND 16
#define H_BLAST 32
#define H_ALL  128                                           /* plates don't help */
u8 item_new(u8 k, u8 x, u8 y, u8 a) BANKED; void items_step(void) BANKED;
/* shots of the aliens, storms, the skyfire: src/storm.c */
#define CH_FULL 240
#define NSTORM 21
typedef struct { u8 on; u16 left; struct { u8 a, s, c, n; } l[2]; } storm_t;
extern storm_t sto; extern u8 charge, gold_n, sky_t, sky_x, sky_y, near_t, capt; void shoot(u8 k, u8 x, u8 y, u8 ang, u8 v) BANKED; void shots_step(void) BANKED;
void gain(u8 n); void gold(u8 x, u8 y, u8 r) BANKED; void strike(u8 x, u8 y) BANKED; void storm_begin(u8 n, u16 t) BANKED; void storm_run(u8 x, u8 y) BANKED; void storm_step(void) BANKED; void storm_clear(void) BANKED; void captain_new(u8 i) BANKED; void captain_dead(u8 x, u8 y) BANKED;
u8 scan(u8 x, u8 y); u8 cell_get(u8 n); u8 cell_big(void); void cell_free(u8 c, u8 n); extern u8 cells[40], cell_was, cell_hot;
void copy32(const void *from, void *to); void bullets_fly(void); void shots_fly(void); void aliens_draw(void); void bullets_draw(void); void shots_draw(void);
extern u8 sh_ev, bu_ev, rot, shx, shy; extern u8 __at(0xFFD0) shot_look[10];

/* ---------------------------------------------------------------- the place */
extern u16 cam, cam_end; extern u8 camx, camy, stage, stop_t, slow_t, shake, light_st, light_t, gmode, goal, tide, up_;      /* cam: how far the screen has come; cam_end: how far it may */
void stage_load(u8 n) BANKED; void level_step(void) BANKED; void level_next(void) BANKED; void level_show(void) BANKED; void level_begin(u8 seg) BANKED; void light(u8 st) BANKED; void flash(u8 st, u8 t); void quake(u8 n); void colours(const u8 *c) BANKED;
enum { G_GO, G_HOLD, G_CAPT, G_BOSS, G_WIN, G_DEAD, G_QUIT, G_EXIT }; extern u8 gst;
extern u8 chk_seg; extern u16 tide_h; void arena_begin(u8 bank, const u8 *pal) BANKED;
extern u8 hit_y, zone_;                                      /* how high the shot is that hits somebody (0: all of him); where that is: 0 the head, 1 the body, 2 the legs */
/* ---------------------------------------------------------------- giants */
extern u8 depth; extern u8 bo_on, boss_bar; void boss_show(void) BANKED; extern i16 bo_hp, bo_max; void boss_start(u8 n) BANKED; void boss_step(void) BANKED; void boss_next(void) BANKED; void boss_hit(u8 part, u8 dmg, u8 how) BANKED;
extern u8 mk_n, mk_x[6], mk_y[6], mk_t[6];

void draw(void) BANKED; void boom_reset(void) BANKED; void hud_init(void) BANKED; void hud_step(void) BANKED; void say(u8 n, u8 t) BANKED; void points(u8 n) BANKED;
void fade_out(void) BANKED; void fade_in(void) BANKED; void play(void) BANKED;
enum { Y_NONE, Y_STAGE1, Y_STAGE2, Y_STAGE3, Y_STAGE4, Y_STAGE5, Y_STAGE6, Y_STAGE7, Y_BOSS1, Y_BOSS2, Y_BOSS3, Y_BOSS4, Y_BOSS5, Y_BOSS6, Y_BOSS7, Y_HOLD, Y_CLEAR, Y_GO, Y_CAPTAIN, Y_CHECK, Y_PATCHED, Y_STRONGER, Y_LOG, Y_CORES, Y_RAPID, Y_BARRIER, Y_SKYFIRE, Y_FULL, Y_LOST, Y_RUN, Y_G0, Y_G1, Y_G2, Y_G3, Y_G4, Y_G5, Y_G6, Y_G7, Y_H1, Y_H2, Y_H3, Y_H4, Y_H5, Y_H6, Y_H7, Y_H8, Y_H9, Y_H10, Y_TIDE, Y_STORM, Y_RIP = Y_STORM+14, Y_PARRY, Y_FEVER, Y_DEAL, Y_DEALOK, Y_D0, Y_MEDAL = Y_D0+6, Y_M0, Y_H11 = Y_M0+N_MEDAL, Y_H12, Y_H13, Y_H14, Y_ONEUP, Y_GETUP };
void snd_tick(void);
/* ---------------------------------------------------------------- blood: src/gore.c. Only pictures: the game never knows how much of it there is */
extern u8 gore, lc_n, gore_t, load; extern u8 cs_[NE];              /* 0 none, 1 blood, 2 brutal; the dead who are still about longer than the game itself keeps them; lines its last painting took; lines a step and its picture take in this fight; how each of the dead falls (128: such a one) */
extern u16 cols; extern u8 __at(0xDE80) sn_[32]; extern u8 __at(0xDEA0) uk_[32];      /* which piece (segs) each column of the map shows, and on the way up each row; there also which row of tiles it has */
void gore_opt(void) BANKED; void gore_new(u8 bank, const u8 *p, u8 mode, u8 top) BANKED; void gore_room(const giant_t *g) BANKED; void gore_pal(void) BANKED; void gore_set(void) BANKED; void gore_draw(void) BANKED;
void gore_hit(u8 i, u8 ang) BANKED; u8 gore_die(u8 i, u8 ang, u8 how) BANKED; u8 gore_body(void) BANKED; u8 gore_evict(void) BANKED; void gore_brass(u8 x, u8 y, u8 left, u8 big) BANKED; void gore_hero(u8 i, u8 right, u8 dead) BANKED; void gore_burst(u8 x, u8 y, u8 n) BANKED;
