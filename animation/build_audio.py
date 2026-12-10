"""Сборка звуковой дорожки: музыка, эффекты, озвучка. Результат — media/soundtrack.wav"""
import math
import os

import numpy as np

from audio import (SR, VO_DIR, boom, brass, clang, dur, load_mono, lowpass,
                   mix_into, noise, note_hz, rain_bed, synth_tone, thump,
                   thunder, whoosh)
from film import SHOTS, timeline

HERE = os.path.dirname(os.path.abspath(__file__))

# локальные тайминги реплик внутри сцен
VO_CUES = {
    "city": [("n1.mp3", 0.0, 1.0)],
    "duck": [("d1.mp3", 0.45, 1.0)],
    "bat": [("b1.mp3", 0.35, 1.0)],
    "attack": [("d2.mp3", 0.05, 1.0)],
    "dodge": [("b2.mp3", 0.15, 1.0)],
    "hat": [("d3.mp3", 0.30, 1.0)],
    "ally": [("b3.mp3", 0.18, 1.0)],
    "reply": [("d4.mp3", 0.12, 1.0)],
    "outro": [("n2.mp3", 0.30, 1.0)],
}


def chord(freqs, dur_s, gain=1.0, attack=0.5, release=1.0):
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float32)
    for f in freqs:
        out += brass(f, dur_s, gain=0.22) / len(freqs)
    env = np.minimum(1, t / attack) * np.minimum(1, (dur_s - t) / release)
    env = np.clip(env, 0, 1) * gain
    return out * env


def build():
    tl, total = timeline()
    n = int(total * SR)
    music = np.zeros(n, dtype=np.float32)
    sfx = np.zeros(n, dtype=np.float32)
    voice = np.zeros(n, dtype=np.float32)

    # ---------- атмосфера: дождь
    rain = rain_bed(total) * 0.22
    music += rain

    # ---------- музыкальные подложки по сценам
    D3, F3, A3 = note_hz(50), note_hz(53), note_hz(57)
    D2, A2, Bb2, C3 = note_hz(38), note_hz(45), note_hz(46), note_hz(48)
    F3s, A3s = note_hz(53), note_hz(57)

    for i, (name, t0, t1, fn) in enumerate(tl):
        d = t1 - t0
        if name in ("city", "title"):
            pad = chord([D3, F3, A3, D3 * 2], d, gain=0.55, attack=1.2, release=1.6)
            mix_into(music, pad, t0, 0.9)
            if name == "title":
                # героическая фраза
                for k, note in enumerate((57, 62, 65, 69)):
                    mix_into(music, brass(note_hz(note), 0.5, gain=0.6), t0 + 0.7 + k * 0.32, 0.9)
                mix_into(music, thump(70, 0.8, 1.0), t0 + 0.7, 1.0)
                mix_into(music, thump(70, 0.8, 1.0), t0 + 2.2, 0.8)
        elif name in ("duck", "ally", "reply", "outro", "end"):
            pad = chord([D3, F3, A3], d, gain=0.42, attack=0.9, release=1.2)
            mix_into(music, pad, t0, 0.85)
        elif name in ("bat", "faceoff"):
            pad = chord([D3 * 0.5, note_hz(51), F3], d, gain=0.5, attack=0.8, release=1.0)
            mix_into(music, pad, t0, 0.95)
            for k in range(int(d / 0.62)):
                mix_into(music, thump(58, 0.35, 0.55), t0 + 0.2 + k * 0.62, 0.7)
        elif name in ("attack", "dodge", "hat", "fight", "tangle"):
            pad = chord([D3, note_hz(51), F3, A3], d, gain=0.45, attack=0.3, release=1.0)
            mix_into(music, pad, t0, 1.0)
            beat = 0.42 if name != "tangle" else 0.55
            for k in range(int(d / beat)):
                tt = t0 + 0.1 + k * beat
                mix_into(music, thump(70, 0.22, 0.75), tt, 0.9)
                if k % 2 == 1:
                    mix_into(music, thump(120, 0.14, 0.3), tt + beat / 2, 0.6)
                # бас-линия
                step = (k // 4) % 4
                bass_note = [D2, D2, Bb2, C3][step]
                mix_into(music, synth_tone(bass_note, 0.34, "saw", attack=0.01,
                                           decay=0.22), tt, 0.28)
        elif name == "leap":
            pad = chord([D3, F3, A3, D3 * 2], d, gain=0.5, attack=0.4, release=1.4)
            mix_into(music, pad, t0, 1.0)
            for k, note in enumerate((62, 65, 69, 74)):
                mix_into(music, brass(note_hz(note), 0.6, gain=0.5), t0 + 0.3 + k * 0.5, 0.8)

    # ---------- эффекты
    mix_into(sfx, thunder(3.4), 3.5, 0.55)
    mix_into(sfx, thunder(2.6), 23.2, 0.35)
    mix_into(sfx, thunder(3.0), 105.0, 0.25)

    # шаги/рывок утки
    for tt in (46.4, 54.4, 62.4, 78.4):
        mix_into(sfx, whoosh(0.5), tt, 0.3)
    # броски бумерангов
    for tt in (54.6, 55.2, 55.8, 56.4):
        mix_into(sfx, whoosh(0.35), tt, 0.35)
    # удар по шляпе
    mix_into(sfx, clang(1.0), 68.9, 0.45)
    mix_into(sfx, thump(90, 0.4, 1.0), 68.9, 0.6)
    # удары в драке
    for tt in (80.4, 82.6, 87.0):
        mix_into(sfx, boom(0.9), tt, 0.55)
    # финальный прыжок
    mix_into(sfx, whoosh(1.2), 110.3, 0.4)

    # ---------- озвучка
    for name, t0, t1, fn in tl:
        for fname, local, g in VO_CUES.get(name, []):
            path = os.path.join(VO_DIR, fname)
            if not os.path.exists(path):
                continue
            v = load_mono(path)
            # лёгкая нормализация
            peak = np.max(np.abs(v)) or 1.0
            v = v / peak * 0.85
            mix_into(voice, v, t0 + local, g)

    # ---------- мастер
    duck_music = np.zeros(n, dtype=np.float32)
    # приглушаем музыку под речью
    env = np.ones(n, dtype=np.float32)
    win = int(0.18 * SR)
    vmask = (np.abs(voice) > 0.02).astype(np.float32)
    ker = np.ones(win, dtype=np.float32) / win
    vmask = np.convolve(vmask, ker, mode="same")
    duck_music = 1.0 - 0.45 * np.clip(vmask, 0, 1)

    mix = music * duck_music + sfx * (1.0 - 0.25 * np.clip(vmask, 0, 1)) + voice
    # фейды
    fade = int(0.6 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
    # мягкий лимитер
    mix = np.tanh(mix * 1.15) * 0.92
    peak = np.max(np.abs(mix)) or 1.0
    if peak > 0.98:
        mix = mix / peak * 0.98

    return mix, total, n


def write_wav(path, mono, total):
    import wave
    data = (np.clip(mono, -1, 1) * 32767).astype(np.int16)
    # псевдостерео: небольшой сдвиг и разная эквализация
    left = data
    right = np.roll(data, int(0.008 * SR))
    right[: int(0.008 * SR)] = 0
    st = np.stack([left, right], axis=1).ravel()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


if __name__ == "__main__":
    mix, total, n = build()
    out = os.path.join(HERE, "..", "media", "soundtrack.wav")
    write_wav(out, mix, total)
    print("ok", total, "s ->", out, "peak", float(np.max(np.abs(mix))))
