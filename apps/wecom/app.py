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
    markdown message does not use;
  * refused too: a message in which nothing can be seen, a link that does not begin with http:// or https://, and a file in a card, as none can be uploaded;
  * a mention of someone who is not in the group is sent, as nothing tells the connector who is;
  * the lengths the page only advises, such as 26 characters for a title, are not enforced, nor is the limit of 20 messages a minute, as no time passes here.

The data file:

  * ``bots``: {id, name}, maybe ``description``: what the agent sees of each, so say there which group it posts to. The ids are in lower case;
    one is ``default``, whose messages are those without a ``bot_id``;
  * ``messages``, what the bots posted, in order, at first mostly []: {bot, type, content}. For ``type`` markdown and markdown_v2 ``content`` is the text as the
    agent gave it (the connector still rewrites list marks and slashes on the way); for text_notice and news_notice it is the card in
    WeCom's form: {source, main_title, card_action}, maybe emphasis_content, quote_area and the others.
"""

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
CLICKS = {0: (), 1: ("url",), 2: ("appid",), 3: ("userid",)}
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
NEEDED = ("source", "main_title", "card_action")
CARDS = {
    "text_notice": shape({key: PARTS[key] for key in NEEDED}, **{key: PARTS[key] for key in ("emphasis_content", "quote_area", "sub_title_text", "horizontal_content_list", "jump_list")}),
    "news_notice": shape({key: PARTS[key] for key in (*NEEDED, "card_image")}, **{key: PARTS[key] for key in ("image_text_area", "quote_area", "vertical_content_list", "horizontal_content_list", "jump_list")}),
}
DATA = shape({
    "bots": {"type": "array", "items": shape({"id": TEXT | {"pattern": "^[a-z0-9_-]+$"}, "name": TEXT | {"pattern": r"\S"}}, description=TEXT)},
    "messages": {"type": "array", "items": shape({"bot": TEXT, "type": {"enum": ["markdown", "markdown_v2", *CARDS]}, "content": {"type": ["string", "object"]}})},
})


def blank(text: str) -> bool:
    """Whether nothing in the text can be seen."""
    return all(unicodedata.category(character)[0] in "CZ" for character in text)


def wrong_with(kind: str, content: str | dict) -> str | None:
    """Why WeCom would not take a message, or None."""
    if kind not in CARDS:
        if not isinstance(content, str) or blank(content):
            return "Message content cannot be empty"
        size = len(content.encode("utf-8", "surrogatepass"))
        return f"content is {size} bytes long, and at most {LONGEST} are allowed: shorten it, or send it in parts" if size > LONGEST else None
    if fault := problem(CARDS[kind], content, "card", {}):
        return fault
    title = content["main_title"].get("title", "")
    if blank(title) and (kind == "news_notice" or blank(content.get("sub_title_text", ""))):
        return "main_title.title must say something" + (", or sub_title_text" if kind == "text_notice" else "")
    parts = {key: content[key] for key in ("image_text_area", "quote_area", "card_action") if key in content}
    parts |= {f"{key}[{at}]": item for key in ("horizontal_content_list", "jump_list") for at, item in enumerate(content.get(key, []))}
    for where, part in parts.items():
        for key in CLICKS[part.get("type", 0)]:
            if blank(part.get(key, "")):
                return f"{where} of type {part['type']} needs {key}"
    return None


class WeCom(App):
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
        content = {name: parts[key] for name in PARTS if (key := "image" if name == "card_image" else name) in parts}
        self.post(f"send_wecom_template_card_{kind}", "template card", bot_id, kind, content)
        return {"status": "success", "message": "Template card sent successfully"}
