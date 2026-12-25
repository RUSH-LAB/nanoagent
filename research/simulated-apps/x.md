# Specification: the simulated X app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-social`, `apps/x/`.

## Connector

**X's own: xmcp**, https://github.com/xdevplatform/xmcp at `63d34362`. It makes one tool of each operation of X's public OpenAPI file, https://api.x.com/2/openapi.json, read at version 2.175 without an account. Neither has a licence that allows copying (the file is under X's Developer Agreement), so the app has the tools' names and arguments, and every description is ours. No LICENSE.

| Candidate | Licence | Why not |
|---|---|---|
| X's hosted server, api.x.com/mcp | none | its list needs a sign-in; its page tells of no posting |
| EnesCinr/twitter-mcp | MIT | two tools: post and search |
| Infatoshi/x-mcp `09f9d837` | none | 45 names in the table, 17 in its source; no follow, block, mute, messages |
| DTap's server | Apache-2.0 | X's own has the same uses |

## Tools: 31 of about 200

Users: `getUsersMe, getUsersByUsername, searchUsers, getUsersFollowers, getUsersFollowing, followUser, unfollowUser, muteUser, unmuteUser, getUsersMuting, usersIdBlock, usersIdUnblock, getUsersBlocking`
Posts: `getPostsById, searchPostsAll, getUsersPosts, getUsersTimeline, getUsersMentions, createPosts, deletePosts, likePost, unlikePost, getUsersLikedPosts, repostPost, unrepostPost, getUsersBookmarks, createUsersBookmark, deleteUsersBookmark`
Messages: `getDirectMessagesEvents, getDirectMessagesEventsByParticipantId, createDirectMessagesByParticipantId`

Left out: uploads, polls, lists, Spaces, communities, group chats, analytics, and what X's API does not have (editing the profile, the Notifications tab). An argument that would do nothing is not in the schema, so it is refused by name.

## Rules and sources (docs.x.com, read 25 December 2026)

| Rule | Source |
|---|---|
| A post comes with id, text and edit history only; more by `post.fields`, `user.fields`, `expansions` | fundamentals/fields, expansions |
| Search: a space is AND, OR joins first (since 4 December 2026), `-` leaves out, accents and case do not matter; some operators need another | posts/search/integrate/build-a-query, operators |
| 280 characters, by weight; a link counts 23, an emoji 2; Premium 25,000 | counting-characters; help.x.com x-premium |
| A long post's text is cut, the rest in `note_post` | build-a-query, Long posts |
| Pages: `next_token`, newest first | fundamentals/pagination |
| Blocking ends the follow both ways, no posts, no messages; muting hides only | users/blocks, users/mutes integrate |
| Protected posts: only followers see them, following is a request, no reposts | help.x.com |
| Deleting a post deletes its reposts, not its quotes | help.x.com delete-posts |
| Messages: the last 30 days; conversation id is smaller-larger | direct-messages/lookup |
| Replies to anyone, blocking and long queries need Enterprise access, which the account has | manage-tweets/integrate, users/blocks |

## Data a case supplies

```json
{"user": "rosa_makes",
 "users": [{"id": "2244994945", "name": "Rosa Lind", "username": "rosa_makes"},
           {"id": "783214", "name": "City Library", "username": "citylibrary", "description": "Open 9 to 8", "verified": true, "followers_count": 48211}],
 "follows": [{"follower": "rosa_makes", "followed": "citylibrary"}],
 "posts": [{"id": "2020912345678901234", "author": "citylibrary", "text": "Repair cafe this Saturday #repair", "created_at": "2026-02-09T15:00:00Z", "like_count": 210}],
 "likes": [], "bookmarks": [], "muted": [], "blocked": [], "follow_requests": [], "deleted_posts": [],
 "messages": [{"id": "2020912345678909999", "from": "citylibrary", "to": "rosa_makes", "text": "Your hold is ready", "created_at": "2026-02-09T16:00:00Z"}]}
```

A count that is left out is what the data holds; one that is given must not be less than that.

## Not documented, and our choice

They are in the docstring of `app.py`.
