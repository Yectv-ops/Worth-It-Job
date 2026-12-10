"""Final audio mix: narration + optional music bed + sound effects, loudness -14 LUFS .

    python pipeline/long/mix.py <video_in.mp4> <narration.mp3> <video_out.mp4> [--music bed.mp3] [--sfx sfx.json]

sfx.json: [{"file": "brand/audio/sfx/tick_number.wav", "at": 12.4}, ...] — whoosh/tick at scene changes / number landings.
Music and effects sit ~20 dB under the voice. Two-pass loudnorm to -14 LUFS, -1.5 dBTP (LRA 20 so the linear mode is kept).
"""
import argparse
import json
import re
import subprocess

from common import ROOT, run


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("narration")
    ap.add_argument("out")
    ap.add_argument("--music")
    ap.add_argument("--sfx")
    a = ap.parse_args()
    inputs = ["-i", a.video, "-i", a.narration]
    chains, mixes = ["[1:a]aresample=48000,aformat=channel_layouts=stereo[voice]"], ["[voice]"]
    n = 2
    if a.music:
        inputs += ["-stream_loop", "-1", "-i", a.music]
        chains.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-20dB[music]")
        mixes.append("[music]")
        n += 1
    for i, fx in enumerate(json.load(open(a.sfx)) if a.sfx else []):
        inputs += ["-i", str(ROOT / fx["file"])]
        ms = int(fx["at"] * 1000)
        chains.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-20dB,adelay={ms}|{ms}[fx{i}]")
        mixes.append(f"[fx{i}]")
        n += 1
    graph = ";".join(chains) + f";{''.join(mixes)}amix=inputs={len(mixes)}:duration=first:normalize=0[pre]"
    # pass 1: measure
    p = subprocess.run(["ffmpeg", "-hide_banner", *inputs, "-filter_complex", graph + ";[pre]loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json[o]", "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(re.findall(r"\{[^{}]+\}", p.stderr)[-1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=20:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph + f";[pre]{ln}[o]", "-map", "0:v", "-map", "[o]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", a.out])


if __name__ == "__main__":
    main()
