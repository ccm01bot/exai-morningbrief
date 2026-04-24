#!/usr/bin/env python3
"""
Create a viral YouTube Short by:
1. Gemini picks today's top stories
2. Download viral AI demo clips from YouTube/social
3. ffmpeg stitches clips + transitions
4. Hyperframes adds branding, text overlays, subscribe CTA
5. Upload to YouTube
"""

import sys
sys.path.insert(0, '/Users/franzccm/Library/Python/3.14/lib/python3.14/site-packages')

import os, json, subprocess, datetime, time, shutil, glob, urllib.request

TODAY = datetime.date.today()
DATE_SHORT = TODAY.strftime("%Y-%m-%d")
WORK_DIR = f"/tmp/morningbrief/viral_short_{DATE_SHORT}"
HF_DIR = "/Users/franzccm/projects/ex-venture-platform/morningbrief-edit"
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
BRIEF = None

# Find brief
for f in sorted(glob.glob("/tmp/morningbrief/brief_*.md"), reverse=True):
    BRIEF = f
    break

os.makedirs(WORK_DIR, exist_ok=True)

print(f"[{time.strftime('%H:%M:%S')}] === Viral AI Short Creator ===\n")

# ═══ Step 1: Get stories + find viral video URLs ═══
print("Step 1: Getting stories and video URLs from Gemini...")

brief_text = ""
if BRIEF:
    with open(BRIEF) as f:
        brief_text = f.read()[:2000]

try:
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}",
        data=json.dumps({
            "contents": [{"parts": [{"text": f"""I need 4 viral AI demo/news videos from YouTube that were uploaded in the last 7 days. Search for the most viewed/trending AI demos, tool showcases, and news recaps.

Focus on: ChatGPT demos, Claude demos, Gemini demos, AI tool showcases, AI news recaps, viral AI moments.

For each video provide:
1. The YouTube URL
2. A 5-word description of what's shown
3. Start timestamp (seconds) for the best 8-second clip

Also write for each clip:
- overlay: punchy text overlay (max 6 words, ALL CAPS)
- subtitle: 2-line subtitle that explains what's happening (max 15 words, sentence case)

Based on this brief for context:
{brief_text[:1000]}

Return JSON:
{{
  "clips": [
    {{"url": "youtube_url", "desc": "short description", "start": 10, "overlay": "BOLD TEXT OVERLAY", "subtitle": "Subtitle explaining the clip"}},
    ...
  ],
  "hook": "Attention-grabbing first line under 8 words",
  "title": "Viral YouTube Short title with emoji under 50 chars"
}}"""}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }).encode(),
        headers={"Content-Type": "application/json"}
    )
    resp = urllib.request.urlopen(req, timeout=30)
    data = json.loads(json.loads(resp.read())['candidates'][0]['content']['parts'][0]['text'])
    print(f"  ✓ {len(data['clips'])} clips found")
    print(f"  Hook: {data['hook']}")
    print(f"  Title: {data['title']}")
except Exception as e:
    print(f"  ✗ Gemini failed: {str(e)[:80]}")
    # Fallback
    data = {
        "clips": [
            {"url": "https://www.youtube.com/watch?v=iUQjxiJAJoE", "desc": "AI news weekly recap", "start": 15, "overlay": "AI JUST CHANGED FOREVER"},
            {"url": "https://www.youtube.com/watch?v=iUQjxiJAJoE", "desc": "GPT-5 demo showcase", "start": 60, "overlay": "GPT-5 IS INSANE"},
            {"url": "https://www.youtube.com/watch?v=iUQjxiJAJoE", "desc": "Claude design tool", "start": 120, "overlay": "CLAUDE BUILDS WEBSITES"},
            {"url": "https://www.youtube.com/watch?v=iUQjxiJAJoE", "desc": "Gemini workspace AI", "start": 180, "overlay": "GOOGLE WENT ALL IN"},
        ],
        "hook": "AI just broke the internet AGAIN",
        "title": "🤯 AI Just Broke The Internet AGAIN!"
    }

# ═══ Step 2: Download clips via yt-dlp search (real videos, not Gemini URLs) ═══
print("\nStep 2: Downloading clips from YouTube...")

searches = [
    "AI news today 2026 demo",
    "ChatGPT new update demo",
    "Claude AI demo",
    "Gemini AI new feature",
    "AI tool goes viral",
]

clip_files = []
for i, query in enumerate(searches):
    if len(clip_files) >= 4:
        break

    out_full = f"{WORK_DIR}/full_{i}.mp4"
    out_file = f"{WORK_DIR}/clip_{i}.mp4"
    overlay = data['clips'][i]['overlay'] if i < len(data.get('clips', [])) else query.upper()[:25]
    print(f"  Searching: {query}...")

    try:
        subprocess.run([
            "yt-dlp", "--no-warnings", "-q",
            "-f", "best[height<=720]",
            "--max-downloads", "1",
            "-o", out_full,
            f"ytsearch1:{query}"
        ], capture_output=True, text=True, timeout=120)

        if os.path.exists(out_full) and os.path.getsize(out_full) > 10000:
            subprocess.run([
                "ffmpeg", "-y", "-ss", "15", "-i", out_full,
                "-t", "8", "-c:v", "libx264", "-c:a", "aac",
                out_file
            ], capture_output=True, text=True)

            try:
                os.unlink(out_full)
            except:
                pass

            if os.path.exists(out_file) and os.path.getsize(out_file) > 5000:
                clip_files.append({"file": out_file, "overlay": overlay})
                print(f"  ✓ {os.path.getsize(out_file)/1024:.0f} KB")
            else:
                print(f"  ✗ Trim failed")
        else:
            print(f"  ✗ Download failed")
    except Exception as e:
        print(f"  ✗ {str(e)[:60]}")

if len(clip_files) < 2:
    print("Not enough clips. Aborting.")
    sys.exit(1)

# ═══ Step 3: Process each clip to 9:16 ═══
print("\nStep 3: Processing clips to 9:16...")

processed = []
for i, clip in enumerate(clip_files):
    out = f"{WORK_DIR}/processed_{i}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-i", clip['file'],
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-c:v", "libx264", "-c:a", "aac", "-ac", "2", "-ar", "44100",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-t", "10",
        out
    ], capture_output=True, text=True)
    if os.path.exists(out):
        processed.append({"file": out, "overlay": clip['overlay']})
        print(f"  ✓ Clip {i+1}: {os.path.getsize(out)/1024:.0f} KB")

