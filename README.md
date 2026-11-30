# LOOM-837: LOOM-8 for the M-Vave SMK-37

**A huge thank you to [charlesvestal](https://github.com/charlesvestal)**, who wrote
[LOOM-8](https://github.com/charlesvestal/fm1-loom). LOOM-837 is his groovebox, carried over to the M-Vave SMK-37
Pro, SMK-37 Elite and MKE-P37. Everything that makes it a groovebox (the engines, the sequencer, the players, the
effects, the mixer) is his work. LOOM-837 adds the SMK-37's own controls and a few features of its own.

LOOM-837 works with charlesvestal's LOOM-8 page, <https://charlesvestal.github.io/fm1-loom/>, for saving and
loading presets from a computer.

## What LOOM-837 adds

- **The SMK-37's controls, by their printed names.** Every hint, help card and message names the button or knob as
  it is printed on the SMK-37 (SEQ PLAY, PATCH, SCALE, K1-K8 ...). The 16 pads are the steps and tiles, the
  keybed always plays, the faders are a four-bank mixer, the outer keys extend the range (or play a kit's sounds),
  the wheels bend and modulate, and K1 is the master volume, with a volume bar while it turns.
- **Inserts per pattern.** Switch a track's Insert 1 or Insert 2 on or off for each pattern (FX, Insert page,
  SCALE, THIS PATTERN).
- **Recording a player.** With the arp, strum or random player on, recording writes what the player plays, and
  those steps play back exactly as heard.
- **Seeds you can see, type and hold.** The random player's phrase comes from two four-digit seeds, the notes' and
  the rhythm's, shown on the Players page. Type either or both, hold both, one or neither with KNOB BANK, and step
  back through the last 16 with KNOB BANK and < / >.
- **Dice you can hold.** The rest of a track's chance (step chance, random tricks, jumps, bends, ratchets, jitter)
  rolls from a four-digit code each loop. KNOB BANK on Steps holds it, so every loop rolls the same; < / > go back
  to earlier loops' rolls.
- **Band seeds.** RANDOMIZE PRESETS and new projects show the seed of the band they made; BAND FROM SEED makes it
  again.
- **Saved with the project.** Seeds, dice and holds are kept in the project. The project still opens on an FM-1.

**How LOOM-837 differs from LOOM-8**, in short:

- On-screen names follow the SMK-37's panel, and a few controls work differently. K4 on Steps and Bar steps
  through sounds. BT held opens the MIDI settings. Help cards can be switched off.
- The user sample bank is 132 KB, against LOOM-8's 200 KB. LOOM-8's own sounds take about 109 KB of it, which
  leaves about 21 KB for your own samples.
- Samples are loaded with `tools/loom_samples.py`. LOOM-8's web samples page is made for the FM-1.
- Six more kits (Corduroy, Tweed, Flannel, Lurex, Chiffon, Gingham) and five one-shots made for them.
- There is no MIDI in on the TRS jack, no headphone switch and no SD card.

SMK37.md's "Differences from LOOM-8" lists them all.

**Read [SMK37.md](SMK37.md)** for the controls table, how each feature works, building and installing, and the way
back to the stock firmware. The [LOOM-8 manual](docs/MANUAL.md) covers everything else; read it with SMK37.md's
controls table, since the manual names the FM-1's controls.

The FM-1 build in this repository is unchanged: it is byte-identical to upstream LOOM-8's.

---

The rest of this page is LOOM-8's own README.

# LOOM-8 for the M-VAVE FM-1

LOOM-8 turns the M-VAVE FM-1 into a pocket groovebox: eight instrument tracks, each in its own colour, on
fourteen engines (nine synths: knit, rayon, jacquard, bellows, cane, voile, lace, tartan and acid, a TB-303; a sample player, a break slicer, a grain cloud, a drum kit, and MIDI out to drive another synth), 169 factory presets and 64 of your own; a 64-step sequencer with step tricks and parameter locks; players (arp,
strum, hold); weave, which crosses two patterns (bar by bar, step by step, or one's rhythm with the other's
notes); throws (momentary effects); a conductor track that moves the song through a progression; two
send-effect tracks (the reverb with lush, lush S and the PlayStation's reverbs among its modes), a mixer with EQ
and a compressor on the master, scenes and a song. MIDI over USB, Bluetooth and the TRS jack. Built on
[fm1-base](https://github.com/charlesvestal/fm1-base) and [felucca-bsp](https://github.com/hugelton/felucca-bsp),
from [Felucca](https://github.com/hugelton/Felucca) by Leo Kuroshita (Hügelton Instruments), with X0X's sequencer
discipline and Polly's menu paradigm.

- **Read the manual**: [docs/MANUAL.md](docs/MANUAL.md), with a ten-minute quick start, every page and gesture, and screenshots
- **Try it in your browser** (no FM-1 needed): <https://charlesvestal.github.io/fm1-loom/emu/>
- **Install it** (Chrome or Edge, with the FM-1 plugged in): <https://charlesvestal.github.io/fm1-loom/install/>
- **Download the firmware file**: [releases](https://github.com/charlesvestal/fm1-loom/releases)

Installing is at your own risk, though it's hard to get stuck: the web installer can put M-VAVE's
firmware back, and an FM-1 that keeps crashing starts in a safe mode.

The design is in `docs/superpowers/specs/2026-10-15-xy1-design.md`.

Your projects and presets can be backed up to a computer and put back (the site's Backup page). Preset packs, and
Juno-106 or Prophet-5 banks of your own turned into knit sounds, go onto the FM-1 from the site's Presets page. Your
own samples and wavetables (Serum or Vital WAVs, for jacquard) load on the Samples page, or with
`tools/loom_samples.py` (see the manual).

## Building and testing

LOOM-8 is an app (`app/`) on fm1-base, a git submodule (`base/`): clone with `--recursive`. See `BUILDING.md`.
`tests/run_tests.sh` runs everything on the host, silently (the audio goes to WAV files). `LICENSING.md` says
where the code comes from. LOOM-8 is GPL-3.0-only as a whole (`COPYING`), for its acid engine and 909 models; most of its files are
MPL-2.0 (`LICENSE`), each on its own.

## Credits

The platform: fm1-base and felucca-bsp (MPL-2.0), from Felucca by Leo Kuroshita (Hügelton Instruments), with his
permission (felucca-bsp#4). cane and voile: Mutable Instruments Braids by Emilie Gillet (MIT). acid: X0X's 303, from Open303 by Robin Schmidt (MIT), with jc303's Devilfish ranges by midilab (GPL-3.0) and dm-Rat's RAT drive by Dave Mollen (GPL-3.0). The reverb's PlayStation modes: PSXVerb (MIT); lush and lush S after Jon Dattorro's plate (the same design as Mutable Instruments' Clouds and Rings reverbs); shimmer after Chordism. The x drums: after MACHINEDRUM by Omodaka9375 (MIT); sophie: Sophie by Matt Estela (MIT); clang: digisophie (MIT). The factory breaks: free loops by u/FCTRYBEATS,
with their permission; the plate reverb and the 909 kick, snare and clap: 9W9 by athousanddetails, under MPL-2.0 with his permission; the 909 kit models: 9W9's circuits by athousanddetails (GPL-3.0); the acid engine's and the 909 sampler's speed-ups: Optimist (GPL-3.0); the 909 hat: ER-99's sample by Matthew Cieplak, through 9W9 (GPL-3.0, in the sound bank only); the 909 cymbals (hat, open hat, ride, crash): ER-99's samples by Matthew Cieplak, through 9W9, played by 9W9's sampler (GPL-3.0, in the resource region beside the firmware); the singing bowl (tulle's texture): hollandm on Freesound (CC0); the recorded instruments: Versilian Studios Chamber
Orchestra 2 Community Edition (CC0). The fonts: Barlow and Terminus (SIL OFL 1.1). The second core's lessons: Melodee (keremimo) and Jangada (zednaked).
Bluetooth MIDI and Bluetooth audio: Optimist's own stack by Henri David (MPL-2.0, in fm1-base), with Android's SBC
encoder (Apache-2.0) and micro-ecc by Kenneth MacKay (BSD-2-Clause); the radio's start-up tables and calibration
after JieLi's AC79 SDK (Apache-2.0).
The idea of a browser emulator: Groove OS.

LOOM-8's way of working owes a great deal to teenage engineering's OP-XY; LOOM-8 is not affiliated with
teenage engineering.
