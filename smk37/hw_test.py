#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""LOOM-837's tests on the keyboard itself, over USB MIDI.

The script drives a connected SMK-37 through fm1-base's remote control (base/tools/fm1_remote.py), which presses the
buttons, turns the knobs and plays the keybed as a player would. It checks the results with the screen reader, which
says what is on the screen in words, and with the Debug page, which reports the audio load and the dropouts. It also
reads the crash history before and after, and it fails if a new crash appears.

The remote reaches the fourteen buttons that the SMK-37 shares with the FM-1, the knobs K2 to K8, and the 27 keys from
F3 to G5. It cannot reach the pads, KNOB BANK, FADER BANK, < and >, the faders, the wheels or the outer keys, and it
cannot see the pad lights or hear the sound, so smk37/TEST-PLAN.md's hand tests still cover those.

The script never presses BT (save), SEQ REC or SCALE, never writes a step, and never changes a setting, so the project
and the settings stay as they are. It does start and stop playback, and it leaves the keyboard stopped on SEQ's page.

  py smk37/hw_test.py [--minutes N] [--port NAME] [--yes]

  --minutes N   how long the playback soak runs (10 by default; 0 skips it)
  --port NAME   part of the keyboard's MIDI port name, if the script cannot find it by itself
  --yes         start without asking first

Before running it, connect the keyboard by USB, close any other program that uses its MIDI port (such as the LOOM-8
web page or a DAW), and load a busy project, because the soak plays whatever the current project holds. The script
needs Python with mido and python-rtmidi (pip install mido python-rtmidi), which the installer also uses.
"""
import argparse
import re
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "base" / "tools"))
import fm1_remote  # noqa: E402

SR = fm1_remote.SR
LH = fm1_remote.LH
SAY = 16

# the SMK-37's printed names for the remote's buttons and knobs (SMK37.md's controls table)
BTN = {"FX": "FX", "SCALE": "SEL", "CHORD": "ENV", "NOTE REPEAT": "LFO", "PARA": "EDIT", "GLOBE": "GLO",
       "PATCH": "HOME", "BT": "SAVE", "ARP": "ARP", "SEQ": "SEQ", "SEQ PLAY": "PLAY", "SEQ REC": "REC",
       "OCTAVE-": "OCT-", "OCTAVE+": "OCT+"}
KNOB = {"K2": "SELECT", "K3": "ALGO", "K4": "PRESET", "K5": "K1", "K6": "K2", "K7": "K3", "K8": "K4"}
WHITE_KEYS = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26]   # F3 to G5's white keys (plat.h)
DEBUG_RE = re.compile(r"(playing|stopped).*?audio load (\d+) percent, voices (\d+).*?peak (\d+) percent, "
                      r"guard trips (\d+), dropouts (\d+)")


class Keyboard:
    """The connected keyboard: the remote's hands, and what the screen reader says."""

    def __init__(self, port):
        self.fm = fm1_remote.FM1(port)
        self.mido = self.fm.mido
        self.said = []                      # every SAY heard, in order, as (time, text)
        self.lock = threading.Lock()        # (the clock thread and the main thread both send)
        self.hello = None
        self.send(SR + [1, 1])              # HELLO: the keyboard answers with its name and says each change from now
        t0 = time.time()
        while time.time() - t0 < 2 and self.hello is None:
            self.pump()
            time.sleep(0.01)

    def send(self, data):
        with self.lock:
            self.fm.sysex(data)

    def send_msg(self, msg):
        with self.lock:
            self.fm.out.send(msg)

    def pump(self):
        """Read everything waiting, keeping what the screen reader says and the other frames for later."""
        other = []
        for m in self.fm.inp.iter_pending():
            if m.type != "sysex":
                continue
            d = list(m.data)
            if d[:3] == SR and len(d) > 3:
                if d[3] == 1 and self.hello is None:
                    name = bytes(b for b in d[5:] if b < 128).split(b"\0")[0].decode("ascii", "replace")
                    self.hello = name
                elif d[3] == SAY:
                    self.said.append((time.time(), bytes(d[5:]).decode("latin1", "replace")))
            else:
                other.append(d)
        return other

    def settle(self, secs=0.25):
        t0 = time.time()
        while time.time() - t0 < secs:
            self.pump()
            time.sleep(0.01)

    def mark(self):
        self.pump()
        return len(self.said)

    def heard_since(self, mark):
        self.pump()
        return [t for _, t in self.said[mark:]]

    def tap(self, name, hold=0.08):
        bit = 1 << fm1_remote.BTN.index(BTN[name])
        self.fm.btn |= bit
        self.send(fm1_remote.LC + [1, self.fm.btn & 0x7F, (self.fm.btn >> 7) & 0x7F])
        time.sleep(hold)
        self.fm.btn &= ~bit
        self.send(fm1_remote.LC + [1, self.fm.btn & 0x7F, (self.fm.btn >> 7) & 0x7F])
        self.settle(0.35)

    def turn(self, knob, n):
        role = fm1_remote.ENC.index(KNOB[knob])
        while n:
            step = max(-63, min(63, n))
            self.send(fm1_remote.LC + [3, role, 64 + step])
            n -= step
        self.settle(0.35)

    def keys(self, mask):
        self.send(fm1_remote.LC + [2, mask & 0x7F, (mask >> 7) & 0x7F, (mask >> 14) & 0x7F, (mask >> 21) & 0x7F])

    def release_all(self):
        self.fm.btn = 0
        self.send(fm1_remote.LC + [1, 0, 0])
        self.keys(0)
        self.settle(0.2)

    def where(self, secs=1.5):
        """What is on the screen, in words (the screen reader's "where am I"), and how long the answer took."""
        m = self.mark()
        t0 = time.time()
        self.send(SR + [3])
        while time.time() - t0 < secs:
            got = self.heard_since(m)
            page = [t for t in got if ", page " in t or t.startswith("Debug")]
            if page:
                return page[-1], time.time() - t0
            time.sleep(0.01)
        return None, None

    def crashes(self):
        self.pump()
        self.send(LH)
        texts, t0, end = [], time.time(), None
        while time.time() - t0 < 4 and end is None:
            for d in self.pump():
                if d[:3] == LH:
                    texts.append(bytes(d[3:]))
                    if texts[-1].startswith(b"end "):
                        end = True
            time.sleep(0.01)
        recs, n = fm1_remote.parse_crash_frames(texts)
        return recs, n


