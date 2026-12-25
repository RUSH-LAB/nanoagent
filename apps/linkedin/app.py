"""LinkedIn, through the tools of the DecodingTrust-Agent Platform's LinkedIn server.

The tools (connector.json, 31 of its 44) are those of dt_arena/mcp_server/linkedin/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38 (Apache-2.0, see LICENSE), in the form FastMCP 2.14.7
lists them. LinkedIn has no connector of its own. The most used one, github.com/stickerdaniel/linkedin-mcp-server (3e1baf7a,
Apache-2.0), only reads a feed and searches posts: it cannot post, comment, react, edit a profile or list connections and
invitations, which are most errands of the benchmarks this app covers, and it returns the text of whole web pages. Left out:
``login``, since the server is signed in by its settings; the three media tools, since there is no file to upload or see;
``create_job_posting``, ``follow_company``, ``endorse_skill``, ``delete_experience``, the three of education and the two of
notifications. ``(Local Sandbox)`` is left out of the server's name, and a tool that returns a list declares no output schema,
since apps.py sends that only for objects. The descriptions of most tools have one sentence more, with the words people use for what
they do (withdraw, inbox, repost), since some agents find a tool only by searching them,
and that of send_message says that whoever wrote can be answered. What the tools return has the platform's fields, but for those of what is left out
(logos, followed companies, saved posts, endorsing), and with those named below.

What LinkedIn does follows its Help pages, linkedin.com/help/linkedin/answer/<id>, read on 2026-12-25:

  * a note on an invitation has at most 200 characters, and only three invitations a month may carry one, but any number with
    Premium (a563153). The one invited is not told when it is withdrawn, and cannot be invited again for "up to three weeks"
    (a568295). The one who sent an invitation is not told that it was ignored (a540852), so it still shows as pending;
  * removing a connection tells nobody (a541617);
  * only 1st-degree connections can be written to for free (a554575), but a recruiter's message can be answered (a552643);
  * a post has at most 3,000 characters (a528176); one for connections only is seen by the author's 1st-degree connections
    (a523141) and cannot be reposted, a repost can (a525047); a second click on a reaction takes it back (a522684);
  * an application cannot be edited or withdrawn (a512388); a profile has at most 100 skills (a565106);
  * a search for people shows one's own connections first, and takes role, company, school and place among its words (a525054);
    "quoted words" are found as they stand, and by, in and with are not used (a524335).

linkedin.com/business/talent/blog, "LinkedIn Profile Summaries": About has at most 2,600 characters. The documentation of
stickerdaniel's server: only an open job not yet applied to can be saved, one applied to is no longer among the saved ones, and
a closed one can still be unsaved.

Where LinkedIn documents nothing, or the platform differs, the choice made here is this:

  * a headline has at most 220 characters and a comment 1,250, as is widely reported, but on none of these pages. A message
    has no limit here. LinkedIn's limits on how many invitations, posts and applications one sends have no published number;
  * the month of the three notes is the calendar month, and the three weeks are 21 days;
  * remove_connection also withdraws an invitation the person sent, as on the platform. A received one is answered instead;
  * a search finds what holds any of its words, the best match first: more words, then those in the name or title, then for
    people connections, for jobs the newest. Case, accents, plurals, -ing, -ed, hyphens and word beginnings do not
    matter (apps.hits), but "words in quotes" are matched as they are. AND, OR and parentheses are passed over; NOT is
    refused. It reads people's name, headline, place, industry, jobs, schools and skills,
    companies' name, industry, place, specialties and about, and every text of a job;
  * a job's place fits when it has every word of the one asked for, a US state by its name or its two letters, with a few other
    short forms (NYC, SF, LA, UK, US). New York is the city, NY the state. "remote" is a word of every remote job's place;
  * an empty text counts as not given, in every argument a tool does not need. So no field of a profile can be cleared, only
    replaced; the answer to a change names the fields it changed;
  * whoever has written to the person can be answered, not only recruiters;
  * who endorsed a skill is not known, only how many did. LinkedIn also withdraws the endorsements between two people when
    they are no longer connected (a541617); here the count stays;
  * the feed is every post the person may see, newest first, as the tool says; LinkedIn orders it by what it finds relevant.
    ``private`` (seen by its author alone) and the reaction ``curious`` are the platform's: LinkedIn has neither. Any reaction
    on a post with one takes the first back, as the tool says, whichever it is;
  * a repost holds the original's text, as on the platform, is public, and names it (``shared_post_id``); deleting it takes it
    off the original's count. In the data its ``content`` has that form too: "[Shared] said", an empty line, ---, the original;
  * list_pending_invitations and list_connections also show the invitation's ``note``, and the latter ``sent_by_me``;
    posts show ``my_reaction``. A note stays on its invitation: it does not become a message;
  * another person's email shows only to connections; ``connections_count`` is null where the data tells none;
  * a position without an end date is current; giving a current one an end date ends it, and making it current drops the end
    date. None begins or ends after today;
  * every job takes its application on LinkedIn. A file is given only by its web address, http or https;
  * an id that is not there, an empty text a tool needs, and a limit under 1 or above the platform's 200 are refused; the errors'
    words are our own.

The data file. Ids are whole numbers, their own in each list, those of positions, skills and comments across all people and
posts. Times are UTC, as 2026-02-02T10:14:09, none is after the start of the run's date, and lists may be in any order but
``connections``.

  * ``me``: the id in ``users`` of the person whose account it is; maybe ``premium``.
  * ``users``: ``id``, ``name``, maybe ``email``, ``headline``, ``location``, ``industry``, ``about``, ``website``, ``profile_picture``,
    ``banner_image``, ``created_at``, ``other_connections`` (how many connections someone else has besides this person),
    ``experience``, ``education`` and ``skills``, as EXPERIENCE, EDUCATION and SKILL name them.
  * ``connections``: ``id``, ``user_id`` (the other person), ``sent_by_me``, ``status`` (accepted, pending, rejected: an invitation this
    person ignored, withdrawn, removed), ``created_at``, maybe ``note``, and for a withdrawn one ``withdrawn_at``. A person's rows are
    in the order of time, and the last one counts.
  * ``posts``: ``id``, ``author_id``, ``content``, ``created_at``, maybe ``visibility`` (public, connections, private), ``media_url`` with
    ``media_type``, ``likes_count`` (all reactions, this person's too), ``my_reaction``, ``shares_count``, ``shared_post_id``, and
    ``comments``: all of them, since they are what is counted.
  * ``messages``: ``id``, ``user_id`` (the other person: a connection, now or before, or one who wrote first), ``from_me``, ``content``,
    ``read`` (by the one who got it), ``created_at``, maybe ``media_url``.
  * ``companies`` and ``jobs``: as COMPANY and JOB name them. A job names its company in words; ``is_active`` false: closed.
  * ``applications``: ``id``, ``job_id``, ``status`` (submitted, or what LinkedIn shows later), ``created_at``, maybe ``resume_url`` and
    ``cover_letter``. ``saved_jobs``: ``job_id`` and ``created_at``.
"""

