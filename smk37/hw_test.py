#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""LOOM-837's tests on the keyboard itself, over USB.

The script drives a connected SMK-37 through fm1-base's remote control (base/tools/fm1_remote.py), which presses the
buttons, turns the knobs and plays the keybed as a player would. It checks the results with the screen reader, which
says what is on the screen in words, and with the Debug page, which reports the audio load, the dropouts and the
wheels. It reads the crash history before and after, and it fails if a new crash appears. It can also listen to the
keyboard's USB audio and watch its pads through a camera.

The remote reaches the fourteen buttons that the SMK-37 shares with the FM-1, the knobs K2 to K8, and the 27 keys from
F3 to G5. It cannot reach the pads, KNOB BANK, FADER BANK, < and >, the faders, the wheels or the outer keys, so
smk37/TEST-PLAN.md's hand tests still cover those.

The script never presses BT (save), SEQ REC or SCALE, and it never writes a step. The only setting it changes is
Setup's CLOCK, which it sets to send for the clock test and then sets back. It starts and stops playback, and it
leaves the keyboard stopped on SEQ's page.

  py smk37/hw_test.py [--minutes N] [--every S] [--camera N] [--no-audio] [--audio-device NAME]
                      [--no-clock] [--no-compare] [--port NAME] [--yes]

  --minutes N          how long the playback soak runs (10 by default; 480 is a night; 0 skips it)
  --every S            how often the soak reads the Debug page, in seconds (30 by default)
  --camera N           watch the pads through camera N (0 is usually the first); off by default
  --no-audio           don't listen to the keyboard's USB audio
  --audio-device NAME  part of the keyboard's audio input's name, if the script cannot find it by itself
  --no-clock           skip the clock output test, which changes Setup's CLOCK for about half a minute
  --no-compare         skip the comparison with the simulator
  --port NAME          part of the keyboard's MIDI port name, if the script cannot find it by itself
  --yes                start without asking first

Everything the run finds goes into build/hw_test/<date and time>/: report.txt, readings.csv, the camera's snapshots
and the audio around any break. Needs Python with mido and python-rtmidi; the audio needs numpy and sounddevice, the
camera needs opencv-python, and the comparison needs WSL with the simulator built (sh smk37/run_tests.sh).
"""
import argparse
import csv
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "base" / "tools"))
import fm1_remote  # noqa: E402
import fm1ports  # noqa: E402

SR = fm1_remote.SR
LH = fm1_remote.LH
SAY = 16
HOST = ROOT / "app" / "build-smk37-elite" / "host" / "loom-smk37-elite_host"

# the SMK-37's printed names for the remote's buttons and knobs (SMK37.md's controls table)
BTN = {"FX": "FX", "SCALE": "SEL", "CHORD": "ENV", "NOTE REPEAT": "LFO", "PARA": "EDIT", "GLOBE": "GLO",
       "PATCH": "HOME", "BT": "SAVE", "ARP": "ARP", "SEQ": "SEQ", "SEQ PLAY": "PLAY", "SEQ REC": "REC",
       "OCTAVE-": "OCT-", "OCTAVE+": "OCT+"}
KNOB = {"K2": "SELECT", "K3": "ALGO", "K4": "PRESET", "K5": "K1", "K6": "K2", "K7": "K3", "K8": "K4"}
PAGE_BUTTONS = ["SEQ", "PARA", "CHORD", "NOTE REPEAT", "FX", "ARP", "PATCH", "GLOBE"]
WHITE_KEYS = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26]   # F3 to G5's white keys (plat.h)
NUM = r"(minus \d+|\d+)"
DEBUG_RE = re.compile(r"(playing|stopped).*?audio load (\d+) percent, voices (\d+).*?peak (\d+) percent, "
                      r"guard trips (\d+), dropouts (\d+)(?:, mod wheel " + NUM + ", pitch wheel " + NUM + ")?")
PAGE_RE = re.compile(r"^([^,.]+), page (\d+) of (\d+)")
TRACK_RE = re.compile(r"\b(T\d) (\w+)")


def num(s):
    if s is None:
        return None
    return -int(s[6:]) if s.startswith("minus ") else int(s)


class Keyboard:
    """The connected keyboard: the remote's hands, and what the screen reader says."""

    def __init__(self, port, log):
        self.port = port
        self.log = log
        self.fm = fm1_remote.FM1(port)
        self.mido = self.fm.mido
        self.said = []                      # every SAY heard, in order, as (time, text)
        self.lock = threading.Lock()        # (the clock thread and the main thread both send)
        self.hello = None
        self.reconnects = 0
        self.say_hello()

    def say_hello(self):
        self.hello = None
        self.send(SR + [1, 1])              # HELLO: the keyboard answers with its name and says each change from now
        t0 = time.time()
        while time.time() - t0 < 2 and self.hello is None:
            self.pump()
            time.sleep(0.01)
        return self.hello is not None

    def reconnect(self):
        """Open the keyboard's ports again (after it restarted, or after the USB link dropped)."""
        try:
            self.fm.inp.close()
            self.fm.out.close()
        except Exception:
            pass
        try:
            self.fm.inp, self.fm.out, self.fm.name = fm1ports.connect(self.port, mido=self.mido)
        except Exception:
            return False
        self.reconnects += 1
        self.fm.btn = 0
        return self.say_hello()

    def send(self, data):
        with self.lock:
            try:
                self.fm.sysex(data)
            except Exception:
                pass

    def send_msg(self, msg):
        with self.lock:
            try:
                self.fm.out.send(msg)
            except Exception:
                pass

    def pump(self):
        """Read everything waiting. It keeps what the screen reader says and returns the other SysEx frames."""
        other = []
        try:
            pending = list(self.fm.inp.iter_pending())
        except Exception:
            return other
        for m in pending:
            if m.type != "sysex":
                continue
            d = list(m.data)
            if d[:3] == SR and len(d) > 3:
                if d[3] == 1 and self.hello is None:
                    self.hello = bytes(b for b in d[5:] if b < 128).split(b"\0")[0].decode("ascii", "replace")
                elif d[3] == SAY:
                    self.said.append((time.time(), bytes(d[5:]).decode("latin1", "replace")))
                    if len(self.said) > 5000:
                        del self.said[:2500]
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
        self.said_base = len(self.said)
        return self.said_base

    def heard_since(self, mark):
        self.pump()
        return [t for _, t in self.said[mark:]] if mark <= len(self.said) else []

    def buttons(self):
        self.send(fm1_remote.LC + [1, self.fm.btn & 0x7F, (self.fm.btn >> 7) & 0x7F])

    def tap(self, name, hold=0.08, settle=0.35):
        bit = 1 << fm1_remote.BTN.index(BTN[name])
        self.fm.btn |= bit
        self.buttons()
        time.sleep(hold)
        self.fm.btn &= ~bit
        self.buttons()
        self.settle(settle)

    def turn(self, knob, n, settle=0.35):
        role = fm1_remote.ENC.index(KNOB[knob])
        while n:
            step = max(-63, min(63, n))
            self.send(fm1_remote.LC + [3, role, 64 + step])
            n -= step
        self.settle(settle)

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
            page = [t for t in self.heard_since(m) if PAGE_RE.match(t)]
            if page:
                return page[-1], time.time() - t0
            time.sleep(0.01)
        return None, None

    def crashes(self):
        self.pump()
        self.send(LH)
        texts, t0, end = [], time.time(), False
        while time.time() - t0 < 4 and not end:
            for d in self.pump():
                if d[:3] == LH:
                    texts.append(bytes(d[3:]))
                    end = end or texts[-1].startswith(b"end ")
            time.sleep(0.01)
        return fm1_remote.parse_crash_frames(texts)


