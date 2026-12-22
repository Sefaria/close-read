"""Render the video: timeline from clip durations, eased camera over 4K stills, mixed audio, SRT.

usage: python3 render.py cues.json AUDIO_DIR SHOTS_DIR OUT.mp4 [--range FIRST:LAST] [--music music.wav]
"""
import argparse, hashlib, json, re, subprocess, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

FPS, OW, OH = 30, 1920, 1080
CW, CH = 3840, 2160
SR = 48000
LEAD, TAIL = 0.8, 0.0
XFADE, MOVE, EARLY = 0.55, 1.0, 0.3   # crossfade length, camera move length, how far visuals lead the voice
PAUSE = 0.45
DRIFT = 0.025                          # slow push-in over each shot


def shot_key(s):
    return hashlib.sha1(json.dumps(s, sort_keys=True).encode()).hexdigest()[:12]


def fit(box, pad):
    """16:9 camera rect around box, at most 2x zoom, inside the canvas."""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    w, h = w * pad, h * pad
    if w / h < 16 / 9: w = h * 16 / 9
    else: h = w * 9 / 16
    w = min(max(w, CW / 2), CW); h = w * 9 / 16
    x = min(max(cx - w / 2, 0), CW - w); y = min(max(cy - h / 2, 0), CH - h)
    return (x, y, w, h)


def shrink(r, f):
    x, y, w, h = r
    return (x + w * f / 2, y + h * f / 2, w * (1 - f), h * (1 - f))


def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)


def layout(s):
    return ("panel", s["panel"]) if s.get("panel") else ("other", shot_key(s))


def build(spec, audio_dir, shots_dir, rng):
    shots = json.load(open(Path(shots_dir) / "shots.json"))
    cues = spec["cues"]
    if rng:
        a, b = rng.split(":"); ids = [c["id"] for c in cues]
        cues = cues[ids.index(a): ids.index(b) + 1]
    t, segs = LEAD, []
    for c in cues:
        if c.get("v"):
            with wave.open(str(Path(audio_dir) / f"{c['id']}.wav")) as w: dur = w.getnframes() / w.getframerate()
        else:
            dur = c.get("hold", 3.0)
        info = shots[shot_key(c["shot"])]
        s = c["shot"]
        if s.get("title"):
            rect = fit(info["frame"], 1.35)
        elif s.get("panel"):
            base = fit(info["frame"], 1.14)
            rect = fit(info["focus"], s.get("pad", 1.6)) if s.get("zoom") and info.get("focus") else base
        else:
            rect = (0, 0, CW, CH)
        segs.append({"id": c["id"], "start": t, "dur": dur, "img": str(Path(shots_dir) / info["file"]),
                     "rect": rect, "layout": layout(s), "cue": c})
        t += dur + c.get("pause", PAUSE)
    total = t + TAIL
    for i, g in enumerate(segs):
        g["s"] = 0.0 if i == 0 else g["start"] - EARLY
        g["e"] = segs[i + 1]["start"] - EARLY if i + 1 < len(segs) else total
    return segs, total


def rect_at(g, t):
    u = (t - g["s"]) / max(g["e"] - g["s"], 0.01)
    return shrink(g["rect"], DRIFT * ease(u) if g["layout"][0] == "panel" else DRIFT * 0.6 * u)


@lru_cache(maxsize=3)
def load(path):
    return Image.open(path).convert("RGB")


def view(path, r):
    x, y, w, h = r
    return load(path).resize((OW, OH), Image.BICUBIC, box=(x, y, x + w, y + h))


SEGS = None
def init(segs):
    global SEGS; SEGS = segs


