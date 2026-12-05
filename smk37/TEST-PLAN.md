# LOOM-837 test plan (SMK-37 Elite)

This plan has two parts. Part 1 lists the tests that run automatically on a computer every time the firmware is
built, so you don't need to repeat them by hand. Part 2 lists the tests that only a person with the keyboard can do,
because they depend on seeing, hearing or feeling the hardware.

## Part 1: Automated tests

`smk37/run_tests.sh` builds a simulated SMK-37 on the computer and runs scripted sessions on it. Each script presses
buttons, turns knobs, hits pads and plays keys, and then checks the result: what is on the screen, what the
pattern holds, what the screen reader announces, which notes play, and how loud the output is. In the simulated
SMK-37, a script's white key presses the pad in the same place, because the pads do every job of the FM-1's white
keys. That lets LOOM-8's own 99 scripts test the SMK-37's code without any changes. Four more scripts test the
features that only the SMK-37 has.

The tests have already caught two display bugs that only the SMK-37 had: the hint for a held step ran off the
screen, and in large type the random player's seeds were drawn over the line beneath the title. Both are fixed.

These tests check the firmware's logic. They cannot tell whether a pad shows the right colour to your eye, whether a
key feels right, or whether a sound is pleasant. Part 2 covers those.

### What the computer checks

