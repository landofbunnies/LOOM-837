# LOOM-837 test plan (SMK-37 Elite)

Tick each box as the test passes. If a test fails, write down what you did, what you expected and what actually
happened, and then carry on with the rest. A photo of the screen helps a great deal.

The steps use the names printed on the SMK-37. "Pad 1" to "pad 16" are the pads, with pads 1 to 8 on the top row.
"Black key 1" to "black key 11" are the black keys from F#3 to F#5, so F#3 is black key 1, G#3 is black key 2, A#3
is black key 3, C#4 is black key 4, and so on. K2 turns the page, K3 picks the track, K4 is the page's list knob, and
K5 to K8 are the page's four knobs.

## Before you start

- [ ] Work in project slot 3, or in any slot you don't mind losing. To open it, press GLOBE, press SCALE, pick slot
  3 with K2 and press SCALE again. An empty slot starts a new project with random sounds.
- [ ] Make sure the kit track, T1, and at least one synth track (T2 or T3) each have a pattern of four to eight
  notes. Then give T1 and T2 a second pattern that sounds clearly different from the first. K5 on the Steps page
  picks the pattern.

## 1. Scenes and the song

- [ ] Press PATCH to open Arrange, and then press an empty pad. The pad should become a new scene that copies the
  scene that is playing.
- [ ] On Arrange, pick T1 with K3 and set its pattern for this scene with K8 (the screen reads "T1 PAT"). Do the
  same for T2. Then make scene 2 use the other patterns.
- [ ] Press SEQ PLAY, and then press scene 2's pad. The scene should change at the next bar. When you press a scene's
  pad twice, it should change at once.
- [ ] In SCALE's list on Arrange, set SCENES SWITCH to "pattern end". A scene change should now wait for T1's pattern
  to finish.
- [ ] On Arrange, press a track's black key. That track's notes should stop in this scene only, and the track should
  play again when you change scenes. Then hold T1's black key and press pads 1 to 11; each pad should mute one of the
  kit's sounds in this scene.
- [ ] On Arrange, OCTAVE+ should put scenes 17 to 32 on the pads, and OCTAVE- should bring back scenes 1 to 16.
- [ ] Hold a scene's pad for about a second. LOOM-837 should ask before clearing it; SCALE answers yes and PATCH
  answers no.
- [ ] On any page, hold PATCH and turn K4. The scenes should change.
- [ ] On Arrange, turn K2 to the Song page (pressing PATCH again also gets you there). Press scene 1's pad, then
  scene 2's, then scene 1's again. The song should now have three slots.
- [ ] K5 should pick a slot, K6 should change its scene, K7 should set how many bars it plays (from 1 to 64), and K8
  should choose whether the song loops or stops.
- [ ] Press SEQ PLAY on the Song page; the song should play from the selected slot. PLAY SONG in SCALE's list should
  play it from the top. A bar along the playing slot should fill up as it plays, and the scenes should change on time.
- [ ] Set K8 to stop, and the song should stop at its end. Set it back to loop, and the song should start over.
- [ ] In SCALE's list, INSERT SLOT, DUPLICATE SLOT, DELETE SLOT and CLEAR SONG should each do what their names say.
- [ ] Turn the SMK-37 off and on again. The scenes and the song should still be there.

## 2. Throws

- [ ] Press FX and turn K2 to the last page, Throws. While the pattern plays, hold a pad on the top row (pads 1 to
  8). You should hear an effect on the drums for as long as you hold it. A pad on the bottom row (pads 9 to 16)
  should put an effect on the melodic tracks instead. Each pad should give a different throw, and each should stop
  when you let go.
- [ ] Hold one drum throw and one melodic throw at the same time. Both should work together.
- [ ] While the pattern plays, hold SEQ REC and hold a throw pad. The throw should be recorded into the THROW track,
  so that after you let go of both, it plays by itself on the next loop.
- [ ] Pick THROW with K3 and press SEQ. The recorded throws should appear on its steps. When you tap one of those
  steps to clear it, that throw should stop playing.
- [ ] On Arrange, black key 10 should mute the throws in that scene.

## 3. Step conditions, chance and tricks

Run these tests on a synth track's Steps page (press SEQ), holding a step's pad for each one.

- [ ] Hold a step and turn K7 to 50 %. The step should play on about half of the loops.
- [ ] Keep turning K7 past 99 % to reach the A:B cycles (1:2, 2:2, 1:4 and so on). A step set to 1:2 should play
  every other loop, and one set to 1:4 should play every fourth loop.
- [ ] Hold a step and press ARP. K5 picks the first trick and K6 sets its value. Try pulse, multiply (ratchets),
  ramp up, random, glide, bend, jump, skip trigger and flam, and check that each sounds as its name suggests. K7 and
  K8 should set a second trick in the same way.
- [ ] Turn a trick back to "-", and it should be removed.
- [ ] Turn a skip trick's value past "random". You should see the cycles, then the "not on the last pass" settings,
  and then the "only the first" settings.
- [ ] On T1, give a step two sounds by holding it and pressing a second black key. Then hold the step, turn K4 to
  one of the sounds (the header names it) and turn K7. Only that sound should get the chance.
