# SIDEBREAK

A side-scrolling run-and-gun for the ModRetro Chromatic and other Game Boy Color hardware, for one player or two with a link cable. It is a
spinoff of [HIVEBREAK](https://github.com/macmus82/hivebreak) and [HIVEBREAK 2](https://github.com/macmus82/hivebreak2): two other soldiers,
the same night, and a second hive nobody was told about.

![Real play](docs/img/play.gif)

**Play it:** download [`dist/SideBreak.gbc`](dist/SideBreak.gbc) (4 MB, MBC5, battery save, Color only) and open it in a Game Boy Color
emulator, or put it on a cartridge that holds 4 MB.

![The title and the seven stages](docs/img/screens.png)

[Two minutes of play with sound](docs/gameplay.mp4)

Tested in SameBoy and on the Chromatic's own published core running as a simulation, but **not yet on a real console or over a real link
cable**. All testing was done by a bot; nobody has tuned it by hand yet.

## The story

The night Deepwell 9 burned, a relief ship was sent with two hundred soldiers. Over a moon called Verge something shot it down. One pod got
out. Two seats: Sergeant Bram Rusk, who doesn't talk, and Corporal Ilse Vey, who does. There is a light in the jungle, and under it
Site Thirteen, where the company kept what it never told anyone about.

Who is in front at the end decides how it ends. Find all seven hidden logs and it ends in a third way.

![Pictures from the story](docs/img/story.png)

## Controls

| Input | What happens |
|---|---|
| D-pad | Run, and aim in eight directions |
| Hold B | Fire |
| B right next to an alien | The blade. It turns shots into gold too |
| A | Jump; hold it to jump higher |
| A in the air, as Rusk | Ram through whatever is in the way. With DOWN: slam into the ground |
| A in the air, as Vey | Phase in any direction, through anything |
| DOWN | Lie down. Most shots go over you |
| DOWN + A | Slide under them; on a thin platform: drop through |
| Tap SELECT | The other soldier jumps in and hits everything near. The one who rests heals slowly |
| Tap SELECT when `S!` blinks | **Skyfire**: a beam from orbit goes from alien to alien, and every shot in the air turns to gold |
| Hold SELECT | Stand still and aim |
| B when the gun is too hot | Press it as the marker crosses the blue mark: the gun is ready at once and hits harder. Miss and it takes longer |
| START | Pause |

## What it adds to the old run-and-guns

- **Two soldiers in one life.** Rusk is slow, tough and rams; Vey is quick and slips through things. Swap at any moment, and the swap itself is an attack.
  When one falls the other one takes over; only when both are down is it over.
- **Health instead of one-hit deaths**, checkpoints, and as many tries as you need.
- **Being shot at pays.** A shot that passes close charges the Skyfire. Killing things near shots turns those shots into gold.
- **Guns with a temper.** Eight weapons that you keep: rifle, breach gun, dragon, arc rod, longbolt, ripsaw, swarm, frost gun. All of them run hot, and
  the jam is a chance if you hit the mark.
- **Chains.** Kill after kill without a pause: every tenth one is worth a hive core, and cores make your weapons better.
- **Upgrades.** After each stage you choose one of three out of ten, so no two runs are the same.
- **Captains and ambushes.** The way shuts until what comes at you is dead, and its leader brings a small storm of shots of its own.
- **Ranks from C to S** for every stage on both difficulties.

## Seven giants

![The seven giants](docs/img/giants.png)

Every stage ends with one. Each fills the air in its own way, and hurting one enough breaks its attack and turns every shot to gold.

## The game

- Seven stages: a jungle at dusk, the base, a flue to climb with acid rising below you, a train at night, a frozen store, the second hive and its heart.
  Then the way out.
- 20 kinds of aliens and machines, six captains, seven giants, 18 pieces of music.
- **Normal and Hard**, **Endless Run** (random stages, a giant after every third), **Boss Rush** (seven giants on the clock), and **Mission** (any stage once more).
- The game saves at every checkpoint, at every giant's door and after every stage, and survives being switched off in the middle of a save.

## Two players

Two consoles, a link cable, and the game on both. Choose LINK CABLE on both. Everything can be played together: the campaign, Endless Run and Boss Rush.
A fallen partner comes back after a few seconds and takes one health from the one who is still standing. If the cable comes out, each player goes on
alone.

![Two consoles, one fight](docs/img/coop.png)

## How it was tested

Everything here was measured on `dist/SideBreak.gbc` or on a build of the same code, with the scripts in `test/`:

- **Whole games.** A bot played six games from the title to an ending, with normal damage. Normal took it 15 to 22 minutes and 3 to 13 deaths, Hard 15
  and 27 minutes with 2 and 21 deaths.
- **Giants, first try, six fights each.** On Normal the bot won 4 to 6 of 6 against every giant. On Hard 1 to 6 of 6; the Pale Brute is the worst.
- **Speed.** Over a whole game 1 to 2 pictures in 100 are skipped, almost half of them in the last stage and on the way out (up to 6 in 100). With nine aliens on
  the screen it can be every other one for about a second. The game keeps its speed when that happens.
- **Two consoles.** Fifteen linked games, crystals up to 100 ppm apart: both sides stayed the same at every step that was compared.
- **Saves.** The power was cut at each of the 44 bytes of a save: the old or the new game was always there.
- **The Chromatic's core.** The opening of every stage and giant and eight places further on: nothing was drawn at a moment when the console would drop it.

What a bot can't say is whether it is fun. If something feels unfair, please open an issue.

## Building

    ./build.sh            quick build -> build/sidebreak.gbc
    ./build.sh release    thorough optimiser -> dist/SideBreak.gbc (about six minutes)

It needs GBDK-2020 4.5 (`GBDK_HOME`; by default the copy installed by the ModRetro Chromatic plugin) and Python 3 with numpy, scipy, numba and
pillow (`PYTHON`, by default `build/venv/bin/python`). The first build draws all pictures and plays all music, which takes some minutes more; after
that only what changed is made again.

| Folder | Contents |
|---|---|
| `src/` | The game, in C with some assembly |
| `tools/` | Scripts that draw every picture and make every sound, voice and song |
| `test/` | A bot that plays the game, and the tests |

The tests need the SameBoy core as a library: `test/sameboy_core/build.sh <SameBoy checkout>`.

| Script | What it does |
|---|---|
| `test/camp.sh` | six whole games at once |
| `test/war.py` | stages and giants, many at a time |
| `test/flow.py` | hurries through every mode and looks at every screen |
| `test/links.sh` | twelve games on two linked consoles |
| `test/save.py` | cuts the power at every byte of a save |
| `test/chroma.sh` | stages and giants on the Chromatic's own core, built with `test/chromatic_core/build.sh` |

## Credits

Everything here was made for this game; all graphics, music, sounds and voices are generated by the scripts in `tools/`. Built with
[GBDK-2020](https://github.com/gbdk-2020/gbdk-2020). Not connected with Konami or Contra.
