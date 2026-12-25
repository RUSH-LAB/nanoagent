"""WeCom (企业微信) group robots, which only post to their groups, through the connector wecom-bot-mcp-server.

The tools (connector.json, 4 of its 6), what they return and their errors are those of https://github.com/loonghao/wecom-bot-mcp-server
v0.11.2, commit c2489b0 (MIT, see LICENSE), as the MCP SDK 1.25.0, which it uses, lists them. Left out are send_wecom_image and
send_wecom_file, which read a file of the agent's machine: an app here cannot. Their names are taken out of the connector's instructions, and out of
what list_wecom_bots answers. No tool reads the group. After the words of an error, what to do instead is ours.

What WeCom takes follows its page (developer.work.weixin.qq.com/document/path/99110, last changed 2025-08-07, read on 2026-12-25):

  * a message in markdown or markdown_v2 has at most 4096 bytes in UTF-8; <@userid> mentions someone in markdown, and only there;
  * a card opens a link (type 1, with a url) or a mini program (type 2, with an appid) when it is clicked;
  * a text_notice needs a title or a sub_title_text, a news_notice a title and an image, whose aspect_ratio is 1.3 to 2.25;
  * a card has at most 6 horizontal contents, 4 vertical ones and 3 links to jump to, each with the fields listed there.

What neither settles, and the choice made here:

  * refused, though WeCom would drop it and say done: a field its page does not list, and mentioned_list or mentioned_mobile_list, which a
    markdown message does not use, and a url, appid, pagepath or userid beside a type that does not use it, or no type;
  * kept as it is: <@userid> in markdown_v2, the default, is sent and mentions nobody, as the tool's description warns. So where someone is to be
    mentioned, a verifier must check a message's ``type`` as well as its text;
  * a blank text and an empty list or object in a card count as left out; the connector drops the last two;
  * the 4096 bytes are of the text as given, though the connector sends more: a backslash before each " and \\, and in markdown_v2 before each /;
  * refused too: a message in which nothing can be seen, a link that does not begin with http:// or https://, and a file in a card, as none can be uploaded;
  * a mention of someone who is not in the group is sent, as nothing tells the connector who is;
  * the lengths the page only advises, such as 26 characters for a title, are not enforced, nor is the limit of 20 messages a minute, as no time passes here.

The data file:

  * ``bots``: {id, name}, maybe ``description``: what the agent sees of each, so say there which group it posts to. The ids are in lower case;
    one is ``default``, whose messages are those without a ``bot_id``;
  * ``messages``, what the bots posted, in order, at first mostly []: {bot, type, content}. For ``type`` markdown and markdown_v2 ``content`` is the text as the
    agent gave it (the connector still rewrites list marks, quotes and slashes on the way); for text_notice and news_notice it is the card in
    WeCom's form: {main_title, card_action}, a news_notice also card_image, and maybe source, emphasis_content, quote_area and the others.
"""

import json
import unicodedata

from apps import App, ToolError, problem

LONGEST = 4096  # bytes in a message
TEXT = {"type": "string"}
LINK = TEXT | {"pattern": r"^https?://\S+$"}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def some(items: dict, most: int) -> dict:
    return {"type": "array", "items": items, "maxItems": most}


def one_of(*values: int) -> dict:
    return {"type": "integer", "enum": list(values)}