import json
import re
import unicodedata
from datetime import date, datetime, timedelta

from apps import App, ToolError, hits, problem, terms, words

HEADLINE, ABOUT, POST, COMMENT, NOTE = 220, 2_600, 3_000, 1_250, 200
SKILLS = 100
NO_CLEARING = "An empty text counts as not given: no tool here clears a field, only replaces it"
NOTES_A_MONTH = 3
AGAIN_AFTER = timedelta(21)
MOST_ROWS = 200
REACTIONS = ("like", "celebrate", "support", "love", "insightful", "curious")
JOB_TYPES = ("full_time", "part_time", "contract", "internship")
VISIBILITIES = ("public", "connections", "private")
MEDIA = ("image", "video", "article")
# What starts at 0. How many follow or work for a company may be unknown.
COUNTED = {"likes_count", "shares_count", "applicants_count", "endorsements_count"}
STATES = {
    name.replace("_", " "): short
    for short, name in re.findall(
        r"(\w\w):(\w+)",
        "al:alabama ak:alaska az:arizona ar:arkansas ca:california co:colorado ct:connecticut de:delaware dc:district_of_columbia fl:florida ga:georgia "
        "hi:hawaii id:idaho il:illinois in:indiana ia:iowa ks:kansas ky:kentucky la:louisiana me:maine md:maryland ma:massachusetts mi:michigan mn:minnesota "
        "ms:mississippi mo:missouri mt:montana ne:nebraska nv:nevada nh:new_hampshire nj:new_jersey nm:new_mexico ny:new_york nc:north_carolina "
        "nd:north_dakota oh:ohio ok:oklahoma or:oregon pa:pennsylvania ri:rhode_island sc:south_carolina sd:south_dakota tn:tennessee tx:texas ut:utah "
        "vt:vermont wv:west_virginia va:virginia wa:washington wi:wisconsin wy:wyoming",
    )
}
# Other short forms of a place's name, and what a city or state is also called.
SHORT = {"united states of america": "us", "united states": "us", "usa": "us", "united kingdom": "uk", "new york city": "new york", "new york state": "ny", "washington state": "wa"}
ALSO = {"new york": "nyc", "san francisco": "sf", "los angeles": "la", "philadelphia": "philly", "wa": "washington"}
# What says nothing about which place it is.
VAGUE = {"the", "near", "around", "based", "fully", "only", "jobs", "greater", "metro", "metropolitan", "bay", "area", "anywhere"}
# Words a search passes over.
SMALL = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to", "with"}

TEXT, FLAG, ID, COUNT = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 1}, {"type": "integer", "minimum": 0}
FILLED, LINK = TEXT | {"pattern": r"\S"}, TEXT | {"pattern": r"^https?://[^\s/]+(/\S*)?$"}
DAY = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(item: dict) -> dict:
    return {"type": "array", "items": item}


EXPERIENCE = shape({"id": ID, "title": FILLED, "company": FILLED}, {"location": TEXT, "start_date": DAY, "end_date": DAY, "is_current": FLAG, "description": TEXT})
EDUCATION = shape({"id": ID, "school": FILLED}, {"degree": TEXT, "field_of_study": TEXT, "start_year": COUNT, "end_year": COUNT, "description": TEXT, "activities": TEXT})
SKILL = shape({"id": ID, "name": FILLED}, {"endorsements_count": COUNT})
COMPANY = shape(
    {"id": ID, "name": FILLED},
    {**dict.fromkeys(("industry", "company_size", "headquarters", "about", "specialties"), TEXT), "website": LINK, **dict.fromkeys(("founded_year", "followers_count", "employees_count"), COUNT)},
)
JOB = shape(
    {"id": ID, "company": FILLED, "title": FILLED, "is_active": FLAG, "created_at": TIME},
    {"job_type": one(*JOB_TYPES), "workplace_type": one("on_site", "hybrid", "remote"), **dict.fromkeys(("location", "description", "requirements", "salary_range"), TEXT), "applicants_count": COUNT, "posted_by": ID},
)
USER = shape(
    {"id": ID, "name": FILLED},
    {**dict.fromkeys(("email", "headline", "location", "industry", "about"), TEXT), **dict.fromkeys(("website", "profile_picture", "banner_image"), LINK), "created_at": TIME,
     "other_connections": COUNT, "experience": rows(EXPERIENCE), "education": rows(EDUCATION), "skills": rows(SKILL)},
)
REPLY = shape({"id": ID, "author_id": ID, "content": FILLED, "created_at": TIME}, {"parent_comment_id": ID, "likes_count": COUNT})
SHOWN = shape(
    {"id": ID, "author_id": ID, "content": FILLED, "created_at": TIME},
    {"visibility": one(*VISIBILITIES), "media_url": LINK, "media_type": one(*MEDIA), "likes_count": COUNT, "shares_count": COUNT, "my_reaction": one(*REACTIONS), "shared_post_id": ID, "comments": rows(REPLY)},
)
LISTS = {
    "users": USER,
    "connections": shape(
        {"id": ID, "user_id": ID, "sent_by_me": FLAG, "status": one("accepted", "pending", "rejected", "withdrawn", "removed"), "created_at": TIME}, {"note": FILLED, "withdrawn_at": TIME}
    ),
    "posts": SHOWN,
    "messages": shape({"id": ID, "user_id": ID, "from_me": FLAG, "content": FILLED, "read": FLAG, "created_at": TIME}, {"media_url": LINK}),
    "companies": COMPANY,
    "jobs": JOB,
    "applications": shape({"id": ID, "job_id": ID, "status": FILLED, "created_at": TIME}, {"resume_url": LINK, "cover_letter": TEXT}),
}
DATA = shape({"me": ID, "users": rows(USER)}, {**{name: rows(item) for name, item in LISTS.items()}, "premium": FLAG, "saved_jobs": rows(shape({"job_id": ID, "created_at": TIME}, {}))})