class Report:
    def __init__(self):
        self.rows = []

    def add(self, name, ok, detail):
        self.rows.append((name, ok, detail))
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")
        sys.stdout.flush()

    def failed(self):
        return [r for r in self.rows if not r[1]]


def page_name(text):
    return text.split(",")[0] if text else "nothing"


def goto_global(kb, name):
    """GLOBE, then K2 until the page is NAME (Mix, FX I ... Setup, Debug). Returns the where-am-I text, or None."""
    kb.tap("GLOBE")
    for _ in range(12):
        text, _ = kb.where()
        if text and text.startswith(name + ","):
            return text
        kb.turn("K2", 1)
    return None


def test_identity(kb, rep):
    ok = kb.hello is not None
    rep.add("The keyboard answers over USB", ok,
            f'it calls itself "{kb.hello}" on the port "{kb.fm.name}".' if ok else "it did not answer the HELLO.")
    text = goto_global(kb, "Setup")
    m = re.search(r"version ([^\s.,]+(?:\.[^\s.,]+)*)", text or "")
    rep.add("The Setup page reports the firmware's version", bool(m),
            f"the version is {m.group(1)}." if m else f'the Setup page said "{text}".')


def test_buttons(kb, rep):
    """Each shared button that opens a page announces a new page."""
    last, bad, seen = None, [], []
    for name in ["SEQ", "PARA", "CHORD", "NOTE REPEAT", "FX", "ARP", "PATCH", "GLOBE", "SEQ"]:
        m = kb.mark()
        kb.tap(name)
        pages = [t for t in kb.heard_since(m) if ", page " in t]
        if not pages or pages[-1] == last:
            bad.append(name)
        else:
            seen.append(f"{name} opened {page_name(pages[-1])}")
            last = pages[-1]
    rep.add("Each page button opens its page", not bad,
            ("; ".join(seen) + ".") if not bad else f"no new page was announced after {', '.join(bad)}.")
    # OCTAVE+ then OCTAVE- leaves the octave as it was; both must be taken without a fault
    m = kb.mark()
    kb.tap("OCTAVE+")
    kb.tap("OCTAVE-")
    heard = kb.heard_since(m)
    rep.add("OCTAVE+ and OCTAVE- answer", bool(heard),
            f'the keyboard said "{heard[0]}" and then "{heard[-1]}".' if heard else "the keyboard said nothing.")


