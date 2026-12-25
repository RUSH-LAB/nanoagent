"""163 Mail (网易邮箱): one person's inbox, and sending mail, through the connector universal-email-mcp.

The tools (connector.json, 3 of its 7), what they return and their errors are those of https://github.com/TimeCyber/email-mcp v1.0.1, commit
69509fb (MIT, see LICENSE), the connector MCP-Persona names for 163 Mail; the tools it recorded are the same. Left out are the four that
set up an account, test its connection or list providers: the account is signed in already. As there, an error is an ordinary result,
"错误: ..."; what to do instead is ours. A 163 account is read by POP3, so there are no folders, no search, no drafts, and nothing tells
whether a mail was read. Addresses and dates look as mailparser 3.9.8 and Node.js write them.

What the connector leaves open, or gets wrong, and the choice made here:

  * now is midnight at the start of the run's date in China, whose time all dates are in, a list's written as in a Chinese Node.js;
  * get_recent_emails looks, as there, only at the newest ``limit`` mails (20), and shows those of the last ``days`` (3), newest first. Both
    must be whole numbers from 1 on; the connector waits forever for a limit of 0;
  * a mail's number in the list is its uid; in the connector the list shows a POP3 number and the other tool wants an IMAP one. A uid
    that is not there, for which it waits forever, is an error;
  * a recipient is an address, maybe as ``Name <address>``, and any of to, cc and bcc may hold them; a blank one counts as left out, as does a blank ``html``. A mail that says and
    holds nothing is refused;
  * an attachment needs a filename and its content in base64. One given by its path is refused: an app cannot read the agent's files;
  * what is sent arrives nowhere in the data, also when it is sent to the account itself, and no tool shows it;
  * the limits of 163 Mail on sizes and on mails a day are not enforced: I found no page of NetEase that states them.

The data file: ``account``, the person's address, at 163.com, 126.com or yeah.net; ``inbox``, oldest first: {uid, at, from, to, subject, text},
``uid`` a number that grows, ``at`` the time in China, as 2026-12-21T09:14:05, ``from`` an address, maybe as ``Name <address>``, ``to`` a list of
them, and maybe ``cc``, ``html`` and ``attachments`` [{filename, size}], whose contents no tool gives; and ``sent``, what the person sent through the
connector, at first mostly []: {to, subject, text}, maybe cc, bcc, html and attachments [{filename, content}], as the agent gave them.
"""

import base64
import re
from datetime import datetime, time, timedelta
from hashlib import sha256

from apps import App, ToolError, problem

LINE = "─" * 32
MAILBOX = r"[\w!#$%&'*+/=?^`{|}~-]+(?:\.[\w!#$%&'*+/=?^`{|}~-]+)*@[\w-]+(?:\.[\w-]+)+"

TEXT = {"type": "string"}
FILLED = TEXT | {"pattern": r"\S"}
NUMBER = {"type": "integer", "minimum": 1}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


DATA = shape({
    "account": TEXT | {"pattern": r"^[a-z0-9._-]+@(163\.com|126\.com|yeah\.net)$"},
    "inbox": many(shape(
        {"uid": NUMBER, "at": TEXT | {"pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$"}, "from": TEXT, "to": many(TEXT), "subject": TEXT, "text": TEXT},
        cc=many(TEXT), html=FILLED, attachments=many(shape({"filename": FILLED, "size": NUMBER})),
    )),
    "sent": many(shape({"to": many(TEXT), "subject": TEXT, "text": TEXT}, cc=many(TEXT), bcc=many(TEXT), html=FILLED, attachments=many(shape({"filename": FILLED, "content": TEXT})))),
})


def refuse(wrong: str) -> ToolError:
    """The connector's error, which it gives as an ordinary result."""
    return ToolError(f"错误: {wrong}", flagged=False)


def shown(address: str) -> str | None:
    """An address as mailparser writes it, or None when it is none."""
    name, bracket, inside = address.strip().rpartition("<")
    name = name.strip()
    if not re.fullmatch(MAILBOX, inside.removesuffix(">")) or bool(bracket) != inside.endswith(">") or not re.fullmatch(r'"[^"<>\n]*"|[^"<>\n,;]*', name):
        return None
    name = name.strip('"').strip()
    return f'"{name}" {bracket}{inside}' if name else inside.removesuffix(">")


def unsendable(mail: dict) -> str | None:
    """Why a mail cannot be sent, or None."""
    if not any(mail.get(key) for key in ("to", "cc", "bcc")):
        return "没有收件人，请在 to、cc 或 bcc 中填写邮箱地址"
    for key in ("to", "cc", "bcc"):
        for address in mail.get(key, []):
            if not shown(address):
                return f"{key} 中的 {address!r:.80} 不是邮箱地址。每一项填写一个地址，如 user@163.com 或 张三 <user@163.com>"
    for attached in mail.get("attachments", []):
        try:
            whole = base64.b64decode("".join(attached["content"].split()), validate=True)
        except ValueError:
            whole = b""
        if not whole:
            return f"附件 {attached['filename']!r:.80} 的 content 必须是 base64 编码的内容"
    if not mail["text"].strip() and "html" not in mail and "attachments" not in mail:
        return "邮件没有内容，请填写 text"
    return None


