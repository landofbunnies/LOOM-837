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
| KNOB BANK | the page's next page, and back (lit while there) |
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

What the SMK-37 cannot do: MIDI in on the TRS jack (its pin is a key-matrix row), the headphone switch and the SD
card. The user sample bank is 108 KB (the FM-1's 200 KB): the SMK-37's flash keeps its own calibration and stock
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
