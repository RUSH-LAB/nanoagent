---
name: free-memory
description: Choose which open apps to close to bring a machine's used memory to a target for the least total reopen time, from the monitoring agent's app export.
---

# Freeing memory by closing apps

The person gives the target for used memory, what the operating system itself uses, and the monitoring agent's export `apps.csv`: one row per open app with its `State` (Foreground, Visible, Service, Background or Cached), `Memory (MB)`, `Unsaved work` (Yes/No) and `Cold start (s)`, the seconds it takes to reopen. Those are the only open apps.

## Rules

- **Used memory** is the OS's memory plus every open app's memory. The apps closed must free at least used memory minus the target. If that is zero or less, close nothing.
- **Protected apps are never closed**: the Foreground app, and any app with unsaved work, whatever its state.
- **Cheapest set.** Among sets of unprotected apps that free enough, choose one with the smallest total cold-start time. Closing the biggest apps first is not always cheapest; compare combinations (a short script that tries them is the reliable way). If several sets tie, any one is fine.
- **Not possible** when even closing every unprotected app frees too little.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Close: Chat, Maps
Reopen time: 12 s
</answer>
```

`Close:` lists the apps to close by name in A-Z order, separated by `, `, or says `nothing`; `Reopen time:` is their cold-start times added up, `0 s` when nothing is closed. When it is not possible, the answer is the one line `Close: not possible`.
