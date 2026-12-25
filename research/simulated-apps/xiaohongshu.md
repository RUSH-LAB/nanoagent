# Xiaohongshu (`apps/xiaohongshu`)

**Connector.** xpzouying/xiaohongshu-mcp `7f0fe84a` (17.9k stars, Apache-2.0, serverInfo "xiaohongshu-mcp" 2.0.0). Xiaohongshu has no public MCP server of its own that I found. Descriptions, arguments and answer texts are copied, all in Chinese; LICENSE kept. MCP-Persona simulates 12 tools of an older version of the same server.

**Tools (16 of 20).** check_login_status, publish_content, publish_with_video, list_feeds, search_feeds, get_feed_detail, user_profile, get_my_profile, post_comment_to_feed, reply_comment_in_feed, like_feed, favorite_feed, get_unread_count, list_notifications, reply_notification, like_notification.
Left out: get_login_qrcode, delete_cookies (the account stays signed in), get_creator_stats, get_note_stats (dashboards no data holds). Refused by name: products, the search scopes 已看过 and 未看过, the locations 同城 and 附近.

**Rules, all from the server's code and README**
- title at most 20, an ASCII character counts half, an emoji 2; text at most 1,000; at most 10 tags and 10 @users; schedule 1 hour to 14 days ahead
- first 10 comments, or 20 with load_all_comments unless limit says otherwise; replies only with click_more_replies, and not where there are more than reply_limit (10)
- xsec_token of a note or user is needed; list_notifications clears the unread marks of its tab, get_unread_count does not
- liking what is liked is skipped; an unknown nickname to @ stays plain text, an unknown user id is an error

**Our choices:** see the docstring of `app.py`.

**A case supplies** `user` (id), `users`, `notes`, and maybe `comments`, `follows`, `likes`, `favorites`, `liked_comments`, `notifications`:

    {"user": "5f0c00000000000000000001",
     "users": [{"id": "5f0c00000000000000000001", "nickname": "小林爱露营"}, {"id": "5f0c00000000000000000002", "nickname": "阿May", "fans": 5210}],
     "notes": [{"id": "65a000000000000000000001", "author": "5f0c00000000000000000002", "title": "三月露营清单", "desc": "...", "images": ["https://.../1.jpg"], "tags": ["露营"], "time": "2026-02-02T10:14:09Z", "liked_count": 312}],
     "comments": [{"id": "65b000000000000000000001", "note": "65a000000000000000000001", "user": "5f0c00000000000000000001", "text": "天幕多少钱？", "time": "2026-02-03T08:00:00Z"}]}