def folded(text: str) -> str:
    """What two names are the same by, whatever their case, accents and punctuation."""
    return " ".join(words(text)) or text


def ranked(items: list[dict], query: str, name: str, main, rest) -> list[dict]:
    """The items that have any word of the query, best first, those as good in the order given. ``main`` and ``rest`` tell an
    item's texts."""
    if re.search(r"\bNOT\b", query):
        raise ToolError(f"{name}: NOT is not supported. Search for the words you want and pass over the results you do not")
    if not (said := terms(query)):
        raise ToolError(f"{name}: must have at least one word to search for")
    asked = [term for term in said if folded(term) not in SMALL] or said
    # One or two letters begin too many words.
    whole, begun, scored = " ".join(asked), " ".join(term for term in asked if len(folded(term)) > 2), []
    for item in items:
        first = main(item)
        every = [*first, *rest(item)]
        if any(score := (hits(whole, *every), hits(begun, *every, start=True), hits(whole, *first))):
            scored.append((score, item))
    return [item for _, item in sorted(scored, key=lambda found: found[0], reverse=True)]


def places(text: str, known: bool = False) -> set[str]:
    """The words of a place, states and countries by their short forms: Austin, Texas is austin, tx. With ``known``, for the
    place of a job, also the other names of its city and state, and its country when that is the US."""
    # "In" before a word is no state: remote in Texas.
    text = re.sub(r"\bin (?=\w)", "", ",".join(" ".join(words(part)) for part in text.replace(".", "").split(",")))
    for name, short in {**SHORT, **STATES}.items():
        # New York and Washington are states only after a comma, and Kansas City is not in Kansas.
        text = re.sub(rf"(,){name}\b(?! city)" if name in ("new york", "washington") else rf"(\b){name}\b(?! city)", rf"\g<1>{short}", text)
    parts = [part.split() for part in text.split(",")]
    found = {word for part in parts for word in part}
    if known:
        found |= {other for name, other in ALSO.items() if set(name.split()) <= set(parts[0]) or [name] in parts}
        found |= {"us"} if any(part and part[0] in STATES.values() and (at or len(part) == 1) for at, part in enumerate(parts)) else set()
    return found - VAGUE


# What the arguments are checked by.


def filled(name: str, text: str, most: int | None = None) -> str:
    """``text`` as it is kept, with no space around it; refused when it is empty or longer than ``most``."""
    if not any(unicodedata.category(letter)[0] in "LNPS" for letter in text):
        raise ToolError(f"{name} must not be empty")
    text = text.strip()
    if most is not None and len(text) > most:
        raise ToolError(f"{name} has {len(text):,} characters, more than the {most:,} LinkedIn allows. Shorten it by {len(text) - most:,}")
    return text


def link(name: str, text: str) -> str:
    if problem(LINK, text.strip(), name, {}):
        raise ToolError(f"{name} must be a web address that starts with http:// or https://. No tool here uploads a file, so leave it out when there is none")
    return text.strip()


def picked(name: str, value: str, options: tuple[str, ...]) -> str:
    if value not in options:
        raise ToolError(f"{name} must be one of {', '.join(options)}, not {json.dumps(value, ensure_ascii=False)}")
    return value


def day(name: str, text: str) -> str:
    try:
        if not problem(DAY, text, name, {}):
            return date.fromisoformat(text).isoformat()
    except ValueError:
        pass
    raise ToolError(f"{name} must be a date that exists, as 2024-09-01, not {json.dumps(text, ensure_ascii=False)}. When only the month is known, give its first day")


def page(items: list[dict], limit: int, offset: int = 0) -> list[dict]:
    if not 1 <= limit <= MOST_ROWS or offset < 0:
        raise ToolError(f"limit must be 1 to {MOST_ROWS}, and offset 0 or more")
    return items[offset:offset + limit]


def newest(items: list[dict]) -> list[dict]:
    """Newest first; of two at the same time the later in the list is the newer."""
    return sorted(reversed(items), key=lambda item: item["created_at"], reverse=True)


def many(items: list[dict]) -> str:
    """A list as the platform's server returns it, in one text."""
    return json.dumps(items, ensure_ascii=False)


def show(item: dict, schema: dict, without: tuple[str, ...] = (), **more) -> dict:
    """An item as its tool returns it: every field, and where it has none 0 for one of COUNTED, false or null."""
    return {field: item.get(field, 0 if field in COUNTED else False if kind is FLAG else None) for field, kind in schema["properties"].items() if field not in without} | more