# What each type of click needs beside it.
CLICKS = {0: None, 1: "url", 2: "appid", 3: "userid"}
CLICK = {"url": LINK, "appid": TEXT, "pagepath": TEXT}
# The parts of a card, in the order of WeCom's page, and whether each type of card has them.
PARTS = {
    "source": shape({}, icon_url=LINK, desc=TEXT, desc_color=one_of(0, 1, 2, 3)),
    "main_title": shape({}, title=TEXT, desc=TEXT),
    "emphasis_content": shape({}, title=TEXT, desc=TEXT),
    "card_image": shape({"url": LINK}, aspect_ratio={"type": "number", "minimum": 1.3, "maximum": 2.25}),
    "image_text_area": shape({"image_url": LINK}, type=one_of(0, 1, 2), title=TEXT, desc=TEXT, **CLICK),
    "quote_area": shape({}, type=one_of(0, 1, 2), title=TEXT, quote_text=TEXT, **CLICK),
    "sub_title_text": TEXT,
    "vertical_content_list": some(shape({"title": TEXT}, desc=TEXT), 4),
    "horizontal_content_list": some(shape({"keyname": TEXT}, value=TEXT, type=one_of(0, 1, 3), url=LINK, userid=TEXT), 6),
    "jump_list": some(shape({"title": TEXT}, type=one_of(0, 1, 2), **CLICK), 3),
    "card_action": shape({"type": one_of(1, 2)}, **CLICK),
}
NEEDED = ("main_title", "card_action")
CARDS = {
    "text_notice": shape({key: PARTS[key] for key in NEEDED}, **{key: PARTS[key] for key in ("source", "emphasis_content", "quote_area", "sub_title_text", "horizontal_content_list", "jump_list")}),
    "news_notice": shape({key: PARTS[key] for key in (*NEEDED, "card_image")}, **{key: PARTS[key] for key in ("source", "image_text_area", "quote_area", "vertical_content_list", "horizontal_content_list", "jump_list")}),
}
DATA = shape({
    "bots": {"type": "array", "items": shape({"id": TEXT | {"pattern": "^[a-z0-9_-]+$"}, "name": TEXT | {"pattern": r"\S"}}, description=TEXT)},
    "messages": {"type": "array", "items": shape({"bot": TEXT, "type": {"enum": ["markdown", "markdown_v2", *CARDS]}, "content": {"type": ["string", "object"]}})},
})


def blank(text: str) -> bool:
    """Whether nothing in the text can be seen."""
    return all(unicodedata.category(character)[0] in "CZ" for character in text)


def filled(value: object) -> object:
    """What a call gives without its blank texts and empty lists and objects."""
    if isinstance(value, list):
        return [filled(item) for item in value]
    if not isinstance(value, dict):
        return value
    kept = {key: filled(item) for key, item in value.items()}
    return {key: item for key, item in kept.items() if item not in ([], {}) and not (isinstance(item, str) and blank(item))}


def wrong_with(kind: str, content: str | dict) -> str | None:
    """Why WeCom would not take a message, or None."""
    if kind not in CARDS:
        if not isinstance(content, str) or blank(content):
            return "Message content cannot be empty"
        size = len(content.encode("utf-8", "surrogatepass"))
        return f"content is {size} bytes long, and at most {LONGEST} are allowed: shorten it" if size > LONGEST else None
    if not isinstance(content, dict) or content != filled(content):
        return "a card is an object, without blank texts and empty parts"
    if fault := problem(CARDS[kind] | {"properties": dict.fromkeys(CARDS[kind]["properties"], {})}, content, "card", {}):
        return fault.removeprefix("card: ")
    for key, value in content.items():
        parts = {f"{key}[{at}]": item for at, item in enumerate(value)} if PARTS[key]["type"] == "array" and isinstance(value, list) else {key: value}
        if len(parts) > PARTS[key].get("maxItems", 1):
            return f"{key} has {len(parts)} items, and at most {PARTS[key]['maxItems']} are allowed"
        for where, part in parts.items():
            form = PARTS[key]["items"] if where != key else PARTS[key]
            if key == "horizontal_content_list" and isinstance(part, dict) and part.get("type") == 2:
                return f"{where}: type 2 is a file, which cannot be sent here"
            if fault := problem(form, part, where, {}):
                return fault if fault.startswith(where) else f"{where}.{fault}"
            if fault := wrong_click(where, part) if "type" in form.get("properties", {}) else None:
                return fault
    if "title" not in content["main_title"] and (kind == "news_notice" or "sub_title_text" not in content):
        return "main_title needs a title" + (", or the card a sub_title_text" if kind == "text_notice" else "")
    return None