- [ ] Put a chance on a few steps, and then press KNOB BANK on the Steps page. KNOB BANK should light, and every loop
  should now roll the same way. Pressing < or > should go back to earlier loops' rolls, and pressing KNOB BANK again
  should let them roll freely.

## 4. Locks and step editing

- [ ] Hold a step, press PARA and turn K5. Only that step should take the new value. The CHORD, FX and NOTE REPEAT
  pages should work the same way.
- [ ] To clear a lock, hold SCALE and turn the knob. CLEAR LOCKS in the step's SCALE list should also clear it.
- [ ] Hold a step and press a later pad. The note should last until that later step.
- [ ] Hold a step and press OCTAVE- or OCTAVE+. The step should nudge earlier or later.
- [ ] Hold a step and turn K8. Its pitch should change, and this should work on a kit step too.
- [ ] Hold a step and tap SEQ, play a chord on the keys, and then tap SEQ again. The chord should be on the step.
- [ ] On the Steps page, press SCALE and pick COPY PATTERN, go to another pattern, and pick PASTE. COPY BAR and PASTE
  should work in the same way. To copy one step, hold it, press SCALE and pick COPY STEP; then hold another step,
  press SCALE and pick PASTE STEP.
- [ ] DOUBLE PATTERN, SHIFT NOTES and ROTATE in SCALE's list should each work as their names say.
- [ ] PATCH + SEQ REC should undo the last change, and PATCH + SEQ PLAY should redo it.

## 5. Bars and long patterns

- [ ] Make a pattern of 32 or 64 steps, either with K7 on the Steps page or with DOUBLE PATTERN. OCTAVE+ and OCTAVE-
  should show the next and previous bars.
- [ ] Press SEQ and turn K2 to the Bar page. Hold SEQ and press black key 1, 2, 3 or 4, and the pattern should jump
  to that bar. Holding two of those keys should loop the bars between them, and tapping one twice should loop that
  bar alone.
- [ ] Hold SEQ and press SEQ PLAY. Playback should start from the bar on the screen.
- [ ] On a synth track's Bar page, the black keys should set the track scale. Black keys 1 to 8 give 1, 2, 3, 4, 5,
  6, 8 and 16 sixteenths a step, and black key 9 gives half a sixteenth.

## 6. Recording

- [ ] While stopped, hold SEQ REC and press SEQ PLAY, and then play the keys. The notes should land where you played
  them.
- [ ] While the pattern plays, hold SEQ REC and play. It should record only while SEQ REC is held. If you hold SEQ
  REC and press SEQ PLAY, recording should stay on until you press SEQ PLAY to stop.
- [ ] While stopped, hold SEQ REC and turn K5 to K8. These set the click, the count-in, quantize, and overdub or
  replace. Try each one (including the "on note" count-in) and check that it behaves as set.
- [ ] While the pattern plays, go to a sound page, hold SEQ REC and turn a knob. The knob's motion should play back
  on the following loops.
- [ ] While stopped, on the Steps page, tap SEQ REC to start step record. Each key you play should be written at the
  cursor. OCTAVE+ should skip a step and OCTAVE- should go back one. SEQ REC + OCTAVE+ or OCTAVE- should clear a step.
  Tap SEQ REC again to finish.
- [ ] Turn the arp on (press ARP) and record while the pattern plays. What the arp played, not the keys you held,
  should be written. Repeat the test with the strum and the random player.
