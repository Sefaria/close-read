"""Pronunciation QA: send a clip to an audio-input model and ask for a critique."""
import base64, json, os, sys, urllib.request

PROMPT = """You are a strict native Israeli Hebrew speaker and dialogue coach doing QA on one narration clip for an English-language documentary about Jewish texts.
Intended script (Hebrew words appear in Hebrew letters and must be spoken in modern Israeli pronunciation; names like Avraham, Yitzhak, Moriah, Tanhuma, midrash, mashal, nimshal, Akeda, Rashi should sound Hebrew, not anglicized):

SCRIPT:
{script}

Mark verdict "fail" if ANY of these is true:
- a word is skipped, added, repeated or changed (ignore punctuation only);
- the speaker comments on, answers or introduces the text instead of just reading it;
- any Hebrew word is translated instead of spoken, or is mispronounced (wrong vowels, wrong stress that changes the word, English-style 'ch' for ח/כ, silent letters voiced);
- the audio is cut off before the end, or contains long silences, glitches or a second voice.
Otherwise "pass". An English-flavored r is acceptable in English sentences. Common English words such as Sodom, Isaac, Bible, Sabbath, Satan are correct in their ordinary English pronunciation.

Reply in JSON only:
{{"transcript": "<what you actually hear; Hebrew you hear in Hebrew letters>",
  "problems": ["<each problem, specific>"],
  "hebrew": [{{"word": "<script word>", "heard_as": "<Latin transliteration of what you heard>", "ok": true}}],
  "delivery": "<one line on pace and tone>",
  "verdict": "pass"}}"""

def listen(wav, script, model="google/gemini-3.1-pro-preview"):
    b64 = base64.b64encode(open(wav, "rb").read()).decode()
    body = {"model": model, "messages": [{"role": "user", "content": [
        {"type": "text", "text": PROMPT.format(script=script)},
        {"type": "input_audio", "input_audio": {"data": b64, "format": "wav"}}]}],
        "response_format": {"type": "json_object"}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {os.environ['OR_KEY']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        txt = json.load(r)["choices"][0]["message"]["content"]
    txt = txt.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(txt)

if __name__ == "__main__":
    print(json.dumps(listen(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=1))
