"""Voiceover with Chatterbox (MIT, free, built-in default voice: no real person is imitated) + whisper word timings.
Owner chose a free, natural voice over Kokoro. Each line is generated separately (better prosody, easy retries),
trimmed, joined with short gaps, then polished (high-pass, presence EQ, gentle compression, tiny room) and sped up a
little for a fast Shorts pace.
script.json: [{"id":..., "text": shown/captioned text, "say": spoken text (numbers in words), "pause": s,
               "exaggeration": 0.6, "cfg": 0.4}]
Usage: python -m sk.tts_cb VIDEO_DIR [--tempo 1.06]  -> voice.wav, segs.json, words.json (+ prints transcript)
If a line comes out wrong in the transcript (skipped/garbled words), rerun: lines are cached in VIDEO_DIR/tts/ by
text hash; delete that line's wav to regenerate only it."""
import hashlib, json, os, subprocess, sys
import numpy as np, soundfile as sf

def run(vdir, tempo=1.06, seed=1):
    import torch, torchaudio
    from chatterbox.tts import ChatterboxTTS
    os.makedirs(f"{vdir}/tts", exist_ok=True)
    lines = json.load(open(f"{vdir}/script.json"))
    model = None
    sr = 24000; parts = []
    for ln in lines:
        say = ln.get("say", ln["text"]); ex = ln.get("exaggeration", 0.6); cfg = ln.get("cfg", 0.4)
        h = hashlib.md5(f"{say}|{ex}|{cfg}|{seed}".encode()).hexdigest()[:10]
        p = f"{vdir}/tts/{ln['id']}_{h}.wav"
        if not os.path.exists(p):
            if model is None:
                model = ChatterboxTTS.from_pretrained(device="cpu")
            torch.manual_seed(seed)
            w = model.generate(say, exaggeration=ex, cfg_weight=cfg)
            torchaudio.save(p, w, model.sr)
        a, sr = sf.read(p)
        if a.ndim > 1: a = a.mean(1)
        env = np.abs(a); idx = np.where(env > 0.015)[0]
        a = a[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)] if len(idx) else a
        parts.append((ln, a.astype(np.float32)))
    raw = []; segs = []; t = 0.2
    raw.append(np.zeros(int(sr * 0.2), np.float32))
    for ln, a in parts:
        d = len(a) / sr / tempo
        segs.append({"id": ln["id"], "text": ln["text"], "start": round(t, 3), "end": round(t + d, 3)})
        raw.append(a); gap = ln.get("pause", 0.18) * tempo
        raw.append(np.zeros(int(sr * gap), np.float32)); t += d + ln.get("pause", 0.18)
    sf.write(f"{vdir}/voice_raw.wav", np.concatenate(raw), sr)
    af = (f"atempo={tempo},highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=250:t=q:w=1:g=-2,"
          "acompressor=threshold=-18dB:ratio=3:attack=8:release=120:makeup=3,"
          "aecho=0.8:0.5:22:0.08,alimiter=limit=0.95")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{vdir}/voice_raw.wav", "-af", af, "-ar", "24000", "-ac", "1",
                    f"{vdir}/voice.wav"], check=True)
    full, sr = sf.read(f"{vdir}/voice.wav")
    json.dump(segs, open(f"{vdir}/segs.json", "w"), indent=1)
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    C = os.path.expanduser(os.environ.get("SK_CACHE", "~/.cache/sk")) + "/"
    a16 = resample_poly(full, 2, 3).astype(np.float32)
    m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=C + "whisper")
    ws, _ = m.transcribe(a16, word_timestamps=True, beam_size=5)
    words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in ws for w in s.words]
    # merge tokens whisper splits ("$297" ",000", "U" ".S.", "5" "%")
    out = []
    for x in words:
        if out and (x["w"][:1] in ",." and x["w"][1:2].isdigit() or x["w"] in ("%", ".S.", ".S")):
            out[-1]["w"] += x["w"]; out[-1]["e"] = x["e"]
        else: out.append(x)
    json.dump(out, open(f"{vdir}/whisper_words.json", "w"), indent=0)
    # Captions use the script's display text (whisper reformats numbers, e.g. "five years" -> "$5,000"); whisper
    # only supplies timing. Display word i of a line takes the timing of whisper word round(i * nW / nD) in that line.
    disp = []
    for sg in segs:
        ww = [w for w in out if sg["start"] - 0.15 <= w["s"] < sg["end"] + 0.05] or [{"s": sg["start"], "e": sg["end"]}]
        dw = sg["text"].split()
        for i, w in enumerate(dw):
            j = min(len(ww) - 1, int(i * len(ww) / len(dw)))
            j2 = min(len(ww) - 1, int((i + 1) * len(ww) / len(dw)) - 1)
            disp.append({"w": w, "s": ww[j]["s"], "e": max(ww[j]["e"], ww[max(j, j2)]["e"])})
    json.dump(disp, open(f"{vdir}/words.json", "w"), indent=0)
    print("duration", round(len(full) / sr, 2))
    for s in segs: print(f'{s["start"]:6.2f} {s["end"]:6.2f} {s["id"]}')
    print("TRANSCRIPT:", " ".join(w["w"] for w in out))

if __name__ == "__main__":
    a = sys.argv[1:]; tempo = float(a[a.index("--tempo") + 1]) if "--tempo" in a else 1.06
    run(a[0], tempo)