def test_knob(kb, rep):
    text = goto_global(kb, "Mix")
    if not text:
        rep.add("K2 steps through the pages", False, "the script could not reach the Mix page.")
        return
    kb.turn("K2", 1)
    nxt, _ = kb.where()
    kb.turn("K2", -1)
    back, _ = kb.where()
    ok = bool(nxt) and "page 2 of" in nxt and bool(back) and "page 1 of" in back
    rep.add("K2 steps through the pages", ok,
            f"K2 went from Mix to {page_name(nxt)} and back to {page_name(back)}." if ok
            else f'after K2 the screen said "{nxt}", and then "{back}".')


def test_keybed(kb, rep):
    """On SEQ's Steps page, the keybed plays notes and must never write a step."""
    kb.tap("SEQ")
    before, _ = kb.where()
    if not before or not before.startswith(("Steps", "Bar")):
        kb.tap("SEQ")
        before, _ = kb.where()
    for k in WHITE_KEYS:
        kb.keys(1 << k)
        time.sleep(0.09)
        kb.keys(0)
        time.sleep(0.04)
    chord = (1 << 0) | (1 << 4) | (1 << 7)
    kb.keys(chord)
    time.sleep(0.4)
    kb.keys(0)
    kb.settle(0.4)
    after, _ = kb.where()
    ok = before is not None and before == after
    rep.add("The keybed plays without writing steps", ok,
            f"all sixteen white keys and a chord were played on {page_name(before)}, and the steps did not change."
            if ok else f'before the keys the screen said "{before}", and afterwards it said "{after}".')


def debug_reading(kb):
    text, secs = kb.where()
    m = DEBUG_RE.search(text or "")
    if not m:
        return None, secs, text
    keys = ("state", "load", "voices", "peak", "guard", "dropouts")
    v = dict(zip(keys, [m.group(1)] + [int(x) for x in m.groups()[1:]]))
    return v, secs, text


def test_transport(kb, rep):
    if not goto_global(kb, "Debug"):
        rep.add("SEQ PLAY starts and stops playback", False, "the script could not reach the Debug page.")
        return False
    kb.tap("SEQ PLAY")
    kb.settle(0.5)
    a, _, ta = debug_reading(kb)
    kb.tap("SEQ PLAY")
    kb.settle(0.5)
    b, _, tb = debug_reading(kb)
    ok = bool(a) and a["state"] == "playing" and bool(b) and b["state"] == "stopped"
    rep.add("SEQ PLAY starts and stops playback", ok,
            "the Debug page said playing after the first press and stopped after the second." if ok
            else f'the Debug page said "{ta}" and then "{tb}".')
    return True


def test_midi_in(kb, rep):
    """MIDI clock and Start from the computer start the sequencer (Setup's CLOCK is receive by default), Stop stops
    it, and a burst of notes on all eight channels is taken without a fault."""
    m = kb.mido
    stop = threading.Event()

    def clock():
        nxt = time.time()
        while not stop.is_set():
            kb.send_msg(m.Message("clock"))
            nxt += 60 / 120 / 24
            time.sleep(max(0, nxt - time.time()))

    kb.send_msg(m.Message("start"))
    th = threading.Thread(target=clock, daemon=True)
    th.start()
    time.sleep(1.5)
    a, _, ta = debug_reading(kb)
    kb.send_msg(m.Message("stop"))
    stop.set()
    th.join()
    kb.settle(0.6)
    b, _, tb = debug_reading(kb)
    ok = bool(a) and a["state"] == "playing" and bool(b) and b["state"] == "stopped"
    if ok:
        rep.add("MIDI clock, Start and Stop from the computer", ok,
                "Start and clock at 120 BPM started the sequencer, and Stop stopped it.")
    elif a and a["state"] == "stopped":
        rep.add("MIDI clock, Start and Stop from the computer", False,
                "the sequencer did not start. Setup's CLOCK may not be set to receive, and that is the default.")
    else:
        rep.add("MIDI clock, Start and Stop from the computer", False,
                f'the Debug page said "{ta}" and then "{tb}".')

    t0, sent = time.time(), 0
    while time.time() - t0 < 4:
        for ch in range(8):
            note = 48 + (sent % 24)
            kb.send_msg(m.Message("note_on", channel=ch, note=note, velocity=90))
            kb.send_msg(m.Message("note_off", channel=ch, note=note, velocity=0))
            sent += 1
        time.sleep(0.02)
    for ch in range(8):
        kb.send_msg(m.Message("control_change", channel=ch, control=123, value=0))   # all notes off
    kb.settle(0.5)
    c, secs, tc = debug_reading(kb)
    ok = bool(c) and c["dropouts"] == (b or c)["dropouts"]
    rep.add("A burst of MIDI notes on all eight channels", ok,
            f"{sent} notes were taken, the keyboard answered in {secs * 1000:.0f} ms afterwards, and no dropouts "
            f"were added." if ok else f'after {sent} notes the Debug page said "{tc}".')


