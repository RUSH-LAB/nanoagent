# Specification: the simulated Reddit app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-reddit`, `apps/reddit/`.

## Connector

**DTap's Reddit server**, `dt_arena/mcp_server/reddit/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). Reddit has no connector of its own that reads or writes posts.

| Candidate | Licence, stars | Why not |
|---|---|---|
| karanb192/reddit-mcp-buddy `5c042ebd` | MIT, 934 | no votes, messages or joining |
| jordanburke/reddit-mcp-server `c587276c` | MIT, 385 | no votes, messages or joining; it does edit and delete, and lists rules and flairs |
| Arindam200/reddit-mcp `5c563637` | MIT, 301 | no votes or messages; last change a year ago |
| redditapis/redditapis-mcp `3afaf24` | MIT, 179 | votes and messages, but a paid service, and it cannot answer a comment |
| MCP-Persona `real_tools/reddit.json` | none | no votes or messages |

DTap's covers what DTap's Reddit and MCP-Persona's four simulated tools do.

## Tools: 26 of 41

`who_am_i, get_user_info, get_user_posts, get_user_comments, get_frontpage_posts, get_subreddit_hot_posts, get_subreddit_new_posts, get_subreddit_top_posts, get_subreddit_info, list_joined_subreddits, join_subreddit, leave_subreddit, search, search_posts, get_post_content, get_post_comments, create_post, create_comment, vote, save_post, get_saved_posts, get_messages, send_message, mark_messages_read, get_notifications, mark_notifications_read`

Left out: second names for these (`get_top_posts`, `get_submission_by_id`, `reply_to_post`, `reply_to_comment`, `search_reddit`), pictures and media, `login`, `create_subreddit`, rising, trending, statistics, `get_submission_by_url`. DTap has no tool to edit or delete.

Texts changed because they tell of a sandbox or of arguments that do nothing: `who_am_i`, `time` of `get_subreddit_top_posts`, `search_posts`, `icon/banner` of `get_subreddit_info`; `media_url` of `send_message` is gone with the upload.

## Rules and sources

Help = support.reddithelp.com/hc/en-us/articles/<number>. The site refuses automated reading, so these were read as a search engine quotes them. Source = github.com/reddit-archive/reddit `753b1740`, Reddit's own code, last published in 2017.

| Rule | Source |
|---|---|
| Private: only approved users see it. Restricted: approved users post, everyone votes and comments (default setting) | Help 360060416112, 15484546290068 |
| Locked: only moderators comment, everyone votes | Help 15484642147988 |
| Archived, where the community does so: after 18 months no votes or comments | Help 15484546290068, 55472297340308 |
| Text 40,000 characters | Help 360043034412 |
| Title 300, comment and message 10,000, subject 100 | Source, api.py, validator.py |
| Search fields author, flair, subreddit, title; what relevance weighs | Help 19696541895316, 19695706914196 |
| Own post or comment starts at 1 with one's own upvote; a post's score is never shown below 0 | Source, link.py |
| Hot order | Source, _sorts.pyx |
| A deleted post or comment takes no votes or answers; no list shows a deleted post, nor search a post whose author is deleted | Source, api.py, validator.py, link.py, builder.py |

## Data a case supplies

The docstring of `app.py` tells every field. Counts of comments and replies are worked out, never given.

```json
{"user": "maya_r",
 "users": [{"id": 1, "username": "maya_r", "karma": 1520}, {"id": 2, "username": "pipe_wizard"}],
 "subreddits": [{"id": 1, "name": "HomeImprovement", "description": "Home repair", "members_count": 5400000, "type": "public", "created_at": "2010-01-01T00:00:00Z", "joined": true}],
 "posts": [{"id": 1, "author": "pipe_wizard", "subreddit": "HomeImprovement", "title": "How to fix a leaking dishwasher", "content": "Check the door gasket first.", "score": 812, "created_at": "2026-12-20T14:05:00Z"}],
 "comments": [{"id": 1, "author": "maya_r", "post_id": 1, "content": "The gasket was it!", "score": 30, "created_at": "2026-12-20T15:00:00Z"}],
 "votes": [{"comment_id": 1, "vote_type": 1}], "saved_posts": [1],
 "messages": [{"id": 1, "from": "pipe_wizard", "to": "maya_r", "subject": "", "content": "Which model?", "read": false, "created_at": "2026-12-24T08:00:00Z"}]}
```

## Not documented, and our choice

- `best` orders comments by score, as `top`: the data has no downvotes. `rising` is DTap's formula. A month is 30 days.
- Search reads title, text, link and flair, and compares words with the search `benchmark/apps.py` has for all apps. Any word finds a post, best match first, a title word counting three times. By another order, only the posts with as many of the words as the best one.
- Quotes ask for words side by side; `-word` leaves out. AND, OR, NOT and the fields self, selftext, site and url, which Reddit has, are refused by name.
- Subreddits and users: whole words of the name, then of the description, then the start or end of the name; letters inside it only when nothing better is found.
- `[removed]`, or a post by `[deleted]` without a text, such as a link, counts as deleted.
- An empty optional argument counts as not given.
- The home feed holds only joined subreddits. With none joined it is refused with what to do instead.
- Votes change no karma. No new post's score is hidden.
- A link post is made without its text, and the answer says so.
- Messages keep the subject, though Reddit sends them as chats since 2025.
