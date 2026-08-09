# Shorts Factory — autonomous, $0-to-start YouTube Shorts pipeline

Runs on a schedule via **GitHub Actions**, not your laptop. Set the secrets once,
push, and it runs daily forever (or until a free-tier limit changes).

## How each step works and why it's free

| Step | Tool | Why this one |
|---|---|---|
| Script/hook writing | Google Gemini API (free tier) | Generous free daily quota, good enough for short scripts |
| Visual concept | Gemini again | Picks search keywords for stock footage |
| Footage | Pexels + Pixabay video APIs | Free, no watermark, commercial use allowed |
| Voiceover | `edge-tts` (Python lib) | Uses Microsoft Edge's TTS engine, no API key, no cap |
| Music | Pixabay Audio (pre-downloaded once into `assets/music/`) | Free royalty-free tracks, licensed for YouTube |
| Assembly | `ffmpeg` | Free, runs in the GitHub Actions container |
| Upload | YouTube Data API v3 | Free, **but capped at ~6 uploads/day by default quota (1600 units per upload / 10,000 daily units)** |

**To get 10/day**: request a free quota increase in Google Cloud Console →
YouTube Data API → Quotas. Takes a form + a few days for approval, no cost.
Until then, set `VIDEOS_PER_DAY=5` or `6` in the workflow env.

## The "3-4 agents + judge" pattern

For the two *creative* steps (script, visual concept) the pipeline fires
3 parallel Gemini calls with different temperature/persona prompts, then a
4th "judge" call picks the strongest one against a rubric (hook strength,
retention, clarity). This is where your API call budget actually gets spent —
3-4x the calls per video. On Gemini's free tier this is fine at 5-10
videos/day; if you ever add a paid key, this is the step that will cost the most.

Voice and music aren't generative-creative in the same way (deterministic
tools, not writers), so instead of "competing agents" they use a **scored
candidate pool**: e.g. 3 voice style variants synthesized, one auto-picked by
matching duration/pace to the script's beat count.

## One-time setup (you do this once, then never touch it again)

1. **Fork/push this folder to a GitHub repo** (private is fine).
2. Get free API keys:
   - Gemini: https://aistudio.google.com/app/apikey
   - Pexels: https://www.pexels.com/api/
   - Pixabay: https://pixabay.com/api/docs/
3. **YouTube upload auth** (the only fiddly one-time step):
   - Create a project in Google Cloud Console, enable "YouTube Data API v3".
   - Create OAuth Client (Desktop app type), download `client_secret.json`.
   - Run `python youtube_uploader.py --authorize` **once, locally on your laptop**
     to generate `token.json` (opens a browser for consent).
   - Copy the contents of `token.json` and `client_secret.json` into GitHub
     repo secrets (see below). This refresh token is what lets uploads happen
     with zero human interaction forever after.
4. Add these as **GitHub repo secrets** (Settings → Secrets and variables → Actions):
   - `GEMINI_API_KEY`
   - `PEXELS_API_KEY`
   - `PIXABAY_API_KEY`
   - `YT_CLIENT_SECRET` (paste full contents of client_secret.json)
   - `YT_TOKEN` (paste full contents of token.json)
5. Download ~15-20 royalty-free tracks from Pixabay Audio once, drop into
   `assets/music/`, commit them. (One-time, keeps the pipeline from needing
   a music-generation API, which has no free option worth using.)
6. Push. The workflow in `.github/workflows/daily.yml` runs on a cron schedule
   automatically — nothing left to run manually, ever.

## Local test run (optional, before trusting the cron)

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=... PEXELS_API_KEY=... PIXABAY_API_KEY=...
python orchestrator.py --count 1 --no-upload   # generates 1 video, skips upload
```

## Honest limits to know about

- Free Gemini tier has a requests-per-day cap — comfortable for 5-10
  videos/day at 4 calls/video, but if you raise `VIDEOS_PER_DAY` a lot, you'll
  hit it and the run just logs a skip for that day.
- Stock footage ≠ true AI-generated video. It's genuinely how most faceless
  shorts channels operate, but if you specifically want text-to-video generation
  later, that's a paid step (Runway/Pika/Luma) — swap it into `agents/visual_agent.py`.
- GitHub Actions free minutes: 2,000/month on private repos. Video assembly
  for 5-10 shorts/day comfortably fits; watch it if you go much higher.