# ═══ Step 4: Stitch clips together ═══
print("\nStep 4: Stitching clips...")

concat_file = f"{WORK_DIR}/concat.txt"
with open(concat_file, "w") as f:
    for p in processed:
        f.write(f"file '{p['file']}'\n")

stitched = f"{WORK_DIR}/stitched.mp4"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file,
    "-c:v", "libx264", "-c:a", "aac",
    "-pix_fmt", "yuv420p",
    stitched
], capture_output=True, text=True)

if not os.path.exists(stitched):
    print("  ✗ Stitching failed")
    sys.exit(1)

dur_check = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", stitched], capture_output=True, text=True)
total_dur = float(json.loads(dur_check.stdout)["format"]["duration"])
print(f"  ✓ Stitched: {total_dur:.0f}s, {os.path.getsize(stitched)/1024/1024:.1f} MB")

# ═══ Step 5: Hyperframes overlay ═══
print("\nStep 5: Adding Hyperframes overlays...")

shutil.copy2(stitched, os.path.join(HF_DIR, "short_input.mp4"))

# Build overlay HTML
overlay_divs = ""
for i, p in enumerate(processed):
    start = i * 10
    overlay_divs += f'''
    <div class="clip overlay" data-start="{start+1}" data-duration="6" data-track-index="{i+4}"
         style="position:absolute;bottom:300px;left:40px;right:40px;background:rgba(0,20,60,0.85);
                border-left:4px solid #00aaff;border-radius:0 12px 12px 0;padding:20px 30px">
      <span style="color:#fff;font-size:40px;font-weight:bold;text-shadow:0 2px 8px rgba(0,0,0,0.8)">{p["overlay"]}</span>
    </div>'''

html = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:Arial,sans-serif}}
#bg-video{{position:absolute;width:1080px;height:1920px;object-fit:cover}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{int(total_dur)}" data-width="1080" data-height="1920">
<video id="bg-video" data-start="0" data-duration="{int(total_dur)}" data-track-index="0" src="short_input.mp4" autoplay muted></video>

<div class="clip" data-start="0" data-duration="{int(total_dur)}" data-track-index="1"
     style="position:absolute;bottom:0;left:0;right:0;height:400px;background:linear-gradient(to top,rgba(0,0,0,0.8),transparent)"></div>

<div class="clip" data-start="0" data-duration="{int(total_dur)}" data-track-index="2"
     style="position:absolute;top:0;left:0;right:0;padding:50px 30px 60px;background:linear-gradient(to bottom,rgba(0,0,0,0.8),transparent);display:flex;justify-content:space-between;align-items:center">
  <span style="color:#00aaff;font-size:28px;font-weight:bold;letter-spacing:3px">EXAI GLOBAL</span>
  <span style="background:#cc0000;color:#fff;padding:6px 16px;border-radius:6px;font-size:18px;font-weight:bold">AI NEWS</span>
