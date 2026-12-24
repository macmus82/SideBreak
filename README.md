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
| B near an alien that reels (a **B** floats over it) | **Rip**: leap at it and tear it apart, then on to the next one |
| B with a shot right in front of you | **Parry**: the shot flies back |
| A | Jump; hold it to jump higher |
| A in the air, as Rusk | Ram through whatever is in the way. With DOWN: slam into the ground |
| A in the air, as Vey | Phase in any direction, through anything |
| DOWN | Lie down. Most shots go over you |
| DOWN + A | Slide under them; on a thin platform: drop through |
| Tap SELECT | The other soldier jumps in and hits everything near; the first one covers for a moment, then rests and heals slowly |
| Tap SELECT when `S!` blinks | **Skyfire**: a beam from orbit goes from alien to alien, and every shot in the air turns to gold |
| Hold SELECT | Stand still and aim |
| B when the gun is too hot | Press it as the marker crosses the blue mark: the gun is ready at once and hits harder. Miss and it takes longer |
| START | Pause |

## What it adds to the old run-and-guns

![A leap, a rip, a parry, Overdrive, a contract, the armoury, three doors, medals](docs/img/moves.png)

- **Two soldiers in one life.** Rusk is slow, tough and rams; Vey is quick and slips through things. Swap at any moment, and the swap itself is an attack.
  When one falls the other one takes over; only when both are down is it over.
- **Health instead of one-hit deaths**, checkpoints, and as many tries as you need.
- **Stagger and rip.** Wear an alien down and it reels. Tap B and your soldier leaps at it, tears it apart and is thrown back into the air, with a cool gun
  and time for the next leap. Every fourth rip heals, and so does every big one. Giants reel too: ripping one open costs it a fourteenth of its health.
- **Parry.** Swing the blade as a shot arrives and it goes back to whoever fired it.
- **Chains and Overdrive.** Kill after kill without a pause: a bar next to the number shows how long you have for the next one, and shots that miss you by a
  hair give you more time. Every tenth kill is worth a hive core. At 15 the guns stop overheating for as long as the chain holds.
- **Two guns at once.** The gun of the soldier who rests changes the gun of the one who fights. Eight guns, 64 pairs:

  | The partner carries | Your shots |
  |---|---|
  | Rifle | come faster |
  | Breach gun | get two more pellets every third time |
  | Dragon | set aliens on fire |
  | Arc rod | send a spark on to the next alien |
  | Longbolt | go through one more alien |
  | Ripsaw | come back from walls |
  | Swarm | bring a rocket with every eighth |
  | Frost gun | chill until aliens freeze |

- **Guns with a temper.** All of them run hot, and the jam is a chance: hit the mark and the gun is ready at once.
- **Being shot at pays.** A shot that passes close charges the Skyfire. Killing things near shots turns those shots into gold.
- **Contracts.** Each stage has a job on the side: rip six, a chain of twenty, five parries, no more than two hits... It pays eight cores, and cores make
  your guns better.
- **16 medals** that stay on the cartridge. Each one gives you two more cores at the start of every new game.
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
- **Normal and Hard**, **Endless Run** (random stages, a giant after every third, and after each one a choice of three doors: a rest, better guns, cores, an upgrade, a dare that
  doubles all points, or a giant's lair), **Boss Rush** (seven giants on the clock), and **Mission** (any stage once more).
- The game saves at every checkpoint, at every giant's door and after every stage, and survives being switched off in the middle of a save.

## Two players

Two consoles, a link cable, and the game on both. Choose LINK CABLE on both. Everything can be played together: the campaign, Endless Run and Boss Rush.
A fallen partner comes back after a few seconds and takes one health from the one who is still standing. If the cable comes out, each player goes on
alone.

![Two consoles, one fight](docs/img/coop.png)

## How it was tested

`test/all.sh` runs everything below one after the other. It was run again and again, each time on a fixed game, until a whole round found nothing:

- **Every picture.** 172,000 pictures from every stage and giant were compared with what they should be, on Normal and Hard: every point of the ground
  with the map, and every tile and place of every soldier, alien, blast and badge with the art on the cartridge. More than a fifth of them with the ground shaking
  all the time. None was wrong. The version before this one failed the same tests in almost every stage.
- **Every move.** Rip, parry, Overdrive, cover fire, all eight weapon links and the end of every giant: 30 of 30 do what they should.
- **Whole games.** A bot played six games from the title to an ending, with normal damage. Normal took it 14 to 18 minutes and 0 to 3 deaths, Hard 19
  and 20 minutes with 5 and 7 deaths.
- **First try, three each.** On Normal the bot won 21 of 21 fights against giants and 18 of 21 stages; on Hard 19 of 21 fights and 5 of 21 stages. The last
  four stages on Hard were never won at the first try.
- **Speed.** The game always keeps its speed. When a moment is too full a picture is skipped: 4 in 1000 over all, at most 14 in 1000 in the last stage.
- **Two consoles.** Twelve linked games, crystals up to 100 ppm apart: both sides stayed the same at every step that was compared.
- **Saves.** The power was cut at each byte of a save: the old or the new game was always there.
- **The Chromatic's core.** The opening of every stage and giant: nothing was drawn at a moment when the console would drop it.

What a bot can't say is whether it is fun. If something feels unfair, please open an issue.

## Building

    ./build.sh            quick build -> build/sidebreak.gbc
    ./build.sh release    thorough optimiser -> dist/SideBreak.gbc (one to two minutes)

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
| `test/all.sh` | everything below except the last one, one after the other |
| `test/moves.py` | every move and every giant's end, one at a time: does it do what it should? |
| `test/ground.py` | compares every point of the ground on the screen with the map, picture by picture; `SHAKE=1` lets the ground shake all the time |
| `test/figures.py` | compares every soldier, alien, blast and badge with its art on the cartridge, picture by picture |
| `test/camp.sh` | six whole games at once |
| `test/war.py` | stages and giants, many at a time |
| `test/flow.py` | hurries through every mode and looks at every screen |
| `test/links.sh` | twelve games on two linked consoles |
| `test/save.py` | cuts the power at every byte of a save |
| `test/chroma.sh` | stages and giants on the Chromatic's own core, built with `test/chromatic_core/build.sh` |

## Credits

Everything here was made for this game; all graphics, music, sounds and voices are generated by the scripts in `tools/`. Built with
[GBDK-2020](https://github.com/gbdk-2020/gbdk-2020). Not connected with Konami or Contra.
