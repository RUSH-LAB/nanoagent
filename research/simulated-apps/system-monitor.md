# Specification: the simulated system-monitor app

Written 25 December 2026. Nothing from a cloned repository was run. Branch `app-system-monitor`, `apps/system-monitor/`.

## Connector

**mcp-sysmon 0.3.0**, https://github.com/dragogargo/mcp-sysmon at `7a101bb2` (MIT, LICENSE kept). `connector.json` comes from its signatures and docstrings alone, listed by its locked mcp 1.27.0.

| Candidate | Stars, licence | Why not |
|---|---|---|
| seekrays/mcp-monitor `003a3285` | 91, Apache-2.0 | no tool says which program holds a port, none ends a process |
| huhabla/mcp-system-monitor | 3, MIT | the same two missing |
| DesktopCommanderMCP, Windows-MCP | over 10,000, MIT | whole-computer control; their process tools are a small part |

mcp-sysmon has only 3 stars: it was taken for what it covers.

## Tools: all 9

`get_system_overview, get_top_processes, get_disk_usage, get_network_info, find_process, kill_process, get_open_ports, get_battery_status, get_system_health`

No tool shows a command line, a parent or a service, or says how large a folder is.

## Rules and sources

| Rule | Source |
|---|---|
| Memory used = total - available; a disk's percent = used / (used + free) | psutil 7.2.2, `_pslinux.py`, `disk_usage` |
| The holder of another user's port is `N/A` | the connector's `get_open_ports` description |
| Another user's process: "Access denied" | kill(2) |
| Children of an ended process go on, under process 1; its zombies go | _exit(2), wait(2) |
| SIGTERM may be ignored, and does not reach a stopped process; SIGKILL ends both. The answer is the same whether it ended or not | signal(7); the connector's code |
| A service's main process takes its other processes along; `always` starts it again, `on-failure` only after SIGKILL. One that ends with its parent, its manager, does not start again | systemd.kill(5), systemd.service(5) |

## Data a case supplies

Sizes in bytes. The CPU's and the memory's use are added up from the processes, never given. Process 1 must be there, root's. `user` is not root. Optional: `cpu.mhz`, `battery`, a network's `speed`, and in a process `ports`, `ignores_sigterm`, `ends_children`, `service`. A service's `rss` is its memory just after a start, at most what it uses now. In a relative case `boot_time` needs a date placeholder: `get_system_health` warns after 14 days up, and a run before `boot_time` does not load. `fstype` is one on a disk (no tmpfs, overlay or nfs, which psutil leaves out). Two processes cannot listen on one TCP port of the same address, nor one on 0.0.0.0 (or ::) and another on an address of the same family; UDP ports can be shared.

```json
{"user": "maria", "boot_time": "2026-12-03T07:12:40Z",
 "cpu": {"cores": 8, "mhz": 2400},
 "memory": {"total": 17179869184, "other": 2147483648},
 "swap": {"total": 4294967296, "used": 1073741824},
 "disks": [{"mountpoint": "/", "device": "/dev/nvme0n1p2", "fstype": "ext4", "total": 536870912000, "used": 485331304448, "free": 23622320128}],
 "disk_io": {"read": 86973087744, "written": 150323855360},
 "network": [{"name": "wlan0", "up": true, "speed": 866, "ipv4": ["192.168.1.23"], "ipv6": [], "sent": 2147483648, "received": 20401094656}],
 "battery": {"percent": 41, "plugged": false, "seconds_left": 5400},
 "processes": [
  {"pid": 1, "ppid": 0, "name": "systemd", "user": "root", "status": "sleeping", "cpu_percent": 0, "rss": 12582912},
  {"pid": 640, "ppid": 1, "name": "nginx", "user": "root", "status": "sleeping", "cpu_percent": 0, "rss": 9437184,
   "ports": [{"proto": "TCP", "address": "0.0.0.0", "port": 80}]},
  {"pid": 3001, "ppid": 1, "name": "node", "user": "maria", "status": "running", "cpu_percent": 98.5, "rss": 1610612736, "ignores_sigterm": true,
   "ports": [{"proto": "TCP", "address": "127.0.0.1", "port": 3000}]},
  {"pid": 4000, "ppid": 1, "name": "syncthing", "user": "maria", "status": "sleeping", "cpu_percent": 3, "rss": 5368709120,
   "service": {"restart": "always", "rss": 83886080}}]}
```

## Not documented, and our choice

- Shared memory is counted for each process, so `other` and the rss must fit in the total.
- An ended process's ports are free, though a forked child could really still hold them.
- A process in disk-sleep never ends during the case, nor with its parent; systemd's limit on quick restarts is not kept.
- A service starts again at once, with a new pid (from 100001), the same ports, no children, no CPU use, and no longer hung.
- `ends_children` holds for SIGTERM and SIGKILL alike.
- CPU use is shown at the first call; the real connector's `find_process` first shows 0.0.
- "Now" is midnight UTC.
