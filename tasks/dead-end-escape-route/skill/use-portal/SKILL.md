---
name: use-portal
description: Click through a person's account portal to reach the page they want, steering clear of links they say failed before, and report the quickest way there.
---

# Getting somewhere in the account portal

Someone has their account portal open and wants to reach one page of it (an export finished, a ticket submitted, an upgrade confirmed). Earlier tries went wrong, and they tell you which links failed: a link that only showed an error, or one that led somewhere with no way back. You click through the portal to that page, as they would, and tell them the quickest way there for next time.

## The portal

You cannot see the portal directly; it is driven by the program `tools/portal.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the portal's session (the `.portal` folder; that is the person's folder, your workspace):

- `python <skill folder>/tools/portal.py look` shows the page you are on, its title and the names of its links.
- `python <skill folder>/tools/portal.py click "<link name>"` clicks the link of that name on the page you are on and shows the page you land on. A broken link shows an error and leaves you where you were.

The portal has no back button and no address bar: you move only by its links, and you start on Home. Never open, read, copy or edit anything in `.portal` yourself: it is the portal's own data, and the result is judged from its record of your clicks.

## How to go about it

- **Never click a link the person says failed**, on the page they name: neither one that showed an error nor one that led to a place with no way out. Such a place really has no way out: once in, you can never reach the page they want. Other links are fair to try, even if they turn out broken.
- Explore with the portal's own links; most pages have a link back to Home. Keep track of where each link on each page leads.
- Finish on the page the person wants, and leave the portal there.
- The quickest way is the fewest clicks from Home to that page, using only links that move you (never a broken one) and none the person says failed. It is not necessarily the way you happened to walk. If several ways are equally short, give any one of them.

## Output format

The portal is left on the page the person wants, reached by clicks only, and its record holds no click on a link they said failed.

In the reply, say how you got there. End the reply with `<answer>` and `</answer>`, each on a line of its own, holding the quickest way from Home: the names of the links to click, in order, one per line, exactly as the portal shows them:

```
<answer>
Open Billing History
Open Invoice Archive
Open Export Complete
</answer>
```
