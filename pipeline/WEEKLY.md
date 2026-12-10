# Weekly runs: long video + 2 Shorts (Friday), independent Short (Tuesday)

Scheduled tasks run these. Nothing is scheduled unless every gate below passes; then the owner's approval is asked
(step 6) as CLAUDE.md requires. If any gate fails, NOTHING from that run is scheduled and the owner is alerted (Turkish
SendUserMessage + PushNotification: what failed, which video, whether he must act). Follow CLAUDE.md in full; this
file sets the order of work. Messages to the owner are in Turkish, short, and lead with the outcome.

Usage budget: the owner's Claude plan is shared by two channels. Work lean: no exploratory research loops, one
render of the final cut (stills for checks before it), fact-check agents get only what they must check.

## 0. Setup (fresh container)
- `bash pipeline/setup.sh` (Shorts tools) and `bash pipeline/long/setup.sh` (Remotion; Friday run only).
  `export PYTHONPATH=$PWD/pipeline`.
- Keys come ONLY from the cloud environment's variables: `$ELEVEN_KEY` (or `$ELEVENLABS_API_KEY`); `$PIXABAY_KEY` is
  optional (without it, build every shot in code). Never write a key into any file, commit, log or message: the repo is
  public. If no ElevenLabs key is set: STOP and tell the owner it must be added under the environment's variables
  (claude.ai/code → environment → settings).
- The container is reclaimed when the session goes idle. Run every long step (render, re-encode) inside the turn, in
  the foreground or as a background task polled with `sleep 540` in foreground calls. Never end the turn mid-render.
- Guards: ONCE-PER-WEEK GUARD (CLAUDE.md "Run guards"); `list_posts` for channel `6b10b4f28541f09ecb26cd9c` to see
  which slots are already taken.

## 1. Topic
- Read `data/log.json` and `data/trends.md`. Alternate job/career and business/side hustle week to week. Prefer a
  surprising answer. Never repeat a topic. The independent Short (Tuesday) must not cover the week's long video.
- Look and structure must visibly differ from the last videos in the log (scene types, chart types, chapter order,
  hook type); keep the signature elements (noir, verdict stamp, Penny).

## 2. Research → `work/<slug>/` (long) or `videos/NNN-slug/` (independent Short)
- `claims.md`: every number with its source URL and year; every derived number (real hourly pay, payback, per-$100
  split) recomputed in Python and shown there. Sources per CLAUDE.md "Numbers" (BLS OEWS/OOH, Census, SBA, government
  data, established industry sources). Medians over averages for pay.
- Long video files: `split.json` → `python3 pipeline/long/split.py <slug>` (if the video has a per-$100 split);
  `episode.json` (scene list, see `remotion/src/types.ts` and `remotion/src/demo-episode.json`); `meta.json`
  {title ≤100 chars, description}. Description: chapters (first 0:00, ≥3, each ≥10 s), the key numbers, sources with
  URLs, "USA · USD · Estimates, not guarantees.", "AI voiceover", 3–5 hashtags. Never an advisor persona, never an
  income promise.
- Long video length: 8:00–12:00. Narration runs ~0.4 s per word: aim for 1,300–1,700 words. Structure: ~20 s hook
  with a surprising contrast, 4–6 chapters (twist every 60–90 s), `verdict` scene with Penny, one line inviting the
  next video (`teaser`). At most one number per spoken sentence; spoken numbers = on-screen numbers = description.
- Visuals: a visual change every 6–8 s. Scene types in `remotion/src/types.ts` (number, bars, line, waffle, bar,
  hourly, summary, three-store, three-bill, photo, verdict…). Add at least ONE new visual per long video (a new 3D
  model in `remotion/src/three/` or a new scene type) and commit it. `penny` on a scene adds a small reaction (≤2 per
  video, never over numbers). Render stills (`cd remotion && npx remotion still LongVideo out/x.png --props=... --frame=N`)
  of frame 0, every chapter start and every new scene; look at them before narrating.
- Use the yt-script skill (if listed) for ≥3 hook options, yt-package for title + thumbnail, yt-chapters for chapters.

## 3. Independent check (gate)
- Spawn a fresh general-purpose agent that has not seen the research and must not open claims.md. Give it the final
  narration, all on-screen text and source tags, and the description(s). It checks against primary sources and replies
  APPROVED or NOT APPROVED with fixes.
- Apply fixes and re-check with a NEW agent. At most 3 rounds (usage budget). Not approved after round 3: publish
  nothing, alert the owner. Record every round in claims.md.