| Area | What is checked | Scripts |
| --- | --- | --- |
| Starting up | The firmware boots, draws every page on a kit track, a synth track and the aux tracks, plays for two seconds and stops cleanly. | smoke, pages |
| Writing beats and melodies | A beat is written on the kit, a bass line and a melody are written on synth tracks, and two chords are written on the Steps page. | beat, bass, ux_beat, ux_melody, ux_chords |
| Step editing | Several steps can be held and edited together, a held step gets a length from a later pad, a removed step comes back plain, and a held step's SCALE list works over the lock editor. | multistep, stepfresh, heldsteplist |
| Chance, conditions and tricks | Each sound on a kit step keeps its own chance and tricks, the jump trick offers the right beats, and the tick marks, trick letters, chance and lock dots stay in place on the screen. | hits, jump, ticks |
| Locks | Locks are written on held steps, and a knob can be reset to its default from any page. | bass, reset |
| Copying | COPY and PASTE for steps, bars and patterns; COPY TO EMPTY; COPY DRUM and PASTE DRUM; COPY SCENE, PASTE SCENE and DUPLICATE SLOT. | copyempty, copypaste |
| Chord mode | Holding a step and tapping SEQ writes a chord onto it. | chordmode |
| The Bar page and long patterns | The Bar page writes steps as Steps does, holding SEQ with black keys 1 to 4 jumps to and loops bars, and SEQ + SEQ PLAY starts from the bar on the screen. | barsteps, loop, playfrom |
| Moving a pattern | SEQ held + OCTAVE- or OCTAVE+ moves a pattern by an octave, and one undo takes it back. | pattern_octave |
| Recording | Live recording starts from step 1, the "on note" count-in waits for the first key, knob motion is recorded while SEQ REC is held, and step record's clears work. | liverec, firstnote, recknob, stepclear |
| Undo and redo | PATCH + SEQ REC and PATCH + SEQ PLAY undo and redo sounds, the master, the song and steps with their locks. | undo, holdedit |
| Scenes | Scenes are cloned and muted, a switch while playing waits for the bar line or switches at once, pattern-end switching works, K4 steps through the scenes in use, and holding a scene's pad clears it. | scenes, scenesknob, sceneclear, edits |
| The song | The Song page's bar fills through each slot while playing, and a song set to stop ends exactly at its last bar line. | songprog, songend |
| Throws | The Throws page fires throws from any track, and the THROW track's keys fire them too. | punch |
| Weave | ARP's Weave page weaves T2 with T1's beat and KEEP AS PATTERN saves the result; the WEAVE track records and plays weaves. | weavepage, weavetrack |
| The conductor | A track follows the conductor's progression at scale 4, and harmony snaps a follower's notes to the chord. | brain, harmony |
| The MOD track | Lanes are added and learned, the knobs show what a lane is holding, and a project with the MOD track selected saves and loads. | modtrack, modknobs, modsave, modview |
| The random player | Its knobs, its note pool and its steps work as described. | random |
| Kits and drums | Factory and user kits load, no more than three kits play at once, a kit's PARA pages write steps, a key is picked while playing without an unwanted preview, the kit's insert and sends work, a kit's pads flash and fade on the screen, and each key keeps its own envelope and filter. | kits, kits4, kits8, kitedit, kitpick, kitchar, kitsends, padflash, samples |
| Sounds and engines | Each engine's PARA pages and their knobs, the second knob page, knit's osc 2 and extras, tartan's pages, the slice engine, the MIDI engine, user presets, preset packs, a kit in a preset pack, and PARA held + K3 changing the engine. | editpages, sub, osc2fine, osc2page, knitextras, tartanpages, slice, midiengine, userpresets, presetpack, kitpack, holdedit, ux_sound |
| Envelopes and LFOs | The mod envelopes, very long envelope times, and changing the LFO type while keeping the matching knobs. | menv, longenv, lfotype |
| Effects | The delay's time steps and its ping width, the effects' shared memory pool and what happens when it is full, and the master filter. | delaytime, pingwidth, poolroom, poolfull, masterfilter |
| Mixing | Solo, the pump, the overload guard, and sending note mutes out as MIDI CC 9. | solo, pump, guard, muteout |
| Saving and projects | Saving survives a restart, autosave can be turned off, the keyboard opens the last project at power-on, GLOBE's project list shows each slot's tempo and scene count, older project formats load, and backups over USB can be made and put back. | save, autosave_off, lastslot, glo_projects, slot_reads, migrate, migrate17, backup |
| MIDI | Fixed channels, the CC map in and out, scenes over MIDI, endless CCs, and step record from MIDI notes. | midicc, ccendless, midisteprec |
| USB audio | The ten USB audio channels carry the master on 1 and 2 and tracks 1 to 8 on 3 to 10, each before its pan. | usbtracks |
| The screen and the reader | Every page, engine and type is checked for text that overlaps or overflows the screen, in normal and in large type, with the SMK-37's button names. The melodic step cells are checked at their fullest, and so are the screen reader's announcements on the main paths. | layout sweep, layout sweep in large type, melcells, reader, algo |
| **SMK-37: kits on K4** | K4 steps through the kits on a kit's Steps and PARA pages, starting from the track's own kit; undo brings it back; on a kit's PARA pages, a pad writes a step, holding SEQ makes the pads only play, and you stay on PARA. | smk37/tests/kits |
| **SMK-37: pad colours** | A pad lights in the track's colour when its step is on and goes dark when it is off, and another track's steps light in its own colour. | smk37/tests/pads |
| **SMK-37: panel** | < and > turn the pages; KNOB BANK holds and frees the dice; the faders set levels, and FADER BANK steps through its four banks; an outer key plays the kit; the keybed plays notes on the Steps page; the wheels move without trouble; BT held opens the MIDI settings. | smk37/tests/panel |
| **SMK-37: freeze, reverse and tape stop** | Pad 15, the last black key and pad 16 fire the three new throws. Freeze stops the kit's hits, reverse runs the playhead backwards and returns it in time, and tape stop lets only five hits through in a bar and lets them back when released. | smk37/tests/throws |
| **SMK-37: its own features** | An insert is switched off for one pattern, and KNOB BANK steps the random player's seed hold through both, notes, rhythm and off. | smk37/tests/features |

### LOOM-8 scripts that the SMK-37 skips

Seven of LOOM-8's scripts check things that the SMK-37 does differently on purpose, so the test run skips them. The
areas they cover still need a check by hand, and Part 2 includes those checks.

| Script | Why it is skipped |
| --- | --- |
| bluetooth | It expects the FM-1's wording ("press SEL"), and the SMK-37 says "press SCALE". |
| modtrack | One of its checks expects "KNOB 1", and the SMK-37 says "K5". |
| projects, copypaste, mixmute | They expect the random sounds that a new FM-1 project gets. On the SMK-37, a new project's band comes from a seed, so its sounds differ. |
| upload, wavetable | They use sample banks laid out for the FM-1's 200 KB bank, which the SMK-37's 132 KB bank correctly refuses. |

### Tests that the computer runs on the keyboard over USB

