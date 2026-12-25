#pragma once
/* screens and the cartridge's memory (src/ui.c) */
#define N_BOON 10
enum { BN_HP, BN_DMG, BN_RATE, BN_LEECH, BN_SKY, BN_AIR, BN_FIND, BN_LIFE, BN_SAFE, BN_LAST };      /* what the soldiers can be given on the way */
extern u8 boon[N_BOON];
typedef struct { u8 magic, seq, stage, seg, diff, wpn[2], hpmax[2], cur, marks[8], boon[N_BOON]; u16 cores, owned, secs, kills; u32 score; u8 deaths; u8 sum[2]; } save_t;      /* stage: the next one, from 1; 0: no game */
typedef struct { u8 magic, seq, opt, ends, open, logs; u16 run[2], rush[2]; u32 best; u8 rank[2][7]; u8 sum[2]; } rec_t;      /* open: how many stages have been seen; rank: 0 none, 1 C .. 4 S */
typedef struct { u8 magic, seq; u16 got, rips; u8 sum[2]; } med_t;      /* medals: a block of its own, so that older saves stay good */
extern save_t __at(0xD600) sv; extern rec_t __at(0xD680) rec; extern med_t __at(0xD6C0) med; extern u8 opt; void save_med(void) BANKED; u8 medals(void) BANKED;
#define O_SHAKE 1
#define O_FLASH 2
#define O_MUSIC 4
#define O_GORE 48                                            /* 0 bloody, 16 brutal, 32 none */
#define O_BRUTAL 16
#define gore_next() ((opt & ~O_GORE) | ((opt & O_GORE) == 32 ? 0 : (opt & O_GORE)+16))
#define DOOR 99                                              /* seg: before the giant */
enum { M_CONT, M_NEW, M_RUN, M_RUSH, M_PICK, M_LINK, M_BOOK, M_OPT, M_EASY, M_HARD };
void ui_boot(void) BANKED; void ui_home(void) BANKED; u8 ui_title(void) BANKED; u8 ui_link(void) BANKED; void ui_story(u8 a, u8 b) BANKED; void ui_armoury(void) BANKED; u8 ui_over(u8 seg) BANKED; void ui_result(u8 mode, u16 n) BANKED; void ui_rank(u16 t) BANKED; void ui_boon(void) BANKED; u8 ui_doors(void) BANKED; void ui_log(u8 n) BANKED;
u8 ui_pause(void) BANKED; void save_game(void) BANKED; void save_rec(void) BANKED;
extern u8 first, deaths, s_deaths, hurts, top_combo, s_logs, mission;
void score_set(u32 v) BANKED;
