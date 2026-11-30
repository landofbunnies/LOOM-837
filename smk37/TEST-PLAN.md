# LOOM-837 test plan (SMK-37 Elite)

Tick each box as it passes. If one fails, write down what you did, what you expected and what happened (a photo of
the screen helps), and carry on with the rest.

**Names.** The steps use the SMK-37's names. "Pad 1-16" are the pads, 1-8 the top row. "Black key 1-11" are the black
keys from F#3 to F#5 (F#3 is 1, G#3 is 2, A#3 is 3, C#4 is 4 ...). K2 turns the page, K3 picks the track, K4 is the
page's list knob, and K5-K8 are the page's four knobs.

**Before you start**

- [ ] Use project slot 3 (or one you don't mind losing): GLOBE, SCALE, pick slot 3 with K2, SCALE. An empty slot
  starts a new project with random sounds.
- [ ] Keep the kit track T1 and at least one synth track (T2 or T3) with a pattern of 4-8 notes. Make two patterns on
  T1 and T2 (K5 on Steps picks the pattern) that sound clearly different.

## 1. Scenes and the song

- [ ] **New scene:** press PATCH (Arrange), press an empty pad. It becomes a copy of the playing scene.
- [ ] **A scene's patterns:** on Arrange, pick T1 with K3 and set its pattern for this scene with K8 ("T1 PAT"). Do
  the same for T2. Make scene 2 use the other patterns.
- [ ] **Switching while playing:** SEQ PLAY. Press scene 2's pad: it changes at the next bar. Press a scene's pad
  twice: it changes at once.
- [ ] **Pattern-end switch:** SCALE's list on Arrange, SCENES SWITCH "pattern end": the switch waits for T1's
  pattern to end.
- [ ] **Scene mutes:** on Arrange, a black key mutes that track's notes in this scene only. Change scene: it plays
  again. Hold T1's black key and press pads 1-11: the kit's sounds mute one by one, in this scene.
- [ ] **Scenes 17-32:** OCTAVE+ on Arrange puts them on the pads; OCTAVE- goes back.
- [ ] **Clear a scene:** hold its pad about a second; it asks first (SCALE yes, PATCH no).
- [ ] **Scene from any page:** hold PATCH and turn K4.
- [ ] **Song page:** on Arrange, K2 to Song (or PATCH again). Press scene 1's pad, then scene 2's, then scene 1's:
  three slots.
- [ ] K5 picks a slot, K6 changes its scene, K7 its bars (1-64), K8 loop or stop.
- [ ] SEQ PLAY on Song plays from the selected slot. SCALE, PLAY SONG plays from the top. The slot's bar fills as
  it plays, and the scenes change on time.
- [ ] Set K8 to stop: the song stops at its end. Back to loop: it starts over.
- [ ] SCALE's list: INSERT SLOT, DUPLICATE SLOT, DELETE SLOT, CLEAR SONG each do what they say.
- [ ] Turn the SMK off and on: the scenes and the song are still there.

## 2. Throws

- [ ] FX, K2 to the last page, Throws. While playing, hold a pad of the top row (pads 1-8): an effect on the drums while
  held. A bottom-row pad (9-16): on the melodic tracks. Each pad, a different throw; let go, it stops.
- [ ] Two throws at once (one drums, one melodic).
- [ ] **Recording throws:** while playing, hold SEQ REC and hold a throw pad: it is recorded into the THROW track.
  Let go of both; on the next loop the throw plays by itself.
- [ ] Pick THROW with K3, SEQ: the recorded throws are on its steps. Clear one (tap the step) and it stops playing.
- [ ] On Arrange, black key 10 mutes the throws in that scene.

## 3. Step conditions, chance and tricks

On a synth track's Steps page (SEQ), hold a step's pad for each test.

- [ ] **Chance:** hold a step, turn K7 to 50 %: it plays about half the loops.
- [ ] **A:B cycles:** keep turning K7 past 99 % to 1:2, 2:2, 1:4 ...: 1:2 plays every other loop, 1:4 every fourth.
- [ ] **Tricks:** hold a step, press ARP. K5 picks the first trick, K6 its value. Try pulse, multiply (ratchets),
  ramp up, random, glide, bend, jump, skip trigger, flam, each heard as expected. K7/K8 set a second trick.
- [ ] Turn a trick back to "-": it is gone.
- [ ] **Skip patterns:** a skip trick's value past "random" gives the cycles, then "not on the last pass", then "only
  the first".
- [ ] **Drum sound chance:** on T1, a step with two sounds (hold the step, press a second black key). Hold the step,
  turn K4 to one sound (the header names it), turn K7: only that sound gets the chance.
- [ ] **Hold the dice:** with chance on a few steps, KNOB BANK on Steps holds the dice (lit): every loop rolls the
  same. < / > go back to earlier loops' rolls. KNOB BANK again lets them roll.

## 4. Locks and step editing

- [ ] **Lock:** hold a step, press PARA, turn K5: that step alone has the knob's value. CHORD, FX, NOTE REPEAT pages
  the same.
- [ ] **Clear a lock:** hold SCALE and turn that knob. Or the step's SCALE list, CLEAR LOCKS.
- [ ] **Length:** hold a step, press a later pad: the note lasts until there.
- [ ] **Nudge:** hold a step, OCTAVE- / OCTAVE+.
- [ ] **Note:** hold a step, turn K8: its pitch changes (on a kit step too).
- [ ] **Chord on a step:** hold a step, tap SEQ, play a chord on the keys, tap SEQ again.
- [ ] **Copy / paste:** SCALE on Steps, COPY PATTERN, go to another pattern, PASTE. COPY BAR / PASTE. One step:
  hold it, SCALE, COPY STEP; hold another, SCALE, PASTE STEP.
- [ ] **DOUBLE PATTERN**, **SHIFT NOTES**, **ROTATE** from SCALE's list.
- [ ] **Undo / redo:** PATCH + SEQ REC undoes, PATCH + SEQ PLAY redoes.

## 5. Bars and long patterns

- [ ] A 32- or 64-step pattern (K7 on Steps, or DOUBLE PATTERN). OCTAVE+ / OCTAVE- show the next bar.
- [ ] SEQ, K2 to Bar. Hold SEQ and press black key 1-4: it jumps to that bar. Hold two: it loops those bars. Tap one
  twice: it loops that bar.
- [ ] Hold SEQ, press SEQ PLAY: it starts from the bar on the screen.
- [ ] On a synth track's Bar page, a black key sets the track scale (1, 2, 3, 4, 5, 6, 8, 16 sixteenths a step; 9 is
  half a sixteenth).

