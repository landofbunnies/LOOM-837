# LOOM-8 on the M-Vave SMK-37

LOOM-837 builds LOOM-8 for the M-Vave SMK-37 Pro, the SMK-37 Elite and the MKE-P37. These three are one board sold
under three model names, and the Donner Starrykey 37 Play takes the Pro package. The FM-1 build is unchanged. All of
the SMK-37's code sits behind `BOARD_SMK37`, and `smk37/verify_fm1.sh` checks that the FM-1 firmware is
byte-identical to upstream LOOM-8's.

The facts about the hardware come from [fm1-to-smk37](https://github.com/genkigenki/fm1-to-smk37) by genkigenki,
and the board layer follows genkigenki's SMK-37 layer for Felucca.

**Status:** LOOM-837 runs on an SMK-37 Elite. The Pro and MKE-P37 packages are built from the same code, but nobody
has tried them on a unit yet.

## Controls

Every hint, help card and message on the SMK-37 uses the control's name as it is printed on the panel. The
[LOOM-8 manual](docs/MANUAL.md) uses the FM-1's names, so read it alongside this table.

| SMK-37 control | FM-1 name in the manual | Notes |
| --- | --- | --- |
| SEQ PLAY | PLAY | It lights green while playing and red while recording. |
| SEQ REC | REC | |
| PATCH | HOME | It opens Arrange, works as the shift key, and answers "no" to a question. |
| CHORD | ENV | |
| NOTE REPEAT | LFO | |
| SCALE | SEL | It opens the page's list and answers "yes" to a question. |
| PARA | EDIT | |
| FX, ARP, SEQ | FX, ARP, SEQ | |
| GLOBE | GLO | |
| BT | SAVE | If you hold it alone for about a second and let go, it opens Setup's MIDI settings. |
| OCTAVE- and OCTAVE+ | OCT- and OCT+ | |
| < and > | SELECT | They step through the pages and lists, as SELECT does, but they never change the tempo. |
| KNOB BANK | (none) | It shows the page's next page and goes back again, and it stays lit while you are there. On ARP's pages with the random player, and on SEQ's Steps and Bar pages, it holds the seeds and the dice instead (see below). |
| FADER BANK | (none) | It switches the faders between four banks: bank A sets the levels of T1 to T4, bank B the levels of T5 to T8, bank C the sends to FX I, and bank D the sends to FX II. It is lit on every bank except A. |
| K1 | MASTER | While it turns, the header shows a volume bar. |
| K2 | SELECT | |
| K3 | ALGORITHM | |
| K4 | PRESETS | On SEQ's Steps and Bar pages, it steps through the track's sounds. On a kit track, it steps through the kits instead, on the PARA pages as well. On COND and THROW, which have no sounds, it does nothing on those pages. |
| K5 to K8 | KNOB 1 to KNOB 4 | On SEQ's Steps and Bar pages, K5 picks the pattern. |
| The 16 pads | The 16 white keys' jobs | The pads are the steps, the scenes, the save slots, the throws and the other tiles. Pads 1 to 8 are the top row, and the pads light in the track's colour. |
| Keys F3 to G5 | The FM-1's keys | These keys play with velocity, and they always play notes. Wherever the FM-1's white key would be a tile, the pad does that job instead. |
| Black keys | Black keys | They do what the FM-1's black keys do: they pick tracks on Mix, a kit's keys, bars, and scene mutes. |
| Keys C3 to E3 and G#5 to C6 | (none) | These keys play more notes. On a kit track, they play the kit's sounds: the kick, snare, hat, open hat and clap on the low keys, and the next five sounds on the high keys. |
| FADER 1 to 4 | (none) | They set the bank's four values. A fader does nothing until it actually moves. |
| Pitch wheel | (none) | It bends the track on the screen by the bend range set on its Play page. |
| Mod wheel | (none) | It adds vibrato to the track on the screen, up to a quarter tone either way. When the track's LFO is on, it also raises the LFO's amount up to the maximum. |

The wheels do nothing until you really move them. The pitch wheel learns its centre wherever it comes to rest, so a
resting wheel never bends a track. KNOB BANK, FADER BANK, < and > have no help cards, because the FM-1 has no such
buttons. The HELP CARDS setting turns every help card off or on, and it stays the same across projects. To find it,
press GLOBE, go to Setup and press SCALE; it is in the LOOM-8 section.

To calibrate the hardware, hold OCTAVE- and OCTAVE+ while you turn the keyboard on. The calibration then teaches
each button and knob by its printed name.

## What the SMK-37 build adds

### Inserts per pattern

On FX's Insert 1 and Insert 2 pages, SCALE's list has a THIS PATTERN setting. It turns the insert on or off while
this pattern plays, and each pattern keeps its own setting. The effect itself and its knobs still belong to the
track. The switches are stored in the pattern (in the top bits of its shape and quantise values), so a project
carries them with it. A project made on an FM-1 has every insert on. If you take a project back to an FM-1, a
pattern with an insert turned off plays its quantise and shape at 100.

### Recording a player

With the arp, the strum or the random player on, record as you normally would, either by holding SEQ REC or by
holding SEQ REC and pressing SEQ PLAY. LOOM-837 writes what the player plays, not the keys you hold. Those steps then
play exactly as written and bypass the player, so the loop stays as you heard it while the player carries on. The
arp's notes that came from the pattern's own steps are not written a second time. On a track that follows the
conductor, the conductor's shift is applied again to what was recorded.

### Seeds

The random player's phrase comes from two four-digit seeds, one for the notes and one for the rhythm. The Players
page always shows them, for example "NOTES: 4207  RHYTHM: 0815", and a held seed is drawn brighter. At the end of
each phrase, the pitch % and rhythm % settings decide whether each seed moves on to a new one.

You can type the seeds from SCALE's list, which has NOTES SEED, RHYTHM SEED and COMBINED SEED (which sets both to the
same number). K5 to K8 set the four digits, SCALE confirms the seed and restarts the phrase, and PATCH leaves without
changing anything. Each track starts from its own seeds: T1 from 1111, T2 from 2222, and so on.

