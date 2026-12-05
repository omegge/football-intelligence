#!/usr/bin/env python3
"""
Upload one video to the Computed Science YouTube channel.
 
Credentials come from environment variables (never from the repo):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
 
Safety defaults:
  * privacy is always "private" unless --privacy is given explicitly
    (the API itself would default to PUBLIC if no value were sent)
  * the upload is refused if the token belongs to any channel other than
    Computed Science, so nothing can land on Sinemastika by mistake
  * --dry-run prints the exact request without uploading
 
Examples:
  python3 upload_youtube.py --file out/apophis.mp4 --meta out/apophis.json --dry-run
  python3 upload_youtube.py --file out/apophis.mp4 --title "What if Apophis hit Earth?" \
      --description-file out/apophis_desc.txt --tags asteroid,Apophis \
      --thumbnail out/apophis_thumb.jpg --synthetic yes
 
--meta takes a JSON file with any of: title, description, tags (list),
category_id, language, audio_language, privacy, publish_at, synthetic (bool),
made_for_kids (bool), thumbnail. Command-line flags override the JSON.
"""
import argparse
import json
import os
import random
import sys
import time
 
EXPECTED_CHANNEL_ID = "UCn35zbzr_Bne-UIOHeDVbeQ"  # Computed Science
DEFAULT_TAGS = [
    "what if", "science explained", "space", "physics", "NASA data",
    "simulation", "astronomy", "computed science", "data visualization", "earth science",
]
SCIENCE_AND_TECH = "28"
RETRIABLE_STATUS = {500, 502, 503, 504}
MAX_RETRIES = 8
 
 
def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Upload a video to Computed Science (private by default).")
    p.add_argument("--file", required=True, help="video file (.mp4)")
    p.add_argument("--meta", help="JSON metadata file")
    p.add_argument("--title")
    p.add_argument("--description")
    p.add_argument("--description-file")
    p.add_argument("--tags", help="comma-separated, added to the channel default tags")
    p.add_argument("--no-default-tags", action="store_true")
    p.add_argument("--category-id")
    p.add_argument("--language", help="title/description language, e.g. en")
    p.add_argument("--audio-language", help="spoken language, e.g. en")
    p.add_argument("--privacy", choices=["private", "unlisted", "public"])
    p.add_argument("--publish-at", help="ISO 8601 UTC time, e.g. 2026-12-12T19:00:00Z (needs private)")
    p.add_argument("--synthetic", choices=["yes", "no"],
                   help="realistic altered/synthetic content disclosure (AI label)")
    p.add_argument("--made-for-kids", choices=["yes", "no"])
    p.add_argument("--thumbnail")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args(argv)
 
 
def build_request(a):
    meta = {}
    if a.meta:
        with open(a.meta, encoding="utf-8") as f:
            meta = json.load(f)
 
    def pick(flag, key, default=None):
        return flag if flag is not None else meta.get(key, default)
 
    title = pick(a.title, "title")
    if not title:
        sys.exit("A title is required (--title or \"title\" in --meta).")
    if len(title) > 100:
        sys.exit(f"Title is {len(title)} characters; YouTube allows 100.")
 
    description = a.description
    if a.description_file:
        with open(a.description_file, encoding="utf-8") as f:
            description = f.read()
    description = pick(description, "description", "")
    if len(description.encode("utf-8")) > 5000:
        sys.exit("Description is over YouTube's 5000-byte limit.")
    if "<" in title + description or ">" in title + description:
        sys.exit("Title/description may not contain < or > characters.")
 
    tags = [] if a.no_default_tags else list(DEFAULT_TAGS)
    extra = a.tags.split(",") if a.tags else meta.get("tags", [])
    for t in extra:
        t = t.strip()
        if t and t.lower() not in {x.lower() for x in tags}:
            tags.append(t)
    if sum(len(t) + (2 if " " in t else 0) for t in tags) + len(tags) - 1 > 500:
        sys.exit("Tags exceed YouTube's 500-character total.")
 
    privacy = pick(a.privacy, "privacy", "private")
    publish_at = pick(a.publish_at, "publish_at")
    if publish_at and privacy != "private":
        sys.exit("--publish-at only works with privacy 'private'.")
 
    synthetic = a.synthetic == "yes" if a.synthetic else meta.get("synthetic")
    if synthetic is None:
        sys.exit("Decide the AI label: --synthetic yes (realistic AI scenes) or --synthetic no.")
    kids = a.made_for_kids == "yes" if a.made_for_kids else meta.get("made_for_kids", False)
 
    status = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": bool(kids),
        "containsSyntheticMedia": bool(synthetic),
    }
    if publish_at:
        status["publishAt"] = publish_at
 
    lang = pick(a.language, "language", "en")
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": pick(a.category_id, "category_id", SCIENCE_AND_TECH),
            "defaultLanguage": lang,
            "defaultAudioLanguage": pick(a.audio_language, "audio_language", lang),
        },
        "status": status,
    }
    thumbnail = pick(a.thumbnail, "thumbnail")
    return body, thumbnail
 
 
