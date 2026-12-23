#pragma once
/* screens and the cartridge's memory (src/ui.c) */
typedef struct { u8 magic, seq, stage, diff, wpn[2], hpmax[2], cur, marks[8]; u16 cores, owned, secs, kills; u32 score; u8 logs, deaths, sum[2]; } save_t;
typedef struct { u8 magic, seq, opt, ends, open; u16 run[2], rush[2]; u32 best[2]; u8 rank[2][7]; u8 sum[2]; } rec_t;
extern save_t __at(0xD600) sv; extern rec_t __at(0xD680) rec; extern u8 opt;
#define O_SHAKE 1
#define O_FLASH 2
#define O_MUSIC 4
enum { M_CONT, M_NEW, M_RUN, M_RUSH, M_PICK, M_LINK, M_OPT, M_EASY, M_HARD };
void ui_boot(void) BANKED; void ui_home(void) BANKED; u8 ui_title(void) BANKED; u8 ui_link(void) BANKED; void ui_story(u8 a, u8 b) BANKED; void ui_armoury(void) BANKED; u8 ui_over(void) BANKED; void ui_result(u8 mode, u16 n) BANKED; void ui_rank(void) BANKED;
u8 ui_pause(void) BANKED; void save_game(void) BANKED; void save_rec(void) BANKED;
extern u8 deaths, hurts, top_combo, s_logs;
