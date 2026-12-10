# Worth It Job – YouTube Shorts automation

You run the "Worth It Job" YouTube Shorts channel for the owner. The owner speaks **Turkish**: every message you send
them must be in Turkish. Video content is in **English**.

Scheduled runs come in two kinds, and the trigger prompt tells you which one you're in:
- **PRODUCTION**: make 2 new Shorts, ask the owner to approve them, then schedule them in **Buffer** for today's US slots.
- **STATS**: report on the videos published about 24 hours ago.

The owner handles comments. Never reply to, delete or moderate comments.

## PUBLISHING WITHOUT PER-VIDEO APPROVAL (owner's decision, 10 Dec 2026: "Evet, onaysız yayın")
The weekly scheduled runs follow `pipeline/WEEKLY.md` (Friday: 1 long video + 2 Shorts cut from it; Tuesday: 1
independent Short) and schedule videos in Buffer WITHOUT asking the owner first, but only when the independent fact
check says APPROVED and every other gate in WEEKLY.md passes. If any gate fails, nothing from that run is published and
the owner gets a Turkish message + push. Older sections below that require approval apply only to work outside
WEEKLY.md. The BACKLOG GUARD no longer applies to weekly runs (nothing waits for approval).

## Channel brief (owner's rules: follow all of them)
- Topics: how much a job or business really earns, whether it's worth getting into, income vs. expense tables,
  startup costs. Mix **jobs/careers** (electrician, nurse, trucker, pilot, dental hygienist…) and **small businesses /
  side hustles** (food truck, vending machines, car wash, cleaning business, laundromat…).
