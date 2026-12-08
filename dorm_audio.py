"""Original chiptune music and effects using the Windows audio mixer."""

from array import array
import ctypes
from math import exp, sin, tau
from random import Random
import sys


RATE = 22050


def tone(note, length, volume, overtone=2):
    frequency = 440 * 2 ** ((note - 69) / 12)
    step = tau * frequency / RATE
    count = round(length * RATE)
    return [
        volume * (sin(i * step) + 0.28 * sin(overtone * i * step))
        * min(i / 100, (count - i) / 600, 1) * exp(-3 * i / count)
        for i in range(count)
    ]


def mix(track, offset, samples):
    start = round(offset * RATE)
    for index, sample in enumerate(samples, start):
        track[index] += sample


def music():
    beat = 60 / 112
    bars = (
        (45, (69, 72, 76, 72)), (41, (67, 69, 72, 76)),
        (48, (79, 76, 72, 74)), (43, (71, 74, 67, 64)),
        (45, (69, 72, 76, 79)), (41, (81, 76, 72, 69)),
        (50, (77, 74, 69, 72)), (52, (71, 68, 64, 68)),
    )
    track = [0.0] * round(len(bars) * 4 * beat * RATE)
    for bar, (bass, melody) in enumerate(bars):
        for step, note in enumerate(melody):
            offset = (bar * 4 + step) * beat
            mix(track, offset, tone(note, 0.39, 0.095))
            if step % 2 == 0:
                mix(track, offset, tone(bass + (7 if step else 0), 0.48, 0.072))
            mix(track, offset + 0.25, tone(note, 0.23, 0.023))
    return track


def flourish(notes, spacing, start=0):
    track = [0.0] * round((start + (len(notes) - 1) * spacing + 0.31) * RATE)
    for index, note in enumerate(notes):
        mix(track, start + index * spacing, tone(note, 0.30, 0.31, 3))
    return track


def create_tracks():
    rng = Random(42)
    slap = [
        (0.45 * rng.uniform(-1, 1) + 0.21 * sin(tau * 180 * i / RATE))
        * exp(-i / 410) * min(i / 35, 1)
        for i in range(round(0.10 * RATE))
    ]
    thud = tone(39, 0.19, 0.55, 3)
    tracks = {
        "music": music(),
        "hit": slap,
        "miss": thud,
        "alarm": flourish((91, 86, 91), 0.095),
        "day_clear": flourish((76, 81, 84), 0.12, 0.12),
        "won": flourish((72, 76, 79, 84, 88), 0.13, 0.12),
        "lost_miss": flourish((58, 55, 49), 0.14, 0.22),
        "lost_alarm": flourish((58, 55, 49), 0.14, 0.50),
    }
    for name in ("day_clear", "won"):
        mix(tracks[name], 0, slap)
    mix(tracks["lost_miss"], 0, thud)
    mix(tracks["lost_alarm"], 0, tracks["alarm"])
    return {
        name: array("h", (round(sample * 32767) for sample in track)).tobytes()
        for name, track in tracks.items()
    }


class WaveFormat(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("encoding", ctypes.c_uint16), ("channels", ctypes.c_uint16),
        ("sample_rate", ctypes.c_uint32), ("byte_rate", ctypes.c_uint32),
        ("frame_size", ctypes.c_uint16), ("bits", ctypes.c_uint16),
        ("extra_size", ctypes.c_uint16),
    ]


class WaveHeader(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.c_void_p), ("size", ctypes.c_uint32),
        ("recorded", ctypes.c_uint32), ("user_data", ctypes.c_size_t),
        ("flags", ctypes.c_uint32), ("loops", ctypes.c_uint32),
        ("next", ctypes.c_void_p), ("reserved", ctypes.c_size_t),
    ]


class WaveOutput:
    def __init__(self):
        self.handle = ctypes.c_void_p()
        self.buffer = self.header = None
        if sys.platform == "win32":
            self.winmm = ctypes.windll.winmm
            format_ = WaveFormat(1, 1, RATE, RATE * 2, 2, 16, 0)
            result = self.winmm.waveOutOpen(ctypes.byref(self.handle), ctypes.c_uint32(-1),
                                           ctypes.byref(format_), None, None, 0)
            if result:
                self.handle = ctypes.c_void_p()

    def play(self, data, loop=False):
        if not self.handle:
            return
        self.stop()
        self.buffer = ctypes.create_string_buffer(data, len(data))
        self.header = WaveHeader(ctypes.addressof(self.buffer), len(data))
        if loop:
            self.header.flags = 0x04 | 0x08  # WHDR_BEGINLOOP and WHDR_ENDLOOP
            self.header.loops = 0xFFFFFFFF
        header = ctypes.byref(self.header)
        size = ctypes.sizeof(self.header)
        if self.winmm.waveOutPrepareHeader(self.handle, header, size) == 0:
            self.winmm.waveOutWrite(self.handle, header, size)

    def stop(self):
        if self.header is not None:
            # Reset returns queued buffers before their Python storage is released.
            self.winmm.waveOutReset(self.handle)
            self.winmm.waveOutUnprepareHeader(
                self.handle, ctypes.byref(self.header), ctypes.sizeof(self.header))
            self.buffer = self.header = None

    def close(self):
        if self.handle:
            self.stop()
            self.winmm.waveOutClose(self.handle)
            self.handle = ctypes.c_void_p()


class Audio:
    def __init__(self):
        self.music_output = WaveOutput()
        self.effect_output = WaveOutput()
        self.available = bool(self.music_output.handle or self.effect_output.handle)
        self.muted = False
        self.tracks = create_tracks() if self.available else {}

    def background(self, playing):
        if self.available and playing and not self.muted:
            if self.music_output.header is None:
                self.music_output.play(self.tracks["music"], loop=True)
        else:
            self.music_output.stop()

    def effect(self, name):
        if self.available and not self.muted:
            self.effect_output.play(self.tracks[name])

    def stop_effect(self):
        self.effect_output.stop()

    def close(self):
        self.effect_output.close()
        self.music_output.close()
