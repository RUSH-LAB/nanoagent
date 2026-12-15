---
name: free-memory
description: Choose which open apps to close to bring a machine's used memory to a target for the least total reopen time.
---

# Freeing memory by closing apps

The person gives the target for used memory, what the operating system itself uses, which app they're working in, and which have unsaved work. The open apps come from a process list they exported, a CSV with one row per process: the process, the app it belongs to, and its memory in MB. An app's memory is the sum of the memory of all its processes, helpers included; name each app as its App column does. How long each app takes to reopen is in their notes, one app per line. Those are the only open apps.

## Rules

- **Used memory** is the OS's memory plus every open app's memory. The apps closed must free at least used memory minus the target. If that is zero or less, close nothing.
- **Protected apps are never closed**: the app the person is working in, and any app with unsaved work.
- **Cheapest set.** Among sets of unprotected apps that free enough, choose one with the smallest total reopen time. Closing the biggest apps first is not always cheapest; compare combinations (a short script that tries them is the reliable way). If several sets tie, any one is fine.
- **Not possible** when even closing every unprotected app frees too little.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Close: Chat, Maps
Reopen time: 12 s
</answer>
```

`Close:` lists the apps to close by name in A-Z order, separated by `, `, or says `nothing`; `Reopen time:` is their reopen times added up, `0 s` when nothing is closed. When it is not possible, the answer is the one line `Close: not possible`.
