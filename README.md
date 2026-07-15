This project takes a playlist off of YouTube Music, looks up every song's lyrics, tokenizes the words, 
then allows you to view various statistics about your songs and their vocabulary.

## How to Use
1. Setup enviornmental variables. You could replace `os.environ["PLAYLIST_ID"]` in playlist_fetcher.py with your YT playlist ID
or if you would prefer to do it as intended, you must create a file called `.env`. In the file add `PLAYLIST_ID = YOUR_PLAYLIST_ID_HERE`.
In case it was not obvious, replace `YOUR_PLAYLIST_ID_HERE` with your playlist ID surrounded in quotes. Another key you may want
is `GENIUS_ACCESS_TOKEN`. However, this is optional and requires a bit of work as explained in step 3. However, if you only listen to popular songs,
the Genius API is significantly faster than lrclib at the cost of the size of the catalog whne it comes to lesser known songs.
2. Run playlist_fetcher.py. If your playlist is private, you will need to create `headers.json` and add your headers which I will not explain
how to do here. If it is public playlist, you should be able to remove `"headers.json"` from line 9 and it will work.
Once this is run, a file named `playlist.json` should appear.
3. Run lytich_fetcher.py. So long as `playlist.json` exists, this should work as is. However, if for whatever reason you would like to
use the Genius API portion of the code. Uncomment out lines 194-206 and comment out lines 208-218.
4. Run lyric_processor.py. This will compile data for all of the lyric files that the program was able to locate.
Due to how long it takes to lookup a definition with Jamdict, this process can take a few minutes if you have several hundred songs.
Fortunately, because of the cahcing it does, unless you songs have very unique vocabulary, the process should speed up the longer it is running for.
5. Finally, you can run data_compiler.py. This allows you to view data about your songs. The main feature is seeing a ranked list of your most commons
words and by selecting one, you can see it's definition and how many songs it appears across.
