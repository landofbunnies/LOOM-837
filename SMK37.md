# LOOM-8 on the M-Vave SMK-37

LOOM-8 builds for the M-Vave SMK-37 Pro, the SMK-37 Elite and the MKE-P37 (one board, three model names; the
Donner Starrykey 37 Play takes the Pro package). The FM-1 build is unchanged: the SMK-37's code is behind
`BOARD_SMK37`, and `smk37/verify_fm1.sh` checks that the FM-1 firmware is byte-identical to upstream's.

The hardware facts come from [fm1-to-smk37](https://github.com/genkigenki/fm1-to-smk37) by genkigenki, and the
board layer follows genkigenki's SMK-37 layer for Felucca.

**Status: not yet tested on a unit.** Everything below is built and checked on the host; the first installs will
tell what needs fixing.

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
| BT | SAVE |
| OCTAVE- / OCTAVE+ | OCT- / OCT+ |
| < / > | SELECT's step through the pages and lists (never the tempo) |
| KNOB BANK | the page's next page, and back (lit while there). On ARP's pages with the random player: the seed's hold (below) |
| FADER BANK | the faders' bank: A T1-T4 levels, B T5-T8 levels, C sends to FX I, D sends to FX II (lit when not A) |
| K1 | MASTER |
| K2 / K3 / K4 | SELECT / ALGORITHM / PRESETS |
| K5-K8 | KNOB 1-4 |
| 16 pads | the 16 white keys' jobs: steps, scenes, save slots, throws, tiles; pad 1-8 the top row. Lit in the track's colour |
| keys F3-G5 | the FM-1's keys, with velocity. They always play: where the FM-1's white key would be a tile, the pad is |
| black keys | as on the FM-1 (tracks on Mix, a kit's keys, bars, scene mutes) |
| keys C3-E3, G#5-C6 | more notes; on a kit, its sounds (kick, snare, hat, open, clap low; the next five high) |
| FADER 1-4 | the bank's four values; a fader acts once it moves |
| pitch wheel | bends the track on the screen by its bend range (Play page) |
| mod wheel | the track's LFO amount up to the top, while it is up |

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
- **Seeds.** The random player's phrase has a four-digit seed, always on the Players page ("SEED 4207"). It is two
  seeds, the notes' and the rhythm's: pitch % and rhythm % move each on at the end of a phrase, so they can part
  ("SEED 4207/0815": notes 4207, rhythm 0815). SCALE's list SEED types one (both): K5-K8 the digits, SCALE sets it
  (the phrase starts over from it), PATCH leaves. Each track starts from its own (T1 1111, T2 2222 ...).
  On ARP's pages, a tap of KNOB BANK holds the seed (KNOB BANK lit, "HELD 4207"): the phrase repeats, whatever
  pitch % and rhythm % say; another tap frees it. Hold KNOB BANK and press < for the seed before (up to 16 back), >
  for the one after: each is held as it comes. The project keeps each track's seed (the one typed or held) and its
  hold; an FM-1 plays such a project from its own seeds.
  RANDOMIZE PRESETS and a new project say their band's seed; PATCH's list BAND FROM SEED makes that band again from
  one typed.

What the SMK-37 cannot do: MIDI in on the TRS jack (its pin is a key-matrix row), the headphone switch and the SD
card. The user sample bank is 104 KB (the FM-1's 200 KB): the SMK-37's flash keeps its own calibration and stock
resources, which are never written.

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

The installer checks the keyboard's model against the package's on every path. The first start clears the stock
firmware's settings (not the calibration).

## Back to stock

M-Vave's updater (M-UPGRADE) installs the unit's factory package (`.fwsc`) again: each LOOM-8 package reports its
model's name, so the updater still takes the stock firmware. LOOM-8 never writes the boot head, the Bluetooth
pairing, the calibration, the stock resources or the key data.
