"""Voiceover with ElevenLabs (owner's decision, 4 Dec 2026) -> same outputs as sk.tts_cb (voice.wav, segs.json,
words.json), so scenes.py / sk.vid.Timing work unchanged.
Uses the REST API with the key in $ELEVEN_KEY (never write the key into a file). One /with-timestamps request per
script line, cached in VIDEO_DIR/tts/ by text hash (a cached line costs no credits). Character alignment gives word
timings directly; faster-whisper transcribes the finished narration only for QA (printed TRANSCRIPT).
script.json: [{"id":..., "text": captions/display text, "say": spoken text (numbers in words), "pause": s}]
Usage: python -m sk.tts_el VIDEO_DIR [--tempo 1.04] [--voice VOICE_ID]
Credit guard: python -m sk.tts_el --credits  (prints remaining characters; the run refuses below 20,000)."""
import base64, hashlib, json, os, subprocess, sys, urllib.request
import numpy as np, soundfile as sf

VOICE_ID = "EXAVITQu4vr4xnSDxMaL"   # "Sarah - Mature, Reassuring, Confident" (ElevenLabs premade), channel voice
MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True}
API = "https://api.elevenlabs.io/v1"
MIN_REMAINING = 20000

def _req(path, body=None):
    key = os.environ["ELEVEN_KEY"]
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.loads(f.read())

def credits():
    d = _req("/user/subscription"); return d["character_limit"] - d["character_count"]

def _line(say, voice, path):
    """One request (plus at most one retry on a transient error). Saves mp3 + alignment json."""
    body = {"text": say, "model_id": MODEL, "voice_settings": SETTINGS}
    for attempt in range(2):
        try:
            d = _req(f"/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", body); break
        except Exception as e:
            if attempt: raise
            print("retry after", e)
    open(path + ".mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(d["alignment"], open(path + ".json", "w"))
    return len(say)

def _words_from_alignment(al):
    """Group character timings into words: [(word, start, end)]."""
    out, cur, s, e = [], "", None, None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: out.append((cur, s, e)); cur = ""
            continue
        if not cur: s = a
        cur += ch; e = b
    if cur: out.append((cur, s, e))
    return out

def run(vdir, tempo=1.04, voice=VOICE_ID):
    os.makedirs(f"{vdir}/tts", exist_ok=True)
    lines = json.load(open(f"{vdir}/script.json"))
    spent = 0; sr = 44100; parts = []
    for ln in lines:
        say = ln.get("say", ln["text"])
        h = hashlib.md5(f"{say}|{voice}|{MODEL}|{json.dumps(SETTINGS, sort_keys=True)}".encode()).hexdigest()[:10]
        p = f"{vdir}/tts/{ln['id']}_{h}"
        if not os.path.exists(p + ".mp3"):
            if spent == 0 and credits() < MIN_REMAINING:
                sys.exit("ElevenLabs credits below 20,000: use the Chatterbox fallback (python -m sk.tts_cb)")
            spent += _line(say, voice, p)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p + ".mp3", "-ar", str(sr), "-ac", "1", p + ".wav"], check=True)
        a, _ = sf.read(p + ".wav")
        wds = _words_from_alignment(json.load(open(p + ".json")))
        env = np.abs(a); idx = np.where(env > 0.01)[0]
        i0 = max(0, idx[0] - int(0.03 * sr)) if len(idx) else 0
        i1 = idx[-1] + int(0.08 * sr) if len(idx) else len(a)
        parts.append((ln, a[i0:i1].astype(np.float32), [(w, s - i0 / sr, e - i0 / sr) for w, s, e in wds]))
    raw = [np.zeros(int(sr * 0.15), np.float32)]; segs = []; words = []; t = 0.15
    for ln, a, wds in parts:
        d = len(a) / sr / tempo
        segs.append({"id": ln["id"], "text": ln["text"], "start": round(t, 3), "end": round(t + d, 3)})
        spoken = [{"w": w, "s": round(t + max(0, s) / tempo, 3), "e": round(t + e / tempo, 3)} for w, s, e in wds]
        # captions show the display text; map display word i onto the spoken word timings proportionally
        dw = ln["text"].split()
        for i, w in enumerate(dw):
            j = min(len(spoken) - 1, int(i * len(spoken) / len(dw)))
            j2 = min(len(spoken) - 1, max(j, int((i + 1) * len(spoken) / len(dw)) - 1))
            words.append({"w": w, "s": spoken[j]["s"], "e": spoken[j2]["e"]})
        raw.append(a); pause = ln.get("pause", 0.15)
        raw.append(np.zeros(int(sr * pause * tempo), np.float32)); t += d + pause
    sf.write(f"{vdir}/voice_raw.wav", np.concatenate(raw), sr)
    af = (f"atempo={tempo},highpass=f=70,equalizer=f=3000:t=q:w=1.2:g=1.5,"
          "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,alimiter=limit=0.95")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{vdir}/voice_raw.wav", "-af", af, "-ar", "24000", "-ac", "1",
                    f"{vdir}/voice.wav"], check=True)
    json.dump(segs, open(f"{vdir}/segs.json", "w"), indent=1)
    json.dump(words, open(f"{vdir}/words.json", "w"), indent=0)
    full, fsr = sf.read(f"{vdir}/voice.wav")
    print("characters spent this run:", spent)
    print("duration", round(len(full) / fsr, 2))
    for s in segs: print(f'{s["start"]:6.2f} {s["end"]:6.2f} {s["id"]}')
    try:   # QA transcript (whisper), compare with the script's `say`
        from faster_whisper import WhisperModel
        from scipy.signal import resample_poly
        C = os.path.expanduser(os.environ.get("SK_CACHE", "~/.cache/sk")) + "/"
        m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=C + "whisper")
        ws, _ = m.transcribe(resample_poly(full, 2, 3).astype(np.float32), beam_size=5)
        print("TRANSCRIPT:", " ".join(s.text.strip() for s in ws))
    except Exception as e:
        print("whisper QA skipped:", e)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--credits": print(credits()); sys.exit()
    tempo = float(a[a.index("--tempo") + 1]) if "--tempo" in a else 1.04
    voice = a[a.index("--voice") + 1] if "--voice" in a else VOICE_ID
    run(a[0], tempo, voice)
