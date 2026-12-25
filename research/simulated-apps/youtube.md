# Specification: the simulated YouTube app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-youtube`, `apps/youtube/`. It covers two rows of the table: YouTube, and YouTube transcripts.

## Connector

**ZubeidHendricks/youtube-mcp-server**, version 1.0.2, `src/server.ts` at `36142e30` (MIT, LICENSE kept), 634 stars, and the one Toolathlon runs. We found no YouTube connector of Google's own: a web search, its list of supported products (docs.cloud.google.com/mcp/supported-products) and github.com/google/mcp show none.

| Candidate | Licence | Why not |
|---|---|---|
| kimtaeyoon83/mcp-server-youtube-transcript `7bd44028`, 621 stars | MIT | transcripts only |
| jkawamoto/mcp-youtube-transcript `9c74eeb1`, 515 stars, Toolathlon's other one | MIT | transcripts and basic video facts only |
| kirbah/mcp-youtube `5904fbec`, 41 stars | MIT | has comments, but far less used |

## Tools: all 10, read only

`videos_getVideo, videos_searchVideos, transcripts_getTranscript, channels_getChannel, channels_getChannels, channels_searchChannels, channels_findCreators, channels_listVideos, playlists_getPlaylist, playlists_getPlaylistItems`

The connector has no tool for comments, none that searches playlists, and no paging: a list holds at most 50. A longer channel is read in windows of dates with `videos_searchVideos`; of a longer playlist only the first 50 items can be read.

## Rules and sources

Pages under developers.google.com/youtube/v3/, read 25 December 2026.

| Rule | Source |
|---|---|
| Orders of a search; RFC 3339 dates; `publishedAfter` not in the future; invalid channelId refused | docs/search/list, docs/errors |
| Both dates inclusive | revision_history, 2 November 2016 |
| `-word` excludes, `\|` is or | revision_history |
| At most 50 IDs; 0 to 50 results | docs/channels/list, docs/playlistItems/list |
| Durations, `caption`, lengths of titles and descriptions | docs/videos, docs/channels, docs/playlists |
| Subscribers rounded down to 3 significant figures, absent when hidden | docs/channels |
| Positions from 0; private and deleted videos keep their place | docs/playlistItems |
| Channel filters act on the results already found; the fields of `normalizedMetadata` | the connector's src/services/ |
| Transcript errors, exact language code, `en` by default | youtube-transcript 1.3.1, the connector's transcript.ts |

## Data a case supplies

Times are UTC and not after the start of the run's date. The docstring of `app.py` tells every field.

```json
{"channels": [{"id": "UC0000000000000000000001", "title": "Home Help", "customUrl": "@homehelp", "publishedAt": "2020-01-01T00:00:00Z", "subscriberCount": 123456}],
 "videos": [{"id": "v0000000001", "channelId": "UC0000000000000000000001", "title": "Wi-Fi not working? 5 fixes", "publishedAt": "2026-01-05T15:00:00Z",
             "duration": 125, "viewCount": 1000, "likeCount": 50, "description": "Reset the router.", "tags": ["wifi"],
             "transcripts": {"en": [{"text": "unplug the router", "offset": 72000, "duration": 3000}]}}],
 "playlists": [{"id": "PLabcdefghijkl", "channelId": "UC0000000000000000000001", "title": "Fixes", "publishedAt": "2025-01-01T00:00:00Z",
                "items": [{"videoId": "v0000000001", "publishedAt": "2026-01-06T01:00:00Z"},
                          {"videoId": "gone0000001", "publishedAt": "2025-01-02T00:00:00Z", "unavailable": "deleted"}]}]}
```

## Not documented, and our choice

- A search finds what holds any word of the query (title, tags, description, channel). Order by relevance: most words, one in the title counting twice, then most words in the title, then views. Any other order sorts only what holds as many words as the first by relevance. Words are compared by the shared search of benchmark/apps.py. Quotation marks do nothing, but for a phrase to exclude. Transcripts are not searched.
- `rating` is by likes. A search gives at most 50 results; the present page states no limit.
- A search result shows up to 160 characters of the description, as real answers do. Titles are plain text, where real search answers write `&amp;`.
- An unknown ID, bad date, empty range, or unknown order, ranking or part is refused with advice; the real connector answers null, an empty list or ignores it.
- A transcript also says `timeUnit: milliseconds`: the real answer names no unit.
- `videoCount` may be more than the videos supplied. The agent can see the gap, so a case that asks about all of a channel's videos must supply them all.
- Left out: thumbnails, etags, `localized`, live and upcoming broadcasts, parts other than snippet, contentDetails, statistics and a channel's brandingSettings, `channelType: show`.
- The data check also refuses a transcript in seconds (ten lines or more, all in the video's first hundredth), a blank title, more likes than views, and an item added before its playlist was made.
