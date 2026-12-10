"""Параллельный рендер кадров и сборка mp4."""
import os
import subprocess
import sys
from multiprocessing import Pool

import imageio_ffmpeg

import film

FRAMES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")


def _init():
    pass


def _work(i):
    tl, _ = film.timeline()
    img = film.render_frame(i, tl)
    img.save(os.path.join(FRAMES, f"{i:05d}.png"), compress_level=1)
    return i


def main():
    os.makedirs(FRAMES, exist_ok=True)
    tl, total = film.timeline()
    n = int(total * film.FPS)
    print(f"frames={n} total={total:.1f}s", flush=True)
    with Pool(2, initializer=_init) as p:
        for k, _ in enumerate(p.imap_unordered(_work, range(n), chunksize=8)):
            if k % 200 == 0:
                print(f"{k}/{n}", flush=True)
    print("render done", flush=True)

    FF = imageio_ffmpeg.get_ffmpeg_exe()
    audio = os.path.join(os.path.dirname(FRAMES), "..", "media", "soundtrack.wav")
    out = os.path.join(os.path.dirname(FRAMES), "..", "media", "cernyy-plasch-vs-betmen.mp4")
    cmd = [FF, "-y", "-framerate", str(film.FPS), "-i", os.path.join(FRAMES, "%05d.png"),
           "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", out]
    print(" ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    print("video ->", out, flush=True)


if __name__ == "__main__":
    main()