`smk37/hw_test.py` tests the keyboard itself while it is connected by USB. It uses LOOM-8's remote control, which
can press the buttons, turn the knobs and play the keys from F3 to G5 as a player would. It checks each result with
the screen reader, which tells the computer in words what is on the screen. It can also listen to the keyboard's USB
audio and watch the pads through a camera. It never saves, records or writes a step. The only setting it changes is
Setup's CLOCK, which it sets to send for about half a minute and then sets back. It leaves the keyboard stopped on
SEQ's page.

#### Running it

1. Connect the keyboard by USB. Close any other program that uses its MIDI port or its audio, such as the LOOM-8 web
   page or a DAW.
2. Load a busy project, such as the eight-track loop from section 8 of Part 2, because the soak plays the current
   project. Make sure that the pattern loops, so that it keeps playing for the whole soak.
3. Leave the wheels and the controls alone while it runs.
4. From the LOOM-837 folder, run one of these commands:

```
py smk37/hw_test.py                                  # every check, with a ten-minute soak
py smk37/hw_test.py --minutes 480 --camera 0         # the overnight run: eight hours, with the camera
```

The script prints PASS, FAIL or SKIP for each check, and a total at the end. Everything it finds goes into
`build/hw_test/` under the date and time of the run. That includes `report.txt`, which repeats what the screen showed;
`readings.csv`, which holds every reading of the Debug page; the camera's snapshots; and the audio around any break.

#### The overnight run

For the overnight run, set up the camera before you start:

1. Point a webcam or a phone used as a webcam straight down at the pads, close enough that the pads fill most of the
   picture. Keep it steady, and turn off any light that shines on the pads or changes during the night.
2. Start the script with `--camera 0`. If the first camera is the wrong one, try `--camera 1`. A window shows the
   camera's picture. Drag a box around the sixteen pads so that its edges touch the outer edges of the outer pads,
   and press Enter. The script remembers the box, and `--yes` reuses it next time without asking.
3. Press Enter when the script asks, and leave it running.

The soak keeps going after a failure. If the keyboard stops answering, the script opens the USB link again. If
playback stops, it reads the crash history, notes whether there was a crash, and starts playback again. In the
morning, `report.txt` lists every problem in the order it happened.

#### What it checks

| Check | What the script does, and what must happen |
| --- | --- |
| The crash history can be read | The script reads the crash history at the start, so that it can find any new crash at the end. |
| The keyboard answers over USB | The keyboard must answer with its firmware's name. |
| The Setup page reports the version | The script goes to Setup and reads the firmware's version from the screen. |
| Each page button opens its page | The script presses SEQ, PARA, CHORD, NOTE REPEAT, FX, ARP, PATCH and GLOBE, and each press must announce a new page. |
| OCTAVE+ and OCTAVE- answer | On SEQ's Steps page, each button must announce a change of bar. |
| K2 steps through the pages | On GLOBE's Mix page, K2 must step to FX I and back to Mix. |
| The keybed plays without writing steps | The script plays all sixteen white keys and a chord on the Steps page, and the steps must not change. |
| SEQ PLAY starts and stops playback | The Debug page must say "playing" after the first press and "stopped" after the second. |
| The wheels read zero at rest | The Debug page reports both wheels, and both must read 0 while nobody touches them. This check guards against the stuck mod wheel that caused the warble on T4. |
| MIDI clock, Start and Stop from the computer | The script sends MIDI Start and clock at 120 BPM, and the sequencer must start. When it sends Stop, the sequencer must stop. This needs Setup's CLOCK set to receive, which is the default. |
| A burst of MIDI notes | The script sends about 1,500 notes on all eight channels in four seconds. The keyboard must keep answering, and no dropouts may be added. |
| The MIDI notes are heard on the tracks' USB channels | While the notes play, the script measures each track's own USB audio channel, and at least one must sound. It lists the tracks that stayed silent, which is expected for a muted or empty track. |
| MIDI clock out is steady | The script sets CLOCK to send, plays for twenty seconds, and times every clock message. The tempo must match the project's to within half a percent, no clock may be missing, and no clock may be more than 5 ms off. Then it sets CLOCK back. |
| The pages match the simulator's | The script walks every page of each button's group with K2, on the keyboard and in the simulator, and the pages must be the same. Groups whose pages depend on the track's type are compared only when T1 is the same type in both. This needs WSL and the simulator built with `sh smk37/run_tests.sh`. |
| Playback soak | The script plays the project on SEQ's Steps page and, every thirty seconds, switches to the Debug page, reads it and switches back. No dropouts may be added, playback must never stop, the keyboard must always answer, and the wheels must read 0. It reports the audio load, the highest peak, the most voices, the guard's trips and the slowest answer. |
| The USB audio has no breaks | During the soak, the script scans the master for a repeated block, a gap of silence or a held sample, and it saves the audio around each one. |
| The pads show no stray colours | With `--camera`, the camera learns the pads' colours during the first ninety seconds of the soak. After that, a pad lit in any other colour is a failure, and the script saves a snapshot with that pad marked. |
| No new crash was recorded | The script reads the crash history again, and it must hold no new crash. |