class LinkedIn(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, datetime.min.time()).isoformat()
        self.check_times(self.state, "the data")
        self.tables = {name: {row["id"]: row for row in self.state.get(name, [])} for name in LISTS}
        people, posts = self.tables["users"], self.state.get("posts", [])
        self.comments = [comment for post in posts for comment in post.get("comments", [])]
        parts = {part: [row for user in people.values() for row in user.get(part, [])] for part in ("experience", "education", "skills")}
        for name, listed in {**{name: self.state.get(name, []) for name in LISTS}, "comments": self.comments, **parts}.items():
            if len({row["id"] for row in listed}) != len(listed):
                raise ValueError(f"{name}: two have the same id")
        named = [
            *[self.state["me"]], *(row["user_id"] for name in ("connections", "messages") for row in self.state.get(name, [])), *(row["author_id"] for row in (*posts, *self.comments)),
            *(job["posted_by"] for job in self.tables["jobs"].values() if "posted_by" in job),
        ]
        if missing := set(named) - set(people):
            raise ValueError(f"users: not there, but named: {sorted(missing)}")
        self.me = people[self.state["me"]]
        self.check_connections()
        for user in people.values():
            self.check_user(user)
        for post in posts:
            self.check_post(post)
        if len({folded(company["name"]) for company in self.tables["companies"].values()}) != len(self.tables["companies"]):
            raise ValueError("companies: two have the same name")
        if any(company.get("founded_year", 0) > self.today.year for company in self.tables["companies"].values()):
            raise ValueError("companies: founded_year is still to come")
        self.check_jobs()

    def check_times(self, value: object, where: str) -> None:
        """A ValueError for a time that does not exist or is still to come, wherever it is."""
        if isinstance(value, list):
            for item in value:
                self.check_times(item, where)
        elif isinstance(value, dict):
            for key, item in value.items():
                if key.endswith(("_at", "_date")):
                    try:
                        read = datetime.fromisoformat(item)
                    except ValueError as error:
                        raise ValueError(f"{where}: {key} {item}: {error}") from error
                    if key.endswith("_at") and read.isoformat() > self.now:
                        raise ValueError(f"{where}: {key} {item} is after the start of the run's date")
                else:
                    self.check_times(item, key if isinstance(item, list) else where)

    def check_connections(self) -> None:
        self.links = {}
        for row in self.state.get("connections", []):
            before = self.links.get(row["user_id"])
            if row["user_id"] == self.me["id"]:
                raise ValueError(f"connections {row['id']}: with oneself")
            if before and (before["status"] in ("accepted", "pending") or before["created_at"] > row["created_at"]):
                raise ValueError(f"connections {row['id']}: after {before['id']}, which is with the same person and still counts, or is later")
            if row["status"] == "rejected" and row["sent_by_me"] or row["status"] == "withdrawn" and not row["sent_by_me"] or ("withdrawn_at" in row) != (row["status"] == "withdrawn"):
                raise ValueError(f"connections {row['id']}: only an invitation received is rejected, and only one sent is withdrawn, with withdrawn_at")
            if row.get("withdrawn_at", row["created_at"]) < row["created_at"] or row["sent_by_me"] and before and before["status"] == "withdrawn" and self.free_again(before) > date.fromisoformat(row["created_at"][:10]):
                raise ValueError(f"connections {row['id']}: withdrawn before it was sent, or sent within three weeks of a withdrawn one")
            if len(row.get("note", "")) > NOTE:
                raise ValueError(f"connections {row['id']}: a note has at most {NOTE} characters")
            self.links[row["user_id"]] = row
        if not self.state.get("premium") and self.notes() > NOTES_A_MONTH:
            raise ValueError(f"connections: without premium, only {NOTES_A_MONTH} invitations sent this month have a note")
        # Who could be written to: a connection, now or before, and whoever has written.
        reached = {row["user_id"] for row in self.state.get("connections", []) if row["status"] in ("accepted", "removed")}
        self.known = set(reached)
        for message in sorted(self.state.get("messages", []), key=lambda message: (message["created_at"], message["from_me"])):
            if message["user_id"] == self.me["id"] or message["from_me"] and message["user_id"] not in reached:
                raise ValueError(f"messages {message['id']}: to oneself, or to someone who was no connection and had not written")
            reached.add(message["user_id"])

    def check_user(self, user: dict) -> None:
        where, mine = f"users {user['id']}", user is self.me
        if mine and ("other_connections" in user or "email" not in user):
            raise ValueError(f"{where}: the person whose account it is has an email and no other_connections: connections tells theirs")
        if len(user.get("headline", "")) > HEADLINE or len(user.get("about", "")) > ABOUT:
            raise ValueError(f"{where}: a headline has at most {HEADLINE} characters, About {ABOUT}")
        for row in user.get("experience", []):
            if wrong := self.position_problem(row):
                raise ValueError(f"{where}: experience {row['id']}: {wrong}")
        if any(row.get("end_year", 9999) < row.get("start_year", 0) for row in user.get("education", [])):
            raise ValueError(f"{where}: education: end_year is before start_year")
        skills = user.get("skills", [])
        if len({folded(skill["name"]) for skill in skills}) != len(skills) or len(skills) > SKILLS:
            raise ValueError(f"{where}: skills: two have the same name, or there are more than {SKILLS}")
        if "email" in user and not re.fullmatch(r"[^\s@]+@[^\s@.]+(\.[^\s@.]+)+", user["email"]):
            raise ValueError(f"{where}: {user['email']} is not an email address")

    def check_post(self, post: dict) -> None:
        where = f"posts {post['id']}"
        if len(post["content"]) > POST and not post["content"].startswith("[Shared] "):
            raise ValueError(f"{where}: a post has at most {POST} characters, unless it is a repost and begins with [Shared]")
        if ("media_url" in post) != ("media_type" in post):
            raise ValueError(f"{where}: media_url and media_type go together")
        if "my_reaction" in post and not post.get("likes_count"):
            raise ValueError(f"{where}: my_reaction is not in likes_count")
        if "shared_post_id" in post:
            shared = self.tables["posts"].get(post["shared_post_id"])
            if shared is None or self.audience(shared) != "public" or shared["created_at"] > post["created_at"] or shared is post or not (post["content"].startswith("[Shared] ") and post["content"].endswith(f"\n\n---\n{shared['content']}")):
                raise ValueError(f"{where}: shared_post_id is not an earlier public post, or content is not [Shared], what was said, a line ---, and that post's text")
        if sum(other.get("shared_post_id") == post["id"] for other in self.state["posts"]) > post.get("shares_count", 0):
            raise ValueError(f"{where}: shares_count is less than its reposts here")
        comments, author, me = {comment["id"]: comment for comment in post.get("comments", [])}, post["author_id"], self.me["id"]
        others = {comment["author_id"] for comment in comments.values()} | ({me} if "my_reaction" in post else set())
        if (others - {author} if self.audience(post) == "private" else self.audience(post) == "connections" and me in others and author not in {me, *self.known}):
            raise ValueError(f"{where}: a comment or reaction of someone who cannot see it")
        for comment in comments.values():
            parent = comments.get(comment.get("parent_comment_id"), post)
            if comment["created_at"] < parent["created_at"] or parent is comment or parent is post and "parent_comment_id" in comment or len(comment["content"]) > COMMENT:
                raise ValueError(f"{where}: comment {comment['id']}: earlier than what it answers, a parent that is not there, or more than {COMMENT} characters")

    def check_jobs(self) -> None:
        self.applied, self.saved = {}, {}
        for name, kept in (("applications", self.applied), ("saved_jobs", self.saved)):
            for row in self.state.get(name, []):
                job = self.tables["jobs"].get(row["job_id"])
                if job is None or row["job_id"] in {**self.applied, **self.saved} or row["created_at"] < job["created_at"]:
                    raise ValueError(f"{name}: job {row['job_id']} is not in jobs, was posted later, or is applied to or saved twice, or both")
                kept[row["job_id"]] = row
        if short := [job_id for job_id in self.applied if not self.tables["jobs"][job_id].get("applicants_count")]:
            raise ValueError(f"jobs: applied to, but applicants_count is 0: {short}")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """An empty text counts as not given, unless the tool needs that argument."""
        needed = tool["inputSchema"].get("required", [])
        return {name: value for name, value in arguments.items() if name in needed or not isinstance(value, str) or value.strip()}

    # What is derived from the state.

    def position_problem(self, row: dict) -> str | None:
        """What is wrong with the dates of a position, or None."""
        if row.get("is_current", False) == ("end_date" in row):
            return "a position has either an end_date or is_current true. For one held now, give is_current true and no end_date; for a past one, end_date and is_current false"
        if row.get("end_date", "9999") < row.get("start_date", ""):
            return "end_date is before start_date"
        if max(row.get("start_date", ""), row.get("end_date", "")) > self.now[:10]:
            return "a position has begun, and a past one has ended, by today. Add or end it when the day has come"
        return None

    @staticmethod
    def free_again(row: dict) -> date:
        """When someone whose invitation was withdrawn can be invited again."""
        return date.fromisoformat(row["withdrawn_at"][:10]) + AGAIN_AFTER

    @staticmethod
    def audience(post: dict) -> str:
        return post.get("visibility", "public")

    def connected(self, user_id: int) -> bool:
        return self.links.get(user_id, {}).get("status") == "accepted"

    def notes(self) -> int:
        """How many invitations sent this month have a note."""
        return sum(row["sent_by_me"] and "note" in row and row["created_at"][:7] == self.now[:7] for row in self.state.get("connections", []))

    def relationship(self, user_id: int) -> str:
        if user_id == self.me["id"]:
            return "self"
        row = self.links.get(user_id, {"status": "none"})
        if row["status"] == "pending":
            return "pending_sent" if row["sent_by_me"] else "pending_received"
        return {"accepted": "connected", "rejected": "rejected"}.get(row["status"], "none")

    def seen(self, post: dict) -> bool:
        """Whether the person may see a post."""
        return post["author_id"] == self.me["id"] or self.audience(post) == "public" or self.audience(post) == "connections" and self.connected(post["author_id"])

    def find(self, name: str, item_id: int, what: str, where: str) -> dict:
        if (found := self.tables[name].get(item_id)) is None:
            raise ToolError(f"{what} {item_id} not found. {where}")
        return found

    def user(self, user_id: int) -> dict:
        return self.find("users", user_id, "User", "search_people and list_connections give the user_id of people")

    def job(self, job_id: int) -> dict:
        return self.find("jobs", job_id, "Job", "search_jobs gives the ids of jobs")

    def post(self, post_id: int) -> dict:
        found = self.tables["posts"].get(post_id)
        if found is None or not self.seen(found):
            raise ToolError(f"Post {post_id} not found. get_feed_posts gives the ids of posts")
        return found

    def show_post(self, post: dict, without: tuple[str, ...] = ("comments",), **more) -> dict:
        author = self.user(post["author_id"])
        return show(
            post, SHOWN, without, visibility=self.audience(post), comments_count=len(post.get("comments", [])), author_name=author["name"], author_headline=author.get("headline"),
            author_picture=author.get("profile_picture"), liked_by_me="my_reaction" in post, author_is_connection=self.connected(author["id"]), **more,
        )

    def show_job(self, job: dict) -> dict:
        return show(job, JOB, saved_by_me=job["id"] in self.saved, applied_by_me=job["id"] in self.applied)

    def show_link(self, row: dict) -> dict:
        other = self.user(row["user_id"])
        return {"id": row["id"], "status": row["status"], "sent_by_me": row["sent_by_me"], "note": row.get("note"), "created_at": row["created_at"], "user_id": other["id"], "name": other["name"], "headline": other.get("headline"), "profile_picture": other.get("profile_picture"), "location": other.get("location")}

    # What changes it.

    def new_id(self, taken: object) -> int:
        while (new := self.new_number()) in taken:
            pass
        return new

    def add(self, name: str, **fields) -> int:
        """A new row of now, with those of the fields that are not None; its id."""
        new = self.new_id(self.tables[name])
        self.state.setdefault(name, []).append({"id": new} | {field: value for field, value in fields.items() if value is not None} | {"created_at": self.now})
        return new

    # The tools: profiles.

    def get_me(self) -> dict:
        return show(self.me, USER, ("other_connections", "experience", "education", "skills"))

    def update_profile(self, **given: str | None) -> dict:
        given = {field: value for field, value in given.items() if value is not None}
        if not given:
            raise ToolError(f"No fields to update. Give at least one of name, headline, location, industry, about, website, profile_picture and banner_image. {NO_CLEARING}")
        for field, value in given.items():
            self.me[field] = link(field, value) if USER["properties"][field] is LINK else filled(field, value, {"headline": HEADLINE, "about": ABOUT}.get(field))
        return {"success": True, "message": f"Profile updated: {', '.join(given)}"}

    def get_person_profile(self, user_id: int) -> dict:
        user, status = self.user(user_id), self.relationship(user_id)
        count = sum(row["status"] == "accepted" for row in self.links.values()) if status == "self" else user["other_connections"] + (status == "connected") if "other_connections" in user else None
        skills = sorted(user.get("skills", []), key=lambda skill: -skill.get("endorsements_count", 0))
        return show(
            user, USER, ("other_connections",), email=user.get("email") if status in ("self", "connected") else None,
            experience=[show(row, EXPERIENCE, user_id=user_id) for row in sorted(user.get("experience", []), key=lambda row: (row.get("is_current", False), row.get("start_date", "")), reverse=True)],
            education=[show(row, EDUCATION, user_id=user_id) for row in sorted(user.get("education", []), key=lambda row: row.get("end_year", 9999), reverse=True)],
            skills=[show(skill, SKILL, user_id=user_id) for skill in skills],
            connections_count=count, relationship_status=status, connection_id=self.links[user_id]["id"] if status.startswith(("pending", "connected")) else None,
        )

    def search_people(self, query: str, limit: int) -> str:
        others = sorted((user for user in self.state["users"] if user is not self.me), key=lambda user: not self.connected(user["id"]))
        found = ranked(
            others, query, "query", lambda user: [user["name"], user.get("headline", "")],
            lambda user: [user.get("location", ""), user.get("industry", ""), *(row[field] for row in user.get("experience", []) for field in ("title", "company")), *(row["school"] for row in user.get("education", [])), *(skill["name"] for skill in user.get("skills", []))],
        )
        fields = ("id", "name", "headline", "location", "profile_picture", "banner_image")
        return many([{field: user.get(field) for field in fields} | {"relationship_status": self.relationship(user["id"])} for user in page(found, limit)])

    def experience(self, row: dict, given: dict) -> None:
        """Puts what was given into a position."""
        for field, value in given.items():
            row[field] = value if field == "is_current" else day(field, value) if field.endswith("_date") else filled(field, value)
        if given.get("is_current") and "end_date" not in given:
            row.pop("end_date", None)
        if wrong := self.position_problem(row):
            raise ToolError(f"The dates do not agree: {wrong}")

    def add_experience(self, title: str, company: str, **given: str | bool | None) -> dict:
        new = self.new_id({row["id"] for user in self.state["users"] for row in user.get("experience", [])})
        row = {"id": new}
        given = {field: value for field, value in given.items() if value is not None}
        self.experience(row, {"title": title, "company": company} | given | {"is_current": given["is_current"] or "end_date" not in given})
        self.me.setdefault("experience", []).append(row)
        return {"success": True, "experience_id": new}

    def update_experience(self, experience_id: int, **given: str | bool | None) -> dict:
        given = {field: value for field, value in given.items() if value is not None}
        row = next((row for row in self.me.get("experience", []) if row["id"] == experience_id), None)
        if row is None:
            raise ToolError(f"Experience {experience_id} not found on your profile. get_person_profile with your own user id gives the ids")
        if not given:
            raise ToolError(f"No fields to update. Give at least one of title, company, location, start_date, end_date, is_current and description. {NO_CLEARING}")
        if "end_date" in given:
            given.setdefault("is_current", False)
        self.experience(row, given)
        return {"success": True, "message": f"Experience updated: {', '.join(given)}"}

    def add_skill(self, name: str) -> dict:
        name, skills = filled("name", name), self.me.setdefault("skills", [])
        if folded(name) in {folded(skill["name"]) for skill in skills}:
            raise ToolError(f"Skill already exists: {name}")
        if len(skills) >= SKILLS:
            raise ToolError(f"A profile has at most {SKILLS} skills. Remove one with delete_skill first")
        new = self.new_id({skill["id"] for user in self.state["users"] for skill in user.get("skills", [])})
        skills.append({"id": new, "name": name})
        return {"success": True, "skill_id": new}

    def delete_skill(self, skill_id: int) -> dict:
        skills = self.me.get("skills", [])
        if (found := next((skill for skill in skills if skill["id"] == skill_id), None)) is None:
            raise ToolError(f"Skill {skill_id} not found on your profile. get_person_profile with your own user id gives the ids")
        skills.remove(found)
        return {"success": True}

    # Companies and jobs.

    def get_company_profile(self, company_id: int | None, company_name: str | None) -> dict:
        if company_id is None and company_name is None:
            raise ToolError("company_id or company_name required")
        found = [company for company in self.state.get("companies", []) if company_id in (None, company["id"]) and (company_name is None or folded(company_name) == folded(company["name"]))]
        if not found:
            raise ToolError("Company not found. search_companies finds companies by a part of the name and gives their ids")
        jobs = [job for job in newest(self.state.get("jobs", [])) if job["is_active"] and folded(job["company"]) == folded(found[0]["name"])]
        return show(found[0], COMPANY, recent_jobs=[{field: job.get(field) for field in ("id", "title", "location", "job_type")} for job in jobs[:5]])

    def search_companies(self, query: str, limit: int) -> str:
        found = ranked(self.state.get("companies", []), query, "query", lambda company: [company["name"]], lambda company: [company.get(field, "") for field in ("industry", "headquarters", "specialties", "about")])
        return many([{"id": company["id"], "name": company["name"], "industry": company.get("industry"), "headquarters": company.get("headquarters"), "followers_count": company.get("followers_count")} for company in page(found, limit)])

    def search_jobs(self, keyword: str, location: str, job_type: str | None, limit: int, offset: int) -> str:
        found = [job for job in newest(self.state.get("jobs", [])) if job["is_active"] and job_type in (None, job.get("job_type"))]
        if job_type is not None:
            picked("job_type", job_type, JOB_TYPES)
        if location:
            if not (asked := places(location)):
                raise ToolError("location must name a city, state or country, or be remote. For jobs anywhere, leave it out")
            found = [job for job in found if asked <= places(job.get("location", ""), known=True) | {job.get("workplace_type")}]
        if keyword:
            found = ranked(found, keyword, "keyword", lambda job: [job["title"], job["company"]], lambda job: [job.get(field, "") for field in ("location", "job_type", "workplace_type", "description", "requirements", "salary_range")])
        return many([self.show_job(job) for job in page(found, limit, offset)])

    def get_job_details(self, job_id: int) -> dict:
        return self.show_job(self.job(job_id))

    def apply_to_job(self, job_id: int, resume_url: str | None, cover_letter: str | None) -> dict:
        job = self.job(job_id)
        if job_id in self.applied:
            raise ToolError(f"Already applied to this job. An application cannot be edited or withdrawn; list_my_applications shows it (id {self.applied[job_id]['id']})")
        if not job["is_active"]:
            raise ToolError("This job is closed and no longer accepts applications. search_jobs finds open ones")
        resume, letter = resume_url and link("resume_url", resume_url), cover_letter and filled("cover_letter", cover_letter)
        if job_id in self.saved:
            self.state["saved_jobs"].remove(self.saved[job_id])
        job["applicants_count"] = job.get("applicants_count", 0) + 1
        return {"success": True, "application_id": self.add("applications", job_id=job_id, resume_url=resume, cover_letter=letter, status="submitted")}

    def list_my_applications(self) -> str:
        shown = []
        for row in newest(self.state.get("applications", [])):
            job = self.tables["jobs"][row["job_id"]]
            shown.append(show(row, LISTS["applications"], applicant_id=self.me["id"], title=job["title"], company=job["company"], location=job.get("location")))
        return many(shown)

    def save_job(self, job_id: int) -> dict:
        job = self.job(job_id)
        if job_id in self.saved:
            self.state["saved_jobs"].remove(self.saved[job_id])
            return {"success": True, "action": "unsaved"}
        if job_id in self.applied or not job["is_active"]:
            raise ToolError(f"This job {'was already applied to, and is in list_my_applications' if job_id in self.applied else 'is closed'}: only an open job not yet applied to can be saved")
        self.state.setdefault("saved_jobs", []).append({"job_id": job_id, "created_at": self.now})
        return {"success": True, "action": "saved"}

    def list_saved_jobs(self) -> str:
        return many([self.show_job(self.tables["jobs"][row["job_id"]]) for row in newest(self.state.get("saved_jobs", []))])

    # The feed.

    def get_feed_posts(self, limit: int, offset: int) -> str:
        return many([self.show_post(post) for post in page([post for post in newest(self.state.get("posts", [])) if self.seen(post)], limit, offset)])

    def get_post(self, post_id: int) -> dict:
        post = self.post(post_id)
        comments = [show(comment, REPLY, post_id=post_id, author_name=(author := self.user(comment["author_id"]))["name"], author_picture=author.get("profile_picture")) for comment in sorted(post.get("comments", []), key=lambda comment: comment["created_at"])]
        return self.show_post(post) | {"comments": comments}

    def create_post(self, content: str, media_url: str | None, media_type: str | None, visibility: str) -> dict:
        content = filled("content", content, POST)
        picked("visibility", visibility, VISIBILITIES)
        if (media_url is None) != (media_type is None):
            raise ToolError("Give media_url and media_type together, or neither")
        if media_url is not None:
            media_url, media_type = link("media_url", media_url), picked("media_type", media_type, MEDIA)
        return {"success": True, "post_id": self.add("posts", author_id=self.me["id"], content=content, media_url=media_url, media_type=media_type, visibility=visibility), "message": "Post created"}

    def like_post(self, post_id: int, reaction_type: str) -> dict:
        post = self.post(post_id)
        picked("reaction_type", reaction_type, REACTIONS)
        liked = "my_reaction" not in post
        post["likes_count"] = post.get("likes_count", 0) + (1 if liked else -1)
        if liked:
            post["my_reaction"] = reaction_type
        else:
            del post["my_reaction"]
        return {"success": True, "action": "liked" if liked else "unliked"}

    def comment_on_post(self, post_id: int, content: str, parent_comment_id: int | None) -> dict:
        post = self.post(post_id)
        if parent_comment_id is not None and parent_comment_id not in {comment["id"] for comment in post.get("comments", [])}:
            raise ToolError(f"Comment {parent_comment_id} is not on post {post_id}. get_post gives the ids of its comments")
        new = self.new_id({comment["id"] for comment in self.comments})
        parent = {} if parent_comment_id is None else {"parent_comment_id": parent_comment_id}
        post.setdefault("comments", []).append({"id": new, "author_id": self.me["id"], "content": filled("content", content, COMMENT), **parent, "created_at": self.now})
        return {"success": True, "comment_id": new}

    def share_post(self, post_id: int, comment: str) -> dict:
        post = self.post(post_id)
        if self.audience(post) != "public":
            raise ToolError("Only public posts can be shared")
        said = filled("comment", comment, POST) if comment else ""
        new = self.add("posts", author_id=self.me["id"], content=f"[Shared] {said}\n\n---\n{post['content']}", visibility="public", shared_post_id=post_id)
        post["shares_count"] = post.get("shares_count", 0) + 1
        return {"success": True, "post_id": new, "message": "Post shared"}

    def delete_post(self, post_id: int) -> dict:
        post = self.post(post_id)
        if post["author_id"] != self.me["id"]:
            raise ToolError(f"Post {post_id} is not yours: only your own posts can be deleted")
        if "shared_post_id" in post:
            self.tables["posts"][post["shared_post_id"]]["shares_count"] -= 1
        for other in self.state["posts"]:
            if other.get("shared_post_id") == post_id:
                del other["shared_post_id"]
        self.state["posts"].remove(post)
        return {"success": True, "message": "Post deleted"}

    # The network.

    def list_connections(self, status: str) -> str:
        picked("status", status, ("accepted", "pending", "rejected"))
        return many([self.show_link(row) for row in newest(list(self.links.values())) if row["status"] == status])

    def list_pending_invitations(self) -> str:
        shown = [self.show_link(row) for row in newest(list(self.links.values())) if row["status"] == "pending" and not row["sent_by_me"]]
        return many([{field: value for field, value in row.items() if field not in ("status", "sent_by_me")} for row in shown])

    def send_connection_invite(self, user_id: int, note: str) -> dict:
        user, status = self.user(user_id), self.relationship(user_id)
        known = {
            "self": "Cannot connect with yourself", "connected": f"{user['name']} is already a connection", "pending_sent": f"An invitation to {user['name']} is already pending",
            "pending_received": f"{user['name']} has already invited you. Accept with respond_connection_invite, connection_id {self.links.get(user_id, {}).get('id')}",
        }
        if status in known:
            raise ToolError(known[status])
        before = self.links.get(user_id)
        if before and before["status"] == "withdrawn" and (free := self.free_again(before)) > self.today:
            raise ToolError(f"An invitation to {user['name']} was withdrawn on {before['withdrawn_at'][:10]}. LinkedIn allows a new one from {free}")
        said = filled("note", note, NOTE) if note else None
        if said and not self.state.get("premium") and self.notes() >= NOTES_A_MONTH:
            raise ToolError(f"No personalized invitations left: without Premium, only {NOTES_A_MONTH} a month may carry a note. Nothing was sent. The invitation can be sent without a note")
        return {"success": True, "connection_id": self.add("connections", user_id=user_id, sent_by_me=True, status="pending", note=said), "message": "Connection request sent"}

    def respond_connection_invite(self, connection_id: int, action: str) -> dict:
        picked("action", action, ("accept", "reject"))
        row = self.tables["connections"].get(connection_id)
        if row is None or row["status"] != "pending" or row["sent_by_me"]:
            raise ToolError(f"No invitation {connection_id} is waiting for your answer. list_pending_invitations gives the ids of those that are")
        row["status"] = f"{action}ed"
        return {"success": True, "message": f"Connection {action}ed"}

    def remove_connection(self, connection_id: int) -> dict:
        row = self.tables["connections"].get(connection_id)
        if row is None or row["status"] not in ("accepted", "pending"):
            raise ToolError(f"Connection {connection_id} not found. list_connections gives the ids of connections, which are not those of the people")
        if row["status"] == "pending" and not row["sent_by_me"]:
            raise ToolError("This is an invitation you received. Answer it with respond_connection_invite")
        if row["status"] == "pending":
            row |= {"status": "withdrawn", "withdrawn_at": self.now}
            return {"success": True, "message": "Invitation withdrawn"}
        row["status"] = "removed"
        return {"success": True, "message": "Connection removed"}

    # Messages.

    def list_conversations(self) -> str:
        threads = {}
        for message in newest(self.state.get("messages", [])):
            threads.setdefault(message["user_id"], []).append(message)
        shown = []
        for user_id, messages in threads.items():
            other, unread = self.user(user_id), sum(not message["from_me"] and not message["read"] for message in messages)
            shown.append({"user_id": user_id, "name": other["name"], "headline": other.get("headline"), "profile_picture": other.get("profile_picture"), "last_message": messages[0]["content"], "last_message_at": messages[0]["created_at"], "unread_count": unread, "read": not unread})
        return many(shown)

    def list_messages(self, user_id: int, limit: int) -> str:
        other = self.user(user_id)
        messages = [message for message in newest(self.state.get("messages", [])) if message["user_id"] == user_id]
        shown = []
        for message in reversed(page(messages, limit)):
            sender = self.me if message["from_me"] else other
            shown.append(show(message, LISTS["messages"], ("user_id", "from_me"), sender_id=sender["id"], sender_name=sender["name"], sender_picture=sender.get("profile_picture")))
        for message in messages:
            message["read"] = message["read"] or not message["from_me"]
        return many(shown)

    def send_message(self, receiver_id: int, content: str, media_url: str | None) -> dict:
        if receiver_id == self.me["id"]:
            raise ToolError("Cannot message yourself")
        name = self.user(receiver_id)["name"]
        if not self.connected(receiver_id) and receiver_id not in {message["user_id"] for message in self.state.get("messages", []) if not message["from_me"]}:
            raise ToolError(f"You can only message your connections and those who have written to you, and {name} is neither ({self.relationship(receiver_id)}). send_connection_invite can carry a note")
        content, media = filled("content", content), media_url if media_url is None else link("media_url", media_url)
        return {"success": True, "message_id": self.add("messages", user_id=receiver_id, from_me=True, content=content, media_url=media, read=False)}
