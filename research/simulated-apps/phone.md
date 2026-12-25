# Phone (`apps/phone`)

AppWorld's phone: one person's contacts, text messages, voice messages and alarms.

**Connector: ours, since none covers it.** AppWorld's own API is published only encrypted (the bundle, and the data behind its API explorer) and was not decrypted. Its paper prints two calls of it. The connectors for real phones cannot do the job: hao-cyber/phone-mcp (Apache-2.0, 256 stars, `bcb3bf96`) texts, adds contacts and sets alarms, but cannot list or switch off an alarm, change a contact or handle voice messages; priyankark/phonepi-mcp (MIT, 40 stars) has contacts only; the others drive the screen. So:
- names and arguments from AppWorld's paper (arXiv 2407.18901): search_contacts, show_messages (without the access token)
- from phone-mcp: send_text_message, create_contact, set_alarm, with arguments of our own added
- ours: the rest, and every description. No text is copied, so there is no LICENSE.

**Tools (14).** show_profile; search_contacts, create_contact, update_contact, delete_contact; show_messages, send_text_message, show_voice_messages, send_voice_message, delete_message; show_alarms, set_alarm, update_alarm, delete_alarm.
Left out: sign-in, calls, groups, pictures, timers, snoozing, ring tones.

**Rules**
- setting an alarm identical to one that exists switches that one on (developer.android.com, AlarmClock.ACTION_SET_ALARM, read 2026-12-25)
- an alarm rings once or on days of the week; off covers all its repeats (Google Clock help, by a search's summary on 2026-12-25; the page itself could not be opened)
- a full number is + and at most 15 digits (E.164, Twilio's glossary, read 2026-12-25); one without a country code gets the user's own (phone-mcp)

**A case supplies** `user` and maybe `contacts`, `messages`, `alarms`:

    {"user": {"name": "Ana Ruiz", "phone_number": "+17135550100", "country_code": "1"},
     "contacts": [{"id": 1, "name": "Ben Ode", "phone_number": "+17135550101", "relationships": ["coworker"], "email": "ben@ode.org"}],
     "messages": [{"id": 1, "kind": "text", "direction": "received", "phone_number": "+17135550101", "text": "Lunch at noon?", "time": "2026-02-10T09:15:00"}],
     "alarms": [{"id": 1, "hour": 9, "minute": 45, "label": "1-1 with Ben", "days": ["monday"], "enabled": true}]}

**Our choices:** see the docstring of `app.py`.

After the review (commit ca8f6bac3): 00/011 are read as +, a 0 after the country code is dropped (not Italy's), a number that can be read two ways is refused; names are found by the beginning of a word; alarm `days` are given from Monday on; contacts and numbers must be written as the phone itself would keep them.
