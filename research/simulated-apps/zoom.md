# Zoom (`apps/zoom`)

**Connector.** Zoom's own MCP server, "Zoom MCP Server" 1.0.0 (mcp.zoom.us/mcp/zoom/streamable). `tools/list` needs a sign-in, but Zoom publishes the names (developers.zoom.us/docs/mcp/zoom/), the REST operation behind each (its public OpenAPI files, arguments and answers) and the rest in its MIT repositories zoom/skills `6b69d032` and its Claude plugin `11530e3f`. Descriptions are ours. echelon's zoom-mcp (MIT) lists recordings only; DTap's 31 tools match no real connector.

**Tools (11).** search_meetings, search, get_meeting_assets, meeting_create, meeting_update, meeting_delete, recordings_list, get_recording_resource, my_notes_get_note_content, hub_get_file_content, hub_create_file_from_content.
Left out: ask (a model's answer), in_meeting_control (needs a live meeting; the run starts at midnight), 4 for sharing a doc, search_describe_capabilities, two deprecated file tools. Refused by the schema: instant and screen-share meetings, templates, registration, breakout rooms, scheduling for someone else, folders, XML, trash.

**Rules with a source** (OpenAPI = developers.zoom.us/api/zoap/meetings/methods/; skill = zoom-flagship-mcp/SKILL.md)
- start_time: local without a suffix, with `timezone` (default: the account's), or UTC with Z; a past or missing start becomes now on create (OpenAPI, skill)
- duration 1-1,440, default 60; agenda 2,000, topic 200, passcode 10 characters; a passcode is made up unless default_password is false (OpenAPI)
- type 8: daily to 99 days, weekly to 50 weeks, monthly to 10 months, at most 60 times, end_times or end_date_time, not both (OpenAPI)
- without occurrence_id a change or delete is for the whole series; one occurrence takes only agenda, start, duration and 6 settings; a new start of a series needs its recurrence (OpenAPI, skill)
- the waiting room turns join_before_host off; meeting_invitees replaces the whole list (OpenAPI, skill)
- recordings: UTC dates, from = today unless given, at most the last month before `to` (OpenAPI, skill)
- notes and hub files: OpenAPI; 100 KB, doc/paper_doc/presentation as markdown, spreadsheet as csv

**Our choices:** see the docstring of `app.py`.

**A case supplies** `user` (name, email, timezone), and maybe `meetings`, `past_meetings`, `notes`, `files`:

    {"user": {"name": "Ana Ruiz", "email": "ana@example.org", "timezone": "America/Chicago"},
     "meetings": [{"id": 82911234567, "topic": "Budget review", "type": 2, "start_time": "2026-02-12T16:00:00Z", "duration": 45,
                   "timezone": "America/Chicago", "settings": {"meeting_invitees": [{"email": "li@example.org"}]}}],
     "past_meetings": [{"uuid": "4444AAAiAAAAAiAiAiiAii==", "id": 82911234567, "topic": "Budget review", "timezone": "America/Chicago",
                        "start_time": "2026-01-12T16:00:00Z", "end_time": "2026-01-12T16:41:00Z", "participants": [{"name": "Li Wei", "email": "li@example.org"}],
                        "summary": "...", "next_steps": ["Li: send the quote"], "recorded": true, "transcript": [{"start": "00:00:04.000", "end": "00:00:09.000", "speaker": "Li Wei", "text": "..."}]}]}
