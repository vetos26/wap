"""Звук: процедурная музыка/эффекты + сведение с озвучкой."""
import json
import math
import os
import re
import subprocess
import wave

import numpy as np

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(HERE, "..", "media", "vo")


def dur(path):
    out = subprocess.run([FF, "-i", path, "-hide_banner"], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def load_mono(path, sr=SR):
    tmp = path + ".tmp.wav"
    subprocess.run([FF, "-y", "-i", path, "-ar", str(sr), "-ac", "1", "-f", "wav", tmp],
                   capture_output=True)
    with wave.open(tmp) as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    os.remove(tmp)
    return data


# ---------------------------------------------------------------- инструменты
def note_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


def synth_tone(f, dur_s, kind="saw", vib=0.0, vib_hz=5.0, attack=0.01, decay=0.2,
               detune=0.0, sr=SR):
    n = int(dur_s * sr)
    t = np.arange(n) / sr
    f_t = f * (1 + vib * np.sin(2 * np.pi * vib_hz * t))
    ph = 2 * np.pi * np.cumsum(f_t) / sr
    if kind == "saw":
        w = 2 * (ph / (2 * np.pi) % 1.0) - 1
    elif kind == "square":
        w = np.sign(np.sin(ph))
    elif kind == "tri":
        w = 2 * np.abs(2 * (ph / (2 * np.pi) % 1.0) - 1) - 1
    else:
        w = np.sin(ph)
    if detune:
        w = 0.6 * w + 0.4 * np.sin(ph * (1 + detune))
    env = np.minimum(1, t / max(1e-3, attack)) * np.exp(-t / max(1e-3, decay))
    env[-int(0.02 * sr):] *= np.linspace(1, 0, int(0.02 * sr))
    return w * env


def brass(f, dur_s, sr=SR, gain=1.0):
    a = synth_tone(f, dur_s, "saw", vib=0.004, vib_hz=5.2, attack=0.04, decay=dur_s * 0.9)
    b = synth_tone(f * 1.004, dur_s, "saw", attack=0.05, decay=dur_s * 0.9)
    return (a + b) * 0.35 * gain


def noise(dur_s, sr=SR):
    return np.random.RandomState(3).normal(0, 1, int(dur_s * sr)).astype(np.float32)


def lowpass(x, k=8):
    if k <= 1:
        return x
    ker = np.ones(k, dtype=np.float32) / k
    return np.convolve(x, ker, mode="same")


def thunder(dur_s=3.0):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    nz = lowpass(noise(dur_s), 300) * np.exp(-t / 1.1)
    rumble = np.sin(2 * np.pi * 42 * t) * np.exp(-t / 0.9) * 0.5
    return (nz * 0.9 + rumble).astype(np.float32)


def rain_bed(dur_s):
    n = int(dur_s * SR)
    nz = noise(dur_s)
    nz = lowpass(nz, 3)
    hiss = lowpass(noise(dur_s), 2) * 0.35
    env = np.ones(n, dtype=np.float32)
    return (nz * 0.28 + hiss).astype(np.float32)


def thump(f0=120, dur_s=0.25, gain=1.0):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    f = f0 * np.exp(-t * 9)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 12) * gain).astype(np.float32)


def whoosh(dur_s=0.6):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    nz = noise(dur_s)
    # "полёт" через полосовой фильтр-аппроксимацию
    mod = np.sin(2 * np.pi * (300 + 900 * t / dur_s) * t) * 0.2
    env = np.sin(np.pi * np.clip(t / dur_s, 0, 1)) ** 2
    return ((lowpass(nz, 4) + mod) * env * 0.5).astype(np.float32)


def clang(dur_s=0.9):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    parts = [1.0, 1.52, 2.31, 3.17, 4.4]
    w = sum(np.sin(2 * np.pi * 620 * p * t) * np.exp(-t * (5 + i)) / (i + 1.6)
            for i, p in enumerate(parts))
    return (w * 0.5).astype(np.float32)


def boom(dur_s=1.0):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    f = 90 * np.exp(-t * 3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) + 0.4 * lowpass(noise(dur_s), 60)) * np.exp(-t * 4)).astype(np.float32)


def mix_into(track, sig, at, gain=1.0):
    i0 = int(at * SR)
    if i0 >= len(track):
        return
    i1 = min(len(track), i0 + len(sig))
    track[i0:i1] += sig[: i1 - i0] * gain
