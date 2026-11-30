# LOOM-8 on the M-Vave SMK-37

LOOM-8 builds for the M-Vave SMK-37 Pro, the SMK-37 Elite and the MKE-P37 (one board, three model names; the
Donner Starrykey 37 Play takes the Pro package). The FM-1 build is unchanged: the SMK-37's code is behind
`BOARD_SMK37`, and `smk37/verify_fm1.sh` checks that the FM-1 firmware is byte-identical to upstream's.

The hardware facts come from [fm1-to-smk37](https://github.com/genkigenki/fm1-to-smk37) by genkigenki, and the
board layer follows genkigenki's SMK-37 layer for Felucca.

**Status:** running on an SMK-37 Elite. The Pro and MKE-P37 packages are built from the same code but have not
been tried on a unit yet.

## Controls

Every hint, help card and message on the SMK-37 names the control printed on its panel. The
[manual](docs/MANUAL.md) names the FM-1's: read it with this table.

| SMK-37 (printed) | LOOM-8 (FM-1 manual) |
| --- | --- |
| SEQ PLAY | PLAY (green; red while recording) |
| SEQ REC | REC |
| PATCH | HOME (Arrange, the shift key, "no") |
| CHORD | ENV |
| NOTE REPEAT | LFO |
| SCALE | SEL (the page's list, "yes") |
| PARA | EDIT |
| FX, ARP, SEQ | FX, ARP, SEQ |
| GLOBE | GLO |
| BT | SAVE. Held alone (about a second) and let go: Setup's MIDI settings |
| OCTAVE- / OCTAVE+ | OCT- / OCT+ |
| < / > | SELECT's step through the pages and lists (never the tempo) |
| KNOB BANK | the page's next page, and back (lit while there). On ARP's pages with the random player, and on SEQ's Steps and Bar: the holds (below) |
| FADER BANK | the faders' bank: A T1-T4 levels, B T5-T8 levels, C sends to FX I, D sends to FX II (lit when not A) |
| K1 | MASTER (the header shows a volume bar while it turns) |
| K2 / K3 / K4 | SELECT / ALGORITHM / PRESETS. On SEQ's Steps and Bar, K4 steps through the track's sounds (a kit track: the kits, each loaded as it comes; also on a kit's PARA pages) and K5 picks the pattern (on BRAIN and PUNCH, which have no sounds, K4 does nothing there) |
| K5-K8 | KNOB 1-4 |
| 16 pads | the 16 white keys' jobs: steps, scenes, save slots, throws, tiles; pad 1-8 the top row. Lit in the track's colour |
| keys F3-G5 | the FM-1's keys, with velocity. They always play: where the FM-1's white key would be a tile, the pad is |
| black keys | as on the FM-1 (tracks on Mix, a kit's keys, bars, scene mutes) |
| keys C3-E3, G#5-C6 | more notes; on a kit, its sounds (kick, snare, hat, open, clap low; the next five high) |
| FADER 1-4 | the bank's four values; a fader acts once it moves |
| pitch wheel | bends the track on the screen by its bend range (Play page) |
| mod wheel | vibrato on the track on the screen (up to a quarter tone either way); with the track's LFO on, its amount up to the top too |

The wheels do nothing until they are really moved: the pitch wheel learns its centre wherever it rests, so a
resting wheel never bends a track. KNOB BANK, FADER BANK, < and > have no help card (the FM-1 has no such buttons). Setup's HELP CARDS (GLOBE, Setup,
SCALE, in the LOOM-8 section) turns every help card off or on; the setting stays across projects.

Hold OCTAVE- and OCTAVE+ at power-on for the hardware calibration (each button and knob taught by its name).

## What the SMK-37 build adds

- **Inserts per pattern.** On FX's Insert 1 or Insert 2 page, SCALE's list has THIS PATTERN: the insert on or off
  while this pattern plays (each pattern its own; the effect and its knobs stay the track's). The switches sit in
  the pattern (the top bits of its shape and quantise), so a project carries them; a project from the FM-1 has every
  insert on. Moved back to an FM-1, a pattern with an insert off plays its quantise and shape at 100.
- **Recording a player.** With the arp, the strum or the random player on, record as usual (hold SEQ REC, or SEQ REC
  and SEQ PLAY): what the player plays is written, not the keys you hold. Those steps play as written, past the
  player, so the loop stays as you heard it while the player plays on. The arp's notes from the pattern's own steps
  are not written again. On a track that follows the conductor, its shift applies again to what was recorded.
- **Seeds.** The random player's phrase has two four-digit seeds, the notes' and the rhythm's, always on the
  Players page ("NOTES: 4207  RHYTHM: 0815", a held one bright). At the end of a phrase pitch % and rhythm % move
  each on (or not). SCALE's list types them: NOTES SEED, RHYTHM SEED, COMBINED SEED (both the same); K5-K8 the
  digits, SCALE sets it (the phrase starts over), PATCH leaves. Each track starts from its own (T1 1111, T2 2222 ...).
  On ARP's first three pages a tap of KNOB BANK steps the hold: both, notes, rhythm, off (KNOB BANK lit while one is
  held); a held seed never moves on. Hold KNOB BANK and press < for the seeds before (up to 16 back), > for the
  ones after: each pair is held as it comes.
- **Dice.** The rest of a track's chance (a step's chance, the random tricks, random jumps and bends, ratchets, the
  jitter groove) rolls from a four-digit code, a new one each loop. On SEQ's Steps and Bar, a tap of KNOB BANK holds
  it (lit): each loop rolls the same; another tap frees it. KNOB BANK held, < and > step back and on through the
  loops' codes. The project keeps each track's seeds, dice and holds; an FM-1 plays it from its own.
- **Six more kits**, after Twill in a kit track's SELECT list. Each is built from the drum models, so none takes
  room in the sample bank:

  | Kit | Style |
  | --- | --- |
  | Corduroy | 808-style: a long, deep kick, long tuned toms, cowbell, a "hey" |
  | Tweed | dusty boom-bap: a crushed kick, a rim on the clap's key, a wood knock, LOOM-8's vinyl |
  | Flannel | hand percussion: a felt kick, a slap, shaken hats, a finger snap, congas, a paper hit, a knock |
  | Lurex | electro: a swept kick, a noisy snare, laser toms, a sub drop, an FM zap |
  | Chiffon | soft: a quiet kick and snare, brushed hats, mellow tones, a reverse-cymbal swell, a long bell |
  | Gingham | jungle: a tight kick, a high cracking snare, a ghost snare, a ride, a "hey" |

  Keys 1-11 keep the default kit's roles (kick, snare, hat, open hat, clap, low tom, high tom, conga, shaker,
  string, fm), so a pattern plays sensibly on any kit.
- **Five one-shots** made for these kits from scratch (`tools/smk_oneshots.py`, no recordings): hey, swell,
  subdrop, knock and paper, in `smk37/sounds/`. The kits play them as user samples 1-5, so load them in that order
  (Install, below). Until they are loaded, those keys are silent. They take about 16 KB of the bank, which leaves
  about 4.5 KB free. Any of them can also be played from the sample engine.
- RANDOMIZE PRESETS and a new project say their band's seed; PATCH's list BAND FROM SEED makes that band again from
  one typed.

## A computer: presets, USB audio and MIDI

- **Presets.** charlesvestal's LOOM-8 page, <https://charlesvestal.github.io/fm1-loom/>, saves and loads presets
  with the SMK-37 connected by USB (Chrome or Edge).
- **USB audio.** As on the FM-1, the SMK-37 is a ten-channel audio input at 44.1 kHz: the master on 1 and 2, tracks
  1 to 8 on 3 to 10, each on its own. Setup's USB AUDIO sets the level (the manual's "USB" section).
