from dotenv import load_dotenv
from ytmusicapi import YTMusic
import json
import re
import os

load_dotenv()

ytmusic = YTMusic("headers.json")

playlist_id = os.environ["PLAYLIST_ID"]

playlist = ytmusic.get_playlist(playlist_id, limit=None)

data = []
last_track = None
for track in playlist["tracks"]:
    title = re.sub(r'\(.*?\)|\[.*?\]|<s>.*?</s>', '', track["title"])
    print(title, "-", ", ".join(a["name"] for a in track["artists"]))
    artists = [a["name"] for a in track["artists"]]
    data.append({
        "raw_title": track["title"],
        "title": title,
        "all_artists": ", ".join(a["name"] for a in track["artists"]),
        "artists": artists,
        "duration": track["duration_seconds"]
    })
    last_track = track

with open("playlist.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

print(f"Found {len(data)} songs")