from dotenv import load_dotenv
from bs4 import BeautifulSoup
import lyricsgenius
import requests
import json
import time
import os
import re

load_dotenv()

def search_genius(query: str, title: str, artists: list, verbose=False):
    """Searches Genius for a song and returns the lyrics if found."""
    url = f"https://api.genius.com/search"
    
    headers = {
        "Authorization": f"Bearer {os.getenv('GENIUS_ACCESS_TOKEN')}"
    }
    
    params = {
        "q": query
    }
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code != 200:
        return {
            "success": False,
            "message": f"Error request returned response code: {response.status_code}"
        }
    
    data = response.json()
    if not data["response"]["hits"]:
        return {
            "success": False,
            "message": "No search results found."
        }
    
    possible_titles = title.split(" - ")
    possible_titles.append(title)

    artist_test_passed = False
    title_test_passed = False
    api_path = None
    for hit in data["response"]["hits"]:
        artist_names = hit["result"]["artist_names"]
        for possible_artist in artists:
            if possible_artist in artist_names:
                artist_test_passed = True
                break
        
        song_name = hit["result"]["title"]
        for possible_title in possible_titles:
            if possible_title in song_name:
                title_test_passed = True
                break

        if verbose:
            print(f"Lyric state {hit["result"]["lyrics_state"]} for {hit['result']['title']} by {hit['result']['artist_names']}")
            print("Artist test passed:", artist_test_passed)
            print("Title test passed:", title_test_passed)
            
        if artist_test_passed and title_test_passed:
            api_path = hit["result"]["path"]
            break

    if not api_path:
        return {
            "success": False,
            "message": "No possible songs among search results found."
        }
    
    response = requests.get(f"https://genius.com/{api_path}")
    soup = BeautifulSoup(response.text, "html.parser")
    lyrics = ""
    for container in soup.find_all("div", {"data-lyrics-container": "true"}):
        for child in container.children:
            # Only include bare NavigableString or <br>, skip tags like <div>, <button>, etc.
            if getattr(child, 'name', None) is None:  # NavigableString
                text = child.strip()
                if text:
                    lyrics += text
            elif child.name == "br":
                lyrics += "\n"

    if "This song is an instrumental" in soup.text:
        return {
            "success": False,
            "message": "Song is instrumental."
        }
        
    with open("test.html", "w", encoding="utf-8") as f:
        f.write(soup.prettify())
    if lyrics == "":
        return {
            "success": False,
            "message": "Lyrics not found on webpage."
        }
    else:
        lyrics = re.sub(r"\[.*?\]\n?", "", lyrics).replace("「", "").replace("」", "")
        return_data = {
            "success": True,
            "lyrics": lyrics
        }
        return return_data
    
def search_lrclib(artist, title):
    url = "https://lrclib.net/api/get"
    params = {
        "artist_name": artist,
        "track_name": title
    }
    
    # LRCLIB appreciates a descriptive User-Agent header!
    headers = {
        "User-Agent": "PlaylistVocabularyAnalyzer/1.0"
    }
    
    response = requests.get(url, params=params, headers=headers)
    if response.status_code == 200:
        data = response.json()
        return data.get("plainLyrics")
    return None

def get_id_from_url(url):
    html = requests.get(url).text

    depth = 1
    start_index = html.index("const rawData = JSON.parse(") + len("const rawData = JSON.parse(") + 1
    end_index = 0
    for i in range(start_index, len(html)):
        if html[i] == "(":
            depth += 1
        elif html[i] == ")":
            depth -= 1
        if html[i] == ")" and depth == 0:
            break

    raw = html[start_index:i-1]
    json_str = bytes(raw, "utf-8").decode("unicode_escape")

    # unescape the string
    data = json.loads(json_str)

    return data["song_id"]

def make_safe_filename(title, replacement=""):
    # 1. Replace invalid characters: < > : " / \ | ? * and control chars
    invalid_chars = r'[<>:"/\\|?*\x00-\x1f]'
    safe_name = re.sub(invalid_chars, replacement, title)
    safe_name = safe_name.strip(". ")
    safe_name = safe_name[:255]
    
    return safe_name if safe_name else "untitled"

playlist_data = []
with open("playlist.json", "r", encoding="utf-8") as f:
    playlist_data = json.load(f)

instrumental_data = []
cover_data = []
with open("exclusion_data.json", "r", encoding="utf-8") as f:
    instrumental_data = json.load(f)["instrumental_songs"]

overided_songs = []
with open("override_data.json", "r", encoding="utf-8") as f:
    overided_songs = json.load(f)

not_found_songs = set()

num_found = 0
num_new_found = 0
for song_data in playlist_data:
    song_artist_string = f"{song_data['title']} by {song_data['all_artists']}"
    song_artist_string_raw = f"{song_data['raw_title']} by {song_data['all_artists']}"
    if os.path.exists(f"lyrics/{song_artist_string_raw}.txt") or os.path.exists(f"lyrics/{song_artist_string_raw}.txt") or os.path.exists(f"lyrics/{make_safe_filename(song_artist_string_raw)}.txt"):
        num_found += 1
        continue

    if song_artist_string in instrumental_data or song_artist_string_raw in instrumental_data or song_artist_string in cover_data:
        num_found += 1
        continue

    if " - " in song_data["title"]:
        possible_titles = song_data["title"].split(" - ")
    else:
        possible_titles = [song_data["title"]]

    for possible_title in possible_titles: 
        possible_title_with_artist = f"{possible_title} by {song_data['all_artists']}"
        # Originally I used Genius, but it does not have around 1/3rd of my songs.
        # I do, however, keep it here as perhaps someone else will find this code of use.
        # Keep in mind you need to have a Genius API key defined in an .env file to make use of this.
        # results = search_genius(song_artist_string, song_data["title"], song_data["artists"])

        # if results["success"] == True:
        #     with open(f"lyrics/{make_safe_filename(possible_title_with_artist)}.txt", "w", encoding="utf-8") as f:
        #         f.write(results["lyrics"])
        #     num_found += 1
        #     num_new_found += 1
        #     print(f"Lyrics found for {possible_title_with_artist}")
        #     break
        # else:
        #     print(f"Lyrics not found for {possible_title_with_artist}")
        #     print(f"Reason: {results['message']}")
        #     not_found_songs.add(song_artist_string)

        lyrics = search_lrclib(song_data["all_artists"], possible_title)
        if lyrics:
            with open(f"lyrics/{make_safe_filename(possible_title_with_artist)}.txt", "w", encoding="utf-8") as f:
                f.write(lyrics)
            num_found += 1
            num_new_found += 1
            print(f"Lyrics found for {possible_title_with_artist}")
            break
        else:
            print(f"Lyrics not found for {possible_title_with_artist}")
            not_found_songs.add(song_artist_string)

        time.sleep(2.5)

print(f"Identified {num_found} out of {len(playlist_data)}. {num_new_found} more than last run.")

print(f"{json.dumps(not_found_songs, indent=4, ensure_ascii=False)}")
with open("not_found_songs.txt", "w", encoding="utf-8") as f:
    for song in not_found_songs:
        f.write(f"{song}\n")