- [ ] On T1, record with the outer keys (C3 to E3 and G#5 to C6) and with the pads while SEQ is held. The right kit
  sounds should be written.

## 7. Players and seeds

- [ ] Press ARP and try the arp, the strum and the random player. On the players' second page, hold should keep the
  notes playing after you let go of the keys.
- [ ] With the random player on, the Players page should show two four-digit seeds, one for the notes and one for the
  rhythm. When you type a new seed, the phrase should change. KNOB BANK should hold both seeds, one of them or
  neither, and KNOB BANK with < or > should step back through the last 16 seeds.
- [ ] Press PATCH, press SCALE and pick RANDOMIZE PRESETS. The screen should show the new band's seed. Write it down,
  randomize again, and then use BAND FROM SEED with the seed you wrote down. The first band should come back.

## 8. Weave

- [ ] On T2, press ARP and turn K2 to the last page, Weave. Press a black key to pick the track to weave in, and a
  pad to pick its pattern. K7 sets the rule (bar by bar, step by step, or one's rhythm with the other's notes). T2
  should now play woven.
- [ ] Set K8 to "on WEAVE", pick the WEAVE track with K3, and hold T2's pad. T2 should weave only while you hold it.

## 9. The conductor (COND)

- [ ] Pick COND with K3 and press PARA. When you play a chord, the tracks that follow the conductor should move to it.
- [ ] Press SEQ on COND and press a step to write the chord there. On the Bar page, set the scale to 4 so that each
  step lasts a beat. The progression should then play.
- [ ] On another track, open its SCALE list and set FOLLOWS CONDUCTOR to harmony. Its notes should snap to the
  conductor's chord. Try ch. deg as well.
- [ ] On COND's PARA page, turn K2 to Follow. Pressing a track's black key should make that track lead the chords,
  and pressing it again should turn that off.
- [ ] On Arrange, black key 9 should mute the conductor in that scene.

## 10. The MOD track

- [ ] Pick MOD with K3 and press SEQ. Turn K5 to P1. Press SCALE, pick the track, page and knob (for example T2,
  Filter, cutoff) and pick ADD LANE. Turn K7 to 16, so that each step lasts a bar, and K6 to 32. Tap step 1, hold
  step 29 (OCTAVE+ shows its bar) and turn K8 up. T2's filter should open slowly over 32 bars.
- [ ] Press SCALE, pick LEARN, and then turn a knob on any page. That knob should become a new lane.
- [ ] In the song, a slot whose scene uses the same MOD pattern as the slot before it should carry the sweep on
  without restarting it.

## 11. Sounds and kits

- [ ] On a synth track's Steps page, K4 should step through the track's sounds, and K5 should pick the pattern.
- [ ] On a kit track's Steps, Bar and PARA pages, K4 should step through the kits, starting from the track's own kit.
  PATCH + SEQ REC should bring back the kit you had before.
- [ ] On a kit track's PARA pages, the pads should write steps. While you hold SEQ (or PARA), they should only play
  the kit, and you should stay on the PARA page when you let go.
- [ ] The black keys should pick the drum key you are editing, and the outer keys should play the kit's sounds.
- [ ] Load each of the six new kits (Corduroy, Tweed, Flannel, Lurex, Chiffon and Gingham) and check that every key
  makes a sound.
- [ ] Save a kit from SCALE's KIT list and load it back. It should appear after the factory kits when you turn K4.
- [ ] Set a drum key to sample, and check that it plays both the factory sounds and your own (user 1 is "hey").
  Then set a synth track's ENGINE to slice in its SCALE list; each key should play one slice of the break.
- [ ] On a sound page, hold BT and press a pad to save the sound as a user preset (U1 to U16). It should still load
  after you turn the SMK-37 off and on.

## 12. Effects, mix and master

- [ ] On FX's Insert 1 and Insert 2 pages, K4 should step through the effects and K5 to K8 should set them. Use
  THIS PATTERN in SCALE's list to turn an insert off for one pattern and on for another, and then switch patterns;
  you should hear the difference.
- [ ] On FX's Sends page (turn K2), the knobs should set the sends to FX I and FX II. On GLOBE's FX I and FX II pages,
  K4 should pick the effect and K8 should set its return.
- [ ] On GLOBE's Mix page, tapping a black key should mute that track's sound while its notes and echoes ring on.
  Holding a black key should solo the track, and tapping it twice should keep the solo. Holding SCALE and tapping a
  black key should leave only that track's reverb and echoes.
- [ ] On Mix, hold T1's black key and press pads 1 to 11. Each pad should mute one kit sound in every scene.
- [ ] Check the Master filter page (K5 filters the drums, K6 the synths and K7 the whole mix), the pump on the
  Master out page (K8), the Master FX page and the shared LFO page.
- [ ] With FADER BANK on bank A, the faders should set the levels of T1 to T4. Bank B should set T5 to T8, bank C the
  sends to FX I, and bank D the sends to FX II. FADER BANK should be lit on every bank except A, and a fader should do
  nothing until you actually move it.
- [ ] K1 should set the master volume and show a volume bar. The pitch wheel should bend the track and should not
  bend anything while it rests. The mod wheel should add vibrato.

## 13. Saving and power

- [ ] Stop and wait a moment; LOOM-837 should save by itself. BT should save at once, and holding BT while pressing
  pad 1, 2 or 3 should save to that slot.
- [ ] Press GLOBE and SCALE, load another project, and then come back. Everything should be as you left it.
- [ ] Turn the SMK-37 off while stopped and turn it on again. The project, scenes, song, seeds, dice holds and inserts
  should all be kept.
- [ ] Unplug the SMK-37 while it plays and plug it back in. It should start normally.

## 14. Connections

- [ ] Connect USB to a computer. Each track's notes should go out on its own MIDI channel (T1 on channel 1 through T8
  on channel 8), along with the clock. A CC sent from the computer should move a knob.
- [ ] Hold BT to open the MIDI settings and test Bluetooth MIDI.
- [ ] Pair Bluetooth headphones from GLOBE, Setup, SCALE, AUDIO DEVICE. The sound should play through them.
- [ ] The computer should see the SMK-37 as a ten-channel audio input, with the master on channels 1 and 2 and the
  tracks on channels 3 to 10.
- [ ] LOOM-8's Presets page (charlesvestal.github.io/fm1-loom) should load and save presets over USB.
- [ ] Try the site's Backup page: back up the projects and then put them back. Nobody has tried this on an SMK-37
  yet, so write down exactly what happens.

## 15. Help and setup

- [ ] The help cards should name the SMK-37's buttons. When you turn HELP CARDS off on the Setup page, no cards should
  appear, and turning it on again should bring them back.
- [ ] Hold BT for about a second and let go. Setup's MIDI settings should open.