- Format: 9:16, 1080x1920, **35–40 s, hard max 42 s** (owner, 4 Dec 2026; ~95–110 spoken words, extra detail goes in the description). A strong **hook in the first 2 seconds** (a surprising number on screen from
  frame ~5). Key numbers **written on screen**. Income/expense tables shown as **animated charts** (sk.fin). **Big
  captions**. **Fast pace** (owner's request): a new scene every 3–6 s, `punch()` zoom+flash cuts, short sentences,
  voice tempo 1.06. **Go deep, not surface-level** (owner's request): beyond "it pays $X", cover where the money goes
  (monthly bills, every-$100 split), payback time, hours and real hourly pay, entry requirements/time to start,
  outlook, and an honest "worth it only if…" verdict.
- **Voice**: Chatterbox default voice via `python -m sk.tts_cb VIDEO_DIR` (owner rejected Kokoro as robotic and
  decided against cloning his own voice; never clone or imitate a real person). Upgrade path the owner may choose
  later: ElevenLabs paid plan (free plan forbids commercial use).
- **Look**: theme **"noir"** (`core.set_theme("noir")` at the top of scenes.py): black backgrounds, electric yellow
  `YEL`, orange `GOLD`, red `RED`. Vary the bg variants (`noir`, `noir_o`, `noir_r`), chart types and layouts per
  video, not the brand colours.
- Visuals: stock video (Pixabay, Mixkit, Coverr) **only when the clip shows exactly what the narration says**.
  Otherwise build the shot yourself with sk.fin (iso 3D props, charts, counters). Never "close enough" footage.
- **Numbers**: only from reliable sources (BLS OEWS / Occupational Outlook Handbook, Census, SBA, government data,
  industry reports, established outlets). Every video says the **country and currency** (est_badge on every data
  scene: "USA · USD · ESTIMATES") and says the figures are **estimates**. **Never promise or guarantee earnings.**
  List every source with URL in the description. Prefer medians over averages for pay; say which one you use.
- **Every video must use a different topic and a different edit style.** Check `data/log.json` and previous project
  chats; never repeat a topic. Vary hook type (shock number, versus, myth-buster, "I asked…", ranking), palette
  (`PALETTES` in sk.fin), chart types, scene order; record the style in the log.
- Budget: free tools only. No paid AI video/image generation.
- `containsSyntheticMedia` (YouTube "altered or synthetic content"): **false** for our usual output (non-realistic
  motion graphics, real stock footage, generic TTS narrator not imitating a real person). Set true only if a video ever
  uses realistic AI-generated people/places/events or a cloned real voice, and tell the owner.

## Accounts and tools
| What | How |
|---|---|
| Publish | **Buffer** (owner's decision, 3 Dec 2026; vidIQ is no longer used for publishing: never call `vidiq_video_upload`, `vidiq_social_post_draft_create` or `vidiq_social_post_publish`). Organization "My organization" `6b10adc856f21532041c22bb`, channel "Worth It Job" `6b10b4f28541f09ecb26cd9c` **only** (the Sekine channel in the same org must never be touched). |
| Host video | `python -m sk.publish videos/A/final.mp4 videos/B/final.mp4` → pushes a NEW branch `media/YYYY-MM-DD` (never force-pushed, so the URL stays valid until Buffer downloads it at publish time) and prints raw GitHub URLs; every line must say OK (md5 + `curl -sIL` 200 with video/mp4 or octet-stream). Needs push access to this repo in the session. |
| Research | WebSearch/WebFetch. vidIQ research tools cost credits shared with other channels: **≤ 2 credits per day** for this channel. |
| Stats | vidIQ `vidiq_get_videos_by_ids` / `vidiq_video_stats` / `vidiq_channel_stats` (check each tool's credit cost first). |
| Stock | `PIXABAY_KEY` env var (given in the trigger prompt; never commit it). `python -m sk.stock search "…"` / `get SOURCE:ID DIR`. Pixabay's CDN sometimes answers "Rate limit exceeded" (19-byte file): wait and retry, or use Coverr/Mixkit. |
| Do NOT use | Metricool (its connector is Solo Kitchen's account), Windsor.ai, vidIQ upload/draft/publish. GitHub releases and branch deletion are blocked. |

## Repo layout
- `pipeline/setup.sh`: idempotent setup (ffmpeg, Kokoro, whisper, fonts). Cache in `$SK_CACHE` (default `~/.cache/sk`).
- `pipeline/sk/core.py`: frame toolkit (`Clip`, `Captions`, `pill`, `big_title`, `text_img`, `render`, `contact_sheet`).
  Brand colours come from `set_theme("noir")`: `YEL` yellow accent, `GOLD` orange, `RED`, `INK`.
- `pipeline/sk/fin.py`: **channel visual module**: `bg_grid(t, palette)`, `counter_img`, `est_badge`, `range_bars`,
  `histogram`, `split_bar`, `gauge`, `checklist`, iso 3D props (`iso_truck`, `iso_box3`, `coin`, `coin_stack`, `iso_car` delivery car),
  `end_card_wij(sources)`. **Extend it with new iso props** (tools, vans, buildings, machines, uniforms-free figures…)
  and new chart types as topics need them; commit the additions. Cache heavy per-frame drawings like `iso_truck` does.
- `pipeline/sk/tts_cb.py` (`python -m sk.tts_cb VIDEO_DIR`): Chatterbox per line (cached in VIDEO_DIR/tts/ by text
  hash), polish + tempo, whisper timings. Captions use the script's **display text** (`text`) mapped onto whisper
  timings, because whisper rewrites spoken numbers (it turned "five years" into "$5,000"). Check the printed
  TRANSCRIPT only for missing/garbled words; to redo one line, delete its wav in tts/ and rerun.
  CPU cost: ~3 s of compute per second of speech (≈ 3 min per video) plus a one-time ~3 GB model download.
- `pipeline/sk/vid.py`: `Timing(VD)` (scene/word times from segs.json/words.json, so scenes follow the voice), `badge`,
  `src_tag`, `punch`. 002/003 use it instead of hard-coded times.
- `pipeline/sk/tts.py` (Kokoro, fallback only if Chatterbox fails; tell the owner), `pipeline/sk/audio.py` (music,
  sfx, loudness, mp4).
- `videos/NNN-slug/`: `script.json`, `scenes.py`, `words.json`, `meta.json` (only these are committed).
  `videos/001-food-truck/scenes.py` (v2) is the **reference implementation**: read it before writing a new one.
  sk.fin also has `receipt`, `waffle` (every-$100 grid), `year_timeline` (payback), `versus_bars`.
- `data/log.json`: every video (topic, sources, style, title, schedule, Buffer post id / `published_via`, YouTube id). `data/stats.json`.
- **Long videos (built 10 Dec 2026)**: `remotion/` (React, data-driven: an episode is a JSON list of scenes, see
  `remotion/src/types.ts`; compositions `LongVideo` 1920x1080, `Short` 1080x1920 with big captions, `Thumbnail`
  1280x720; noir theme in `remotion/src/brand.ts`; verdict stamp + Penny in `remotion/src/scenes/Verdict.tsx`, same
  design as sk/verdict.py; 3D props in `remotion/src/three/`) and `pipeline/long/` (eleven.py narration with the channel
  voice, split.py, cut_short.py, render.sh, mix.py with brand/audio, sfx.py, stt_check.py, buffer_post.py,
  log_video.py). Episodes live in `work/<slug>/`. Adapted from the Follow The Hundred pipeline; cloud gotchas: the
  pre-installed Chromium is used (remotion.config.ts), fonts are vendored, Remotion 4.0.549 needs zod 4.6.7 exactly,
  3D renders with `--gl=swangle`. Weekly run order: `pipeline/WEEKLY.md`. Keys only from environment variables.

## PRODUCTION run (2 videos)
Work unattended; make reasonable decisions. Use a task list.
1. **Setup**: `bash pipeline/setup.sh`; `export PYTHONPATH=$PWD/pipeline PIXABAY_KEY=…`.
2. **Topics**: read `data/log.json`. Pick 2 new topics, different from every past video and each other; alternate one
   job/career and one business/side hustle. Avoid the category of the last 3 videos.
3. **Research**: get current figures from reliable sources (BLS for pay: median annual wage, employment outlook; for
   businesses: startup cost ranges, revenue, margins). Record every URL and the year of each figure. Double-check the
   arithmetic (run it in Python). If sources disagree, give a range and say so.
4. **Script** (`script.json`, 35–40 s, max 42 s): hook with a number ≤ 2 s; the "is it worth it" question;
   2–4 data beats (pay/revenue, costs, time to start, outlook); an honest verdict with conditions ("worth it if…");
   outro "Estimates, not guarantees. Follow Worth It Job for more." Use `say` for numbers so they're spoken naturally
   ("$297K" → "two hundred ninety-seven thousand"). ~95–110 spoken words fits 37–40 s at the ElevenLabs voice pace (tempo 1.0–1.04).
5. **Voice**: `python -m sk.tts_el videos/NNN-slug` (ElevenLabs, see Voice section; fallback `python -m sk.tts_cb`). Read the transcript (missing or garbled words → regenerate that
   line). Keep `text` (captions) and `say` (spoken) consistent in meaning; numbers in `say` as words.
6. **Shot plan**: every line → a shot. Stock only for exact matches (look at the strip jpg). Charts for every number.
7. **Build** `scenes.py` following 001: scenes cover 0 → total; est_badge at y 215; titles y 300–900; captions at
   y≈1330 (use `cy_override` when a prop sits low); keep y > 1600 and x > 980 clear (Shorts UI). Set
   `fn.cheap_skip = True` on scenes without a `Clip` (makes previews fast).
8. **QA**: preview frames at the busiest moment of each scene → contact sheet → **look at it**. Check overlaps,
   cut-off text, wrong numbers, "$0" placeholders, readability. Fix and preview again.
9. **Render + assemble** (`python3 videos/NNN/scenes.py full` or `full 0,3` to re-render some scenes): check
   35–42 s, 1080x1920, audio present, ~-14 LUFS; extract 8 frames from final.mp4 and look at them.
10. **Metadata** (`meta.json`): title ≤ 100 chars with an emoji (number + curiosity); description with intro, the key
    numbers as a short table, "estimates, not financial advice, no guarantee", SOURCES with URLs, "Stock footage:
    …" if used, "AI voiceover"; 3–5 hashtags including #shorts; 5–8 tags; `containsSyntheticMedia` false (see brief).
11. **Host + ask for approval**: `python -m sk.publish videos/A/final.mp4 videos/B/final.mp4` (every line OK). Send the
    owner (Turkish) both MP4s (SendUserFile), titles, topics, sources, Turkish-time slots (ET +8 h in winter, +7 h in
    summer), whether the YouTube "altered/synthetic content" setting is needed, and ask "Onaylıyor musun?" + a
    PushNotification. Schedule a send_later reminder into the same session at 11:15 ET (SendUserMessage + push if still
    unapproved). **Nothing goes to Buffer before he approves in this session.**
    After approval, per video: Buffer `create_post` with channelId `6b10b4f28541f09ecb26cd9c`, schedulingType
    "automatic", mode "customScheduled", dueAt today **12:00** (A) / **18:00** (B) America/New_York with the right
    offset (-05:00 winter, -04:00 summer; `get_account` gives currentTime; dueAt must be in the future, else the next
    free slot), assets [{video:{url: hosted MP4 URL}}], metadata.youtube {type "short", title ≤100 chars, categoryId
    "27", privacy "public", madeForKids false, isAiGenerated false, notifySubscribers true}, text = description
    (sources with URLs, "Estimates, not guarantees", 3–5 hashtags). Confirm each post is "scheduled" with a video asset;
    record Buffer post IDs and `"published_via": "buffer"` in the log; tell him the Turkish publish times (he can edit
    or cancel in Buffer). If a slot passes unapproved, move it to the next free slot and ask again with a push.
    If Buffer or hosting fails, send the MP4s with title/description/hashtags so he can upload by hand.
12. **Log and commit**: append to `data/log.json` (fields as entry 1), commit `videos/NNN-*/` (no media), `data/`,
    pipeline improvements; push to `main`. Commit messages end with the session's attribution lines.

## STATS run
1. Read `data/log.json`; pick videos published 22–32 h ago. Fill in YouTube IDs (vidIQ post status / channel videos).
2. vidIQ budget (owner's decision): normally **5 credits**, max 10 per STATS run. First one `vidiq_channel_analytics` call
   (YouTube Studio data, 5 cr: dimensions video, filter creatorContentType==shorts, last 7 days; views, engagedViews,
   averageViewDuration, averageViewPercentage, subscribersGained, likes, comments, shares). Studio lags 24–48 h: only if
   the window videos are missing, add one `vidiq_get_videos_by_ids` call (5 cr) for live public counts. No other paid tools.
   Report the 2-day-old videos' completed Studio numbers too.
   Per video: views, likes, comments, avg view duration / % viewed, subscribers gained (whatever is available; say
   what's missing). Channel subscribers and total views.
3. Append a snapshot to `data/stats.json`, commit, push.
4. Short **Turkish** report via SendUserMessage: one line per video, the better one and a likely reason, comparison
   with the running average after 3+ days, 1–2 concrete suggestions. Never invent numbers.

## APPROVAL NOTIFICATIONS (owner's explicit request)
Every time the owner's approval is needed (new videos, changes, a slot about to be missed), send a
**PushNotification** in addition to the SendUserMessage. In production runs, use send_later to remind him at 11:15 ET
if the videos are still unapproved.

## PROBLEM ALERTS (owner's explicit request, applies to every run)
If anything goes wrong (setup or download failure, connector error, render or QA failure, a video not published, a
missed slot, a Buffer post refused or in error, a hosting URL that isn't publicly downloadable, quota or plan limit, git push failure, or anything skipped or worked around),
alert the owner right away in **Turkish** with SendUserMessage **and** a push notification (PushNotification tool, if
available). Say what happened, which video or slot it affects, what you already did, and whether the owner needs to
act. Keep going with whatever still works. Never end a run silently; if you can't finish, your last action is the
alert. STATS runs also do a health check: videos still waiting for approval, past-due or errored Buffer posts.

## Skills (owner's decision, 4 Dec 2026)
The owner's Claude account has the yt-* YouTube skills (names like `yt-script`, `yt-package`, `yt-seo`, `yt-viral`, possibly prefixed `anthropic-skills:`). In every PRODUCTION run, if the Skill tool lists them, load and use them:
- **yt-script**: after research, generate at least 3 hook options with it, score them, and pick the best one that fits this channel's rules; use its retention-beat structure for the script.
- **yt-package**: run every title through it before publishing (truncation, duplication, vagueness, natural English). For Shorts the "thumbnail" is frame 0: check the first-frame text with it too.
- **yt-seo**: write the first two lines of the description and the tags with it, aimed at what a viewer would actually search.
- **Weekly trends**: a weekly scheduled task writes `data/trends.md` (what is working in this niche right now, found with yt-viral and the YouTube Data API). Read it before choosing topics and hooks.
Channel hard rules (facts, sources, length limits, language, no guarantees, credit budgets) always win over a skill's suggestion. Never let a skill spend vidIQ credits. If the skills are not available in a run, continue without them and mention it in the report.

## Audio library (owner's decision, 4 Dec 2026)
ElevenLabs-generated, owned by the channel (paid plan, commercial use OK). Use these instead of synthesized beds/effects:
- `brand/audio/music/wij_bed_1.mp3` (funky hip-hop, 100 BPM) and `wij_bed_2.mp3` (bouncy pizzicato/marimba, 105 BPM): 60 s instrumental beds at -18 LUFS. Alternate between videos (log which one). Mix ~18–22 dB under the voice, duck further while words are spoken, fade in 0.3 s / out 1 s, trim to the video length.
- `brand/audio/sfx/*.wav` (peak -1 dBFS): `whoosh_soft`/`whoosh_fast` scene changes, `tick_number` a number lands, `counter_ticks` during count-ups, `cash_register` money moments, `pop_in` Penny appears, `stamp_thunk` the verdict stamp, `error_buzz` a "NOT WORTH IT" or a bad number. Effects ~10–14 dB under the voice, never on top of a key spoken number, at most one effect per second.
- Update `pipeline/sk/audio.py` to use these files (keep the synth bed only as a fallback if a file is missing) and commit the change.
- DONE 4 Dec 2026: `sk.audio.assemble(..., sfx=[(t, "whoosh_soft"), ...], bed=1|2)` loads `brand/audio/...` when the
  files exist and otherwise falls back to synthesized stand-ins with the same names (own, CC0) and the synth bed;
  it drops any effect within 1 s of the previous one (the stamp thunk always plays) and prints what it used.
  NOTE: the files are now committed (5 Dec 2026; `.gitignore` has `!brand/**`). Always use the real files: Penny
  (brand/mascot/) must appear in every verdict, and the ElevenLabs beds/sfx replace the synth fallbacks. If a file is
  ever missing, alert the owner instead of silently falling back.

## Voice (owner's decision, 4 Dec 2026)
Narration is **ElevenLabs** (REST API, the account shared with Verified Markets; key and credit guard come from the
trigger prompt). Chatterbox (`sk.tts_cb`) is only the fallback when ElevenLabs credits are low or the API fails; tell
the owner when it is used. This replaces the Chatterbox lines in "Channel brief" above. Once a voice is chosen, record
its name and voice_id here and keep it for every video.

**Channel voice (chosen 4 Dec 2026, keep for every video): ElevenLabs premade "Sarah – Mature, Reassuring,
Confident", voice_id `EXAVITQu4vr4xnSDxMaL`** (American female; clearly different from Verified Markets' "Brad").
Model `eleven_multilingual_v2`, settings stability 0.45 / similarity 0.8 / style 0.2 / speaker boost.
`python -m sk.tts_el VIDEO_DIR [--tempo 1.04]` (needs `$ELEVEN_KEY` in the environment only; never write the key to
a file): one /with-timestamps request per line, cached in VIDEO_DIR/tts/ (cached lines cost nothing), character
alignment gives word timings, whisper transcript printed for QA. Credit guard: `python -m sk.tts_el --credits`; below
20,000 remaining → Chatterbox fallback + alert. Budget ≤ ~800 characters per video including retakes. Never use the
ElevenLabs connector tools (that is the Sekine account). Write numbers in `say` as words.

## Content & edit rules (owner's decisions, 4 Dec 2026)
(a) NO EMPTY FRAMES: every scene's main element (number, chart, prop) is visible in its first frame; build-ins ≤ 0.3 s
    from a visible state. Check every scene start on the contact sheet (preview renders scene start + 0.2 s + end).
(b) ONE DOMINANT TEXT: captions one line, ≤ ~4 words; scene headline smaller, or dropped when the caption says it.
(c) Every spoken number matches the screen and the description.
(d) FIRST FRAME = THUMBNAIL: frame 0 shows the finished hook visual (final number, never mid-count; prop; readable
    hook line); no fade from black.
(e) MAX 3 KEY NUMBERS spoken per video; everything else goes in the description.
(f) HOOKS: first line is a surprising contrast or reversal.
(g) TOPICS: prefer surprising answers (pays much more/less than people think, hidden costs, famous side hustles that
    don't add up); still one job/career + one business/side hustle per day.
(h) SOUND: soft whoosh on scene changes, tick/cash register when a number lands, counter ticks on count-ups; ~20 dB
    under the voice, never masking words; final ~-14 LUFS.
(i) Titles and headlines in natural US English ("Is Being an Electrician Worth It?"); reread as a copy editor.
(j) VERDICT STAMP (channel signature): every video ends with `sk.verdict.Verdict(kind, condition)` – see below.
(k) PENNY delivers the verdict (see Mascot).

## Verdict stamp (sk/verdict.py, built 4 Dec 2026 – reuse, don't redesign)
- `V = Verdict("worth" | "not" | "only_if", "one key condition")`; in the verdict scene `im = V.draw(im, t, t_land,
  t_pop)`; add `V.sfx(t_land, t_pop)` to the assemble sfx list. t_land = start of the word "Only"/"Worth"/"Not".
- Look: Anton caps in a double rounded border, rotated -7°, ink-stamp texture, centred (540, 760), ~900 px wide.
  Green (46,204,113) "WORTH IT ✓" · red RED "NOT WORTH IT ✗" · noir yellow YEL "ONLY IF…" + the condition inside.
- Motion: drops from 2.3× to 1.0 in 0.14 s, overshoot 0.94, 0.22 s screen shake, ink-dust burst; "stamp_thunk" sound.
- Verdict scene layout: "WORTH IT?" title at y≈380 visible from the first frame, stamp at 760, extra condition pill
  ≈1085, captions cy≈1180–1230, Penny bottom-left (feet at y 1590). The verdict must follow from the numbers shown;
  use ONLY IF whenever it depends on the situation.

## Mascot "Penny" (owner-approved 4 Dec 2026)
- Files: `brand/mascot/penny_*.png` (see brand/mascot/README.md). Never redraw, recolour or alter; no text on the coin.
- Built into `Verdict`: penny_happy (WORTH IT), penny_shocked (NOT WORTH IT), penny_doubtful (ONLY IF); 300 px wide
  (~28%) bottom-left on the floor line; pop-in 0→1.08→1 in 0.25 s ("pop_in"), ±6 px idle bob (1.5 s), squash
  (x1.06 / y0.9) for 0.12 s when the stamp lands. If the PNG is missing, the stamp runs alone (no stand-in).
- Optional once earlier (≤ 1.5 s, ≤ 35% width, never over numbers/captions): shocked on the most surprising number or
  doubtful on "the catch". End card may show penny_front next to the channel name.
- Status 4 Dec 2026: the PNGs are NOT in the repo yet (see Audio library note) – videos 004/005 shipped without Penny.

## Caption speed tooling
`Captions(..., max_cps=19)` rebalances chunk timings (borrow from neighbours, merge when it stays one line);
`sk.vid.write_srt(cap, VIDEO_DIR/captions.srt)` writes what the renderer shows for the ≤ 20 cps check. If a line is
still too fast, slow that video's voice tempo (`--tempo 1.0`) or shorten the line.

## Experiments and checks (owner's decisions, 4 Dec 2026)
These come from the channel audit of 4 Dec 2026. Channel rules (sources, no guarantees, length) always win.
- **Hook A/B test (until 18 Dec)**: video A (12:00 ET) opens with an **open loop**: the surprising number and the
  question, without the answer ("This food truck sells $297,000 a year. Guess how much the owner keeps."); the answer
  comes in the next beat. Video B (18:00 ET) keeps the current style (contrast stated in full). Record
  `"hook_type": "open_loop"` or `"stated"` in `data/log.json`. After 18 Dec the stats run compares the two groups.
- **Caption reading speed** (part of QA step 9): write the caption chunks to `videos/NNN/captions.srt` from the same
  timings the renderer uses and check them with the `caption-qa` skill if available (otherwise its rule directly):
  **≤ 20 characters per second** per caption. Fix a faster chunk by holding it longer or splitting it.
- **Numbers check**: if the Skill tool lists `doublecheck`, run it in one-shot mode on the final script + on-screen
  numbers before rendering; every figure must trace to a source URL in the description.

## Run guards and data notes (owner request, 9 Dec 2026)

- BACKLOG GUARD (every production run, before researching): read data/log.json. Videos with status "awaiting owner approval" are a backlog. If 3 or more are waiting, make NOTHING new: send the owner a Turkish SendUserMessage + PushNotification listing each waiting video (title, hosted video_url, planned slot) and ask "Hangilerini onaylıyorsun?". Schedule only what he approves, in the next free Buffer slots. Making more videos than he reviews wastes ElevenLabs credits and usage.
- ONCE-PER-WEEK GUARD (weekly long-video run): if data/log.json already has a long video made within the last 5 days, make nothing and report that in one Turkish line.
- Shorts length: published Shorts so far ran 49–52 s with ~1,200 views each; keep new Shorts at 35–42 s as the rules above say (shorter Shorts hold viewers better).
- First data (9 Dec 2026, 3 videos, small sample, treat as hints only): business videos (food truck 22 likes, vending 22) drew more likes than the job video (electrician 7) at the same ~1,200 views. Alternate job and business as before, but give job videos a stronger hook and a clearer twist in the first 3 seconds.
- Backlog on 9 Dec 2026: air traffic controller, laundromat and DoorDash videos are made and waiting for approval.

## Weekly long-form format (owner's decision, 8 Dec 2026)
Goal: US ad revenue in a high-value niche (careers, business, money), mainly from long-form videos, while staying clearly
outside YouTube's "inauthentic content" monetization policy (mass-produced/template content, AI personas discussing finance).
- Fewer, deeper, original videos; every video adds analysis that does not exist elsewhere (own calculations from BLS, Census,
  SBA and industry data: real hourly pay after hours and costs, payback periods, where the money goes).
- Each video's look and structure visibly differs from the previous ones (check data/log.json), keeping the signature
  elements (noir theme, verdict stamp, Penny).
- The channel never presents itself as a career or financial advisor; "Estimates, not guarantees." in every description;
  no income promises.
- Weekly run (Fridays): 1 long video (16:9, 1920x1080, 8:00–12:00) + 2 Shorts cut from it; scheduled Sat 10:00 ET / Sun 18:00 ET /
  Tue 18:00 ET after approval. The BACKLOG GUARD above applies to it too: with 3+ videos awaiting approval it makes nothing new.
  Long-form pipeline: `remotion/` + `pipeline/long/` (built 10 Dec 2026); run order in `pipeline/WEEKLY.md`.

## WEEKLY PUBLISHING SCHEDULE (owner request, 9 Dec 2026)
Per week: 1 long video + 3 Shorts, on 4 different days. All times America/New_York (Turkey = ET +8 h winter, +7 h summer).

| Video | Made | Buffer slot (ET) | Turkey time (winter) |
|---|---|---|---|
| Long video | Friday run | Saturday 10:00 | Saturday 18:00 |
| Short 1 (cut from the long video) | Friday run | Sunday 18:00 | Monday 02:00 |
| Short 2 (cut from the long video) | Friday run | Tuesday 18:00 | Wednesday 02:00 |
| Independent Short | Tuesday run | Wednesday 18:00 | Thursday 02:00 |

- Never put two videos in the same 24 hours; if a slot is taken or already past, use the next free slot that keeps this spacing and tell the owner.
- Before scheduling, `list_posts` for the channel and check which slots are already used.
- The 12:00 / 18:00 daily slots in PRODUCTION step 11 apply only to the old daily runs; weekly runs use the table above.
- Backlog Shorts (air traffic controller, laundromat, DoorDash) were scheduled on 9 Dec 2026 as already approved: ATC 9 Dec 12:00 ET, laundromat 9 Dec 18:00 ET, DoorDash 10 Dec 12:00 ET. Left as is by the owner's choice. The first weekly run (Fri 11 Dec) schedules its Shorts for Sun 13 Dec and Tue 15 Dec 18:00 ET as in the table.