The remote control cannot reach the pads, KNOB BANK, FADER BANK, < and >, the faders, the wheels or the outer keys,
and the camera and the audio cannot tell whether a sound is pleasant or a key feels right. The hand tests in Part 2
still cover all of those.

## Part 2: Tests on the keyboard

### Before you start

1. Flash the latest firmware, `app/build-smk37-elite/loom-smk37-elite.fwsc`. Your samples and projects stay as they
   are.
2. Work in project slot 3, or in any slot you don't mind losing. To open it, press GLOBE, then SCALE, pick slot 3
   with K2, and press SCALE again. An empty slot starts a new project with random sounds.
3. Keep a notebook or a text file beside you. For every failure, write down what you did, what you expected and what
   actually happened. A photo or a short phone video helps a great deal, especially for the pad lights.

In these steps, "pad 1" to "pad 16" are the pads, with pads 1 to 8 on the top row. "Black key 1" to "black key 11"
are the black keys from F#3 to F#5. K2 turns the page, K3 picks the track, K4 is the page's list knob, and K5 to K8
are the page's four knobs.

### 1. The pad lights (the long watch)

The pad lights' earlier fault appeared only now and then, so a short look can't show that it is fixed. This test
takes about twenty minutes, most of which is waiting.

1. On T1, the kit track, press SEQ and switch on 12 of the 16 pads' steps, as in the loop where you saw the fault.
2. Press SEQ PLAY and let the loop play for at least **five minutes**. Watch the pads as much as you can. Every pad
   should show the track's colour (at full or dim brightness) or be dark. Count every pad that briefly shows another
   colour, such as red, green or blue.
3. Press SEQ PLAY to stop, and leave the keyboard alone for another **five minutes**, watching the pads now and then.
   They should not change colour at all while stopped.
4. Press SEQ, then PARA, and back several times. The first pad should never stay green.
5. Repeat steps 1 and 2 on a synth track (T2 or T3) for another five minutes, because each track has its own colour.

**It passes** if you see no stray colours in the whole test. **If you see any**, write down how many you saw in how
many minutes, whether the loop was playing or stopped, which page you were on, and which colour appeared. Take a
video if you can. That tells me which of the two possible causes remains.

### 2. The pads

1. On the Steps page, tap each of the 16 pads once. Each one should switch its own step on, and nothing else.
2. Tap each pad again to switch the steps off.
3. On T1, press PARA and hit pads 1 to 11 while holding SEQ. Each pad should play a kit sound without writing a step.
   Hit them softly and then hard; the soft hits should sound quieter.
4. Hit one pad rapidly about ten times. Every hit should register, with no missed or doubled hits.
5. Hold a pad for a couple of seconds and let go. Nothing should stick on.

### 3. The keybed and the outer keys

1. On a synth track, press PARA and play every key from C3 to C6, all 37 of them. Each key should play its own note,
   rising evenly from bottom to top, with none silent.
