"""Final assembly: concat scene files + voice + music bed (ducked) + sound effects, loudnorm -14 LUFS.
  from sk.audio import assemble
  assemble(vdir, n_scenes, total, sfx=[(t, "whoosh_soft"), (t, "tick_number"), ...], bed=1, seed=7)
  (legacy: pops=[t...], whooshes=[t...] still work for videos 001-003)
Music: brand/audio/music/wij_bed_{1,2}.mp3 (ElevenLabs, owned by the channel) when present, else the synth bed.
SFX: brand/audio/sfx/<name>.wav when present, else a synthesized stand-in with the same name (sfx_synth()).
Effects sit ~12-16 dB under the voice, at most one per second (later ones inside 1 s are dropped)."""
import numpy as np, soundfile as sf, subprocess, os
from scipy.signal import butter, lfilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
BRAND = ROOT + "/brand/audio"
PROGS = [[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]],
         [[62,65,69,72],[58,62,65,69],[60,64,67,70],[57,60,64,67]],
         [[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,67]],
         [[64,67,71,74],[60,64,67,71],[62,65,69,72],[59,62,66,69]]]

# ---------------- synthesized effects (CC0, own) ----------------
def sfx_synth(name, sr=24000, seed=3):
    rng = np.random.default_rng(seed)
    t = lambda d: np.arange(int(d * sr)) / sr
    def bp(x, lo, hi, o=2):
        b, a = butter(o, [lo / (sr / 2), hi / (sr / 2)], 'band'); return lfilter(b, a, x)
    if name in ("whoosh_soft", "whoosh_fast"):
        d = 0.32 if name == "whoosh_soft" else 0.22; x = t(d)
        n = rng.standard_normal(len(x)); env = np.sin(np.pi * x / d) ** 2
        lo = bp(n, 300, 1500); hi = bp(n, 1500, 6000)
        mix = lo * (1 - x / d) + hi * (x / d)
        return mix * env * (0.6 if name == "whoosh_soft" else 0.8)
    if name == "tick_number":
        x = t(0.06); return (np.sin(2 * np.pi * 2400 * x) * 0.6 + bp(rng.standard_normal(len(x)), 2000, 8000) * 0.5) * np.exp(-x * 90)
    if name == "counter_ticks":
        out = np.zeros(int(0.8 * sr)); tk = sfx_synth("tick_number", sr) * 0.6
        for i in range(10):
            j = int(i * 0.08 * sr); out[j:j + len(tk)] += tk[:len(out) - j] * (1 - i * 0.05)
        return out
    if name == "cash_register":
        x = t(0.5)
        ring = sum(np.sin(2 * np.pi * f * x) * g for f, g in ((2093, 0.5), (2637, 0.35), (3136, 0.25))) * np.exp(-x * 9)
        clack = bp(rng.standard_normal(len(x)), 800, 5000) * np.exp(-x * 60)
        d = int(0.07 * sr); ring = np.concatenate([np.zeros(d), ring[:-d]])
        return ring * 0.5 + clack * 0.6
    if name == "pop_in":
        x = t(0.12); return np.sin(2 * np.pi * (500 + 2500 * x) * x) * np.exp(-x * 35) * 0.8
    if name == "stamp_thunk":
        x = t(0.45)
        body = np.sin(2 * np.pi * (95 * np.exp(-x * 4)) * x) * np.exp(-x * 11)
        hit = bp(rng.standard_normal(len(x)), 150, 2500) * np.exp(-x * 45)
        return body * 1.0 + hit * 0.5
    if name == "error_buzz":
        x = t(0.35); return np.sign(np.sin(2 * np.pi * 140 * x)) * 0.25 * np.exp(-x * 4) * (x < 0.33)
    raise KeyError(name)

def load_sfx(name, sr):
    p = f"{BRAND}/sfx/{name}.wav"
    if os.path.exists(p):
        a, s = sf.read(p)
        if a.ndim > 1: a = a.mean(1)
        if s != sr:
            from scipy.signal import resample_poly; a = resample_poly(a, sr, s)
        return a
    s = sfx_synth(name, sr); return s / (np.max(np.abs(s)) + 1e-9) * 0.89   # peak -1 dBFS like the library

