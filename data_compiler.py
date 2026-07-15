import numpy as np
import math
import json
import os

CLEAR = "\033[2J\033[1;1H"
print("Loading data...")
# Stores frequency data for all words
word_frequency = {}
# Stores frequency data for all songs
song_word_frequency = []

for file in os.listdir("word_frequency"):
    with open("word_frequency/" + file, "r", encoding="utf-8") as f:
        data = json.load(f)

    for word_data in data:
        word = word_data["lemma"]
        if word in word_frequency:
            word_frequency[word]["count"] += word_data["count"]
            word_frequency[word]["occurrences"][file.removesuffix(".json")] = word_data["occurrences"]
        else:
            word_frequency[word] = word_data
            occourences = word_data["occurrences"]
            all_occurrences = {}
            all_occurrences[file.removesuffix(".json")] = occourences
            word_frequency[word]["occurrences"] = all_occurrences

    song_word_frequency.append({
        "song": file.removesuffix(".json"),
        "num_words": len(data)
    })

# Sort by count
word_frequency = sorted(
    word_frequency.values(),
    key=lambda x: x["count"],
    reverse=True
)

playlist_data = []
with open("playlist.json", "r", encoding="utf-8") as f:
    playlist_data = json.load(f)

PAGE_SIZE = 10
total_items = len(word_frequency)
total_pages = (total_items + PAGE_SIZE - 1) // PAGE_SIZE

word_freq_page = 1
selected_index = 1
selected_word = None
page = "main"

def format_time(seconds):
    minutes = math.floor(seconds // 60)
    seconds = math.floor(seconds % 60)
    return f"{minutes}:{seconds:02d}"

while True:
    if page == "main":
        print(CLEAR+"Select from the following options:")
        print("1. Word frequency (f)")
        print("2. Statistics (s)")
        print("q. Quit (q)")

        cmd = input("> ").strip().lower()

        if cmd == "f" or cmd == "1":
            page = "word_frequency"
        elif cmd == "s" or cmd == "2":
            page = "statistics"
        elif cmd == "q" or cmd == "quit":
            break
    elif page == "word_frequency":
        print(CLEAR, end="")
        start = (word_freq_page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE

        print(f"\nPage {word_freq_page}/{total_pages}")
        print("-" * 40)

        for i, (data) in enumerate(word_frequency[start:end], start=1):
            #print(type(i), type(selected_index))
            if i == selected_index:
                print(">", end="")
            else:
                print(" ", end="")
            print(f" {start + i}. {data["lemma"]} ({data['reading']}): {data['count']}")

        print("\nCommands: n/next, p/prev, <number>, d/down, u/up, s/select, b/back, q/quit")
        cmd = input("> ").strip().lower()

        if cmd in {"q", "quit"}:
            break

        elif cmd in {"b", "back"}:
            page = "main"

        elif cmd in {"n", "next"}:
            if word_freq_page < total_pages:
                word_freq_page += 1
            else:
                print("Already on last page.")

        elif cmd in {"p", "prev", "previous"}:
            if word_freq_page > 1:
                word_freq_page -= 1
            else:
                print("Already on first page.")

        elif cmd.isdigit():
            target = int(cmd)
            if 1 <= target <= total_pages:
                word_freq_page = target
            else:
                print("Invalid page number.")

        elif cmd in {"u", "up"}:
            if selected_index > 1:
                selected_index -= 1
            else:
                print("Already on first item.")

        elif cmd in {"d", "down"}:
            if selected_index < total_items:
                selected_index += 1
            else:
                print("Already on last item.")

        elif cmd in {"s", "select"}:
            selected_word = word_frequency[start + selected_index - 1]
            page = "word_detail"

        else:
            print("Unknown command.")

    elif page == "word_detail":
        print(f"{CLEAR}{selected_word["lemma"]}: ({selected_word['reading']}) appears {selected_word['count']} times across {len(selected_word['occurrences'])} songs.")
        print("Definitions:")
        for definition in selected_word["definitions"]:
            print(f" - {definition}")
        print()
        print("Commands: b/back, q/quit")
        cmd = input("> ").strip().lower()

        if cmd in {"q", "quit"}:
            break

        elif cmd in {"b", "back"}:
            page = "word_frequency"
    elif page == "statistics":
        print(CLEAR, end="")
        freq_data = np.array([x["num_words"] for x in song_word_frequency])
        highest_freq_index = np.argmax(freq_data)
        duration_data = np.array([x["duration"] for x in playlist_data])
        highest_duration_index = np.argmax(duration_data)
        lowest_duration_index = np.argmin(duration_data)
        print(f"Number of songs: {len(song_word_frequency)}")
        print(f"Average unique words per song: {np.mean(freq_data):.2f}")
        print(f"Standard Deviation: {np.std(freq_data):.2f}")
        print(f"Median unique words per song: {np.median(freq_data)}")
        print(f"Unique word range: {np.min(freq_data)} - {np.max(freq_data)}")
        print(f"Song with the most unique words: {song_word_frequency[highest_freq_index]['song']} ({song_word_frequency[highest_freq_index]['num_words']} words)")
        print("-" * 40)
        print(f"Average song length {format_time(np.mean(duration_data))}")
        print(f"Standard Deviation: {format_time(np.std(duration_data))}")
        print(f"Median song length: {format_time(np.median(duration_data))}")
        print(f"Longest song: {playlist_data[highest_duration_index]['title']} ({format_time(playlist_data[highest_duration_index]['duration'])})")
        print(f"Shortest song: {playlist_data[lowest_duration_index]['title']} ({format_time(playlist_data[lowest_duration_index]['duration'])})")
        

        print("Commands: b/back, q/quit")
        cmd = input("> ").strip().lower()

        if cmd in {"q", "quit"}:
            break

        elif cmd in {"b", "back"}:
            page = "main"
    else:
        print("Unknown page.")