## 6. Recording

- [ ] **Live from stopped:** hold SEQ REC, press SEQ PLAY; play the keys. Notes land where played.
- [ ] **While playing:** hold SEQ REC and play: it records while SEQ REC is held. Hold SEQ REC and press SEQ PLAY:
  recording stays on until SEQ PLAY stops it.
- [ ] **Settings:** stopped, hold SEQ REC and turn K5-K8: click, count-in (try "on note"), quantize, overdub or
  replace. Each one heard as set.
- [ ] **Knob motion:** while playing, on a sound page, hold SEQ REC and turn a knob: the motion plays back.
- [ ] **Step record:** stopped, on Steps, tap SEQ REC. Keys write at the cursor. OCTAVE+ skips, OCTAVE- goes back,
  SEQ REC + OCTAVE+ / OCTAVE- clears. Tap SEQ REC to finish.
- [ ] **Recording a player:** turn the arp on (ARP), record while playing: what the arp played is written. Same
  with strum and the random player.
- [ ] **Recording a kit:** on T1, record the outer keys (C3-E3, G#5-C6) and the pads with SEQ held: the right sounds
  are written.

## 7. Players and seeds

- [ ] ARP: arp, strum, random player; hold (its page 2) keeps notes after you let go.
- [ ] **Random player seeds:** the Players page shows the notes' and the rhythm's four-digit seeds. Type one; the
  phrase changes. KNOB BANK holds both, one or neither. KNOB BANK + < / > steps back through the last 16.
- [ ] **Band seeds:** PATCH, SCALE, RANDOMIZE PRESETS shows a seed. Note it, randomize again, then BAND FROM SEED
  with the noted seed: the same band comes back.

## 8. Weave

- [ ] On T2, ARP, K2 to the last page, Weave. A black key picks the track to weave in, a pad its pattern; K7 the
  rule (bar by bar, step by step, rhythm and notes). It plays woven.
- [ ] K8 "on WEAVE": pick the WEAVE track with K3 and hold T2's pad: it weaves only while held.

## 9. The conductor (COND)

- [ ] K3 to COND, PARA. Play a chord: tracks set to follow move to it.
- [ ] SEQ on COND: press a step to write the chord there. On Bar, scale 4 (a beat a step). A progression plays.
- [ ] A track's SCALE list, FOLLOWS CONDUCTOR, harmony: its notes snap to the chord. Try ch. deg too.
- [ ] COND's PARA, K2 to Follow: a black key makes that track lead the chords; again, off.
- [ ] Black key 9 on Arrange mutes the conductor in that scene.

## 10. The MOD track

- [ ] K3 to MOD, SEQ. K5 to P1. SCALE, pick track, page and knob (T2, Filter, cutoff), ADD LANE. K7 16 (a bar a
  step), K6 32. Tap step 1, hold step 29 (OCTAVE+ for its bar), turn K8 up: the filter opens over 32 bars.
- [ ] SCALE, LEARN, then turn a knob on any page: a new lane.
- [ ] A song slot with the same MOD pattern carries the sweep on into the next slot.

## 11. Sounds and kits

- [ ] K4 on a synth track's Steps steps through its sounds. K5 picks the pattern.
- [ ] K4 on a kit's Steps, Bar and PARA pages steps through the kits, starting from the track's own. PATCH + SEQ REC
  brings the last kit back.
- [ ] On a kit's PARA pages: pads write steps; with SEQ held (or PARA held) they only play, and you stay on PARA.
- [ ] Black keys pick the drum key; the outer keys play the kit's sounds.
- [ ] Each of the six new kits (Corduroy, Tweed, Flannel, Lurex, Chiffon, Gingham) loads and every key sounds.
- [ ] Save a kit (SCALE's KIT list), load it back; it shows up after the factory kits on K4.
- [ ] Samples: a key set to sample plays the factory sounds and your own (user 1 = hey ...). Slice: a synth track,
  SCALE, ENGINE slice: each key a slice of the break.
- [ ] Save a sound as a user preset: on a sound page, hold BT and press a pad (U1-U16). It loads back after a power
  cycle.

## 12. Effects, mix and master

- [ ] FX Insert 1 / Insert 2: K4 steps effects, K5-K8 set them. SCALE, THIS PATTERN: off for one pattern, on for
  another; switch patterns and hear it change.
- [ ] Sends (FX, K2): send to FX I and FX II. GLOBE, the FX I / FX II pages: K4 the effect, K8 the return.
- [ ] GLOBE, Mix: a black key mutes (sound off, notes and echoes ring); hold to solo, tap twice to keep the solo.
  SCALE + black key: wet only.
- [ ] Hold T1's black key on Mix, press pads 1-11: kit sounds muted in every scene.
- [ ] Master filter (K5 drums, K6 synths, K7 all), Master out pump (K8), Master FX, the shared LFO page.
- [ ] **Faders:** bank A T1-T4 levels, B T5-T8, C sends to FX I, D to FX II (FADER BANK, lit when not A). A fader
  does nothing until it moves.
- [ ] K1 master volume, with the bar. Pitch wheel bends, rests without bending. Mod wheel vibrato.

## 13. Saving and power

- [ ] Stop and wait: it saves by itself. BT saves at once. Hold BT + pad 1-3: save to that slot.
- [ ] GLOBE, SCALE: load another project and come back; everything is as left.
- [ ] Turn off while stopped, back on: the project, scenes, song, seeds, dice holds and inserts are kept.
- [ ] Turn off mid-play (unplug): it starts again normally.

## 14. Connections

- [ ] USB MIDI out to a computer: notes on channels 1-8, clock. CC in moves a knob.
- [ ] Bluetooth MIDI (hold BT for the MIDI settings).
- [ ] Bluetooth headphones: GLOBE, Setup, SCALE, AUDIO DEVICE.
- [ ] USB audio: the computer sees a 10-channel input; master on 1-2, tracks on 3-10.
- [ ] Presets page (charlesvestal.github.io/fm1-loom) loads and saves presets over USB.
- [ ] The site's Backup page: back up the projects and put them back. Not tried on an SMK-37 yet; note what
  happens.

## 15. Help and setup

- [ ] Help cards name the SMK-37's buttons. Setup's HELP CARDS off: no cards; on again.
- [ ] BT held about a second, let go: Setup's MIDI settings.
