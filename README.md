# SIDEBREAK

A side-scrolling run-and-gun in the manner of the old arcade ones, for the ModRetro Chromatic and other Game Boy Color hardware, for one
player or two with a link cable. It is a spinoff of [HIVEBREAK](https://github.com/macmus82/hivebreak) and [HIVEBREAK 2](https://github.com/macmus82/hivebreak2): two other soldiers,
the same night, a private army, and a second hive nobody was told about.

![Real play](docs/img/play.gif)

**Play it:** download [`dist/SideBreak.gbc`](dist/SideBreak.gbc) (4 MB, MBC5, battery save, Color only) and open it in a Game Boy Color
emulator, or put it on a cartridge that holds 4 MB.

![The title and the seven stages](docs/img/screens.png)

[Two minutes of play with sound](docs/gameplay.mp4)

Tested in SameBoy and on the Chromatic's own published core running as a simulation, but **not yet on a real console or over a real link
cable**. All testing was done by a bot, so how hard it feels to a person is a guess made from the numbers below.

## The story

The night Deepwell 9 burned, a relief ship was sent with two hundred soldiers. Over a moon called Verge something shot it down. One pod got
out. Two seats: Sergeant Bram Rusk, who doesn't talk, and Corporal Ilse Vey, who does. There is a light in the jungle, and under it
Site Thirteen, where the company kept what it never told anyone about.

Who is in front at the end decides how it ends. Find all seven hidden logs and it ends in a third way.

![Pictures from the story](docs/img/story.png)

## Choose your soldier

![The choice at the start: Rusk or Vey; and how each of them stands when left alone](docs/img/choose.png)

Every new game asks who goes in first. The other one stays with you, one tap on SELECT away.

| | |
|---|---|
| **Sgt. Bram Rusk** | Bare arms, a red headband and a jaw like a brick. Twin pistols, one heart more, and he rams through whatever is in the way |
| **Cpl. Ilse Vey** | Long fair hair, a teal flight suit and nerves of steel. A shotgun, and she phases through anything |

Leave them alone for a moment and they turn to you and pose: he with his legs planted wide and the gun held high, she with a hand on her hip. One button and they are ready again.

## Controls

| Input | What happens |
|---|---|
| D-pad | Run, and aim in eight directions |
| Hold B | Fire. A shot flies on to the edge of the screen; no gun runs hot or empty |
| B right next to an enemy | The blade. You keep running, and it turns shots into gold too |
| A | Jump; hold it to jump higher |
| A in the air, as Rusk | Ram through whatever is in the way. With DOWN: slam into the ground |
| A in the air, as Vey | Phase in any direction, through anything |
| DOWN | Lie down. Most shots go over you |
| DOWN + A | Slide under them; on a thin platform: drop through |
| Tap SELECT | The other soldier jumps in and hits everything near; the first one covers for a moment, then rests and heals slowly |
| Tap SELECT when `S!` blinks | **Skyfire**: a gunship's cannon goes from enemy to enemy, and every shot in the air turns to gold |
| Hold SELECT | Stand still and aim |
| B with a shot right in front of you | **Parry**: the shot flies back |
| B near a big one that reels (a **B** floats over it) | **Rip**: leap at it and tear it apart |
| START | Pause. A there: how much blood there is |

## The guns

![The eight guns at work](docs/img/guns.png)

Shoot the flying capsules and catch the badge. The same badge again makes the gun better, twice; another one changes the gun.

| Badge | Gun | How it shoots |
|---|---|---|
| P | Twin pistols | Left, right, left. What Rusk starts with; aim for the head |
| S | Shotgun | Five pellets in a fan. What Vey starts with. The better, the more pellets. Up close it leaves half a man, or nothing |
| a blade | Saw ripper | Throws a saw blade that cuts through everybody in its way, bounces off the walls and comes back |
| M | Machine gun | Twice as fast as the pistols, for as long as you hold B |
| A | Army rifle | Bursts of three. Each round goes through one body and into the next |
| B | Bazooka | Rockets that gather speed, and blow up a whole group |
| R | Rotary gun | Needs a moment to spin up; after that nothing stays whole in front of it |
| G | Grenade gun | Shells that fly in an arc, bounce, and burst |

Lead, steel and powder, nothing else.

**Every bullet moves the body it hits.** The head snaps back, the belly folds, a shoulder is spun round, depending on where it went in and from which side, and the body is pushed
the way the shot was going. While that lasts an ordinary enemy can't walk or shoot, so a stream of bullets keeps somebody busy until he drops. The big ones are only shaken. This is part of the game itself
and works with every amount of blood.

Three more badges have signs on them: **rapid fire** until you are hit, a **barrier** that throws back whoever you run into, and **one more life**.

## Who is in the way

The company's soldiers guard the place, and there are more of them than aliens: about 50 posted in every stage, and more who run in from both sides.
An ordinary one falls to one or two shots, is thrown back, and stays where he lands. Each kind shows what it is about to do, shoots seldom, and its shots are slow enough to
jump over.

| | |
|---|---|
| Runners | Come from both sides, hop over gaps and steps, never shoot, never stop |
| Riflemen | Stand, kneel or run in, take aim at where you are in one of five directions, then fire |
| Snipers | Sit behind sandbags. They can only shoot, and be shot, when they come up |
| Grenadiers | Throw to where you are now, so don't stay there |
| Commandos | Run, turn a somersault over your shots, land and fire |
| Jet troopers | Fly in, stay above you and shoot down |
| Shield bearers | Nothing gets through from the front until they put the shield aside to shoot |
| The big ones | A machine gun: one burst at the height of your chest, then one along the ground |

Behind them wait 17 kinds of aliens and machines.

## Blood

![The same moment with GORE off, BLOODY and BRUTAL; below, three more moments on BRUTAL](docs/img/gore.png)

How much of it there is, you choose: press START and then A, at any time, or go to OPTIONS on the title screen. It stays on the cartridge.

| GORE | |
|---|---|
| OFF | None at all. Whoever falls is gone with a puff |
| BLOODY | Wounds bleed, blood sticks to walls and floors, bodies stay where they fell, and now and then a head or an arm comes off |
| BRUTAL | How the game starts. Much more of it, and people come apart |

- **It stays.** Blood and bodies are painted into the ground itself, not drawn on top. So there is no limit to how much of it a screen can hold, and it is there until you have left it behind.
- **It flows.** It comes in strokes, as the heart beats, weaker each time. Pools spread, run over the edge and drip on whatever is below. Step into one and you leave footprints,
  and the more you fight up close, the redder your soldiers get.
- **The weapon decides,** on BRUTAL, and where it hit, and from how near. A pistol shot to the head takes it off. The shotgun takes a head or an arm from afar, and half the body or all of it up close. The saw takes what is
  at its height: the head, or it goes through the middle, and then either the legs stay standing for a moment or the upper half crawls on. Rockets, grenades and bare hands leave only pieces: heads, arms, legs, ribs, guts.
- **The dead can be shot to pieces.** Whoever is dead but still on his feet is held up by the bullets that go on hitting him: he jerks with each one, and each one may tear off some more, first the head or an arm,
  then what is left of the arms, then everything above the belt. He can be kept in the air the same way. The big ones burst in the end. Land on somebody who isn't quite dead and that's that.
- **Machines don't bleed,** and neither do the first two giants. Everything that lives does.
- **It is only a picture.** Nobody who is dead is in your way, and the bot below was hit about as often with each setting. With two consoles each player chooses for themselves; there, bodies
  fall at once instead of staggering on.

## What it adds to the old run-and-guns

![A rip, a parry, the barrier, Overdrive, back on your feet, the armoury, an upgrade, three doors](docs/img/moves.png)

- **Two soldiers in one life.** You choose who goes first. Rusk is tough and rams; Vey is quick and slips through things. Swap at any moment, and the swap itself is an attack.
  When one falls the other one takes over. When both are down you get up again where you are, four times in a stage on Normal and twice on Hard, and every 1-UP badge is one more.
- **Health instead of one-hit deaths**, checkpoints, and as many tries as you need. On Normal a fall into a pit costs no health.
- **Stagger and rip.** Wear a big one down and it reels. Tap B and your soldier leaps at it, tears it apart, is healed, and is thrown back into the air. Giants reel too:
  ripping one open costs it a fourteenth of its health.
- **Parry.** Swing the blade as a shot arrives and it goes back to whoever fired it.
- **Chains and Overdrive.** Kill after kill without a pause: a bar next to the number shows how long you have for the next one, and shots that miss you by a
  hair give you more time. Every tenth kill is worth a hive core. At 15 the guns fire faster and hit harder for as long as the chain holds.
- **Two guns at once.** The gun of the soldier who rests changes the gun of the one who fights. Eight guns, 64 pairs:

  | The partner carries | Your shots |
  |---|---|
  | Pistols, machine gun | come faster |
  | Shotgun | get two more pellets every third time |
  | Saw ripper | bring a saw blade with every eighth |
  | Army rifle | go through one more enemy |
  | Bazooka | burst at every sixth hit |
  | Rotary gun | hit harder |
  | Grenade gun | bring a grenade with every eighth |

- **Being shot at pays.** A shot that passes close charges the Skyfire. Killing things near shots turns those shots into gold.
- **Contracts.** Each stage has a job on the side: two rips, a chain of twenty, five parries, no more than two hits... It pays eight cores, and cores make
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
- Eight kinds of soldiers, 17 kinds of aliens and machines, six captains, seven giants, 18 pieces of music.
- **Normal**, for whoever wants to run and shoot, and **Hard**, where they are quicker and fire more; **Endless Run** (random stages, a giant after every third, and after each one a choice of three doors: a rest, better guns, cores, an upgrade, a dare that
  doubles all points, or a giant's lair), **Boss Rush** (seven giants on the clock), and **Mission** (any stage once more).
- The game saves at every checkpoint, at every giant's door and after every stage, and survives being switched off in the middle of a save.

## Two players

Two consoles, a link cable, and the game on both. Choose LINK CABLE on both. Everything can be played together: the campaign, Endless Run and Boss Rush.
A fallen partner comes back after a few seconds and takes one health from the one who is still standing. If the cable comes out, each player goes on
alone.

![Two consoles, one fight](docs/img/coop.png)

## How it was tested

`test/all.sh` runs everything below. It was run again and again, each time on a fixed game, until a whole round found nothing:

- **Every picture.** 178,000 pictures from every stage and giant were compared with what they should be, on Normal and Hard: every point of the ground
  with the map, every spot of blood with what was painted, and every tile and place of every figure, blast and badge with the art on the cartridge. More than a fifth of them with the ground shaking
  all the time. None was wrong.
- **Every move.** Every gun crosses the screen and hits, every badge does what it says, each kind of soldier in all seven stages, rip, parry, Overdrive, all eight weapon
  links, the lives, the pose of each soldier and the end of every giant: 74 of 74 do what they should. Among them how bullets
  move the living and shred the dead, each kind of death with each amount of blood, and changing the amount in the middle of a fight.
- **Who goes first.** Rusk and Vey were each chosen in all four modes that ask: the right one came in every time, 8 of 8.
- **Whole games.** A bot played six games from the title to an ending, with normal damage. It took 12 to 14 minutes each, on Normal and on Hard, and none had a game over.
- **First try, nine each.** Every stage and every giant nine times on Normal and nine times on Hard, three of them with each amount of blood: the bot won all 252. On Normal a stage
  cost it three to four hits on average, on Hard nine, and which amount of blood it was made no difference to speak of.
- **Speed.** The game always keeps its speed. When a moment is too full a picture is skipped: 2 to 4 in 1000 without blood, 20 to 24 in 1000 with it.
- **Two consoles.** Twelve linked games, crystals up to 100 ppm apart: both sides stayed the same at every step that was compared, though each had its own amount of blood.
- **Saves.** The power was cut at each byte of a save: the old or the new game was always there.
- **The Chromatic's core.** A few seconds from three places in every stage, and from every giant, up to BRUTAL: nothing was drawn at a moment when the console would drop it.

What a bot can't say is whether it is fun, and it never gets nervous: a person will be hit more often. If something feels unfair, please open an issue.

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
| `test/all.sh` | everything below except the last one, with some blood and with all of it |
| `test/moves.py` | every move, every gun, every kind of soldier and every giant's end, one at a time: does it do what it should? |
| `test/who.py` | the choice at the start: each soldier, in every mode that asks |
| `test/ground.py` | compares every point of the ground on the screen with the map, picture by picture; `SHAKE=1` lets the ground shake all the time, `GORE=0`, `1` or `2` sets the blood |
| `test/figures.py` | compares every figure, blast and badge with its art on the cartridge, picture by picture |
| `test/camp.sh` | six whole games at once |
| `test/war.py` | stages and giants, many at a time |
| `test/flow.py` | hurries through every mode and looks at every screen |
| `test/links.sh` | twelve games on two linked consoles |
| `test/save.py` | cuts the power at every byte of a save |
| `test/chroma.sh` | stages and giants on the Chromatic's own core, built with `test/chromatic_core/build.sh` |

## Credits

Everything here was made for this game; all graphics, music, sounds and voices are generated by the scripts in `tools/`. Built with
[GBDK-2020](https://github.com/gbdk-2020/gbdk-2020). Not connected with Konami or Contra.