def frame(n):
    t = n / FPS
    i = max(k for k, g in enumerate(SEGS) if g["s"] <= t)
    g = SEGS[i]
    r = rect_at(g, t)
    if i == 0:
        return view(g["img"], r).tobytes()
    p = SEGS[i - 1]
    since = t - g["s"]
    same = p["layout"] == g["layout"]
    if same and since < MOVE:
        r = lerp(rect_at(p, g["s"]), r, ease(since / MOVE))
    cur = view(g["img"], r)
    if since < XFADE and p["img"] != g["img"]:
        prev = view(p["img"], r if same else rect_at(p, t))
        cur = Image.blend(prev, cur, ease(since / XFADE))
    return cur.tobytes()


def mix(segs, total, audio_dir, music, music_dir="."):
    buf = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for g in segs:
        if not g["cue"].get("v"): continue
        with wave.open(str(Path(audio_dir) / f"{g['id']}.wav")) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        k = int(g["start"] * SR); buf[k:k + len(x)] += x
    buf = buf[: int(total * SR)]
    if music:
        for m in [m for m in music if any(g["id"] == m["cue"] for g in segs)]:
            f = Path(m["file"]) if Path(m["file"]).is_absolute() else Path(music_dir) / m["file"]
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True, check=True).stdout
            x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
            off = int(m.get("offset", 0) * SR)
            x = x[off: off + int(m["len"] * SR)] * m["gain"]
            fade = int(m.get("fade", 2.0) * SR)
            x[-fade:] *= np.linspace(1, 0, fade); x[: int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))
            at = next(g["start"] for g in segs if g["id"] == m["cue"]) + m.get("shift", 0)
            k = int(at * SR); end = min(len(buf), k + len(x)); buf[k:end] += x[: end - k]
    pcm = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    return pcm


def srt(segs):
    def ts(t):
        ms = int(round(t * 1000)); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    out, n = [], 1
    for g in segs:
        c = g["cue"]
        if not c.get("v"): continue
        text = c.get("cap", c["say"])
        parts = re.split(r"(?<=[.?!:])\s+(?=[A-Z“‘\"'])", text)
        chunks = []
        for p in parts:
            while len(p) > 84:
                cut = p.rfind(", ", 0, 84)
                if cut < 30: cut = p.rfind(" ", 0, 84)
                chunks.append(p[: cut + 1].strip()); p = p[cut + 1:].strip()
            chunks.append(p)
        L = sum(len(x) for x in chunks); t = g["start"]
        for ch in chunks:
            d = g["dur"] * len(ch) / L
            out.append(f"{n}\n{ts(t)} --> {ts(t + d)}\n{ch}\n"); n += 1; t += d
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cues"); ap.add_argument("audio"); ap.add_argument("shots"); ap.add_argument("out")
    ap.add_argument("--range"); ap.add_argument("--music", help="JSON list of {file, cue, shift, offset, len, gain, fade}")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    spec = json.load(open(a.cues))
    segs, total = build(spec, a.audio, a.shots, a.range)
    out = Path(a.out)
    music = json.load(open(a.music)) if a.music else None
    pcm = mix(segs, total, a.audio, music, Path(a.music).parent if a.music else ".")
    wav = out.with_suffix(".wav"); sub = out.with_suffix(".srt")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    sub.write_text(srt(segs))
    nframes = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
        "-i", str(wav), "-i", str(sub),
        "-map", "0:v", "-map", "1:a", "-map", "2:s",
        "-vf", f"fade=t=in:st=0:d=0.6,fade=t=out:st={total - 1.4:.2f}:d=1.4",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-tune", "stillimage",
        "-af", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={total - 1.4:.2f}:d=1.4",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool(a.workers, initializer=init, initargs=(segs,)) as pool:
        for k, fb in enumerate(pool.imap(frame, range(nframes), chunksize=12)):
            ff.stdin.write(fb)
            if k % (FPS * 30) == 0: print(f"{k / FPS:6.0f}s / {total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    json.dump([{k: g[k] for k in ("id", "start", "dur", "s", "e")} for g in segs],
              open(out.with_suffix(".timeline.json"), "w"), indent=0)
    print("done", out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
