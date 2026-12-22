"""Record consecutive cues as one continuous take, then cut it at the speaker's pauses.

usage: python3 run_take.py cues.json AUDIO_DIR d-1 d-9
"""
import hashlib, json, re, subprocess, sys, wave
import numpy as np
from tts import speak
from listen import listen
from audio import GUIDE, retrying

cues_p, out, first, last = sys.argv[1:5]
spec = json.load(open(cues_p)); ids = [c["id"] for c in spec["cues"]]
run = spec["cues"][ids.index(first): ids.index(last) + 1]
v = spec["voices"][run[0]["v"]]
text = " ".join(c["say"] for c in run)
SR = 48000

for attempt in range(1, 5):
    ins = v["instructions"] + " This is a brisk list of matched pairs; keep it flowing, with a short natural breath between items." + (GUIDE if attempt > 1 else "")
    _, dur = retrying(speak, text, "run.raw.wav", voice=v["voice"], instructions=ins)
    qa = retrying(listen, "run.raw.wav", text)
    print("attempt", attempt, round(dur, 1), qa["verdict"], qa.get("problems"), flush=True)
    if qa["verdict"] != "pass": continue
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "run.raw.wav", "-af",
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,loudnorm=I=-18:TP=-2:LRA=7",
        "-ar", str(SR), "-ac", "1", "run.wav"], check=True)
    with wave.open("run.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    # silence map: 20 ms frames below -40 dBFS
    fr = int(0.02 * SR); n = len(x) // fr
    rms = np.sqrt((x[: n * fr].astype(np.float32).reshape(n, fr) / 32768) ** 2).mean(1) if False else \
          np.sqrt(((x[: n * fr].astype(np.float32) / 32768) ** 2).reshape(n, fr).mean(1))
    quiet = 20 * np.log10(rms + 1e-9) < -40
    gaps, k = [], 0
    while k < n:
        if quiet[k]:
            j = k
            while j < n and quiet[j]: j += 1
            if (j - k) * 0.02 >= 0.18: gaps.append(((k + j) / 2 * 0.02, (j - k) * 0.02))
            k = j
        else: k += 1
    # expected boundaries by text length; pick the nearest real pause to each
    L = [len(c["say"]) for c in run]; total = len(x) / SR
    expect = [total * sum(L[: i + 1]) / sum(L) for i in range(len(run) - 1)]
    cuts, used = [], set()
    for e in expect:
        cand = [(abs(g[0] - e), i) for i, g in enumerate(gaps) if i not in used and (not cuts or g[0] > cuts[-1])]
        if not cand: break
        d, i = min(cand)
        if d > 1.6: break
        used.add(i); cuts.append(gaps[i][0])
    if len(cuts) != len(run) - 1:
        print("could not map pauses", len(gaps), "gaps", [round(g[0], 2) for g in gaps], "expected", [round(e, 2) for e in expect]); continue
    edges = [0.0] + cuts + [total]
    for c, a, b in zip(run, edges, edges[1:]):
        seg = x[int(a * SR): int(b * SR)]
        with wave.open(f"{out}/{c['id']}.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(seg.tobytes())
        key = hashlib.sha1(json.dumps([c["say"], v], ensure_ascii=False).encode()).hexdigest()[:10]
        json.dump({"key": key, "verdict": "pass", "dur": round((b - a), 3), "take": f"{first}..{last}", "qa": qa},
                  open(f"{out}/{c['id']}.json", "w"), ensure_ascii=False, indent=1)
        print(c["id"], round(a, 2), round(b, 2))
    break
