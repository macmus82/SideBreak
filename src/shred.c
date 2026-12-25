#pragma bank 4
#include "sb.h"
#include "snd.h"
#include "gore_kinds.h"
#include "gore.h"
/* Which weapon it was, how near, and where it hit: that decides what comes off, and how somebody dies. */
/* -> how he falls, 0: like always, 255: nothing is left of him */
u8 gore_die(u8 i, u8 ang, u8 how) BANKED {
  alien *a = en+i; u8 near_, bx = ex[i], by = ey[i], k = a->kind, r = vrnd(), c = C_FALL, v = V_ALL, w = how & H_GUN, big = a->sz > 6, all = 0, z; fate *f;
  near_ = NEAR(bx, PXH(pl+lead), 44); if (near_ && soak < 96) { soak += gore << 1; if (!(soak & 0x0E)) redder = 1; }
  ct_[i] = cb_[i] = cp_[i] = 0; cv_[i] = 0; z = zone_;
  f = gore_fate(bx, by, ang); f->j = gore+1;
  if (!gp_[k]) { f->n = gore > 1 ? big ? 5 : 3 : big ? 3 : 1; f->b = gore+1; f->p = big ? 26 : 10; if (big && gore > 1) f->w = W_RIBS | W_GUTS; return C_FALL; }      /* no soldier: it bursts */
  if (gore > 1) {
    if (how & H_BLAST || ((how & H_HAND) && !w)) all = 1;
    else switch (w) {
      case HW_PISTOL: if (!z) { v = V_NOHEAD; c = r < 150 ? C_STAND : C_DANCE; } else c = z == 2 && r < 70 ? C_CRAWL : C_DANCE; break;
      case HW_PELLET: cp_[i] = 1; if (near_) { if (r < 110) all = 1; else if (r < 160) c = C_LEGS; else v = r < 200 ? V_UPPER : z ? V_NOARM : V_NOHEAD; } else if (!z) v = V_NOHEAD; else if (r < 170) v = V_NOARM; break;
      case HW_RIFLE: cp_[i] = 1; if (!z) { v = V_NOHEAD; if (r < 100) c = C_STAND; } else if (z == 2 && r < 150) c = C_CRAWL; else if (r < 150) v = V_NOARM; else c = C_DANCE; break;
      case HW_MG: c = C_DANCE; if (!z && r < 130) v = V_NOHEAD; else if (r < 150) v = V_NOARM; break;
      case HW_ROTARY: c = C_DANCE; if (!z) v = V_NOHEAD; else if (r < 170) v = V_NOARM; break;
      case HW_SAW: c = z ? z == 1 ? C_LEGS : C_CRAWL : C_STAND; break;
      case HW_BLADE: c = r < 150 ? C_STAND : C_LEGS; break;
      default: v = V_NOARM;
    }
    if (big && c != C_DANCE && r < 200) all = 1;
  } else if (how & H_BLAST) { cp_[i] = 1; f->n = 2; v = r < 110 ? V_NOHEAD : V_NOARM; }
  else switch (w) {
    case HW_PELLET: cp_[i] = 1; if (near_) v = z ? r < 140 ? V_NOARM : V_ALL : V_NOHEAD; break;
    case HW_RIFLE: cp_[i] = 1; if (!z && r < 140) v = V_NOHEAD; break;
    case HW_PISTOL: case HW_MG: case HW_ROTARY: c = C_DANCE; if (!z && r < 50) v = V_NOHEAD; break;
    case HW_SAW: if (z) v = V_NOARM; else c = C_STAND; break;
    case HW_BLADE: c = C_STAND;
  }
  if ((!a->gnd && !(a->flags & F_FIX) && k != K_SNIPER) || k == K_JET || co) { if (c == C_STAND) v = V_NOHEAD; if (c == C_LEGS || c == C_CRAWL) all = 1; c = C_FALL; }      /* in the air nobody stands; and two consoles must agree on where he is */
  f->pal = a->pal; f->b = gore+1; if (cp_[i]) f->vx += f->vx/2;
  if (all) { f->w = W_EVERY; f->n = big ? 6 : 3; f->j = 3; f->b = 4; f->p = 26; f->vx += f->vx/2; fx_new(X_GORE, bx, by, 9, 0); sfx(S_BIGGORE); return co ? C_GONE : 255; }
  switch (c) {
    case C_STAND: v = V_NOHEAD; break;
    case C_LEGS: f->w = W_HEAD | W_ARMS | W_RIBS | W_GUTS; f->n = 1; v = V_LEGS; break;
    case C_CRAWL: f->w = W_LEGS; f->p = 20; v = V_UPPER; break;
    case C_DANCE: cb_[i] = 12+(r & 7); cp_[i] = z == 2 ? 1 : z << 1; break;
    default: if (v == V_UPPER) { f->w = W_LEGS | W_GUTS; f->n = 1; }
  }
  if (v == V_NOHEAD) { if (r & 1) f->w = W_HEAD; else f->n += 3; } if (v == V_NOARM) f->w = W_ARM;      /* a head comes off, or there is nothing left of it */
  cv_[i] = v; return c;
}