- **MIDI.** Over USB and Bluetooth, as on the FM-1: each track on its own channel (T1 on 1 ... T8 on 8), clock,
  CC in and out, scenes out. The settings are on Setup: hold BT for about a second and let go, or press GLOBE, go to
  Setup with < / > (or K2), and press SCALE for its list (CLOCK, NOTES, CC IN, CC OUT, SCENES OUT, USB AUDIO, Bluetooth MIDI). A track's own MIDI OUT is
  in PARA's SCALE list. There is no MIDI in on the TRS jack.

## Differences from LOOM-8

Everything not listed here works as LOOM-8's manual describes it.

**Controls** (the table above has them all):

- Names on the screen are the SMK-37's printed names, not the FM-1's.
- K4 on SEQ's Steps and Bar steps through the track's sounds. On LOOM-8, PRESETS there picks the pattern, and steps
  through sounds only with SEQ held. On the SMK-37, K5 picks the pattern, as KNOB 1 does on LOOM-8, so K4 is not
  needed for it. On BRAIN and PUNCH, K4 does nothing on those pages.
- On a kit track's Steps and Bar, K4 steps through the kits (LOOM-8's, the six below, then your saved ones), each
  loaded as it comes, starting from the track's own kit; undo brings the last one back. On LOOM-8, PRESETS there picks the drum key to edit; on the
  SMK-37 the black keys and SEQ held + the keys do that. With a step held, K4 still steps through that step's sounds.
- On a kit track's PARA pages, K4 steps through the kits too (LOOM-8: PRESETS picks the key there; the black keys
  still do). There, holding SEQ makes the pads play the kit without writing steps, as holding PARA does, and you
  stay on PARA.
- The pads' colours are sent again about four times a second, so a colour the LEDs misread is put right at once.
- BT held for about a second opens Setup's MIDI settings. LOOM-8 has no shortcut for them.
- Setup's HELP CARDS turns the help cards off. LOOM-8 has no such setting.
- The pads, the faders, the extra keys and the two wheels are the SMK-37's own (the controls table). The mod wheel
  adds vibrato.