On ARP's first three pages, each tap of KNOB BANK moves the hold to the next setting: both seeds held, the notes
held, the rhythm held, and nothing held. KNOB BANK stays lit while either seed is held, and a held seed never moves
on. To go back to earlier seeds, hold KNOB BANK and press <, which reaches up to 16 seeds back. Pressing > moves
forward again. Each pair you step to is held as it comes.

### Dice

Everything else that is left to chance on a track rolls from a four-digit code, and a new code is drawn every loop.
That covers a step's chance, the random tricks, random jumps and bends, ratchets, and the jitter groove. On SEQ's
Steps and Bar pages, a tap of KNOB BANK holds the current code and lights the button, so every loop rolls the same
way. Another tap lets the dice roll freely again. While you hold KNOB BANK, < and > step backward and forward
through the codes of earlier loops.

The project keeps each track's seeds, dice and holds. An FM-1 plays such a project with its own random choices.

### Band seeds

RANDOMIZE PRESETS and a new project both show the seed of the band they made. BAND FROM SEED, in PATCH's list, makes
the same band again from a seed you type.

### Six more kits

LOOM-837 adds six kits, which come after Twill in the KIT list (press PARA on a kit track, then SCALE). Each one is
built from the drum models, so none of them takes room in the sample bank.

| Kit | Style |
| --- | --- |
| Corduroy | This is an 808-style kit with a long, deep kick, long tuned toms, a cowbell and a "hey". |
| Tweed | This is a dusty boom-bap kit with a crushed kick, a rim on the clap's key, a wood knock and LOOM-8's vinyl. |
| Flannel | This is a hand-percussion kit with a felt kick, a slap, shaken hats, a finger snap, congas, a paper hit and a knock. |
| Lurex | This is an electro kit with a swept kick, a noisy snare, laser toms, a sub drop and an FM zap. |
| Chiffon | This is a soft kit with a quiet kick and snare, brushed hats, mellow tones, a reverse-cymbal swell and a long bell. |
| Gingham | This is a jungle kit with a tight kick, a high cracking snare, a ghost snare, a ride and a "hey". |

