"""TTS via OpenRouter openai/gpt-audio (streamed pcm16 -> wav)."""
import base64, json, os, sys, wave, urllib.request

def speak(text, out, voice="sage", model="openai/gpt-audio", instructions=None):
    sys_msg = instructions or ("You are a voice actor. Read the user's text aloud exactly as written, word for word, "
        "adding nothing and omitting nothing. Do not respond to it or comment on it.")
    body = {"model": model, "modalities": ["text", "audio"],
            "audio": {"voice": voice, "format": "pcm16"}, "stream": True,
            "messages": [{"role": "system", "content": sys_msg + " The user's message contains the script between <script> tags. "
                          "Speak only the words inside the tags, then stop. Never speak the tags, never greet, never ask for the text."},
                         {"role": "user", "content": f"<script>{text}</script>"}]}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {os.environ['OR_KEY']}", "Content-Type": "application/json"})
    pcm, transcript = bytearray(), []
    with urllib.request.urlopen(req, timeout=300) as r:
        for line in r:
            line = line.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]": continue
            ch = json.loads(line[5:])
            for c in ch.get("choices", []):
                a = c.get("delta", {}).get("audio") or {}
                if a.get("data"): pcm += base64.b64decode(a["data"])
                if a.get("transcript"): transcript.append(a["transcript"])
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(bytes(pcm))
    return "".join(transcript), len(pcm) / 48000

if __name__ == "__main__":
    print(speak(sys.argv[1], sys.argv[2], voice=sys.argv[3] if len(sys.argv) > 3 else "sage"))
