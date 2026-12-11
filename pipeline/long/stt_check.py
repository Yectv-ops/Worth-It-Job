"""Speech-to-text check of a final video against its script .

    python pipeline/long/stt_check.py <video.mp4> <episode.built.json> [--max-wer 0.08]

Local faster-whisper by default (no API credits; needs the model from huggingface).
--engine eleven uses ElevenLabs Scribe via REST with $ELEVEN_KEY / $ELEVENLABS_API_KEY (cloud fallback when huggingface is blocked). Prints word error rate and the worst mismatching scenes;
exits 1 if WER is above the limit.
"""
import argparse
import json
import re
import sys


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n: int) -> str:
    """Integer -> English words, so "16" heard by STT matches "sixteen" in the script."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    for div, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= div:
            q, r = divmod(n, div)
            return words(q) + " " + name + ("" if r == 0 else " " + words(r))
    return str(n)


def norm(t: str) -> list[str]:
    t = re.sub(r"\$([0-9][0-9,]*(?:\.[0-9]+)?)", r"\1 dollars", t)  # "$16" is spoken "sixteen dollars"
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    t = re.sub(r"\b\d{1,12}\b", lambda m: words(int(m.group())), t)
    t = t.lower().replace("%", " percent").replace("$", " dollars ")
    return re.sub(r"[^a-z0-9' ]+", " ", t).split()


def wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i in range(1, len(ref) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(hyp) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (ref[i - 1] != hyp[j - 1]))
            prev, d[j] = d[j], cur
    return d[-1] / max(len(ref), 1)


def eleven_stt(video: str) -> str:
    import os, subprocess, tempfile, requests
    key = os.environ.get("ELEVEN_KEY") or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set ELEVEN_KEY (or ELEVENLABS_API_KEY) in the environment.")
    with tempfile.TemporaryDirectory() as d:
        mp3 = f"{d}/a.mp3"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-vn", "-ac", "1", "-b:a", "64k", mp3], check=True)
        with open(mp3, "rb") as f:
            r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": key},
                              data={"model_id": "scribe_v1", "language_code": "en", "tag_audio_events": "false"},
                              files={"file": ("a.mp3", f, "audio/mpeg")}, timeout=600)
    r.raise_for_status()
    return r.json()["text"]


def _decode(path: str):
    """Decode with ffmpeg to 16 kHz mono float32 (works when the installed PyAV is too old for faster-whisper's own decoder)."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("episode")
    ap.add_argument("--max-wer", type=float, default=0.08)
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--engine", choices=["whisper", "eleven"], default="whisper")
    a = ap.parse_args()

    ep = json.load(open(a.episode))
    script = " ".join(s.get("narration", "") for s in ep["scenes"])
    if a.engine == "eleven":
        heard = eleven_stt(a.video)
    else:
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(_decode(a.video), language="en")
        heard = " ".join(s.text for s in segs)
    # numbers: whisper may write "1.50" where the script says "a dollar fifty" — review flagged lines by ear
    w = wer(norm(script), norm(heard))
    print(f"WER {w:.1%} (limit {a.max_wer:.0%})")
    print("HEARD:", heard[:2000])
    sys.exit(0 if w <= a.max_wer else 1)


if __name__ == "__main__":
    main()