Keys 1 to 11 keep the default kit's roles (kick, snare, hat, open hat, clap, low tom, high tom, conga, shaker,
string and FM), so any pattern plays sensibly on any kit.

### Five one-shots

LOOM-837 includes five one-shots made for these kits: hey, swell, subdrop, knock and paper. They were synthesized
from scratch by `tools/smk_oneshots.py`, with no recordings involved, and they live in `smk37/sounds/`. The kits
play them as user samples 1 to 5, so they must be loaded in that order (see Install, below). Until they are loaded,
the keys that use them are silent. Together they take about 16 KB of the sample bank, which leaves about 4.5 KB
free. You can also play any of them from the sample engine.

## Using a computer: presets, USB audio and MIDI

- **Presets.** charlesvestal's LOOM-8 page, <https://charlesvestal.github.io/fm1-loom/>, saves and loads presets
  while the SMK-37 is connected by USB. It needs Chrome or Edge.
- **USB audio.** As on the FM-1, the SMK-37 appears to a computer as a ten-channel audio input at 44.1 kHz. The
  master is on channels 1 and 2, and tracks 1 to 8 are on channels 3 to 10, each on its own channel. Setup's USB
  AUDIO setting sets the level, as the manual's "USB" section describes.
- **MIDI.** MIDI works over USB and Bluetooth, as on the FM-1. Each track uses its own channel (T1 on channel 1
  through T8 on channel 8), and LOOM-837 sends and receives clock and CCs and sends scene changes. The settings are
  on the Setup page. To reach them, either hold BT for about a second and let go, or press GLOBE, go to Setup with <
  and > (or K2), and press SCALE for its list. The list holds CLOCK, NOTES, CC IN, CC OUT, SCENES OUT, USB AUDIO and
  Bluetooth MIDI. A track's own MIDI OUT setting is in PARA's SCALE list. There is no MIDI input on the TRS jack.

## Differences from LOOM-8

Everything not listed here works as LOOM-8's manual describes it.

### Controls

The controls table above lists every control. These are the differences in how they behave:

- The screen uses the SMK-37's printed names, not the FM-1's.
- On SEQ's Steps and Bar pages, K4 steps through the track's sounds. On LOOM-8, PRESETS picks the pattern there and
  steps through sounds only while SEQ is held. On the SMK-37, K5 picks the pattern, as KNOB 1 does on LOOM-8, so K4
  is free for the sounds. On COND and THROW, K4 does nothing on those pages.
- On a kit track's Steps and Bar pages, K4 steps through the kits: first LOOM-8's, then the six above, and then your
  saved kits. Each kit loads as soon as you reach it, and the list starts from the kit the track already has. Undo
  brings the previous kit back. On LOOM-8, PRESETS picks the drum key to edit on these pages; on the SMK-37, the
  black keys do that, as does holding SEQ and pressing a key. While you hold a step, K4 still steps through that
  step's sounds.
- On a kit track's PARA pages, K4 also steps through the kits. On LOOM-8, PRESETS picks the drum key there, and on
  the SMK-37 the black keys still do. On those pages, holding SEQ makes the pads play the kit without writing steps,
  just as holding PARA does, and you stay on the PARA page when you let go.
- Holding BT for about a second opens Setup's MIDI settings. LOOM-8 has no shortcut for them.
- Setup's HELP CARDS setting turns the help cards off. LOOM-8 has no such setting.
- The pads, the faders, the extra keys and the two wheels belong to the SMK-37, and the controls table describes
  them. The mod wheel adds vibrato to the track on the screen and raises that track's LFO amount towards the top,
  and the saved amount comes back when the wheel returns to rest. GLOBE's Debug page reports both wheels, and each
  must read 0 at rest.