def synth_bed(N, sr, total, seed):
    bpm = [88, 92, 96, 100][seed % 4]; beat = 60 / bpm; chords = PROGS[seed % len(PROGS)]
    mus = np.zeros(N)
    def note(m, t, d, g):
        f = 440 * 2 ** ((m - 69) / 12); n = int(d * sr); x = np.arange(n) / sr
        s = (np.sin(2*np.pi*f*x) + 0.3*np.sin(4*np.pi*f*x) + 0.1*np.sin(6*np.pi*f*x)) * np.exp(-x*3.2) * (1 - np.exp(-x*200))
        i = int(t * sr); j = min(N, i + n)
        if i < N: mus[i:j] += s[:j - i] * g
    t = 0; k = 0; pat = [0, 2, 1, 3, 2, 1, 3, 2]
    while t < total:
        ch = chords[(k // 8) % 4]
        if k % 4 == 0: note(ch[0] - 12, t, 1.6, 0.35)
        note(ch[pat[k % 8]] + (12 if k % 2 else 0), t, 0.9, 0.18)
        t += beat / 2; k += 1
    for i in range(int(total / beat)):
        x = np.arange(int(0.15 * sr)) / sr; kk = np.sin(2*np.pi*(55 + 90*np.exp(-x*30))*x) * np.exp(-x*22)
        j = int(i * beat * sr); e = min(N, j + len(kk)); mus[j:e] += kk[:e - j] * 0.25
    return mus / (np.max(np.abs(mus)) + 1e-9)

def load_bed(N, sr, total, bed, seed):
    p = f"{BRAND}/music/wij_bed_{bed}.mp3"
    if bed and os.path.exists(p):
        tmp = f"/tmp/wij_bed_{bed}_{sr}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(sr), tmp], check=True)
        a, _ = sf.read(tmp); a = np.pad(a, (0, max(0, N - len(a))))[:N]
        return a / (np.max(np.abs(a)) + 1e-9) * 0.5, "brand"
    return synth_bed(N, sr, total, seed), "synth"

def mix(vdir, total, pops=(), whooshes=(), seed=7, sfx=(), bed=0):
    v, sr = sf.read(f"{vdir}/voice.wav"); N = int(total * sr)
    v = np.pad(v, (0, max(0, N - len(v))))[:N]; mixd = v.copy()
    events = list(sfx) + [(t, "pop_legacy") for t in pops] + [(t - 0.1, "whoosh_legacy") for t in whooshes]
    events.sort(); last = -9; used = []
    gains = {"whoosh_soft": 0.16, "whoosh_fast": 0.16, "tick_number": 0.16, "counter_ticks": 0.12, "cash_register": 0.2,
             "pop_in": 0.2, "stamp_thunk": 0.5, "error_buzz": 0.16}
    for t, name in events:
        if t - last < 1.0 and name != "stamp_thunk": continue   # at most one effect per second (the stamp always wins)
        last = t; used.append((round(t, 2), name))
        if name == "pop_legacy":
            tt = np.arange(int(0.12 * sr)) / sr; sig = np.sin(2 * np.pi * (900 - 5000 * tt) * tt) * np.exp(-tt * 40); g = 0.18
        elif name == "whoosh_legacy":
            sig = sfx_synth("whoosh_soft", sr, seed); g = 0.12
        else:
            sig = load_sfx(name, sr); g = gains.get(name, 0.15)
        i = int(max(0, t) * sr); j = min(N, i + len(sig))
        if i < N: mixd[i:j] += sig[:j - i] * g
    mus, kind = load_bed(N, sr, total, bed, seed)
    env = np.convolve(np.abs(v), np.ones(2400) / 2400, 'same'); duck = np.where(env > 0.01, 0.07, 0.13)
    duck = np.convolve(duck, np.ones(4800) / 4800, 'same')
    ts = np.arange(N) / sr; fade = np.clip(np.minimum(ts / 0.3, (total - ts) / 1.0), 0, 1)
    mixd += mus * duck * fade
    mixd = mixd / np.max(np.abs(mixd)) * 0.89
    sf.write(f"{vdir}/mix.wav", mixd, sr)
    print("music:", kind, "| sfx used:", used)

def assemble(vdir, n_scenes, total, pops=(), whooshes=(), seed=7, out_name="final.mp4", sfx=(), bed=0):
    mix(vdir, total, pops, whooshes, seed, sfx, bed)
    with open(f"{vdir}/list.txt", "w") as f:
        for i in range(n_scenes): f.write(f"file 'scenes/s{i}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{vdir}/list.txt", "-c", "copy", f"{vdir}/vid.mp4"], check=True)
    tmp = f"{vdir}/out.tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{vdir}/vid.mp4", "-i", f"{vdir}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, f"{vdir}/{out_name}")
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "compact", f"{vdir}/{out_name}"],
                       capture_output=True, text=True).stdout
    print(d)