def wrong_click(where: str, part: dict) -> str | None:
    """Why what a part opens when it is clicked does not agree with its type, or None."""
    needed = CLICKS[part.get("type", 0)]
    if needed and needed not in part:
        return f"{where} of type {part['type']} needs {needed}"
    for kind, key in ((1, "url"), (2, "appid"), (2, "pagepath"), (3, "userid")):
        if key in part and part.get("type", 0) != kind:
            return f"{where}: {key} is only for type {kind}, and this has " + (f"type {part['type']}" if "type" in part else "no type")
    return None


class WeCom(App):
    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """An object or a list may also come as its JSON text, as the MCP SDK takes it."""
        for key, schema in tool["inputSchema"]["properties"].items():
            if isinstance(text := arguments.get(key), str) and any(form.get("type") in ("object", "array") for form in schema.get("anyOf", [schema])):
                try:
                    given = json.loads(text)
                except (ValueError, RecursionError):
                    continue
                if isinstance(given, dict | list):
                    arguments[key] = given
        return arguments

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.bots = {bot["id"]: bot for bot in self.state["bots"]}
        if len(self.bots) != len(self.state["bots"]) or "default" not in self.bots:
            raise ValueError("bots: each has an id of its own, and one is default")
        for at, message in enumerate(self.state["messages"]):
            if message["bot"] not in self.bots:
                raise ValueError(f"messages[{at}]: bot must be the id of one of the bots")
            if wrong := wrong_with(message["type"], message["content"]):
                raise ValueError(f"messages[{at}]: {wrong}")

    def post(self, tool: str, what: str, bot_id: str | None, kind: str, content: str | dict) -> None:
        bot = (bot_id or "default").lower()
        wrong = wrong_with(kind, content) if bot in self.bots else f"Bot '{bot}' not found. Available bots: {', '.join(self.bots)}"
        if wrong:
            if kind in CARDS and bot in self.bots:  # As the arguments are called.
                wrong = "template_card_" + ("image" + wrong.removeprefix("card_image") if wrong.startswith("card_image") else wrong)
            raise ToolError(f"Error executing tool {tool}: Error sending {what}: {wrong}")
        self.state["messages"].append({"bot": bot, "type": kind, "content": content})

    def list_wecom_bots(self) -> dict:
        return {
            "bots": [{"id": bot["id"], "name": bot["name"], "description": bot.get("description", ""), "has_webhook": True} for bot in self.state["bots"]],
            "count": len(self.bots),
            "has_multiple_bots": len(self.bots) > 1,
            "default_bot": "default",
            "instructions": "To send a message to a specific bot, use the 'bot_id' parameter in send_message. If bot_id is not specified, the default bot will be used.",
        }

    def send_message(self, content: str, msg_type: str, mentioned_list: list[str], mentioned_mobile_list: list[str], bot_id: str | None) -> dict:
        if mentioned_list or mentioned_mobile_list:
            raise ToolError("Error executing tool send_message: mentioned_list and mentioned_mobile_list mention nobody in a markdown message: write <@userid> in content, with msg_type 'markdown'")
        self.post("send_message", "message", bot_id, msg_type, content)
        return {"status": "success", "message": "Message sent successfully"}

    def send_wecom_template_card_text_notice(self, **given: object) -> dict:
        return self.card("text_notice", given)

    def send_wecom_template_card_news_notice(self, **given: object) -> dict:
        return self.card("news_notice", given)

    def card(self, kind: str, given: dict) -> dict:
        bot_id = given.pop("bot_id")
        parts = {key.removeprefix("template_card_"): value for key, value in given.items() if value is not None}
        content = filled({name: parts[key] for name in PARTS if (key := "image" if name == "card_image" else name) in parts})
        self.post(f"send_wecom_template_card_{kind}", "template card", bot_id, kind, content)
        return {"status": "success", "message": "Template card sent successfully"}
