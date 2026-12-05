# LAST MAP STANDING — V22.0 SAUL BASS PAPER-CUT ATLAS ENGINE ($0/month • 5+ Years Infinite Autopilot)

## 1) Quick GitHub Setup (Windows — No `git` Required)
1. Create a new **Public** GitHub repository named: `last-map-standing-v22`
2. Unzip `LastMapStanding-V22-SAUL-BASS-ENGINE.zip` on your PC.
3. Click **Add file -> Upload files** on GitHub and drag-and-drop all files and folders (`*.py`, `channel_config.json`, `published_history.json`, `requirements.txt`, `maps/`, `fonts/`).
4. **IMPORTANT (GitHub Web UI hides `.github` folders on drag-and-drop!):**
   - `.github/workflows/social_autopilot.yml` runs **History Unsealed Archives** (TikTok endless ~4–5h random historical figure dossiers) and **Last Map Standing** (Facebook Reels 65s+).
   - `.github/workflows/longform_autopilot.yml` runs **Last Map Standing** YouTube Long-Form (zero YouTube Shorts).

## 2) Add GitHub Secrets (`Settings -> Secrets and variables -> Actions`)
- `YOUTUBE_CLIENT_ID` — From Google Cloud Console (set OAuth Publishing Status to **In Production** so your refresh token NEVER expires!)
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN` — Generated for your `@LastMapStanding` YouTube channel
- `GROQ_API_KEY` — Free Groq key (optional: engine still runs 100% offline with built-in documentary scriptwriter!)
- `GEMINI_API_KEY` — Free Gemini backup key (optional)
- `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID` — Optional live upload alerts

## 3) Automatic Publishing Schedule ($0/month)
- **TikTok (`History Unsealed Archives`):** 5 staggered UTC triggers/day (~4–5h random spacing, endless, zero static miniature).
- **Facebook Reels (`Last Map Standing`):** 65s+ vertical map simulations via `social_autopilot.yml`.
- **YouTube (`Last Map Standing`):** Daily 10–14 minute Long-Form Documentary (zero YouTube Shorts).
- **Auto-commits `published_history.json`** after every upload so GitHub Actions stays active indefinitely.

## 4) YouTube Long-Form = FACTS ABOUT DOGS (Dog Breed 101)

The daily long-form workflow now publishes **dog** videos by default, copying the
proven `@FactsaboutCatsVideos` formulas 1:1 (`{Breed} 101 - Watch This Before Getting One`,
`Must Watch BEFORE Getting a {Breed}`, `{Breed} Vs {Breed}`). See **DOG_CHANNEL_PIVOT.md**
for the full Arabic guide, launch calendar (40 videos), and brand kit in `brand/dog/`.

- `python3 run_daily_v22.py --mode doglongform --breed-id labrador_retriever --dry-run --demo-fast`
- Rollback to Forgotten Cities: `--topic cities` (or workflow input `topic=cities`).
- TikTok/Facebook map pipelines are untouched.
