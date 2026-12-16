---
name: listening-recap
description: Sum up someone's Spotify listening for a period from their streaming history export, with minutes listened, top artists and top songs.
---

# A listening recap from a Spotify export

People get their listening history from Spotify's privacy page ("Extended streaming history") as one or more JSON files named like `Streaming_History_Audio_2025_0.json`. Each file is a list of streams in time order, and a long history is split over several files: read them all.

Each stream has, among other fields:

- `ts`: when the stream ended, in UTC (`2025-03-14T18:22:05Z`);
- `ms_played`: how long it played, in milliseconds;
- `master_metadata_track_name`, `master_metadata_album_artist_name`: the song and its artist, empty (`null`) for a podcast episode or audiobook;
- `spotify_track_uri`: the song's Spotify id;
- `incognito_mode`: `true` for a stream in a private session.

## What counts

- **The period** is the one the person asks about, from its first day to its last day inclusive, read against `ts` as it is written, in UTC. A stream belongs to the day of its `ts`, even if it started the day before.
- **Only music counts.** A stream with no track name (a podcast episode, an audiobook) counts for nothing.
- **Private sessions don't count.** A stream with `incognito_mode` true counts for nothing, as in Spotify's own Wrapped.
- **A song** is its track name and artist together: two versions of a song with different Spotify ids but the same name and artist are one song.
- **Minutes listened** add up `ms_played` of every music stream in the period, however short.
- **A play** is a music stream that played for at least 30 seconds (30000 ms). Shorter streams are skips: they add minutes but are not plays.

## The recap

1. **Minutes**: the total listening time of the period in whole minutes, rounded down.
2. **Top artists**: the 5 artists with the most listening time, most first. A tie goes to the artist whose name comes first in A to Z order (compared exactly as written, character by character). Each artist's minutes are its listening time in whole minutes, rounded down.
3. **Top songs**: the 5 songs with the most plays, most first. A tie goes to the song with more listening time, then to the song whose name comes first in A to Z order (as above), then its artist's.

If fewer than 5 artists or songs qualify, list the ones there are. A song with no plays is not a top song.

## Output format

End your reply with `<answer>`, then the recap's lines, then `</answer>`, each on a line of its own:

```
<answer>
Minutes: 8423
Artist: Taylor Swift, 512 min
Artist: Phoebe Bridgers, 301 min
Song: Cruel Summer by Taylor Swift, 37 plays
Song: Motion Sickness by Phoebe Bridgers, 20 plays
</answer>
```

First `Minutes: <whole minutes>`, then one `Artist: <artist>, <minutes> min` line per top artist in rank order, then one `Song: <track> by <artist>, <plays> plays` line per top song in rank order. Write names exactly as the export does, and write `plays` even for 1.
