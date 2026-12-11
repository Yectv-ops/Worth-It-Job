"""ElevenLabs REST for long videos and the Shorts cut from them (never the ElevenLabs connector: that is the Sekine account).

    python pipeline/long/eleven.py credits <slug>        # credit guard only
    python pipeline/long/eleven.py narrate <slug>        # guard + per-scene TTS + timings + captions

Reads work/<slug>/episode.json, writes:
  remotion/public/episodes/<slug>/narration.mp3
  work/<slug>/episode.built.json   (scene seconds fitted to the voice, captions for Shorts)
"""
import base64
import os
import sys
import tempfile
from pathlib import Path

import requests

from common import PUBLIC, WORK, duration, load_json, run, save_json
from timeline import FPS, TRANSITION_FRAMES, starts

API = "https://api.elevenlabs.io/v1"
VOICE_NAME = "Sarah"
VOICE_ID = "EXAVITQu4vr4xnSDxMaL"  # channel voice (CLAUDE.md "Voice"): ElevenLabs premade Sarah
MODEL = "eleven_multilingual_v2"
RESERVE = 20_000  # characters that must remain after the run (account shared with Follow The Hundred)
PAD = 0.35  # seconds of air after each scene's narration (before the next transition starts)
OVERLAP = TRANSITION_FRAMES / FPS  # the next scene slides in over the end of this one
MIN_SCENE = 2.0


def h():
    # ELEVEN_KEY (channel convention) or ELEVENLABS_API_KEY (ElevenLabs CLI/SDK convention)
    key = os.environ.get("ELEVEN_KEY") or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set ELEVEN_KEY (or ELEVENLABS_API_KEY) in the environment settings.")
    return {"xi-api-key": key}


def remaining() -> int:
    r = requests.get(f"{API}/user/subscription", headers=h(), timeout=30)
    r.raise_for_status()
    s = r.json()
    return int(s["character_limit"]) - int(s["character_count"])


def guard(chars: int) -> None:
    left = remaining()
    print(f"ElevenLabs: {left:,} chars left, this run needs {chars:,}, reserve {RESERVE:,}")
    if left - chars < RESERVE:
        sys.exit("NOT ENOUGH CREDITS — alert the owner before generating.")


def voice_id() -> str:
    if VOICE_ID:
        return VOICE_ID
    r = requests.get(f"{API}/voices", headers=h(), timeout=30)
    r.raise_for_status()
    for v in r.json()["voices"]:
        # matches "Brad" and the account's own copy "VM Brad" (saved by the Verified Markets pipeline)
        if VOICE_NAME.lower() in [w.lower() for w in v["name"].replace("-", " ").split()[:2]]:
            return v["voice_id"]
    sys.exit(f"Voice '{VOICE_NAME}' not found in this ElevenLabs account (add it from the Voice Library).")


def tts(text: str, vid: str, out: Path) -> dict:
    r = requests.post(
        f"{API}/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
        headers=h(),
        json={"text": text, "model_id": MODEL, "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True}},
        timeout=300,
    )
    r.raise_for_status()
    j = r.json()
    out.write_bytes(base64.b64decode(j["audio_base64"]))
    return j["alignment"]


def words_from_alignment(al: dict, offset: float):
    words, cur, start = [], "", None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                words.append((start + offset, last + offset, cur))
            cur, start = "", None
        else:
            if start is None:
                start = s
            cur += ch
            last = e
    if cur:
        words.append((start + offset, last + offset, cur))
    return words


def captions(words, max_words=4):
    out, chunk = [], []
    for w in words:
        chunk.append(w)
        if len(chunk) == max_words or w[2][-1] in ".?!,":
            out.append({"start": round(chunk[0][0], 2), "end": round(chunk[-1][1] + 0.1, 2), "text": " ".join(x[2] for x in chunk)})
            chunk = []
    if chunk:
        out.append({"start": round(chunk[0][0], 2), "end": round(chunk[-1][1] + 0.1, 2), "text": " ".join(x[2] for x in chunk)})
    return out


def local_words(path: Path, text: str, offset: float):
    """Word timings for a clip made OUTSIDE this script (ElevenLabs connector, saved as work/<slug>/tts/<scene id>.mp3).
    Local faster-whisper word times mapped onto the script words; falls back to character-weighted spacing."""
    toks = text.split()
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel("base.en", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(str(path), word_timestamps=True)
        ws = [w for sg in segs for w in sg.words]
        if len(ws) >= 0.8 * len(toks):
            # map by proportional index
            out = []
            for k, t in enumerate(toks):
                w = ws[min(len(ws) - 1, round(k * (len(ws) - 1) / max(len(toks) - 1, 1)))]
                out.append((w.start + offset, w.end + offset, t))
            return out
    except Exception as e:  # model download blocked etc.
        print("whisper unavailable, spacing words by length:", e)
    d = duration(path)
    tot = sum(len(t) + 1 for t in toks)
    out, t0 = [], 0.0
    for t in toks:
        l = (len(t) + 1) / tot * d
        out.append((t0 + offset, t0 + l * 0.9 + offset, t))
        t0 += l
    return out


def narrate(slug: str, local: bool = False) -> None:
    ep = load_json(WORK / slug / "episode.json")
    if ep.get("placeholder"):
        sys.exit("episode.json is still marked placeholder=true — finish claims.md and the script first.")
    chars = sum(len(s.get("narration", "")) for s in ep["scenes"])
    if not local:
        guard(chars)
    vid = None if local else voice_id()
    outdir = PUBLIC / "episodes" / slug
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    clips = {}
    for i, sc in enumerate(ep["scenes"]):
        text = sc.get("narration", "").strip()
        if not text:
            continue
        if local:
            p = WORK / slug / "tts" / f"{sc['id']}.mp3"
            if not p.exists():
                sys.exit(f"missing {p}")
            clips[i] = (p, text)
        else:
            p = tmp / f"{i:03d}.mp3"
            clips[i] = (p, tts(text, vid, p))
        sc["seconds"] = round(max(duration(p) + PAD + OVERLAP, MIN_SCENE), 2)
    # place every clip at its scene's start on the final (transition-overlapped) timeline
    st = starts(ep["scenes"])
    total = st[-1] + ep["scenes"][-1]["seconds"]
    words, inputs, chains = [], [], []
    for n, (i, (p, al)) in enumerate(sorted(clips.items())):
        words += local_words(p, al, st[i]) if local else words_from_alignment(al, st[i])
        inputs += ["-i", p]
        ms = int(st[i] * 1000)
        chains.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=mono,adelay={ms}|{ms}[c{n}]")
    graph = ";".join(chains) + f";{''.join(f'[c{n}]' for n in range(len(chains)))}amix=inputs={len(chains)}:normalize=0,apad=whole_dur={total}[o]"
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[o]", "-t", f"{total:.3f}",
         "-c:a", "libmp3lame", "-b:a", "192k", outdir / "narration.mp3"])
    t = total
    ep["audio"] = f"episodes/{slug}/narration.mp3"
    ep["captions"] = captions(words)
    save_json(WORK / slug / "episode.built.json", ep)
    print(f"narration: {t:.1f}s, {len(ep['captions'])} caption chunks")


if __name__ == "__main__":
    cmd, slug = sys.argv[1], sys.argv[2]
    if cmd == "credits":
        ep = load_json(WORK / slug / "episode.json")
        guard(sum(len(s.get("narration", "")) for s in ep["scenes"]))
    elif cmd == "narrate":
        narrate(slug)
    elif cmd == "narrate-local":
        narrate(slug, local=True)