class Mail163(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now, before = datetime.combine(self.today, time()), (0, datetime.min)
        for mail in self.state["inbox"]:
            here = (mail["uid"], datetime.fromisoformat(mail["at"]))
            if not (before[0] < here[0] and before[1] <= here[1] <= self.now):
                raise ValueError(f"mail {mail['uid']} is not in order of uid and time, or is from after the start of the run's date")
            if odd := [address for address in (mail["from"], *mail["to"], *mail.get("cc", [])) if not shown(address)]:
                raise ValueError(f"mail {mail['uid']}: {odd[0]!r} is no address")
            before = here
        for at, mail in enumerate(self.state["sent"]):
            if wrong := unsendable(mail):
                raise ValueError(f"sent[{at}]: {wrong}")

    def send_email(self, to: list, subject: str, text: str, cc: list = (), bcc: list = (), html: str = "", attachments: list = ()) -> str:
        mail = {"to": [address for address in to if address.strip()], "subject": subject, "text": text}
        for key, given in (("cc", cc), ("bcc", bcc)):
            if kept := [address for address in given if address.strip()]:
                mail[key] = kept
        if html.strip():
            mail["html"] = html
        files = [{key: value for key, value in attached.items() if value != "" and not (key == "path" and attached.get("content"))} for attached in attachments]
        for attached in filter(None, files):
            if "path" in attached:
                raise refuse("这里不能按路径 path 读取附件，请在 content 中填写文件内容的 base64 编码")
            if wrong := problem(shape({"filename": FILLED, "content": TEXT}), attached, "attachments", {}):
                raise refuse(f"附件需要 filename 和 content，不支持其他字段: {wrong}")
            mail.setdefault("attachments", []).append(attached)
        if wrong := unsendable(mail):
            raise refuse(wrong)
        self.state["sent"].append(mail)
        code = sha256(f"mail-163 {self.new_number()}".encode()).hexdigest()
        identifier = f"<{'-'.join((code[:8], code[8:12], code[12:16], code[16:20], code[20:32]))}@{self.state['account'].split('@')[1]}>"
        return f"邮件发送成功！\n消息ID: {identifier}\n收件人: {', '.join(mail['to'])}\n主题: {subject}"

    def get_recent_emails(self, limit: float = 20, days: float = 3) -> str:
        for name, value in (("limit", limit), ("days", days)):
            if value < 1 or value != int(value):
                raise refuse(f"{name} 必须是大于 0 的整数")
        since = self.now - timedelta(days=min(int(days), 366 * 500))
        found = [mail for mail in self.state["inbox"][::-1][:int(limit)] if datetime.fromisoformat(mail["at"]) >= since]
        if not found:
            return f"最近{int(days)}天内没有找到邮件。" if self.state["inbox"] else "邮箱中没有邮件。"
        listed = "\n".join(
            f"📧 邮件号: {mail['uid']}\n📅 日期: {datetime.fromisoformat(mail['at']):%Y/%-m/%-d %H:%M:%S}\n👤 发件人: {shown(mail['from'])}\n📝 主题: {mail['subject'] or '(无主题)'}\n{LINE}"
            for mail in sorted(found, key=lambda mail: mail["at"], reverse=True)
        )
        return f"📬 最近{int(days)}天的邮件列表 (共{len(found)}封，POP3协议):\n\n{listed}"

    def get_email_content(self, uid: str) -> str:
        mail = next((mail for mail in self.state["inbox"] if str(mail["uid"]) == uid.strip()), None)
        if mail is None:
            raise refuse(f"没有找到 UID 为 {uid!r:.80} 的邮件，请用 get_recent_emails 查看邮件号")
        lines = [f"📧 邮件详情 (UID: {mail['uid']})", LINE, f"📅 日期: {datetime.fromisoformat(mail['at']):%a %b %d %Y %H:%M:%S} GMT+0800 (中国标准时间)"]
        lines += [f"👤 发件人: {shown(mail['from'])}", f"👥 收件人: {', '.join(map(shown, mail['to'])) or '未知'}"]
        lines += [f"📋 抄送: {', '.join(map(shown, mail['cc']))}"] if mail.get("cc") else []
        lines += [f"📝 主题: {mail['subject'] or '(无主题)'}", LINE]
        lines += [f"📄 文本内容:\n{mail['text']}"] if mail["text"] else []
        lines += [f"🌐 HTML内容:\n{mail['html']}"] if "html" in mail else []
        if mail.get("attachments"):
            lines += ["📎 附件列表:", *(f"  {at}. {attached['filename']} ({attached['size']} bytes)" for at, attached in enumerate(mail["attachments"], 1))]
        return "\n".join(lines) + "\n"
