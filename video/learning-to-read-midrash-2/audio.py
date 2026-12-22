"""Generate, QA and normalize every voiced cue. Cached by content hash."""
import hashlib, json, re, subprocess, sys, time, urllib.error, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tts import speak
from listen import listen


def words(t): return len(re.findall(r"\w+", t))

GUIDE = (" Pronunciation guide (capitals mark the stressed syllable; say these exactly like this, never anglicized): "
         "אַבְרָהָם = av-ra-HAHM; עֲקֵדָה = ah-keh-DAH; מִדְרָשׁ = mid-RAHSH; מָשָׁל = mah-SHAHL; נִמְשָׁל = nim-SHAHL; "
         "תַּנְחוּמָא = tahn-KHOO-mah (kh as in Bach); יִצְחָק = yits-KHAHK; מוֹרִיָּה = mo-ree-YAH; רַשִׁ״י = RAH-shee; "
         "נָא = NAH; קַח = KAHKH; לֵךְ = LEKH.")

def retrying(fn, *a, **k):
    for wait in (5, 15, 40, 90, None):
        try:
            return fn(*a, **k)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or wait is None: raise
            time.sleep(wait)

def one(c, spec, OUT):
    v = spec["voices"][c["v"]]
    key = hashlib.sha1(json.dumps([c["say"], v], ensure_ascii=False).encode()).hexdigest()[:10]
    meta_p = OUT / f"{c['id']}.json"
    if meta_p.exists():
        m = json.load(open(meta_p))
        if m.get("key") == key and m.get("verdict") == "pass": return c["id"], m
    tries = []
    for attempt in range(1, 4):
        raw = OUT / f"{c['id']}.raw.wav"
        try:
            ins = v["instructions"] + (GUIDE if (attempt > 1 or c.get("guide")) else "") + (" " + c["hint"] if c.get("hint") else "")
            transcript, dur = retrying(speak, c["say"], str(raw), voice=v["voice"], instructions=ins)
        except Exception as e:
            tries.append({"attempt": attempt, "error": str(e)}); continue
        wps = words(c["say"]) / max(dur, 0.1)
        if dur < 0.8 or wps > 4.2 or wps < 0.9:
            tries.append({"attempt": attempt, "dur": dur, "problems": [f"implausible pace {wps:.2f} words/s"]}); continue
        try:
            qa = retrying(listen, str(raw), c["say"])
        except Exception as e:
            tries.append({"attempt": attempt, "error": f"qa: {e}"}); continue
        tries.append({"attempt": attempt, "dur": round(dur, 2), "verdict": qa.get("verdict"), "problems": qa.get("problems"),
                      "transcript": qa.get("transcript"), "delivery": qa.get("delivery")})
        if qa.get("verdict") == "pass":
            final = OUT / f"{c['id']}.wav"
            # trim edge silence, then loudness-normalize to -18 LUFS (speech), 48 kHz mono
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,"
                "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,"
                "loudnorm=I=-18:TP=-2:LRA=7", "-ar", "48000", "-ac", "1", str(final)], check=True)
            with wave.open(str(final)) as w: fdur = w.getnframes() / w.getframerate()
            m = {"key": key, "verdict": "pass", "dur": round(fdur, 3), "tries": tries}
            json.dump(m, open(meta_p, "w"), ensure_ascii=False, indent=1)
            return c["id"], m
    m = {"key": key, "verdict": "fail", "tries": tries}
    json.dump(m, open(meta_p, "w"), ensure_ascii=False, indent=1)
    return c["id"], m

def main():
    OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    spec = json.load(open(sys.argv[1]))
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    todo = [c for c in spec["cues"] if c.get("v") and (not only or c["id"] in only)]
    with ThreadPoolExecutor(3) as ex:
        for cid, m in ex.map(lambda c: one(c, spec, OUT), todo):
            last = m["tries"][-1] if m.get("tries") else {}
            print(f"{cid:10} {m['verdict']:5} {m.get('dur','')!s:7} tries={len(m.get('tries',[]))} {'' if m['verdict']=='pass' else last}", flush=True)


if __name__ == "__main__":
    main()