- The start screen reads "LOOM-837", with "LOOM-8 by charlesvestal" and "for SMK-37s" beneath it.

**Features LOOM-8 does not have:** inserts per pattern, recording a player, seeds, dice and band seeds (above).

**Samples:**

- The user sample bank is **132 KB**, against LOOM-8's 200 KB on the FM-1. The SMK-37's flash keeps its unit
  calibration, its Bluetooth pairing and the stock firmware's resources, which LOOM-837 never writes, and its panel
  code takes 16 KB more.
- LOOM-8's own sounds (the factory set: the kits' drums, the instruments, the sweep and the vinyl) take about 109 KB
  of the bank, as on the FM-1. That leaves about 21 KB for your own samples and wavetables (about 1.8 s at 22050 Hz,
  3.6 s at 11025 Hz), against about 90 KB on the FM-1.
- The break pack (about 86 KB) does not fit beside the factory set. Load it instead of the factory set, or load
  shorter breaks of your own.
- The samples on LOOM-8's web pages (the samples page, and the samples section of the backup page) are made for the
  FM-1's bank, and the SMK-37 refuses them. Use `tools/loom_samples.py` instead (below). It finds the SMK-37's bank
  by itself; `build`, `syx` and `extract` take `--smk37`. The presets page works as it does on the FM-1.

**Hardware:**

- No MIDI in on the TRS jack (its pin is a key-matrix row).
- No headphone switch, and no SD card.

**Installing:**

- The sounds and the resources are installed with their own commands (Install, below). LOOM-8's web installer is
  for the FM-1.
- The flash is laid out for the SMK-37, so a full flash image does not carry over between the two. A project made
  on the SMK-37 still opens on an FM-1.

## Build

As for the FM-1 (`BUILDING.md`), with the board and model:

```
smk37/apply_patches.sh                       # the SMK-37's changes to base/ and base/bsp/ (once, after a clone)
BOARD=smk37 MODEL=elite ./build.sh           # app/build-smk37-elite/loom-smk37-elite.fwsc
BOARD=smk37 MODEL=pro   ./build.sh           # app/build-smk37/loom-smk37.fwsc
BOARD=smk37 MODEL=mke   ./build.sh           # app/build-smk37-mke/loom-smk37-mke.fwsc
smk37/verify_fm1.sh                          # the FM-1 build, byte-identical to upstream's
```

Changes to `base/` or `base/bsp/` go back into `smk37/patches/` with `smk37/save_patches.sh`.

## Install

**First, a full flash backup** (fm1-to-smk37 docs/02-update-and-recovery.md, section 3). Some of the SMK-37's flash
is unique to the unit (its key, pad and wheel calibration) and cannot be downloaded again.

```
python3 base/tools/fm1_install.py app/build-smk37-elite/loom-smk37-elite.fwsc
```

The installer also writes the resources (`loom-smk37-elite-res.bin` beside the package: the 909 cymbals and the
large type). Another updater installs only the package: Setup then says "909 cymbals: missing: reinstall", and
`python3 base/tools/fm1_resources.py app/build-smk37-elite/loom-smk37-elite-res.bin` writes them (Python with
`pip install mido python-rtmidi`, the keyboard connected by USB and stopped).

LOOM-8's own sounds (the kits' drums, the instruments, the sweep and the vinyl) go into the sample bank
separately, once, with the keyboard connected by USB and stopped:

```
python3 tools/loom_samples.py factory        # LOOM-8's sounds into the bank (after any samples already there)
python3 tools/loom_samples.py info           # what the bank holds: "... and LOOM-8's sounds (13), N of 132 KB"
```

Without them, a sample's picture says "install the sounds: samples page"; on the SMK-37 that means this command.

LOOM-837's one-shots, for its six kits (this replaces the samples in the bank; LOOM-8's sounds are added after them):

```
python3 tools/loom_samples.py load smk37/sounds/hey.wav%16k smk37/sounds/swell.wav%16k smk37/sounds/subdrop.wav%11k smk37/sounds/knock.wav%16k smk37/sounds/paper.wav%16k
```

To add your own samples later, list these five first and yours after them, so the kits still find theirs as
user 1-5.
`python3 tools/loom_samples.py load my.wav` loads your own samples (the factory set added after them); run the
tool without arguments for the rest.

The installer checks the keyboard's model against the package's on every path. The first start clears the stock
firmware's settings (not the calibration).

## Back to stock

M-Vave's updater (M-UPGRADE) installs the unit's factory package (`.fwsc`) again: each LOOM-8 package reports its
model's name, so the updater still takes the stock firmware. LOOM-8 never writes the boot head, the Bluetooth
pairing, the calibration, the stock resources or the key data.
