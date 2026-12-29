# LMFAO Songs — YouTube Sources for Beat Sage Generation

The BTS music pack's LMFAO playlist needs charts for the songs **no mapper has
mapped on BeatSaver yet**. Beat Sage generates maps from any audio — this page
is the shopping list: fetch each song's audio, then run it through the
**Beat Sage card in the web app** (section 2: paste the same YouTube URL into
"Fetch audio from YouTube", or upload your own MP3).

**Party Rock Anthem is intentionally absent** — it already ships in the stock
Interscope Mixtape pack. **Already deployed from BeatSaver:** Sorry For Party
Rocking, Sexy And I Know It (3 charts), Shots.

## The songs to fetch (in the popularity order)

| # | Song | Album (year) | YouTube search |
|---|---|---|---|
| 1 | Champagne Showers (feat. Natalia Kills) | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+champagne+showers+official) |
| 2 | La La La | Party Rock (2009) | [search](https://www.youtube.com/results?search_query=lmfao+la+la+la+audio) |
| 3 | Yes | Party Rock (2009) | [search](https://www.youtube.com/results?search_query=lmfao+yes+official+audio) |
| 4 | I'm In Miami Bitch (I'm In Miami Trick) | Party Rock (2009) | [search](https://www.youtube.com/results?search_query=lmfao+i%27m+in+miami+bitch+official) |
| 5 | One Day | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+one+day+audio) |
| 6 | Get Crazy | Party Rock (2009) | [search](https://www.youtube.com/results?search_query=lmfao+get+crazy+audio) |
| 7 | Reminds Me of You | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+reminds+me+of+you+audio) |
| 8 | Best Night | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+best+night+audio) |
| 9 | Rock the Beat II | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+rock+the+beat+2+audio) |
| 10 | Take It to the Hole (feat. Busta Rhymes) | Sorry for Party Rocking (2011) | [search](https://www.youtube.com/results?search_query=lmfao+take+it+to+the+hole+audio) |

(The search links always work; pick the official/audio-upload video and copy
its URL from the address bar.)

## The fetch → generate → deploy flow

1. **Fetch:** Beat Sage card → paste the video URL → **Fetch audio (MP3)** —
   the audio lands in the "fetched audio" dropdown (personal use — YouTube's
   terms apply to what you fetch).
2. **Generate:** pick the fetched file, set the title/artist (e.g.
   "Champagne Showers" / "LMFAO"), pick the difficulties (Normal/Hard/Expert/
   Expert+ — Beat Sage can't make Easy; the descent engine fills Easy from the
   generated charts) → **Generate map with Beat Sage**.
3. **Deploy:** the staged map → the Deploy tab → the BTS slot it belongs to
   (see `example_commands_to_install_custom_songs_over_bts_music_pack.md` for
   the slot layout).

## The slot plan (the BTS pack's custom slots)

| Slot | Song | Source |
|---|---|---|
| Blood Sweat & Tears | Sorry For Party Rocking | BeatSaver `5aca` ✓ deployed |
| Burning Up | Sexy And I Know It | BeatSaver `41d8a` ✓ deployed |
| Dionysus | *(one of the fetched songs)* | Beat Sage |
| DNA | Shots feat. Lil Jon | BeatSaver `12155` ✓ deployed |
| Dope | *(one of the fetched songs)* | Beat Sage |
| *(the 7 stock slots)* | stock BTS songs | — the pack is partial; the mode-button safety handles it |