</div>

<div id="hook" class="clip" data-start="0" data-duration="4" data-track-index="3"
     style="position:absolute;top:40%;left:50%;transform:translate(-50%,-50%);text-align:center;width:900px">
  <div style="width:60px;height:5px;background:#00aaff;margin:0 auto 20px;border-radius:3px"></div>
  <span style="color:#fff;font-size:60px;font-weight:bold;text-shadow:0 4px 20px rgba(0,0,0,0.9)">{data["hook"]}</span>
  <div style="width:60px;height:5px;background:#00aaff;margin:20px auto 0;border-radius:3px"></div>
</div>

{overlay_divs}

<div class="clip" data-start="{int(total_dur)-8}" data-duration="8" data-track-index="10"
     style="position:absolute;bottom:200px;left:50%;transform:translateX(-50%);text-align:center">
  <div style="background:#cc0000;color:#fff;padding:14px 50px;border-radius:8px;font-size:28px;font-weight:bold;display:inline-block">SUBSCRIBE</div>
  <div style="color:rgba(255,255,255,0.5);font-size:18px;margin-top:10px">Daily AI News</div>
</div>

<div class="clip" data-start="0" data-duration="{int(total_dur)}" data-track-index="11"
     style="position:absolute;bottom:0;left:0;height:4px;background:#00aaff;width:0" id="bar"></div>
</div>

<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
tl.from("#hook",{{scale:0.5,opacity:0,duration:0.6,ease:"back.out(1.7)"}},0.2);
tl.to("#hook",{{opacity:0,scale:1.1,duration:0.3}},3.5);
document.querySelectorAll(".overlay").forEach((el,i)=>{{
  tl.from(el,{{x:-1100,duration:0.4,ease:"power3.out"}},i*10+1);
  tl.to(el,{{x:1100,duration:0.3}},i*10+6);
}});
tl.to("#bar",{{width:"1080px",duration:{int(total_dur)},ease:"none"}},0);
window.__timelines["main"]=tl;
</script></body></html>'''

with open(os.path.join(HF_DIR, "index.html"), "w") as f:
    f.write(html)

final = f"{WORK_DIR}/viral_short_final.mp4"
result = subprocess.run(
    ["npx", "hyperframes", "render", "--output", final],
    capture_output=True, text=True, cwd=HF_DIR, timeout=180
)

if os.path.exists(final) and os.path.getsize(final) > 10000:
    print(f"  ✓ Rendered: {os.path.getsize(final)/1024/1024:.1f} MB")
else:
    print(f"  ✗ Hyperframes failed, using stitched video")
    shutil.copy2(stitched, final)

# ═══ Step 6: Upload to YouTube ═══
print("\nStep 6: Uploading to YouTube...")

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

with open(os.path.expanduser("~/.youtube-exai/token.json")) as f:
    t = json.load(f)
creds = Credentials(token=t['token'], refresh_token=t['refresh_token'],
    token_uri=t['token_uri'], client_id=t['client_id'],
    client_secret=t['client_secret'], scopes=t.get('scopes', []))
if creds.expired:
    creds.refresh(Request())

yt = build('youtube', 'v3', credentials=creds)
title = data.get('title', f'🤯 AI News Recap {TODAY.strftime("%b %d")}')[:100]

# Get latest longform video link
longform_link = ""
yt_files = sorted(glob.glob("/tmp/morningbrief/youtube_*.txt"), reverse=True)
if yt_files:
    with open(yt_files[0]) as f:
        longform_link = f.read().strip()

body = {
    'snippet': {
        'title': f'{title} #Shorts',
        'description': f'AI News {TODAY.strftime("%B %d, %Y")} #Shorts #AI #AINews #EXAI\n\n🎬 Watch the full AI news report: {longform_link}\n\n🔔 Subscribe for daily AI updates!',
        'tags': ['AI', 'AI news', 'shorts', 'EXAI', 'viral', 'tech news'],
        'categoryId': '28',
    },
    'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False}
}
media = MediaFileUpload(final, mimetype='video/mp4', resumable=True)
request = yt.videos().insert(part='snippet,status', body=body, media_body=media)
response = None
while response is None:
    status, response = request.next_chunk()

print(f"  ✓ https://youtu.be/{response['id']}")
print(f"\n=== Done ===")
