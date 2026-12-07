---
name: find-peers
description: Find the YC companies in a company list that share a batch, location or industry with a given company, optionally kept to one industry tag.
---

# Finding a company's peers

The person attaches a list of YC companies (a CSV with each company's `Name`, `Batch`, `Location` and `Industries`,
the industries separated by semicolons) and asks which companies share something with one of them: its batch, its
location, or an industry. They may also ask to keep only companies with a certain industry tag.

## Rules

- Batch and location match only when the text is the same (`San Francisco, CA, USA` and `Emeryville, CA, USA` are
  different locations).
- For industries, a company is a peer when it shares at least one industry with the given company. What it shares
  is every industry the two have in common.
- The given company is never its own peer.
- An industry tag the person asks to keep to filters the peers: keep a peer only if its own industries include the
  tag. The tag need not be one of the given company's industries, and it does not change what a peer shares: list
  only what the peer has in common with the given company, by the relation asked.
- Use the names exactly as the list writes them. Work it out with code over the whole list.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, one line per peer as `<name>: ` followed
by what it shares (several industries separated by `; `), then `Total: ` and the number of peers, then `</answer>`
on a line of its own. With no peer, the block holds only `Total: 0`.

```
<answer>
Acme Robotics: B2B; Manufacturing and Robotics
Zephyr Labs: B2B
Total: 2
</answer>
```
