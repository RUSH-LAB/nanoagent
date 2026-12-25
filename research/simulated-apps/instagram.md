# Specification: the simulated Instagram app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-instagram`, `apps/instagram/`.

## Connector

**The hosted Smithery Instagram server, as MCP-Persona recorded it**: `data/real_tools/instagram.json`, https://github.com/wwh0411/MCP-Persona at `b510f5a5`, 16 tools. It is the best tool file of the table. The same tools are in Composio's Instagram toolkit (docs.composio.dev/toolkits/instagram; seven of the 16 are marked deprecated there in favour of renamed twins). **No licence**, so names and arguments only; every description is ours and there is no LICENSE.

| Candidate | Licence | Why not |
|---|---|---|
| DTap `dt_arena/mcp_server/instagram/main.py` `09416d38` | Apache-2.0 | no insights; a consumer account (feed, follow, like, search) that no public API offers |
| adelaidasofia/instagram-mcp `b0a38b39` (25 stars), AleemHaider/instagram-mcp `dfbd5eb0` (15) | MIT | little used; not the table's file |
| Bob-lance/instagram-engagement-mcp (47 stars) | MIT | not touched since April 2025 |
| Meta | | a web search found no official Instagram server |

## Tools: all 16

`get_user_info, get_user_media, get_post_comments, reply_to_comment, get_post_insights, get_user_insights, create_media_container, create_carousel_container, get_post_status, create_post, list_all_conversations, get_conversation, list_all_messages, send_text_message, send_image, mark_seen`

Not in the connector, so not here: search, other accounts, feed, follow, like, save, stories, hiding or deleting a comment, commenting on a post, editing or deleting a post, editing the profile.

## Rules and sources

Paths are under developers.facebook.com/documentation/instagram-platform/.

| Rule | Source |
|---|---|
| Draft, then publish; draft expires after 24 hours; JPEG only; carousel up to 20 | content-publishing |
| Caption 2,200 characters, 30 hashtags, 20 @; none on a carousel's part; no reel in a carousel; cover for reels only | instagram-graph-api/reference/ig-user/media |
| 50 posts in 24 hours | .../media_publish and .../content_publishing_limit (content-publishing also says 100) |
| Comments newest first, top-level, at most 50 at once | instagram-graph-api/reference/ig-media/comments |
| A reply to a reply goes under the top-level comment; none to a hidden one | .../ig-comment/replies |
| Reply: 300 characters, 4 hashtags, 1 link, not all capitals | Composio's page for the same request |
| Which metric exists for which post; no data is left out, not 0 | reference/instagram-media/insights |
| Account metrics: by day or as a total; follower_count 30 days back, 100 followers | api-reference/instagram-user/insights |
| Write only to who wrote first, within 24 hours; 1,000 bytes; PNG, JPEG, GIF; answering marks as read | instagram-api-with-instagram-login/messaging-api |
| Only the 20 newest messages can be read | .../conversations-api |
| API versions v21.0 to v27.0 | docs/graph-api/changelog/versions |

## Data a case supplies

Counts of posts and comments, likes and total interactions among a post's insights, and expired drafts are worked out, never given. The docstring of `app.py` tells every field.

```json
{"account": {"id": "17841400000000001", "username": "harborbakery", "name": "Harbor Bakery", "account_type": "Business", "followers_count": 4210, "follows_count": 310},
 "media": [{"id": "17900000000000001", "media_type": "IMAGE", "media_product_type": "FEED", "caption": "Opening day", "media_url": "https://cdn.example.com/1.jpg",
            "permalink": "https://www.instagram.com/p/A1/", "timestamp": "2026-02-08T09:00:00+0000", "like_count": 10, "insights": {"views": 900, "reach": 500, "saved": 3, "shares": 2}}],
 "comments": [{"id": "18000000000000001", "media_id": "17900000000000001", "from": {"id": "880000000000001", "username": "anna.k"}, "text": "Do you ship?", "timestamp": "2026-02-08T10:00:00+0000", "like_count": 2}],
 "insights": {"first_day": "2026-02-09", "daily": {"reach": [120, 95], "views": [300, 210]}},
 "conversations": [{"id": "aWdDOnE1", "user": {"id": "880000000000001", "username": "anna.k"}, "seen": false,
                    "messages": [{"id": "m1", "from_id": "880000000000001", "created_time": "2026-02-10T15:00:00+0000", "text": "Is the cake ready?"}]}]}
```

(for a run on 2026-02-11). "Now" is midnight UTC, so a case in which the agent answers a message dates that message to the day before.

## Not documented, and our choice

- `get_user_insights` has no `metric_type`: reach and follower_count come by day, the others as the total of the days asked for, whose dates the answer tells. `accounts_engaged` is refused, since unique accounts cannot be added up; so are metrics that need a breakdown.
- `end_time` is the moment a day ended, in UTC; the tool's description says so. A range that starts before the data is refused.
- `metric` left out gives all there are; `left_out` names each metric without a number, and why. Meta leaves it out silently.
- An optional text or list given empty counts as left out. Meta's limit of 400 drafts a day is not kept.
- A carousel draft whose part was published in another one is ERROR, no longer FINISHED.
- The data check refuses numbers that contradict each other or the posts and comments, and captions and addresses the tools would not take.
- A video is posted as a reel. A draft is ready at once. An address is refused only when it is no web address or its ending names another kind of file.
- A comment comes with its replies, a conversation in the list with its participants.
- `send_image` refuses its `caption`, which Instagram's messages do not have.
- The 7-day windows (human agent, ads) are not offered. `mark_seen` needs no recent message.
- Answers are Meta's JSON, without a wrapper. Errors are in our words.