2. Play a few keys softly and then hard. The soft notes should be clearly quieter.
3. Hold a chord of four keys for a few seconds and let go. Every note should stop when you let go.
4. Press OCTAVE- and OCTAVE+. The keys should play an octave lower and higher.
5. On T1, the kit track, play the outer keys (C3 to E3 and G#5 to C6). The low five should play the kick, snare, hat,
   open hat and clap, and the high five should play the next five sounds.
6. On the Steps page of a synth track, play the keybed. It should play notes, even though the pads are steps there.

If several keys or pads misbehave in the same way, the hardware calibration may need redoing. To calibrate, hold
OCTAVE- and OCTAVE+ while you turn the keyboard on.

### 4. The knobs

1. Turn K1 both ways. The volume should change smoothly, and the header should show a volume bar while it turns.
2. On any sound page, turn K5 to K8 slowly and then quickly, both ways. Each value should follow the knob smoothly,
   without skipping or jumping backwards.
3. Turn K2, K3 and K4 one click at a time. Each click should move exactly one page, one track or one item.

### 5. The faders

1. With FADER BANK unlit (bank A), move faders 1 to 4 one at a time over their whole range. They should set the
   levels of T1 to T4, and the screen should show each level as it moves, from 0 at the bottom to 127 at the top.
2. Press FADER BANK. It should light, and the screen should say T5-T8 levels. Move the faders again and check that
   they now set T5 to T8. Press it twice more for the sends to FX I and FX II, and once more to return to bank A,
   where it goes dark.
3. Set a fader to the middle, switch banks, change that track's level another way (for example on the Mix page),
   and switch back. When you touch the fader, the level should not jump. The fader should take over only once it
   moves.

### 6. The wheels

1. Leave the pitch wheel alone and play a held note. The pitch should stay exactly in tune.
2. Push the pitch wheel up and down while holding a note. The note should bend smoothly by the bend range set on the
   track's Play page, and return exactly to pitch when you let go.
3. Push the mod wheel up while holding a note. You should hear vibrato growing as the wheel goes up, and it should
   stop when the wheel returns to the bottom.
4. Repeat the steps that caused the warble on T4. Play the project with T4's long note, press PATCH, and use K3 to
   select T4. Then press SEQ. The note must stay steady on both pages, with no warble and no up-and-down movement.
5. Move the mod wheel all the way up and back down a few times, and then let it rest. Press GLOBE and turn K2 to the
   Debug page, the last one. Within a second of letting go, the page must say "mod wheel 0", and the long note must
   stay steady. Check "pitch wheel 0" the same way after you use the pitch wheel.

### 7. The buttons and the screen

1. Press each printed button once: SEQ, PARA, CHORD, FX, NOTE REPEAT, ARP, GLOBE, PATCH, SCALE, BT, SEQ PLAY,
   SEQ REC, OCTAVE-, OCTAVE+, <, >, KNOB BANK and FADER BANK. Each should do the job given in SMK37.md's controls
   table.
2. SEQ PLAY should light green while playing and red while recording. KNOB BANK should light while it is holding
   something or showing a page's second page. FADER BANK should light on banks B, C and D.
3. Hold BT for about a second and let go. Setup's MIDI settings should open.
4. Hold a step on a synth track's Steps page. The hint line at the bottom should read "PADS length", "ARP tricks",
   "PARA etc. lock" and "SEQ notes", with nothing overlapping or cut off.
5. Hold each button for a moment to see its help card. The cards should name the SMK-37's buttons. Then go to
   GLOBE, Setup, press SCALE, and switch HELP CARDS off; holding a button should then show no card. Switch it back on.
6. Turn on large type (GLOBE, Setup, SCALE, LARGE TYPE) and look through a few pages. The text should fit everywhere.
   Turn it off again.

### 8. The sounds

1. Load each of LOOM-8's kits and each of the six new kits (Corduroy, Tweed, Flannel, Lurex, Chiffon and Gingham)
   with K4 on the kit's Steps page. Play every key of each kit. Every key should make a sound, and none should click,
   distort or cut off abruptly. The "hey", swell, subdrop, knock and paper one-shots should play in the kits that use
   them.
2. Press PATCH, SCALE, and pick RANDOMIZE PRESETS a few times. Each new band should sound reasonable as a whole, with
   no silent or wildly loud tracks. (The automated tests can't check the SMK-37's seeded bands.)
3. Start a new project in an empty slot and check the same things.
4. Build a busy loop with all eight tracks playing, effects on, and the reverb and delay in use. Let it play for a
   few minutes. Listen for crackles, dropouts or stuck notes.
5. Play that loop and press FX, then turn K2 to the last page, Throws. Hold pad 15, which is freeze. The notes that
   are sounding must keep sounding, and nothing new may play. Let go, and the loop must carry on in time with no
   stuck notes.
6. Hold the last black key, F#5, which is reverse. The steps must play backwards. Let go, and the loop must come back
   on the beat, as if it had never reversed.
7. Hold pad 16, which is tape stop. The sound must slow down and fall in pitch over about a second and then go
   silent. Let go, and it must start again at once, in time.
8. Turn K5 to latch on and repeat steps 5 to 7 with single taps, which turn each throw on and off. On the Throws
   page, the drawings of pads 15 and 16 must show "f" and "t" beneath them. While a throw is on, its key in the
   drawing must be lit, and pads 15 and 16 must light on the keyboard as well.

### 9. Samples and wavetables

The automated tests skip these on the SMK-37, so they need a check by hand.

1. Connect the keyboard by USB and run `python3 tools/loom_samples.py info`. It should list LOOM-8's 13 sounds and
   your five one-shots, and report the bank's use out of 132 KB.
2. Set a drum key's model to sample and step through the samples. Each factory sound and each of your one-shots
   should play.
3. If you have a short WAV of your own, load it after the one-shots (list the five one-shots first, as SMK37.md
   explains) and check that it plays.
4. On a synth track, press SCALE, set ENGINE to slice, and play the keys. Each key should play one slice of the break.

### 10. Saving and power

1. Make a change, stop, and wait a few seconds. LOOM-837 should save by itself.
2. Hold BT and press pad 1, 2 or 3 to save to that slot.
3. Press GLOBE, then SCALE, load another project, and then come back. Everything should be as you left it.
4. Turn the keyboard off while stopped, and turn it on again. The project, scenes, song, seeds, dice holds and
   inserts should all be kept.
5. Unplug the keyboard while it is playing, and plug it back in. It should start normally and open your project.

### 11. USB

1. Connect the keyboard to a computer and open a MIDI monitor. Play a pattern on T1 and another on T2. T1's notes
   should arrive on MIDI channel 1 and T2's on channel 2.
2. In Setup's MIDI settings, set CLOCK so that the keyboard sends clock. The computer should receive a steady clock
   at the project's tempo, and a DAW should follow it.
3. Send a CC that the CC map uses from the computer. The matching knob should move on the screen.
4. In a DAW, record from the keyboard's ten-channel USB audio input. The master should be on channels 1 and 2, and
   each track on its own channel from 3 (T1) to 10 (T8).
5. Open <https://charlesvestal.github.io/fm1-loom/> in Chrome or Edge, connect, and save and load a preset.
6. Try the site's Backup page: back up your projects, change something, and put the backup back. Nobody has tried
   this on an SMK-37 yet, so write down exactly what happens. Only try it after saving anything you care about
   elsewhere.

### 12. Bluetooth

1. Hold BT for about a second to open the MIDI settings, turn on Bluetooth MIDI, and connect from a phone, tablet or
   computer. Notes and CCs should pass both ways, as they do over USB. (The automated test skips the Bluetooth
   pages, so check that their wording reads correctly too.)
2. Put a pair of Bluetooth headphones in pairing mode. Press GLOBE, go to Setup, press SCALE, pick AUDIO DEVICE, and
   pick the headphones. The sound should play through them without dropouts for a few minutes.

### 13. A long session

Play and edit normally for at least thirty minutes in one sitting, using as many pages as you can. The keyboard
should never freeze, restart or crash. If it does, write down what you were doing just before, and let me know.
LOOM-837 keeps a record of crashes, which can help find the cause.

### 14. What LOOM-8 0.21 to 0.23 added

These came from Charles's updates in December 2026. The simulator tests cover them, but nobody has tried them on
the keyboard yet.

1. Flash with the full installer, so that the resources are written too. Then pick Jacquard on a synth track and
   play it. It should sound as before; silence would mean the resources are missing.
2. Hold the lowest C of the keybed and the G# near the top together, then let go of the C first and the G# second.
   Both notes should stop. Try the same with a chord playing on the conductor. (This checks the stuck-note fix that
   only the SMK-37 needs.)
3. Put a slice sound on a track: press PARA, press SCALE, pick ENGINE and turn K3 to slice. Load one of your
   samples, set K6 to custom, and turn K2 to reach the Slices page. Hold a keybed key to pick the slice it plays, press OCTAVE+ to split it and OCTAVE- to merge it, and
   check that the hint at the bottom fits on the screen.
4. On the Song page, press SCALE and set RISER on a slot. A noise riser should build into that slot when the song
   reaches it.
5. On the Song page, hold SEQ and press SEQ PLAY. The bars before the slot you picked and its first two bars should
   loop until you stop.
6. Hold a step and turn K7 past the A:B choices to FILL. That step should play only in the bar before a scene
   change.
7. On a track's PARA page, press SCALE and set MIDI CHANNEL. A MIDI monitor should show the track's notes on that
   channel.
8. Type a band seed (PATCH, then SCALE, then BAND FROM SEED). The message should now read "BAND" and the four digits,
   with "K5-K8, then SCALE" beside it, and nothing cut off.

### 15. What LOOM-8 0.24 and 0.24.1 added

These also came from Charles's updates in December 2026. The simulator tests cover them, and a project saved on the
earlier SMK-37 firmware was checked there: it loaded, saved and loaded again with every step the same. Nobody has
tried them on the keyboard yet.

1. Before flashing, back up your projects. After flashing, open each project and check that its patterns play as
   before. Projects are converted to a new format when they load, and once saved, they no longer open on older
   firmware.
2. If you had turned HELP CARDS off in GLOBE's Setup, check that it is still off. Then check that REC's MODE is on
   "auto" and not "extend". (On the SMK-37, both settings used to share one bit, and the new firmware moves HELP
   CARDS to its own.)
3. On an empty pattern, press SEQ REC and play for a few bars. The pattern should grow as you play and stop growing
   where your last note was. On a pattern that already has notes, a take should record over it instead.
4. Set a pattern's LENGTH past 64 steps. OCTAVE+ and OCTAVE- should move through all its bars, and the pads should
   show and write each bar's steps.
5. On Steps, press > and check that the second page shows QUANT, GATE, GROOVE and SHAPE on the knobs.
6. On Steps, press SCALE and run DELETE BAR on a pattern longer than one bar. That bar should disappear and the
   later ones move up. On a pattern of one bar, DELETE BAR should clear it.
7. In GLOBE's Setup, change TEMPO with K3, and check that the tempo changes.
8. On a synth track's second Play page, set GROUP to drums and then to melodic with K5. The track's fills, octave
   and master filter should follow the group.
9. On a kit track, press a sound's key on Steps while the pattern plays. The sound should play. With SEQ held, the
   key should pick the sound without playing it.

### 16. What LOOM-8 0.25 added

These came from Charles's update on 5 December 2026. The simulator tests cover them, but nobody has tried them on
the keyboard yet.

1. Open a project that has an arp track, and check that its notes are as long as before. The arp's old short,
   medium and long settings are converted to the new gate knob when the project loads.
2. On an arp track, turn the gate knob from its lowest setting to its highest. The notes should go from very short
   clicks to notes that run into each other.
3. On the arp's Hold page, set KEYS to chords with K6 and hold a key. The arp should play a chord in the
   conductor's key and scale, and each key you add should add its own chord.
4. On a track's pump LFO, set the source to "kicks". The track should duck on every kick in your kit tracks, even
   when a kit track is muted.
5. On knit, point an LFO past the module's four knobs, at the second oscillator. The LFO should move it.

### 17. Pad false hits and pad lights (December 2026)

The pad driver now has guards against false hits, modelled on M-VAVE's own firmware: a single spike, a knock or a
bounce right after a hit no longer plays. The pad lights are also sent again four times a second, so a garbled
frame lasts at most a quarter of a second. A small test checked the detector against made-up readings, but nobody
has tried it on the keyboard yet.

1. With a pattern stopped, shake the keyboard, tap its case near the pads and set it down firmly. No pad should
   play or light up, especially the left two.
2. Play each pad very softly, then normally, then hard. Every hit should play, and the velocity should follow how
   hard you hit. If the softest hits no longer play, note how soft they were (SMK_PAD_MIN can be lowered).
3. Play a fast roll on one pad with two fingers. Each hit should play, with no doubled hits.
4. Hold a pad down and change the pressure. The pressure should still change the sound where pressure is used.
5. Play loops for a while and watch the pad lights. If a pad shows a wrong color, it should correct itself within
   a quarter of a second. If wrong colors stay longer, or come back often, film it.