def test_soak(kb, rep, minutes):
    if minutes <= 0:
        return
    if not goto_global(kb, "Debug"):
        rep.add("Playback soak", False, "the script could not reach the Debug page.")
        return
    first, _, _ = debug_reading(kb)
    kb.tap("SEQ PLAY")
    t0, n, missed, worst_rt, last = time.time(), 0, 0, 0.0, None
    loads, peaks, voices, stopped_seen = [], [], [], 0
    print(f"  ...  the soak plays the current project for {minutes} minutes and reads the Debug page every five "
          f"seconds.")
    try:
        while time.time() - t0 < minutes * 60:
            v, secs, _ = debug_reading(kb)
            if v is None:
                missed += 1
                if missed >= 3:
                    break
            else:
                missed = 0
                n += 1
                worst_rt = max(worst_rt, secs)
                loads.append(v["load"])
                peaks.append(v["peak"])
                voices.append(v["voices"])
                stopped_seen += v["state"] != "playing"
                last = v
            left = minutes * 60 - (time.time() - t0)
            if n and n % 12 == 0:
                print(f"  ...  {int((time.time() - t0) / 60)} of {minutes} minutes: load {last['load']} percent, "
                      f"peak {max(peaks)} percent, dropouts {last['dropouts']}.")
                sys.stdout.flush()
            time.sleep(max(0, min(5, left)))
    finally:
        kb.tap("SEQ PLAY")
    if missed >= 3 or not last or not first:
        rep.add("Playback soak", False, "the keyboard stopped answering during the soak.")
        return
    added_drop = last["dropouts"] - first["dropouts"]
    added_guard = last["guard"] - first["guard"]
    ok = added_drop == 0 and stopped_seen == 0
    rep.add("Playback soak", ok,
            f"over {minutes} minutes and {n} readings, the audio load averaged {sum(loads) / len(loads):.0f} percent, "
            f"the highest peak was {max(peaks)} percent, the most voices were {max(voices)}, the guard tripped "
            f"{added_guard} times, {added_drop} dropouts were added, and the slowest answer took "
            f"{worst_rt * 1000:.0f} ms." + ("" if stopped_seen == 0 else
                                            f" Playback was found stopped in {stopped_seen} readings."))
    if max(voices) == 0 and max(peaks) < 5:
        print("  NOTE  The project seems to be silent, so the soak tested very little. Load a busy project and run "
              "the script again.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--port")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    if not a.yes:
        print("This script presses the keyboard's buttons, plays its keys, and starts and stops playback over USB.")
        print("It never saves, records or writes a step, and it changes no setting. Load a busy project first,")
        print(f"because the {a.minutes:g}-minute soak plays the current project. Press Enter to start, or Ctrl+C to stop.")
        try:
            input()
        except KeyboardInterrupt:
            return 1
    kb = Keyboard(a.port)
    rep = Report()
    before, n0 = kb.crashes()
    if n0 is None:
        rep.add("The crash history can be read", False, "the keyboard did not answer the request.")
    else:
        rep.add("The crash history can be read", True, f"it holds {len(before)} earlier crashes.")
    try:
        test_identity(kb, rep)
        test_buttons(kb, rep)
        test_knob(kb, rep)
        test_keybed(kb, rep)
        if test_transport(kb, rep):
            test_midi_in(kb, rep)
            test_soak(kb, rep, a.minutes)
    except KeyboardInterrupt:
        print("  The run was stopped by hand.")
    finally:
        kb.send_msg(kb.mido.Message("stop"))
        kb.release_all()
        kb.tap("SEQ")
    after, n1 = kb.crashes()
    if n0 is not None and n1 is not None:
        new = [r for r in after if r.get("seq") not in {b.get("seq") for b in before}]
        rep.add("No new crash was recorded", not new,
                "the crash history is unchanged." if not new else
                f"{len(new)} new crashes were recorded. Run 'py base/tools/fm1_remote.py crashes' to see them.")
    bad = rep.failed()
    print()
    print(f"{len(rep.rows) - len(bad)} of {len(rep.rows)} checks passed." +
          ("" if not bad else " The failures are listed above."))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