- The start screen reads "LOOM-837", with "LOOM-8 by charlesvestal" and "for SMK-37s" beneath it.

### Features that LOOM-8 does not have

Inserts per pattern, recording a player, seeds, dice and band seeds are LOOM-837's own. They are described above.

LOOM-837 also has three more throws, on the keys that are idle on LOOM-8's Throws page. Each one acts on every track
at once. From a track's own page, holding PATCH and pressing the key aims it at that track alone.

| Key | Throw | What it does while you hold it |
| --- | --- | --- |
| Pad 15 | Freeze | No new notes or hits play, and the notes already sounding keep sounding. When you let go, the held notes end and the pattern carries on in time. |
| The last black key (F#5) | Reverse | The steps play backwards from the step that is playing. When you let go, each track comes back in time, as it does after a stutter. |
| Pad 16 | Tape stop | The pitch falls and the filter closes over about a second, as if a tape were slowing to a stop, and then the sound goes silent. When you let go, it starts again at once, in time. |

Like the other throws, they work with K5's latch and can be recorded onto the THROW track's steps.

### Samples

- The user sample bank holds **132 KB**, compared with 200 KB on LOOM-8's FM-1. The SMK-37's flash also has to keep
  the unit's calibration, its Bluetooth pairing and the stock firmware's resources, which LOOM-837 never writes, and
  the code for the SMK-37's panel takes 16 KB more.
- LOOM-8's own sounds (the factory set, which holds the kits' drums, the instruments, the sweep and the vinyl) take
  about 109 KB of the bank, just as on the FM-1. That leaves about 21 KB for your own samples and wavetables, which
  is about 1.8 seconds at 22050 Hz or 3.6 seconds at 11025 Hz. The FM-1 has about 90 KB left over.
- The break pack, at about 86 KB, does not fit beside the factory set. You can load it instead of the factory set,
  or load shorter breaks of your own.
- The sample sections of LOOM-8's web pages (the Samples page, and the samples part of the Backup page) are made for
  the FM-1's bank, and the SMK-37 refuses what they send. Use `tools/loom_samples.py` instead, as described below. It
  finds the SMK-37's bank by itself, and its `build`, `syx` and `extract` commands take a `--smk37` option. The
  Presets page works just as it does on the FM-1.
- For the same reason, you set a sample's custom slice points on the keyboard's Slices page rather than on LOOM-8's
  Samples web page. The Slices page works as it does on the FM-1: hold a key on the keybed to pick the slice it plays,
  then press OCTAVE+ to split it or OCTAVE- to merge it.
- One sample can be at most about 72 KB, because the bank is split across three areas of flash and a sample must fit
  in one of them. That is about 35 seconds at 4000 Hz.

### Hardware

- There is no MIDI input on the TRS jack, because its pin is used as a row of the key matrix.
- There is no headphone switch and no SD card.

### Installing

- The sounds and the resources are installed with their own commands, as described under Install below. LOOM-8's web
  installer is made for the FM-1.
- The SMK-37's flash is laid out differently from the FM-1's, so a full flash image does not carry over between the
  two. A project made on the SMK-37 still opens on an FM-1.

## Build

Building works as it does for the FM-1 (see `BUILDING.md`), except that you name the board and the model:

```
smk37/apply_patches.sh                       # the SMK-37's changes to base/ and base/bsp/ (once, after a clone)
BOARD=smk37 MODEL=elite ./build.sh           # app/build-smk37-elite/loom-smk37-elite.fwsc
BOARD=smk37 MODEL=pro   ./build.sh           # app/build-smk37/loom-smk37.fwsc
BOARD=smk37 MODEL=mke   ./build.sh           # app/build-smk37-mke/loom-smk37-mke.fwsc
smk37/verify_fm1.sh                          # checks that the FM-1 build is byte-identical to upstream's
```