class Report:
    def __init__(self, run_dir):
        self.rows = []
        self.notes = []
        self.f = open(run_dir / "report.txt", "w", encoding="utf-8")

    def line(self, text):
        print(text)
        self.f.write(text + "\n")
        self.f.flush()
        sys.stdout.flush()

    def add(self, name, ok, detail):
        self.rows.append((name, ok, detail))
        self.line(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")

    def skip(self, name, why):
        self.line(f"  SKIP  {name}: {why}")

    def note(self, text):
        self.line(f"  NOTE  {text}")

    def failed(self):
        return [r for r in self.rows if not r[1]]


# ---------------------------------------------------------------------------------------------------------- audio
class Audio:
    """The keyboard's USB audio input: ten channels at 44.1 kHz (the master on 1 and 2, T1 to T8 on 3 to 10)."""

    def __init__(self, device, run_dir):
        import numpy as np
        import sounddevice as sd
        self.np, self.sd = np, sd
        self.dir = run_dir
        info = sd.query_devices(device, "input")
        self.name = info["name"]
        self.ch = min(10, int(info["max_input_channels"]))
        self.fs = 44100
        self.q = queue.Queue()
        self.overflows = 0
        self.stream = sd.InputStream(device=device, channels=self.ch, samplerate=self.fs, dtype="int16",
                                     blocksize=2048, callback=self._cb)
        self.stream.start()
        self.carry = None
        self.chunk = []
        self.chunk_t0 = time.time()
        self.events = []                    # (seconds into the run, kind)
        self.t_start = time.time()
        self.silent_chunks = 0
        self.saved = 0

    @staticmethod
    def find(hint, midi_name):
        """The keyboard's audio input: a device whose name has HINT, else the MIDI port's name, else one with ten
        input channels. Returns (index, name) or (None, the inputs' names)."""
        import sounddevice as sd
        devs = [(i, d) for i, d in enumerate(sd.query_devices()) if d["max_input_channels"] >= 2]
        words = [hint.lower()] if hint else []
        if midi_name:
            base = re.sub(r"[\s\d:]+$", "", midi_name.split(":")[0]).strip().lower()
            if base:
                words.append(base)
        for w in words:
            hits = [(i, d) for i, d in devs if w in d["name"].lower()]
            if hits:
                hits.sort(key=lambda x: -x[1]["max_input_channels"])
                return hits[0][0], hits[0][1]["name"]
        if not hint:
            ten = [(i, d) for i, d in devs if d["max_input_channels"] == 10]
            if len(ten) >= 1:
                return ten[0][0], ten[0][1]["name"]
        return None, [d["name"] for _, d in devs]

    def _cb(self, indata, frames, t, status):
        if status and status.input_overflow:
            self.overflows += 1
        self.q.put(indata.copy())

    def take(self):
        parts = []
        while True:
            try:
                parts.append(self.q.get_nowait())
            except queue.Empty:
                break
        if not parts:
            return self.np.zeros((0, self.ch), self.np.int16)
        return self.np.concatenate(parts)

    def levels(self, secs):
        """Each channel's RMS level over the next SECS seconds."""
        self.take()
        time.sleep(secs)
        x = self.take().astype(self.np.float64)
        if not len(x):
            return [0.0] * self.ch
        return list(self.np.sqrt((x ** 2).mean(axis=0)))

    def scan(self, x):
        """Breaks in the master (channels 1 and 2), as tools/demos/glitch_scan.py finds them: a block repeated,
        exact zeros inside sound, and one frame held. Returns {kind: [seconds into x]}."""
        np = self.np
        x = x.astype(np.int64)
        fs, B = self.fs, 256

        def runs(mask, n):
            m = np.concatenate(([False], mask, [False]))
            d = np.diff(m.astype(np.int8))
            s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
            return s[(e - s) >= n]

        mono = x.sum(axis=1)
        level = np.convolve(np.abs(mono), np.ones(441) / 441, mode="same")
        loud = level > (np.abs(mono).max() * 1e-3 + 1)
        moving = np.concatenate(([False], np.any(x[1:] != x[:-1], axis=1)))
        same = np.all(x[B:] == x[:-B], axis=1) & loud[B:] & moving[B:]
        out = {"repeat": [(s + B) / fs for s in runs(same, 48)], "zeros": [], "hold": []}
        z = np.all(x == 0, axis=1)
        for s in runs(z, 32):
            lo, hi = max(0, s - 2205), min(len(level) - 1, s + 2205)
            if loud[lo] and loud[hi]:
                out["zeros"].append(s / fs)
        held = np.concatenate(([False], np.all(x[1:] == x[:-1], axis=1) & np.any(x[1:] != 0, axis=1)))
        out["hold"] = [s / fs for s in runs(held, 15) if loud[max(0, s - 441)] and loud[min(len(loud) - 1, s + 441)]]
        for k in out:
            c = []
            for t in sorted(out[k]):
                if not c or t - c[-1] > 0.05:
                    c.append(t)
            out[k] = c
        return out, float(np.sqrt((mono.astype(np.float64) ** 2).mean())) if len(mono) else 0.0

    def poll(self, final=False):
        """Gather what came in; every 30 seconds (and at the end), scan it. A stretch with a break is saved."""
        x = self.take()
        if len(x):
            self.chunk.append(x[:, :2])
        if not self.chunk or (not final and time.time() - self.chunk_t0 < 30):
            return []
        np = self.np
        x = np.concatenate(self.chunk)
        t0 = self.chunk_t0 - self.t_start
        self.chunk, self.chunk_t0 = [], time.time()
        found, rms = self.scan(x)
        if rms < 1:
            self.silent_chunks += 1
        new = [(t0 + t, k) for k, ts in found.items() for t in ts]
        if new:
            self.events += new
            if self.saved < 40:
                self.saved += 1
                path = self.dir / f"audio_{int(t0):06d}s.wav"
                with wave.open(str(path), "wb") as w:
                    w.setnchannels(2)
                    w.setsampwidth(2)
                    w.setframerate(self.fs)
                    w.writeframes(x.astype(np.int16).tobytes())
        return new

    def close(self):
        try:
            self.stream.stop()
            self.stream.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------------------------------------- camera
HUE_NAMES = [(8, "red"), (18, "orange"), (33, "yellow"), (78, "green"), (98, "cyan"), (131, "blue"), (170, "magenta"),
             (180, "red")]


def hue_name(h):
    for top, name in HUE_NAMES:
        if h < top:
            return name
    return "red"


class Camera:
    """A camera watching the 16 pads. During the warm-up it learns which colours the pads show; afterwards a pad lit
    in a colour it never showed in the warm-up, for two frames in a row, is an event, and a snapshot is saved."""

    WARMUP = 90

    def __init__(self, index, run_dir, reuse):
        import cv2
        self.cv2 = cv2
        self.dir = run_dir / "camera"
        self.dir.mkdir(exist_ok=True)
        self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(index)
        ok, frame = False, None
        for _ in range(30):
            ok, frame = self.cap.read()
            if ok:
                break
            time.sleep(0.1)
        if not ok:
            raise RuntimeError(f"camera {index} gave no picture")
        roi_file = ROOT / "build" / "hw_test" / "camera_roi.json"
        roi = None
        if reuse and roi_file.exists():
            roi = tuple(json.loads(roi_file.read_text()))
        if not roi:
            print("  A window shows the camera's picture. Drag a box around the 16 pads, so that its edges touch the "
                  "outer edges of the outer pads, and press Enter.")
            roi = cv2.selectROI("Drag a box around the 16 pads, then press Enter", frame, showCrosshair=False)
            cv2.destroyAllWindows()
            if not roi or roi[2] < 16 or roi[3] < 4:
                raise RuntimeError("no area was chosen")
            roi_file.parent.mkdir(parents=True, exist_ok=True)
            roi_file.write_text(json.dumps([int(v) for v in roi]))
        self.roi = roi
        cv2.imwrite(str(self.dir / "pads_area.jpg"), self.annotate(frame, None))
        self.paused = threading.Event()
        self.paused.set()
        self.stop_ev = threading.Event()
        self.learn_until = None
        self.counts = {}
        self.known = None
        self.streak = {}
        self.events = []
        self.frames = 0
        self.last_snap = 0
        self.t_start = time.time()
        self.th = threading.Thread(target=self.loop, daemon=True)
        self.th.start()

    def cell_box(self, r, c):
        x, y, w, h = self.roi
        cw, ch = w / 8, h / 2
        return int(x + c * cw + cw / 4), int(y + r * ch + ch / 4), int(cw / 2), int(ch / 2)

    def annotate(self, frame, hit):
        out = frame.copy()
        for r in range(2):
            for c in range(8):
                x, y, w, h = self.cell_box(r, c)
                colour = (0, 0, 255) if hit == r * 8 + c else (255, 255, 255)
                self.cv2.rectangle(out, (x, y), (x + w, y + h), colour, 3 if hit == r * 8 + c else 1)
        return out

    def read_cells(self, frame):
        import numpy as np
        cells = []
        for r in range(2):
            for c in range(8):
                x, y, w, h = self.cell_box(r, c)
                bgr = frame[y:y + h, x:x + w].reshape(-1, 3).mean(axis=0)
                hsv = self.cv2.cvtColor(np.uint8([[bgr]]), self.cv2.COLOR_BGR2HSV)[0][0]
                hue, sat, val = int(hsv[0]), int(hsv[1]), int(hsv[2])
                if val < 70:
                    cells.append(None)
                elif sat < 60:
                    cells.append("white")
                else:
                    cells.append(f"h{hue * 24 // 180}")
                if cells[-1] and cells[-1] != "white":
                    cells[-1] = (cells[-1], hue_name(hue))
                elif cells[-1]:
                    cells[-1] = ("white", "white")
        return cells

    def start_learning(self):
        self.learn_until = time.time() + self.WARMUP
        self.paused.clear()

    def loop(self):
        while not self.stop_ev.is_set():
            ok, frame = self.cap.read()
            if not ok:
                time.sleep(0.05)
                continue
            if self.paused.is_set() or self.learn_until is None:
                self.streak.clear()
                continue
            self.frames += 1
            cells = self.read_cells(frame)
            now = time.time()
            if now < self.learn_until:
                for cell in cells:
                    if cell:
                        self.counts[cell[0]] = self.counts.get(cell[0], 0) + 1
                continue
            if self.known is None:
                total = sum(self.counts.values()) or 1
                self.known = {k for k, v in self.counts.items() if v >= total * 0.005}
            for i, cell in enumerate(cells):
                if cell and cell[0] not in self.known:
                    self.streak[i] = self.streak.get(i, 0) + 1
                    if self.streak[i] == 2:
                        t = now - self.t_start
                        self.events.append((t, i + 1, cell[1]))
                        if now - self.last_snap > 3 and len(self.events) <= 200:
                            self.last_snap = now
                            self.cv2.imwrite(str(self.dir / f"pad{i + 1:02d}_{cell[1]}_{int(t):06d}s.jpg"),
                                             self.annotate(frame, i))
                else:
                    self.streak[i] = 0

    def colours_learned(self):
        names = {}
        for k in self.known or []:
            if k == "white":
                names["white"] = 1
            else:
                names[hue_name(int(k[1:]) * 180 // 24 + 3)] = 1
        return ", ".join(sorted(names)) or "none"

    def close(self):
        self.stop_ev.set()
        self.th.join(timeout=2)
        self.cap.release()


# ---------------------------------------------------------------------------------------------------------- tests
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


def debug_reading(kb):
    text, secs = kb.where()
    m = DEBUG_RE.search(text or "")
    if not m:
        return None, secs, text
    g = m.groups()
    v = {"state": g[0], "load": int(g[1]), "voices": int(g[2]), "peak": int(g[3]), "guard": int(g[4]),
         "dropouts": int(g[5]), "mod": num(g[6]), "pitch": num(g[7])}
    return v, secs, text


def test_identity(kb, rep):
    ok = kb.hello is not None
    rep.add("The keyboard answers over USB", ok,
            f'it calls itself "{kb.hello}" on the port "{kb.fm.name}".' if ok else "it did not answer the HELLO.")
    text = goto_global(kb, "Setup")
    m = re.search(r"version ([^\s,]+?)\.?(?:\s|$|,)", text or "")
    rep.add("The Setup page reports the firmware's version", bool(m),
            f"the version is {m.group(1)}." if m else f'the Setup page said "{text}".')


def test_buttons(kb, rep):
    """Each shared button that opens a page announces a new page."""
    last, bad, seen = None, [], []
    for name in PAGE_BUTTONS + ["SEQ"]:
        m = kb.mark()
        kb.tap(name)
        pages = [t for t in kb.heard_since(m) if PAGE_RE.match(t)]
        if not pages or pages[-1] == last:
            bad.append(name)
        else:
            seen.append(f"{name} opened {page_name(pages[-1])}")
            last = pages[-1]
    rep.add("Each page button opens its page", not bad,
            ("; ".join(seen) + ".") if not bad else f"no new page was announced after {', '.join(bad)}.")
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
    kb.keys((1 << 0) | (1 << 4) | (1 << 7))
    time.sleep(0.4)
    kb.keys(0)
    kb.settle(0.4)
    after, _ = kb.where()
    ok = before is not None and before == after
    rep.add("The keybed plays without writing steps", ok,
            f"all sixteen white keys and a chord were played on {page_name(before)}, and the steps did not change."
            if ok else f'before the keys the screen said "{before}", and afterwards it said "{after}".')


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


def test_wheels(kb, rep):
    v, _, text = debug_reading(kb)
    if not v:
        rep.add("The wheels read zero at rest", False, f'the Debug page said "{text}".')
    elif v["mod"] is None:
        rep.skip("The wheels read zero at rest", "this firmware's Debug page does not report the wheels yet.")
    else:
        ok = v["mod"] == 0 and v["pitch"] == 0
        rep.add("The wheels read zero at rest", ok,
                "the mod wheel and the pitch wheel both read 0." if ok else
                f"the mod wheel reads {v['mod']} and the pitch wheel reads {v['pitch']}, although nobody is touching "
                f"them.")


def test_midi_in(kb, rep, audio):
    """MIDI clock and Start from the computer start the sequencer (Setup's CLOCK is receive by default), Stop stops
    it, and a burst of notes on all eight channels is taken without a fault (and, with the audio, is heard)."""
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
    name = "MIDI clock, Start and Stop from the computer"
    if a and a["state"] == "playing" and b and b["state"] == "stopped":
        rep.add(name, True, "Start and clock at 120 BPM started the sequencer, and Stop stopped it.")
    elif a and a["state"] == "stopped":
        rep.add(name, False, "the sequencer did not start. Setup's CLOCK may not be set to receive, which is the "
                             "default.")
    else:
        rep.add(name, False, f'the Debug page said "{ta}" and then "{tb}".')

    quiet = audio.levels(1.0) if audio else None
    heard = [0.0] * 10
    t0, sent = time.time(), 0
    if audio:
        audio.take()
    while time.time() - t0 < 4:
        for ch in range(8):
            note = 48 + (sent % 24)
            kb.send_msg(m.Message("note_on", channel=ch, note=note, velocity=90))
            kb.send_msg(m.Message("note_off", channel=ch, note=note, velocity=0))
            sent += 1
        time.sleep(0.02)
    if audio:
        import numpy as np
        x = audio.take().astype(np.float64)
        if len(x):
            heard = list(np.sqrt((x ** 2).mean(axis=0)))
    for ch in range(8):
        kb.send_msg(m.Message("control_change", channel=ch, control=123, value=0))   # all notes off
    kb.settle(0.5)
    c, secs, tc = debug_reading(kb)
    ok = bool(c) and c["dropouts"] == (b or c)["dropouts"]
    rep.add("A burst of MIDI notes on all eight channels", ok,
            f"{sent} notes were taken, the keyboard answered in {secs * 1000:.0f} ms afterwards, and no dropouts "
            f"were added." if ok else f'after {sent} notes the Debug page said "{tc}".')
    if audio and audio.ch >= 10:
        sounded = [f"T{t + 1}" for t in range(8) if heard[2 + t] > max(4 * quiet[2 + t], 8)]
        silent = [f"T{t + 1}" for t in range(8) if f"T{t + 1}" not in sounded]
        rep.add("The MIDI notes are heard on the tracks' USB channels", bool(sounded),
                (f"{', '.join(sounded)} sounded on their own channels." +
                 (f" {', '.join(silent)} stayed silent, which is expected for a muted or empty track."
                  if silent else "")) if sounded else
                "no track's channel rose above its quiet level, so the notes were not heard.")
    elif audio:
        rep.skip("The MIDI notes are heard on the tracks' USB channels",
                 f"the audio input has {audio.ch} channels, not ten.")


def setup_value(kb, name):
    text = goto_global(kb, "Setup")
    m = re.search(name + r" (\w+)", text or "")
    return m.group(1) if m else None


def set_clock(kb, want):
    """Turn K6 (Setup's CLOCK) one step at a time until it says WANT. Returns True when it does."""
    for direction in (1, -1):
        for _ in range(4):
            m = kb.mark()
            kb.turn("K6", direction, settle=0.4)
            said = [t for t in kb.heard_since(m) if t.startswith("CLOCK ")]
            if said and said[-1] == f"CLOCK {want}":
                return True
    return False


def test_clock_out(kb, rep):
    name = "MIDI clock out is steady"
    orig = setup_value(kb, "CLOCK")
    if not orig:
        rep.add(name, False, "the script could not read Setup's CLOCK.")
        return
    tempo_m = re.search(r"tempo ([\d.]+)", kb.where()[0] or "")
    tempo = float(tempo_m.group(1)) if tempo_m else None
    if orig != "send" and not set_clock(kb, "send"):
        rep.add(name, False, f"the script could not set CLOCK to send (it was {orig}).")
        set_clock(kb, orig)
        return
    got = []
    try:
        kb.fm.inp.callback = lambda msg: got.append((time.perf_counter(), msg.type))
        time.sleep(0.3)
        kb.tap("SEQ PLAY", settle=0)
        time.sleep(20)
        kb.tap("SEQ PLAY", settle=0)
        time.sleep(0.5)
    finally:
        kb.fm.inp.callback = None
        kb.settle(0.3)
        restored = orig == "send" or set_clock(kb, orig)
    if not restored:
        rep.add("Setup's CLOCK is set back", False, f"the script could not set CLOCK back to {orig}. Please set it "
                                                   f"by hand on GLOBE's Setup page.")
    ticks = [t for t, k in got if k == "clock"]
    starts = sum(1 for _, k in got if k in ("start", "continue"))
    stops = sum(1 for _, k in got if k == "stop")
    if len(ticks) < 100:
        rep.add(name, False, f"only {len(ticks)} clock messages arrived in 20 seconds of playback.")
        return
    d = [b - a for a, b in zip(ticks, ticks[1:])]
    d = d[24:] if len(d) > 48 else d                     # (the first beat settles)
    mean = sum(d) / len(d)
    bpm = 60 / (mean * 24)
    sd = (sum((x - mean) ** 2 for x in d) / len(d)) ** 0.5
    worst = max(abs(x - mean) for x in d)
    gaps = sum(1 for x in d if x > mean * 1.8)
    ok_tempo = tempo is None or abs(bpm - tempo) <= tempo * 0.005
    ok = ok_tempo and gaps == 0 and worst < 0.005
    rep.add(name, ok,
            f"over {len(ticks)} clocks the tempo was {bpm:.2f} BPM" + (f" against the project's {tempo:g}" if tempo
                                                                      else "") +
            f", the timing varied by {sd * 1000:.2f} ms on average and by {worst * 1000:.2f} ms at most, there were "
            f"{gaps} gaps, and the keyboard sent {starts} Start and {stops} Stop messages. Some of the variation comes "
            f"from USB and from the computer, so a few tenths of a millisecond is normal.")


def sim_walk(button_fm1, turns=15):
    lines = ["wait 300", "listen", f"tap {button_fm1}", "wait 300"]
    lines += ["turn SELECT -1", "wait 150"] * turns + ["turn SELECT 1", "wait 150"] * turns
    return "\n".join(lines) + "\n"


def wsl_path(p):
    p = str(p).replace("\\", "/")
    return f"/mnt/{p[0].lower()}{p[2:]}" if re.match(r"^[A-Za-z]:", p) else p


def test_compare(kb, rep, run_dir):
    """Every page group walked with K2 on the keyboard and in the simulator: the pages found must be the same."""
    name = "The pages match the simulator's"
    if not HOST.exists():
        rep.skip(name, "the simulator is not built. Run 'sh smk37/run_tests.sh' in WSL first.")
        return
    # the device on T1, as the simulator starts
    kb.tap("SEQ")
    for _ in range(10):
        text, _ = kb.where()
        m = TRACK_RE.search(text or "")
        if not m or m.group(1) == "T1":
            break
        kb.turn("K3", -1)
    sim_dir = run_dir / "sim"
    sim_dir.mkdir(exist_ok=True)
    diffs, same, skipped = [], [], []
    for btn in PAGE_BUTTONS:
        m0 = kb.mark()
        kb.tap(btn)
        for d in [-1] * 15 + [1] * 15:
            kb.turn("K2", d, settle=0.15)
        kb.settle(0.3)
        dev = kb.heard_since(m0)
        script = sim_dir / f"{btn.replace(' ', '_')}.xy"
        script.write_text(sim_walk(BTN[btn]))
        out = sim_dir / btn.replace(" ", "_")
        out.mkdir(exist_ok=True)
        try:
            r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--", wsl_path(HOST), wsl_path(script), wsl_path(out)],
                               capture_output=True, text=True, timeout=120)
            sim = [ln.split(": ", 1)[1] for ln in r.stdout.splitlines() if ln.startswith("said") and ": " in ln]
            sim = sim[1:]                                    # (the first is the start's Steps page, before the tap)
        except Exception as e:
            rep.skip(name, f"the simulator could not be run through WSL ({e}).")
            return
        pd = {m.groups() for t in dev if (m := PAGE_RE.match(t))}
        ps = {m.groups() for t in sim if (m := PAGE_RE.match(t))}
        td = {m.group(0) for t in dev if PAGE_RE.match(t) and (m := TRACK_RE.search(t))}
        ts = {m.group(0) for t in sim if PAGE_RE.match(t) and (m := TRACK_RE.search(t))}
        if btn not in ("GLOBE", "PATCH") and td and ts and not (td & ts):
            skipped.append(f"{btn} ({', '.join(sorted(td))} on the keyboard, {', '.join(sorted(ts))} in the "
                           f"simulator)")
            continue
        if pd == ps and pd:
            same.append(f"{btn} ({len(pd)} pages)")
        else:
            only_d = sorted(f"{a} {b} of {c}" for a, b, c in pd - ps)
            only_s = sorted(f"{a} {b} of {c}" for a, b, c in ps - pd)
            diffs.append(f"{btn}: only on the keyboard {only_d or 'none'}, only in the simulator {only_s or 'none'}")
    rep.add(name, not diffs,
            (f"the pages matched for {', '.join(same)}." if not diffs else "; ".join(diffs) + ".") +
            (f" The track types differed for {'; '.join(skipped)}, so those groups were not compared." if skipped
             else ""))


def soak(kb, rep, minutes, every, audio, camera, run_dir):
    name = "Playback soak"
    if minutes <= 0:
        return
    if not goto_global(kb, "Debug"):
        rep.add(name, False, "the script could not reach the Debug page.")
        return
    crashes0, _ = kb.crashes()
    seen_crash = {r.get("seq") for r in crashes0}
    first, _, _ = debug_reading(kb)
    if not first:
        rep.add(name, False, "the Debug page could not be read.")
        return
    kb.tap("SEQ")
    for _ in range(4):                                   # (SEQ's first page, Steps: the pads show the steps)
        kb.turn("K2", -1, settle=0.2)
    kb.tap("SEQ PLAY")
    if camera:
        camera.start_learning()
    rep.line(f"  ...  The soak plays the current project on SEQ's page for {minutes:g} minutes. Every {every:g} seconds "
             f"it switches to the Debug page, reads it, and switches back.")
    t0 = time.time()
    rows, problems = [], []
    base = dict(first)
    drop_added = guard_added = 0
    stopped_n = wheel_n = missed_total = 0
    new_crashes = 0
    worst_rt = 0.0
    last_print = t0
    f = open(run_dir / "readings.csv", "w", newline="")
    w = csv.writer(f)
    w.writerow(["seconds", "state", "load", "voices", "peak", "guard_trips", "dropouts", "mod_wheel", "pitch_wheel",
                "answer_ms", "audio_breaks", "camera_events"])
    try:
        while time.time() - t0 < minutes * 60:
            end = min(t0 + minutes * 60, time.time() + every)
            while time.time() < end:
                if audio:
                    for t, k in audio.poll():
                        problems.append(f"{t:.1f} s: an audio break ({k})")
                kb.settle(0.5)
            if camera:
                camera.paused.set()
            kb.tap("GLOBE")
            v, secs, text = debug_reading(kb)
            if v is None:
                v, secs, text = debug_reading(kb) if goto_global(kb, "Debug") else (None, None, None)
            if v is None:
                missed_total += 1
                problems.append(f"{time.time() - t0:.0f} s: the keyboard did not answer")
                if not kb.say_hello():
                    gone = time.time()
                    while time.time() - gone < 300 and not kb.reconnect():
                        time.sleep(10)
                    problems.append(f"{time.time() - t0:.0f} s: the USB link was opened again"
                                    if kb.hello else f"{time.time() - t0:.0f} s: the keyboard could not be reached")
                    if not kb.hello:
                        break
                continue
            worst_rt = max(worst_rt, secs)
            # the counters start again when the keyboard restarts: count what was added since the last reading
            if v["dropouts"] >= base["dropouts"]:
                drop_added += v["dropouts"] - base["dropouts"]
            else:
                drop_added += v["dropouts"]
            if v["guard"] >= base["guard"]:
                guard_added += v["guard"] - base["guard"]
            else:
                guard_added += v["guard"]
            if v["dropouts"] != base["dropouts"]:
                problems.append(f"{time.time() - t0:.0f} s: the dropouts went from {base['dropouts']} to "
                                f"{v['dropouts']}")
            base = v
            if v["mod"] not in (None, 0) or v["pitch"] not in (None, 0):
                wheel_n += 1
                problems.append(f"{time.time() - t0:.0f} s: the mod wheel read {v['mod']} and the pitch wheel read "
                                f"{v['pitch']} at rest")
            rows.append(v)
            w.writerow([round(time.time() - t0), v["state"], v["load"], v["voices"], v["peak"], v["guard"],
                        v["dropouts"], v["mod"], v["pitch"], round(secs * 1000), len(audio.events) if audio else "",
                        len(camera.events) if camera else ""])
            f.flush()
            if v["state"] != "playing":
                stopped_n += 1
                recs, _ = kb.crashes()
                fresh = [r for r in recs if r.get("seq") not in seen_crash]
                if fresh:
                    new_crashes += len(fresh)
                    seen_crash |= {r.get("seq") for r in fresh}
                    problems.append(f"{time.time() - t0:.0f} s: the keyboard crashed and restarted; playback was "
                                    f"started again")
                else:
                    problems.append(f"{time.time() - t0:.0f} s: playback had stopped; it was started again")
                kb.tap("SEQ")
                kb.tap("SEQ PLAY")
            else:
                kb.tap("SEQ")
            kb.settle(0.6)
            if camera:
                camera.paused.clear()
            if time.time() - last_print > 300:
                last_print = time.time()
                rep.line(f"  ...  {(time.time() - t0) / 60:.0f} of {minutes:g} minutes: load {v['load']} percent, "
                         f"dropouts added {drop_added}, problems so far {len(problems)}.")
    except KeyboardInterrupt:
        rep.line("  The soak was stopped by hand.")
    finally:
        if camera:
            camera.paused.set()
        kb.tap("SEQ PLAY")
        f.close()
        if audio:
            for t, k in audio.poll(final=True):
                problems.append(f"{t:.1f} s: an audio break ({k})")
    played = (time.time() - t0) / 60
    if not rows:
        rep.add(name, False, "no reading of the Debug page succeeded during the soak.")
        return
    loads = [r["load"] for r in rows]
    ok = drop_added == 0 and stopped_n == 0 and new_crashes == 0 and missed_total == 0 and wheel_n == 0
    rep.add(name, ok,
            f"over {played:.0f} minutes and {len(rows)} readings, the audio load averaged "
            f"{sum(loads) / len(loads):.0f} percent and peaked at {max(r['peak'] for r in rows)} percent, the most "
            f"voices were {max(r['voices'] for r in rows)}, the guard tripped {guard_added} times, {drop_added} "
            f"dropouts were added, playback was found stopped {stopped_n} times, {new_crashes} crashes happened, the "
            f"keyboard failed to answer {missed_total} times, the wheels read other than zero {wheel_n} times, and "
            f"the slowest answer took {worst_rt * 1000:.0f} ms.")
    if audio:
        kinds = {}
        for _, k in audio.events:
            kinds[k] = kinds.get(k, 0) + 1
        ok_a = not audio.events and audio.silent_chunks == 0
        rep.add("The USB audio has no breaks", ok_a,
                ("no repeated blocks, gaps of silence or held samples were found in the master" if not audio.events
                 else "the master had " + ", ".join(f"{n} {k}" for k, n in kinds.items()) +
                 f" breaks; the stretches around them are saved as audio_*.wav in {run_dir}") +
                (f", and {audio.silent_chunks} half-minute stretches were silent." if audio.silent_chunks else ".") +
                (f" The computer missed {audio.overflows} blocks of audio itself, which is not the keyboard's fault."
                 if audio.overflows else ""))
    if camera:
        if camera.known is None:
            rep.skip("The pads show no stray colours", "the soak ended before the camera's warm-up did.")
        else:
            ev = camera.events
            rep.add("The pads show no stray colours", not ev,
                    f"after learning the colours {camera.colours_learned()} in the first {camera.WARMUP} seconds, "
                    f"the camera watched {camera.frames} frames" +
                    (" and saw no other colour." if not ev else
                     f" and saw {len(ev)} stray colours, such as " +
                     ", ".join(f"pad {p} {c} at {t / 60:.1f} minutes" for t, p, c in ev[:5]) +
                     f". The snapshots are in {run_dir / 'camera'}."))
    if problems:
        rep.line("  The soak's problems, in order:")
        for p in problems[:200]:
            rep.line(f"    {p}")
    if max(r["voices"] for r in rows) == 0 and max(r["peak"] for r in rows) < 5:
        rep.note("The project seems to be silent, so the soak tested very little. Load a busy project and run the "
                 "script again.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--every", type=float, default=30)
    ap.add_argument("--camera", type=int)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--audio-device")
    ap.add_argument("--no-clock", action="store_true")
    ap.add_argument("--no-compare", action="store_true")
    ap.add_argument("--port")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    run_dir = ROOT / "build" / "hw_test" / time.strftime("%Y%m%d-%H%M%S")
    run_dir.mkdir(parents=True, exist_ok=True)
    if not a.yes:
        print("This script presses the keyboard's buttons, plays its keys, and starts and stops playback over USB.")
        print("It never saves, records or writes a step. It changes only Setup's CLOCK, for half a minute, and sets")
        print(f"it back. Load a busy project first, because the {a.minutes:g}-minute soak plays the current project.")
        print("Don't touch the keyboard while it runs. Press Enter to start, or Ctrl+C to stop.")
        try:
            input()
        except KeyboardInterrupt:
            return 1
    rep = Report(run_dir)
    rep.line(f"LOOM-837 hardware test, {time.strftime('%Y-%m-%d %H:%M')}. The results are in {run_dir}.")
    kb = Keyboard(a.port, rep)
    audio = camera = None
    if not a.no_audio:
        try:
            dev, found = Audio.find(a.audio_device, kb.fm.name)
            if dev is None:
                rep.skip("USB audio", "the keyboard's audio input was not found. The inputs are: " +
                         "; ".join(found) + ". Name it with --audio-device.")
            else:
                audio = Audio(dev, run_dir)
                rep.line(f"  ...  The script is listening to the audio input \"{audio.name}\" ({audio.ch} channels).")
        except ImportError:
            rep.skip("USB audio", "numpy and sounddevice are not installed (py -m pip install numpy sounddevice).")
        except Exception as e:
            rep.skip("USB audio", f"the audio input could not be opened ({e}).")
    if a.camera is not None:
        try:
            camera = Camera(a.camera, run_dir, reuse=a.yes)
            rep.line(f"  ...  The camera is watching the pads. Its view is saved as {run_dir / 'camera' / 'pads_area.jpg'}.")
        except ImportError:
            rep.skip("The camera", "opencv-python is not installed (py -m pip install opencv-python).")
        except Exception as e:
            rep.skip("The camera", f"the camera could not be used ({e}).")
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
            test_wheels(kb, rep)
            test_midi_in(kb, rep, audio)
        if not a.no_clock:
            test_clock_out(kb, rep)
        if not a.no_compare:
            test_compare(kb, rep, run_dir)
        soak(kb, rep, a.minutes, a.every, audio, camera, run_dir)
    except KeyboardInterrupt:
        rep.line("  The run was stopped by hand.")
    finally:
        kb.send_msg(kb.mido.Message("stop"))
        kb.release_all()
        kb.tap("SEQ")
        if audio:
            audio.close()
        if camera:
            camera.close()
    after, n1 = kb.crashes()
    if n0 is not None and n1 is not None:
        new = [r for r in after if r.get("seq") not in {b.get("seq") for b in before}]
        rep.add("No new crash was recorded", not new,
                "the crash history is unchanged." if not new else
                f"{len(new)} new crashes were recorded. Run 'py base/tools/fm1_remote.py crashes' to see them.")
    bad = rep.failed()
    rep.line("")
    rep.line(f"{len(rep.rows) - len(bad)} of {len(rep.rows)} checks passed." +
             ("" if not bad else " The failures are listed above."))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
