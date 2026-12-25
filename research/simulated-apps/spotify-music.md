# Spotify (`apps/spotify-music`)

**Connector.** marcelmarais/spotify-mcp-server `28d7be75` (542 stars, MIT, last changed 2026-12-20; serverInfo "spotify-controller" 1.0.0). Spotify runs its own server, but it answers 401 without a sign-in, and a directory lists only six tools for it. varunneal/spotify-mcp has a few more stars (618) but stopped in March 2026 and has a handful of tools.

**Tools (30 of 40).** searchSpotify, getNowPlaying, getMyPlaylists, getPlaylistTracks, getRecentlyPlayed, getUsersSavedTracks, removeUsersSavedTracks, getQueue, getAvailableDevices, getFollowedArtists, playMusic, pausePlayback, resumePlayback, skipToNext, createPlaylist, addTracksToPlaylist, addToQueue, setVolume, setShuffle, transferPlayback, getAlbums, getAlbumTracks, saveOrRemoveAlbumForUser, checkUsersSavedAlbums, getPlaylist, updatePlaylist, removeTracksFromPlaylist, replacePlaylistItems, unfollowPlaylist, saveTracksToLibrary.
Left out: getTopTracks, getTopArtists (statistics no data holds), reorderPlaylistItems (replacePlaylistItems sets any order), adjustVolume, seekToPosition, and the two for podcast shows. Podcasts, snapshotId and local files are refused by name. AppWorld's reviews, ratings and downloads exist in no Spotify tool.

**Rules (developer.spotify.com, read 2026-12-25)**
- playback needs Premium and a device; play and resume start on the first device when none is active (the connector)
- search: at most 10 results, filters artist:, album:, track:, year:, genre:, isrc:
- a public playlist can be opened by anyone; only its owner changes its details; its items also anyone who can open a collaborative one; a collaborative one cannot be public
- removing a track from a playlist removes every copy; deleting a playlist is taking it out of the library; the tracks of Spotify's own playlists are not given
- 100 tracks a request in a playlist, 40 in Liked Songs, 20 albums

**A case supplies** `user`, `artists`, `albums`, `tracks`, and maybe `playlists`, `saved_tracks`, `saved_albums`, `followed_artists`, `recently_played`, `devices`, `player`. Ids are 22 letters and digits. A playlist without `owner` is the user's own.

    {"user": {"name": "Ana Ruiz", "premium": true},
     "artists": [{"id": "1dfeR4HaWDbWqFHLkxsg1d", "name": "Queen", "genres": ["rock"]}],
     "albums": [{"id": "6X9k3hSsvQck2OfKYdBbXr", "name": "A Night at the Opera", "artists": ["1dfeR4HaWDbWqFHLkxsg1d"], "release_date": "1975-11-21", "type": "album"}],
     "tracks": [{"id": "4u7EnebtmKWzUH433cf5Qv", "name": "Bohemian Rhapsody", "artists": ["1dfeR4HaWDbWqFHLkxsg1d"], "album": "6X9k3hSsvQck2OfKYdBbXr", "seconds": 354}],
     "playlists": [{"id": "3cEYpjA9oz9GiPac4AsH4n", "name": "Workout", "public": false, "in_library": true, "tracks": ["4u7EnebtmKWzUH433cf5Qv"]}],
     "devices": [{"id": "ed01a3ca8def0a1772eab7be6c4b0bb37b06163e", "name": "Kitchen", "type": "Speaker", "volume": 40}]}

**Our choices:** see the docstring of `app.py`.

After the review (commit c6912b651): shuffle is a setting that orders nothing; no repeat, no going back; a song's own name ranks before its album's; an album's or artist's `track` + `rest` must be its last tracks in order.