If you change anything in `base/` or `base/bsp/`, run `smk37/save_patches.sh` to save the changes back into
`smk37/patches/`.

## Testing

`tests/run_tests.sh` runs LOOM-8's own tests against the FM-1 build. `smk37/run_tests.sh` builds the simulator for
the SMK-37 and runs two sets of scenarios on it. The first set is LOOM-8's own scenarios. In the SMK-37 simulator, a
script's white key presses the pad in the same place, because the pads do every job of the FM-1's white keys, so
those scenarios exercise the SMK-37's code without any changes. A few of them check things that the SMK-37 does
differently on purpose, such as its button names and its seeded new projects. The script lists those with the
reason for each and skips them. The second set is in `smk37/tests/` and covers the SMK-37's own controls and
features: the kits on K4, SEQ held on the PARA pages, the pads' colours, the faders and their banks, the outer keys,
the keybed, the wheels, BT held, the dice and seed holds, and inserts per pattern.

The simulator cannot test the hardware itself, such as how the pads look, how the keys feel, or how the sounds
sound. `smk37/TEST-PLAN.md` covers those on the keyboard.
`py smk37/hw_test.py` tests a connected keyboard over USB MIDI. It presses buttons, plays keys, sends MIDI clock and
notes, and plays the current project for ten minutes while it reads the Debug page and the crash history. The test
plan describes each of its checks.

## Install

**Make a full flash backup first**, as described in section 3 of fm1-to-smk37's docs/02-update-and-recovery.md.
Part of the SMK-37's flash is unique to each unit (its key, pad and wheel calibration), and it cannot be downloaded
again if it is lost.

```
python3 base/tools/fm1_install.py app/build-smk37-elite/loom-smk37-elite.fwsc
```

The installer also writes the resources, which are in `loom-smk37-elite-res.bin` beside the package and hold the
909 cymbals, the large type's letters and Jacquard's wavetables. Since LOOM-8 0.21, the resources must match the
firmware, so install them with every update; without them, Jacquard has no wavetables to play. Other updaters
install only the package. If you use one of them, Setup will say
"909 cymbals: missing: reinstall", and you can write the resources with
`python3 base/tools/fm1_resources.py app/build-smk37-elite/loom-smk37-elite-res.bin`. That command needs Python with
`pip install mido python-rtmidi`, and the keyboard must be connected by USB and stopped.

LOOM-8's own sounds (the kits' drums, the instruments, the sweep and the vinyl) go into the sample bank separately.
You only need to do this once, with the keyboard connected by USB and stopped:

```
python3 tools/loom_samples.py factory        # puts LOOM-8's sounds in the bank, after any samples already there
python3 tools/loom_samples.py info           # shows what the bank holds: "... and LOOM-8's sounds (13), N of 132 KB"
```

Until these sounds are installed, a sample's picture says "install the sounds: samples page". On the SMK-37, that
means running the command above.

To install LOOM-837's one-shots for its six kits, run the command below. It replaces the samples in the bank, and
LOOM-8's sounds are added again after them.

```
python3 tools/loom_samples.py load smk37/sounds/hey.wav%16k smk37/sounds/swell.wav%16k smk37/sounds/subdrop.wav%11k smk37/sounds/knock.wav%16k smk37/sounds/paper.wav%16k
```

When you add your own samples later, list these five files first and yours after them, so that the kits still find
theirs as user samples 1 to 5. `python3 tools/loom_samples.py load my.wav` loads your own samples and adds the
factory set after them. Run the tool without any arguments to see its other commands.

On every path, the installer checks that the keyboard's model matches the package's. The first start clears the
stock firmware's settings, but it leaves the calibration alone.

## Going back to the stock firmware

M-Vave's updater, M-UPGRADE, can install the unit's factory package (`.fwsc`) again. Every LOOM-837 package reports
its model's name, so the updater still accepts the stock firmware. LOOM-837 never writes the boot head, the
Bluetooth pairing, the calibration, the stock resources or the key data.