def credentials():
    from google.oauth2.credentials import Credentials
 
    missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing environment variables: " + ", ".join(missing))
    return Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
    )
 
 
def resumable_upload(request):
    from googleapiclient.errors import HttpError
 
    response, retry = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                print(f"  uploaded {int(status.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status not in RETRIABLE_STATUS:
                raise
            retry += 1
            if retry > MAX_RETRIES:
                raise
            wait = random.uniform(0, 2 ** retry)
            print(f"  server error {e.resp.status}, retry {retry} in {wait:.1f}s")
            time.sleep(wait)
        except (ConnectionError, TimeoutError, OSError) as e:
            retry += 1
            if retry > MAX_RETRIES:
                raise
            wait = random.uniform(0, 2 ** retry)
            print(f"  network error ({e}), retry {retry} in {wait:.1f}s")
            time.sleep(wait)
    return response
 
 
def main(argv=None):
    a = parse_args(argv)
    if not os.path.isfile(a.file):
        sys.exit(f"Video file not found: {a.file}")
    body, thumbnail = build_request(a)
    if thumbnail and not os.path.isfile(thumbnail):
        sys.exit(f"Thumbnail not found: {thumbnail}")
    if thumbnail and os.path.getsize(thumbnail) > 2 * 1024 * 1024:
        sys.exit("Thumbnail is over YouTube's 2 MB limit.")
 
    print(json.dumps(body, indent=2, ensure_ascii=False))
    print(f"file: {a.file} ({os.path.getsize(a.file) / 1e6:.1f} MB)   thumbnail: {thumbnail or '-'}")
    if a.dry_run:
        print("Dry run: nothing uploaded.")
        return
 
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
 
    yt = build("youtube", "v3", credentials=credentials(), cache_discovery=False)
    mine = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not mine or mine[0]["id"] != EXPECTED_CHANNEL_ID:
        got = mine[0]["snippet"]["title"] if mine else "no channel"
        sys.exit(f"Token belongs to '{got}', not Computed Science. Upload refused.")
 
    media = MediaFileUpload(a.file, mimetype="video/*", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    print("Uploading...")
    video = resumable_upload(req)
    vid = video["id"]
    print(f"Done: https://youtu.be/{vid}  (privacy: {video['status']['privacyStatus']})")
 
    if thumbnail:
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumbnail)).execute()
            print("Thumbnail set.")
        except Exception as e:  # custom thumbnails need a phone-verified channel
            print(f"Thumbnail not set ({e}). Verify the channel at youtube.com/verify, then set it in Studio.")
 
    print(f"Studio: https://studio.youtube.com/video/{vid}/edit")
 
 
if __name__ == "__main__":
    main()
