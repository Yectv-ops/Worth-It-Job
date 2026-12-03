"""Host finished videos for Buffer and print permanent public raw URLs, verifying md5 and the HTTP headers.
  python -m sk.publish PATH1.mp4 [PATH2.mp4 ...]
Buffer downloads the video when the post goes out (hours later), so every batch goes to its OWN branch
`media/YYYY-MM-DD[-N]` that is never force-pushed or reused: the raw URL stays valid after later runs.
(The old rolling `media/latest` branch was force-pushed each run, which would break a queued Buffer post.)
Branch deletion and releases are not permitted from Claude sessions; pushing a new branch is.
Requires push access to the repo from this session; on failure it exits non-zero and prints FAIL lines."""
import hashlib, os, shutil, subprocess, sys, tempfile, time
REPO = "Yectv-ops/Worth-It-Job"
ATTR = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")

def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()

def _branch_exists(br):
    r = subprocess.run(["git", "ls-remote", "--heads", f"https://github.com/{REPO}", br], capture_output=True, text=True)
    return bool(r.stdout.strip())

def headers_ok(url):
    """200 + video/mp4 or application/octet-stream after redirects, no expiring signature in the URL."""
    h = subprocess.run(["curl", "-sIL", "--max-time", "60", url], capture_output=True, text=True).stdout.lower()
    blocks = [b for b in h.split("\r\n\r\n") if b.strip()]
    last = blocks[-1] if blocks else ""
    ok = last.startswith("http/") and " 200" in last.splitlines()[0] and (
        "content-type: video/mp4" in last or "content-type: application/octet-stream" in last)
    return ok and "signature=" not in url.lower() and "expires=" not in url.lower()

def main(paths):
    base = "media/" + time.strftime("%Y-%m-%d"); br = base; n = 2
    while _branch_exists(br): br = f"{base}-{n}"; n += 1
    d = tempfile.mkdtemp()
    run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True, text=True)
    run("git", "init", "-q"); run("git", "checkout", "-q", "-b", "tmp")
    names = []
    for p in paths:
        nm = os.path.basename(os.path.dirname(os.path.abspath(p))) + ".mp4"   # e.g. 002-electrician.mp4
        shutil.copy(p, f"{d}/{nm}"); names.append(nm)
    run("git", "add", "."); run("git", "-c", "user.name=Worth It Job Bot", "-c", "user.email=noreply@anthropic.com",
                                "commit", "-q", "-m", "Media batch " + time.strftime("%Y-%m-%d") + ATTR)
    run("git", "remote", "add", "origin", f"https://github.com/{REPO}")
    try:
        run("git", "push", "-q", "origin", f"tmp:refs/heads/{br}")
    except subprocess.CalledProcessError as e:
        print("FAIL push", br, (e.stderr or "")[-400:]); shutil.rmtree(d, ignore_errors=True); sys.exit(2)
    time.sleep(3); bad = 0
    for p, nm in zip(paths, names):
        url = f"https://raw.githubusercontent.com/{REPO}/{br}/{nm}"
        out = f"{d}/check_{nm}"
        for _ in range(5):
            subprocess.run(["curl", "-sL", "--max-time", "300", "-o", out, url])
            if os.path.exists(out) and md5(out) == md5(p): break
            time.sleep(5)
        ok = os.path.exists(out) and md5(out) == md5(p) and headers_ok(url)
        bad += not ok
        print(("OK " if ok else "FAIL ") + url)
    shutil.rmtree(d, ignore_errors=True)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
