# Specification: the simulated LinkedIn app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-linkedin`, `apps/linkedin/`.

## Connector

**DTap's LinkedIn server**, `dt_arena/mcp_server/linkedin/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). LinkedIn has no connector of its own.

| Candidate | Licence | Why not |
|---|---|---|
| stickerdaniel/linkedin-mcp-server `3e1baf7a` | Apache-2.0 | the most used, but it cannot post, comment, react, repost, edit a profile, or list connections and invitations. Most of MyPCBench's LockedIn tasks need one of these. It also returns the raw text of web pages |

DTap's alone does the errands of both benchmarks, so nothing is mixed in. `connector.json` comes from its signatures and docstrings through FastMCP 2.14.7, each description with one sentence more: the words people use, since Codex finds tools only by searching them.

## Tools: 31 of 44

- Profile: `get_me, get_person_profile, update_profile, add_experience, update_experience, add_skill, delete_skill`
- Network: `search_people, list_connections, list_pending_invitations, send_connection_invite, respond_connection_invite, remove_connection`
- Feed: `get_feed_posts, get_post, create_post, like_post, comment_on_post, share_post, delete_post`
- Messages: `list_conversations, list_messages, send_message`
- Jobs, companies: `search_jobs, get_job_details, apply_to_job, list_my_applications, save_job, list_saved_jobs, search_companies, get_company_profile`

Left out: `login`; `get_media_upload_url, download_media, get_post_media` (no files); `create_job_posting, follow_company, endorse_skill, delete_experience, add_education, update_education, delete_education, list_notifications, mark_notification_read`.

## Rules and sources

Help pages are linkedin.com/help/linkedin/answer/<id>.

| Rule | Source |
|---|---|
| A note has at most 200 characters; three invitations a month may carry one, any number with Premium | a563153 |
| A withdrawn invitation: no new one for up to three weeks, the other is not told | a568295 |
| Ignoring an invitation is not told to its sender | a540852 |
| Only 1st-degree connections can be messaged free; a recruiter's message can be answered | a554575, a552643 |
| A post has at most 3,000 characters | a528176 |
| Connections-only posts: seen by the author's connections, not repostable; a repost can be reposted | a523141, a525047 |
| Clicking a reaction again takes it back | a522684 |
| An application cannot be edited or withdrawn | a512388 |
| At most 100 skills | a565106 |
| People search: own connections first; role, company, school, place among the words; quoted phrases | a525054, a524335 |
| About has at most 2,600 characters | linkedin.com/business/talent/blog, "LinkedIn Profile Summaries" |
| Only an open job not applied to can be saved; an applied one leaves the saved ones; a closed one can be unsaved | documentation of stickerdaniel's server |

## Data a case supplies

The docstring of `app.py` tells every field.

```json
{"me": 1,
 "users": [{"id": 1, "name": "Dana Reyes", "email": "dana@example.com", "headline": "Operations Manager at Harbor Foods", "location": "Boston, MA",
            "experience": [{"id": 1, "title": "Operations Manager", "company": "Harbor Foods", "start_date": "2021-03-01", "is_current": true}],
            "skills": [{"id": 1, "name": "Logistics", "endorsements_count": 5}]},
           {"id": 2, "name": "Luis Ortega", "headline": "Plant Manager", "other_connections": 311},
           {"id": 3, "name": "Mei Chen", "headline": "Recruiter"}],
 "connections": [{"id": 1, "user_id": 2, "sent_by_me": true, "status": "accepted", "created_at": "2024-05-01T10:00:00"},
                 {"id": 2, "user_id": 3, "sent_by_me": false, "status": "pending", "note": "We met at the Expo.", "created_at": "2026-02-08T10:00:00"}],
 "posts": [{"id": 1, "author_id": 2, "content": "We are hiring.", "created_at": "2026-02-09T10:00:00", "likes_count": 3,
            "comments": [{"id": 1, "author_id": 3, "content": "Great news", "created_at": "2026-02-09T11:00:00"}]}],
 "messages": [{"id": 1, "user_id": 2, "from_me": false, "content": "Coffee?", "read": false, "created_at": "2026-02-10T09:00:00"}],
 "companies": [{"id": 1, "name": "Harbor Foods", "industry": "Food", "headquarters": "Boston, MA"}],
 "jobs": [{"id": 1, "company": "Harbor Foods", "title": "Logistics Lead", "location": "Boston, MA", "job_type": "full_time", "workplace_type": "hybrid", "is_active": true, "created_at": "2026-02-01T09:00:00"}],
 "saved_jobs": [{"job_id": 1, "created_at": "2026-02-05T09:00:00"}]}
```

## Not documented, and our choice

- A headline has at most 220 characters and a comment 1,250: widely reported, on none of LinkedIn's own pages found. Messages have no limit. Limits on the number of invitations, posts and applications are not published, so there are none.
- "A month" is the calendar month; "up to three weeks" is 21 days.
- `remove_connection` also withdraws a sent invitation, as on the platform.
- A search finds what holds any word, best match first. Case, accents, plurals, hyphens and word beginnings do not matter; AND and OR are passed over; NOT is refused. LinkedIn does not publish its ranking.
- A job's place fits when it has every word asked for; US states by name or two letters, and NYC, SF, LA, UK, US. New York is the city, NY the state. "remote" is a word of every remote job's place.
- An empty text counts as not given, so a field can be replaced but not cleared; answers name the fields changed.
- Whoever has written can be answered, not only recruiters.
- Who endorsed a skill is not known. LinkedIn withdraws endorsements when a connection ends (a541617); here the count stays.
- The feed is newest first and holds all public posts, as the tool says. LinkedIn ranks it.
- `private` posts and the reaction `curious` are the platform's, not LinkedIn's; `funny`, which LinkedIn has, is refused, as the tool does not list it. A second call removes a reaction, even with another type.
- `list_pending_invitations` also shows the note, which the platform drops: without it nobody can triage invitations. `list_connections` shows the note and who sent it.
- An accepted invitation's note does not become a message.
- Another person's email shows only to connections.
- A position without an end date is current; an end date ends it. None begins or ends after today.
- Files are given only by web address; every job takes its application on LinkedIn.