## 4. Narration (gate)
- Long: `python3 pipeline/long/eleven.py credits <slug>` then `narrate <slug>` (voice Sarah, credit guard keeps
  ≥20,000 characters for the shared account; if short: alert the owner and stop).
- Gate: long narration 8:00–12:00. Outside: fix the script, re-check (step 3) if facts changed, narrate again.
- Independent Short: `python -m sk.tts_el videos/NNN-slug` as in CLAUDE.md PRODUCTION steps 4–9.

## 5. Render and checks (gates)
1. Long: `pipeline/long/render.sh <slug> long` (≈22 min per 10 min of video on 4 cores; music bed alternates:
   `MUSIC=brand/audio/music/wij_bed_2.mp3` on odd weeks). Thumbnail: `pipeline/long/render.sh <slug> thumb`.
2. Two Shorts cut from it: for each, write `work/<slug>-s1/short.json` (own hook, the long video's most striking
   self-contained moment, verdict, "Full breakdown on the channel."), then
   `python3 pipeline/long/cut_short.py <slug>-s1`, `python3 pipeline/long/eleven.py narrate <slug>-s1`,
   `pipeline/long/render.sh <slug>-s1 short`. Gate: 35–42 s, frame 0 shows the finished hook.
3. Re-encode anything over 95 MB (GitHub limit 100 MB):
   `ffmpeg -i long.mp4 -c:v libx264 -preset slow -tune animation -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart long_web.mp4`
4. Gate, speech: `python3 pipeline/long/stt_check.py <video> <episode.built.json> --engine eleven`, WER ≤ 8 % (each video).
5. Gate, visuals: contact sheet (`ffmpeg -i <video> -vf "fps=1/20,scale=384:216,tile=6x5" sheet.jpg`; Shorts
   `fps=1/3,scale=216:384,tile=6x3`), look at it: no broken, empty or overlapping scenes, numbers readable.
6. Gate, technical: 1920x1080 / 1080x1920, audio present, about -14 LUFS (`ffmpeg -af ebur128`).

## 6. Approval, then publish (only when every gate passed)
- Host first (below), then send the owner in Turkish: the long video and both Shorts (links / SendUserFile), thumbnail,
  titles, chapters, topic and verdict, sources, fact-check result, ElevenLabs characters used/left, planned times in
  ET and Turkey time; ask "Onaylıyor musun?" with a PushNotification. Schedule in Buffer only after he approves in this
  session; if he asks for changes, make them and ask again.
- Host: `python -m sk.publish <files>`; every line must say OK (public raw URL, 200).
- Buffer: organization `6b10adc856f21532041c22bb`, channel `6b10b4f28541f09ecb26cd9c` ONLY (never Sekine or
  Verified Markets/Follow The Hundred). Per video: `upload_asset` with the raw URL → asset id;
  `python3 pipeline/long/buffer_post.py long|short <slug> <asset_id> <YYYY-MM-DD>` prints the `create_post` args;
  `create_post`; confirm status scheduled, dueAt in the future vs `get_account` currentTime.
- Slots (CLAUDE.md WEEKLY PUBLISHING SCHEDULE): long Saturday 10:00 ET, Short 1 Sunday 18:00 ET, Short 2 Tuesday
  18:00 ET, independent Short Wednesday 18:00 ET. Taken or past → next free slot keeping 24 h spacing.
- Never use vidIQ upload/publish. Buffer cannot set a YouTube thumbnail: send the thumbnail to the owner to set in
  YouTube Studio after the video goes live.
- If Buffer cannot post the long video: send the owner the MP4 link, thumbnail, title, description and chapters for
  manual upload.

## 7. Records
- `python3 pipeline/long/log_video.py '{...}'` for every video (format, topic, verdict, look notes, sources, Buffer
  post id, video_url, "published_via": "buffer", status "scheduled (auto, all gates passed)"). Independent Short: as
  CLAUDE.md step 12.
- Commit `work/<slug>/` (no media; `out/` is ignored), `data/`, pipeline and Remotion additions. `git pull --rebase`,
  push `main`. Commit messages end with the session's attribution lines.

## 8. Report (Turkish, ≤80 words)
- Titles, Turkey times (ET +8 h in winter, +7 h in summer), the thumbnail file, reminder to set it in YouTube Studio,
  ElevenLabs characters used/left. On any failure: what failed, that nothing was published, whether he must act.
