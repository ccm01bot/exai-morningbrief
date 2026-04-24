# Morningbrief — Automated AI News Pipeline

Fully automated daily AI news video pipeline. Researches AI news, generates cinematic video via NotebookLM, uploads to Slack + YouTube with SEO optimization, and creates 10 YouTube Shorts per day.

## What It Does

Every day at your scheduled time:

1. **Research** — Claude Code searches for all AI news from the last 48 hours
2. **Brief** — Writes a comprehensive news brief with source URLs
3. **Main Video** — Creates a NotebookLM notebook, generates cinematic animated newscast
4. **Thumbnail** — Generates thumbnail (OpenAI DALL-E → Gemini → Pillow fallback)
5. **Branding** — Adds EXAI watermark over NotebookLM logo
6. **Slack** — Posts MP4 to Slack group chat
7. **YouTube** — Uploads with SEO title (Gemini), clean description, 30 tags, A/B testing
8. **Shorts** — 10 YouTube Shorts per day (5x clip mashups + 5x NotebookLM animated)

## Architecture

- **Main pipeline**: `scripts/morningbrief_daily.sh` (launchd cron)
- **Shorts scheduler**: `scripts/shorts_scheduler.py` (daemon, 10 uploads/day)
- **NotebookLM automation**: Chrome DevTools Protocol (CDP) via websocket
- **Video editing**: Remotion + Hyperframes + ffmpeg + Pillow
- **APIs**: YouTube Data API, Gemini, OpenAI, Slack

## Requirements

- macOS (launchd scheduler)
- Chrome for Testing (NotebookLM automation)
- Node.js (Remotion, Hyperframes)
- Python 3.14+ with: websocket-client, Pillow, google-api-python-client, google-auth-oauthlib
- ffmpeg, yt-dlp
- API keys: Gemini, OpenAI (optional), Slack webhook + user token
- YouTube OAuth token (~/.youtube-exai/token.json)
- NotebookLM logged in via Chrome profile (~/.notebooklm/chrome_profile)

## Setup

1. Clone this repo
2. Install dependencies: `pip install websocket-client Pillow google-api-python-client google-auth-oauthlib`
3. Set up YouTube OAuth: `python3 scripts/youtube_setup.py`
4. Configure API keys in `scripts/morningbrief_daily.sh`
5. Install launchd jobs: `launchctl load launchd/com.exventure.morningbrief.plist`
6. Start shorts scheduler: `launchctl load launchd/com.exventure.shorts-scheduler.plist`

## Built by ExVenture AI Research Team
