# Specification: the simulated WeCom group robot

Written 25 December 2026. Nobody signed in, no key was used. Nothing from a cloned repository was run, except that the signatures and docstrings of four functions, read first, went through the MCP SDK to write `connector.json`. Built on branch `app-chat`, `apps/wecom/`.

## Connector

**[`loonghao/wecom-bot-mcp-server`](https://github.com/loonghao/wecom-bot-mcp-server) v0.11.2** (commit `c2489b0`, 26 November 2026, MIT, LICENSE kept): 4 of its 6 tools. 106 stars and maintained. MCP-Persona's, `gotoolkits/mcp-wecombot-server`, is GPL-3.0 and was last changed in January 2025.

| Tool | What it does |
|---|---|
| `list_wecom_bots` | The robots, one for each group |
| `send_message` | A message in `markdown`, which can mention people, or `markdown_v2`, which has tables and lists |
| `send_wecom_template_card_text_notice` | A card with a title, facts and links |
| `send_wecom_template_card_news_notice` | A card with a picture |

Left out: `send_wecom_image` and `send_wecom_file`. They read a file of the agent's machine, and an app runs outside the sandbox and cannot. The connector has no tool for plain text or news articles; a markdown message and the picture card stand in for them.

## Rules and source

All from WeCom's page, developer.work.weixin.qq.com/document/path/99110 (last changed 7 August 2025, read 25 December 2026): at most 4,096 bytes; mentions only in `markdown`; what each part of a card holds and needs; at most 6 horizontal contents, 4 vertical ones and 3 links.

## Data a case supplies

```json
{"bots": [{"id": "default", "name": "Operations group"}, {"id": "oncall", "name": "On-call group", "description": "Outages only"}], "messages": []}
```

What the robots post is added to `messages` as `{bot, type, content}`, the text as the agent gave it. Nothing reads the group. A person is mentioned by user id, which the prompt or a file must give.

## Not documented, and our choice

| Point | Choice |
|---|---|
| A field the page does not list; `mentioned_list` with markdown | Refused; WeCom would drop it and say done |
| A mention of someone not in the group | Sent |
| `<@userid>` in `markdown_v2`, the default | Sent, and mentions nobody, as in WeCom. A verifier must check `type` as well as the text |
| A link beside a type that does not use it | Refused; WeCom would show no link |
| Blank texts and empty parts of a card | Count as left out |
| Lengths the page only advises; 20 messages a minute | Not enforced |
