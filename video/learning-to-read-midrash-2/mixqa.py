import base64, json, os, subprocess, sys, urllib.request
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(a),"-to",str(b),"-i",src,"-vn","-ac","1","-ar","24000","seg.wav"],check=True)
prompt=("You are a strict post-production audio engineer reviewing a segment of a narrated documentary (two narrator voices: a woman narrator and a man reading ancient sources; some Hebrew words; possibly quiet oud/cello music at a title or credits). "
"Listen to the whole segment and reply in JSON: {\"timeline\": [\"<mm:ss what happens>\"], \"clicks_or_glitches\": \"<times or none>\", "
"\"overlapping_speech\": \"<times or none>\", \"cut_off_words\": \"<times or none>\", \"music_vs_speech\": \"<is music ever loud enough to compete with speech? times>\", "
"\"level_jumps\": \"<abrupt volume differences between lines, or none>\", \"pacing\": \"<gaps too long/short?>\", \"verdict\": \"clean\" or \"problems\"}")
b64=base64.b64encode(open("seg.wav","rb").read()).decode()
body={"model":"google/gemini-3.1-pro-preview","messages":[{"role":"user","content":[{"type":"text","text":prompt},{"type":"input_audio","input_audio":{"data":b64,"format":"wav"}}]}],"response_format":{"type":"json_object"}}
req=urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=json.dumps(body).encode(),headers={"Authorization":f"Bearer {os.environ['OR_KEY']}","Content-Type":"application/json"})
print(json.load(urllib.request.urlopen(req,timeout=300))["choices"][0]["message"]["content"])
