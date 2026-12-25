"""A Linux computer's processes, CPU, memory, disks, network and battery, through the tools of mcp-sysmon.

The nine tools (connector.json) are all those of src/mcp_sysmon/server.py in https://github.com/dragogargo/mcp-sysmon 0.3.0 at
7a101bb2 (MIT, see LICENSE), as its locked mcp 1.27.0 lists them, and the answers below are its texts. The more used seekrays/mcp-monitor
(003a3285, Apache-2.0) neither says which program holds a port nor ends a process.

The numbers follow psutil 7.2.2, which the connector asks (psutil/_pslinux.py, github.com/giampaolo/psutil): memory used is total less
available, a disk's percent is used / (used + free), without what is reserved for root, and an unprivileged user sees every process but
not who holds a port of another user's process ("N/A").

What ending a process does follows man7.org, read on 2026-12-25:

  * only one's own processes; another user's is refused (kill(2)). The connector never runs as root here;
  * its children go on, as those of process 1 (_exit(2)); zombies among them are gone (wait(2)). A zombie has ended already, so a signal
    changes nothing;
  * SIGTERM can be handled or ignored and does not reach a stopped process, SIGKILL always ends it (signal(7)). The answer is the same
    whether the process ended or not: the connector only says that it sent the signal;
  * a systemd service whose main process ends loses its other processes too (KillMode=control-group, systemd.kill(5)) and, by its
    Restart=, starts again: always, or on-failure, for which SIGTERM is a clean end and SIGKILL is not (systemd.service(5)). It does not
    when it ends with its parent, which is then the service manager.

The data, whose sizes are in bytes:

  * ``user``: whom the connector runs as; ``boot_time``: "2026-02-01T08:30:00Z", in a relative case with a
    placeholder for the date, since get_system_health warns after 14 days and a run before it does not load; ``cpu`` {cores, maybe mhz};
  * ``memory`` {total, other}: other is what is used outside the processes, as by the kernel; ``swap`` {total, used};
  * ``disks`` [{mountpoint, device, fstype, total, used, free}]; ``disk_io`` {read, written} since the start;
  * ``network`` [{name, up, maybe speed in Mbps, ipv4 [...], ipv6 [...], sent, received}];
  * maybe ``battery`` {percent, plugged, maybe seconds_left};
  * ``processes`` [{pid, ppid, name, user, status, cpu_percent, rss}], cpu_percent of one core, and maybe ``ports`` [{proto, address,
    port}], those it listens on; ``ignores_sigterm``: true for one that hangs; ``ends_children``: true for one whose children end with it,
    as a browser's; ``service`` {restart, rss}: the main process of a service, and its memory just after a start.

The CPU's and the memory's use are never given but added up from the processes, so they fall when one ends. Ours, as nothing documents it:
memory that processes share is counted for each; a process is never seen half ended; one in disk-sleep does not end while the case lasts,
nor with its parent; an ended process's ports are free, though a child it forked could still hold them;
a service starts again at once, however often, with a new pid, its ports, no children, no CPU use and no longer hung; a CPU use is
shown at the first call, where psutil first says 0.0; now is midnight UTC.
"""

import ipaddress
from datetime import UTC, datetime, time
from typing import Any

from apps import App, ToolError, problem

TEXT = {"type": "string", "pattern": r"^[^\s|\x00-\x1f\x7f-\x9f]([^|\x00-\x1f\x7f-\x9f\u2028\u2029]*[^\s|\x00-\x1f\x7f-\x9f])?$"}
SIZE, YES, FLAG = {"type": "integer", "minimum": 0}, {"const": True}, {"type": "boolean"}
SHARE = {"type": "number", "minimum": 0}
# psutil's, but for those a process has only for a moment.
STATUSES = ["running", "sleeping", "disk-sleep", "stopped", "tracing-stop", "zombie", "idle"]

# Those on a disk of their own: psutil leaves out the others (tmpfs, overlay, nfs), but for zfs.
FILE_SYSTEMS = ["ext2", "ext3", "ext4", "xfs", "btrfs", "zfs", "f2fs", "vfat", "exfat", "ntfs3", "fuseblk", "hfsplus", "iso9660", "udf", "squashfs"]


def record(needed: dict[str, Any], **maybe: Any) -> dict[str, Any]:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(item: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": item}


PORT = record({"proto": {"enum": ["TCP", "UDP"]}, "address": TEXT, "port": {"type": "integer", "minimum": 1, "maximum": 65535}})
PROCESS = record(
    {
        "pid": {"type": "integer", "minimum": 1, "maximum": 4194303}, "ppid": SIZE, "name": TEXT, "user": TEXT,
        "status": {"enum": STATUSES}, "cpu_percent": SHARE, "rss": SIZE,
    },
    ports=many(PORT), ignores_sigterm=YES, ends_children=YES,
    service=record({"restart": {"enum": ["no", "on-failure", "always"]}, "rss": SIZE}),
)
DATA = record(
    {
        "user": TEXT,
        "boot_time": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"},
        "cpu": record({"cores": {"type": "integer", "minimum": 1}}, mhz={"type": "number", "exclusiveMinimum": 0}),
        "memory": record({"total": {"type": "integer", "minimum": 1}, "other": SIZE}),
        "swap": record({"total": SIZE, "used": SIZE}),
        "disks": many(record({
            "mountpoint": TEXT, "device": TEXT, "fstype": {"enum": FILE_SYSTEMS},
            "total": {"type": "integer", "minimum": 1}, "used": SIZE, "free": SIZE,
        })),
        "disk_io": record({"read": SIZE, "written": SIZE}),
        "network": many(record(
            {"name": TEXT, "up": FLAG, "ipv4": many(TEXT), "ipv6": many(TEXT), "sent": SIZE, "received": SIZE},
            speed={"type": "integer", "minimum": 1},
        )),
        "processes": many(PROCESS),
    },
    battery=record({"percent": {"type": "integer", "minimum": 0, "maximum": 100}, "plugged": FLAG}, seconds_left={"type": "integer", "minimum": 1}),
)


def size(count: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if count < 1024:
            return f"{count:.1f} {unit}"
        count /= 1024
    return f"{count:.1f} PB"


def duration(seconds: int) -> str:
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    return " ".join([f"{count}{unit}" for count, unit in ((days, "d"), (hours, "h"), (minutes, "m")) if count] + [f"{seconds}s"])


def percent(used: int, total: int) -> float:
    return round(used / total * 100, 1) if total else 0.0


def full(disk: dict[str, Any]) -> float:
    return percent(disk["used"], disk["used"] + disk["free"])


def need(holds: bool, wrong: str) -> None:
    if not holds:
        raise ValueError(f"the data: {wrong}")


class SystemMonitor(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        data, processes = self.state, self.state["processes"]
        need(data["user"] != "root", "user: the connector does not run as root")
        need(self.uptime() >= 0, "boot_time is after the start of the run's date")
        need(data["swap"]["used"] <= data["swap"]["total"], "swap: more is used than there is")
        need(self.used() <= data["memory"]["total"], "memory: other and the processes' rss are more than the total")
        need(sum(one["cpu_percent"] for one in processes) <= 100 * data["cpu"]["cores"], "the processes use more CPU than the cores have")
        for disk in data["disks"]:
            need(0 < disk["used"] + disk["free"] <= disk["total"], f"disk {disk['mountpoint']}: used and free are nothing, or more than the total")
        for field, key in (("disks", "mountpoint"), ("network", "name"), ("processes", "pid")):
            need(len({one[key] for one in data[field]}) == len(data[field]), f"two of {field} have the same {key}")
        for one in data["network"]:
            for field, kind in (("ipv4", ipaddress.IPv4Address), ("ipv6", ipaddress.IPv6Address)):
                for address in one[field]:
                    kind(address)
        need("seconds_left" not in data.get("battery", {}) or not data["battery"]["plugged"], "battery: seconds_left is for one that is not plugged")

        children, by_pid = self.children(), {one["pid"]: one for one in processes}
        need(1 in by_pid and by_pid[1]["user"] == "root" and by_pid[1]["ppid"] == 0, "process 1 must be there, root's, with the ppid 0")
        listeners: dict[int, list[tuple[Any, int]]] = {}
        for one in processes:
            for port in one.get("ports", []):
                address = ipaddress.ip_address(port["address"])
                if port["proto"] == "UDP":
                    continue
                for other, pid in listeners.setdefault(port["port"], []):
                    every = address.version == other.version and (address.is_unspecified or other.is_unspecified) and pid != one["pid"]
                    need(address != other and not every, f"{pid} and {one['pid']} listen on the same TCP port {port['port']} of the same address")
                listeners[port["port"]].append((address, one["pid"]))
        # Process 2 is the kernel's first thread. Walking down from the two reaches every process unless parents go round in a circle.
        need(all(one["ppid"] in by_pid or one["pid"] <= 2 and one["ppid"] == 0 for one in processes), "a process's ppid is no process's pid")
        need(len(self.below(0, children)) == len(processes), "processes are each other's parents")
        for one in processes:
            if one["status"] == "zombie":
                idle = not one["rss"] and not one["cpu_percent"] and one["pid"] not in children
                need(idle and not one.keys() & PROCESS["properties"].keys() - set(PROCESS["required"]), f"{one['pid']} is a zombie, which has nothing")
                need(one["ppid"] != 1, f"{one['pid']} is a zombie, which process 1 removes")
            if one["status"] in ("stopped", "tracing-stop"):
                need(not one["cpu_percent"], f"{one['pid']} is stopped, which uses no CPU")
            if "service" in one:
                need(one["service"]["rss"] <= one["rss"], f"the service of {one['pid']} uses more memory just after a start than now")
                need(not any("service" in other for other in self.below(one["pid"], children)), f"a service runs inside the service of {one['pid']}")

    def below(self, pid: int, children: dict[int, list[dict[str, Any]]]) -> list[dict[str, Any]]:
        """The processes under ``pid``; ``children`` are those of each pid."""
        found = list(children.get(pid, []))
        for one in found:
            found += children.get(one["pid"], [])
        return found

    def children(self) -> dict[int, list[dict[str, Any]]]:
        found: dict[int, list[dict[str, Any]]] = {}
        for one in self.state["processes"]:
            found.setdefault(one["ppid"], []).append(one)
        return found

    def uptime(self) -> int:
        return int((datetime.combine(self.today, time(), UTC) - datetime.fromisoformat(self.state["boot_time"])).total_seconds())

    def used(self) -> int:
        return self.state["memory"]["other"] + sum(one["rss"] for one in self.state["processes"])

    def cpu(self) -> float:
        return round(sum(one["cpu_percent"] for one in self.state["processes"]) / self.state["cpu"]["cores"], 1)

    def row(self, one: dict[str, Any], *user: str) -> str:
        share = one["rss"] / self.state["memory"]["total"] * 100
        cells = (one["pid"], one["name"][:30], f"{one['cpu_percent']:.1f}", f"{share:.1f}", size(one["rss"]), *user, one["status"])
        return f"| {' | '.join(map(str, cells))} |"

    def get_system_overview(self) -> str:
        data, used, total = self.state, self.used(), self.state["memory"]["total"]
        started = datetime.fromisoformat(data["boot_time"]).strftime("%Y-%m-%d %H:%M UTC")
        lines = ["## System Overview", "", f"**Uptime:** {duration(self.uptime())} (since {started})", ""]
        lines += ["### CPU", f"- Usage: **{self.cpu()}%**", f"- Cores: {data['cpu']['cores']}"]
        if "mhz" in data["cpu"]:
            lines.append(f"- Frequency: {data['cpu']['mhz']:.0f} MHz")
        lines += ["", "### Memory", f"- Used: **{size(used)}** / {size(total)} ({percent(used, total)}%)", f"- Available: {size(total - used)}"]
        if (swap := data["swap"])["total"]:
            lines += ["", "### Swap", f"- Used: {size(swap['used'])} / {size(swap['total'])} ({percent(swap['used'], swap['total'])}%)"]
        lines += ["", "### Disks"]
        return "\n".join(lines + [f"- `{disk['mountpoint']}`: {size(disk['used'])} / {size(disk['total'])} ({full(disk)}%)" for disk in data["disks"]])

    def get_top_processes(self, sort_by: str, limit: int) -> str:
        key = "cpu_percent" if sort_by.lower() == "cpu" else "rss"
        top = sorted(self.state["processes"], key=lambda one: (-one[key], one["pid"]))[:min(max(1, limit), 50)]
        lines = [f"## Top {len(top)} processes by {sort_by}", "", "| PID | Name | CPU% | Mem% | RSS | Status |", "|-----|------|------|------|-----|--------|"]
        return "\n".join(lines + [self.row(one) for one in top])

    def get_disk_usage(self) -> str:
        lines = ["## Disk Usage", "", "| Mount | Device | Total | Used | Free | Usage% | FS |", "|-------|--------|-------|------|------|--------|----|"]
        for disk in self.state["disks"]:
            sizes = " | ".join(size(disk[key]) for key in ("total", "used", "free"))
            lines.append(f"| `{disk['mountpoint']}` | {disk['device']} | {sizes} | {full(disk)}% | {disk['fstype']} |")
        moved = self.state["disk_io"]
        return "\n".join([*lines, "", "### I/O (since boot)", f"- Read: {size(moved['read'])}", f"- Written: {size(moved['written'])}"])

    def get_network_info(self) -> str:
        lines = ["## Network Interfaces", ""]
        for one in self.state["network"]:
            speed = f"{one['speed']} Mbps" if "speed" in one else "N/A"
            lines.append(f"### {one['name']} ({'UP' if one['up'] else 'DOWN'}, {speed})")
            lines += [f"- IPv4: {address}" for address in one["ipv4"]] + [f"- IPv6: {address}" for address in one["ipv6"]]
            lines += [f"- Sent: {size(one['sent'])} | Recv: {size(one['received'])}", ""]
        return "\n".join(lines)

    def find_process(self, name: str) -> str:
        found = sorted((one for one in self.state["processes"] if name.lower() in one["name"].lower()), key=lambda one: one["pid"])
        if not found:
            return f"No processes found matching '{name}'."
        lines = [f"## Processes matching '{name}' ({len(found)} found)", ""]
        lines += ["| PID | Name | CPU% | Mem% | RSS | User | Status |", "|-----|------|------|------|-----|------|--------|"]
        return "\n".join(lines + [self.row(one, one["user"]) for one in found])

    def kill_process(self, pid: int, force: bool) -> str:
        if pid < 0:
            raise ToolError(f"Error executing tool kill_process: pid must be a positive integer (got {pid})")
        one = next((one for one in self.state["processes"] if one["pid"] == pid), None)
        if one is None:
            raise ToolError(f"No process with PID {pid}.", flagged=False)
        if one["user"] != self.state["user"]:
            raise ToolError(f"Access denied — cannot kill process {pid}. May need elevated privileges.", flagged=False)
        answer = f"Sent SIGKILL to process {pid} ({one['name']})." if force else f"Sent SIGTERM to process {pid} ({one['name']}). Use force=True for SIGKILL."
        if one["status"] not in ("zombie", "disk-sleep") and (force or one["status"] not in ("stopped", "tracing-stop") and "ignores_sigterm" not in one):
            self.end(one, force)
        return answer

    def end(self, one: dict[str, Any], force: bool) -> None:
        processes, service = self.state["processes"], one.get("service")
        children, ended, ending = self.children(), set(), [(one, False)]
        for other, whole in ending:
            # One in disk-sleep stays, and a zombie does as long as its parent.
            ends = other["status"] not in ("zombie", "disk-sleep")
            if ends:
                ended.add(other["pid"])
            whole = whole or ends and "service" in other
            if whole or ends and "ends_children" in other:
                ending += [(child, whole) for child in children.get(other["pid"], [])]
        # Who is left of the ended ones' children is process 1's, which removes the zombies.
        processes[:] = [other for other in processes if other["pid"] not in ended and (other["ppid"] not in ended or other["status"] != "zombie")]
        for other in processes:
            if other["ppid"] in ended:
                other["ppid"] = 1
        if service and (service["restart"] == "always" or service["restart"] == "on-failure" and force):
            used = {other["pid"] for other in processes} | ended
            while (pid := 100_000 + self.new_number()) in used:
                pass
            one.pop("ignores_sigterm", None)
            processes.append(one | {"pid": pid, "status": "sleeping", "cpu_percent": 0, "rss": service["rss"]})

    def get_open_ports(self) -> str:
        held = [(port["proto"], port["port"], port["address"], one) for one in self.state["processes"] for port in one.get("ports", [])]
        held.sort(key=lambda row: (row[0], row[1], row[2], row[3]["pid"]))
        lines = [f"## Open Ports ({len(held)} listening)", "", "| Proto | Address | Port | PID | Process |", "|-------|---------|------|-----|---------|"]
        for proto, port, address, one in held:
            holder = f"{one['pid']} | {one['name']}" if one["user"] == self.state["user"] else "N/A | N/A"
            lines.append(f"| {proto} | {address} | {port} | {holder} |")
        return "\n".join(lines if held else [*lines, "| — | — | — | — | No listening ports found |"])

    def get_battery_status(self) -> str:
        if (battery := self.state.get("battery")) is None:
            return "No battery detected — this is likely a desktop or virtual machine."
        source = "AC (plugged in)" if battery["plugged"] else "Battery"
        lines = ["## Battery Status", "", f"- Charge: **{battery['percent']}%**", f"- Power source: **{source}**"]
        if "seconds_left" in battery:
            lines.append(f"- Time remaining: {duration(battery['seconds_left'])}")
        if battery["percent"] < 20 and not battery["plugged"]:
            lines += ["", "**Warning:** Battery below 20% — consider plugging in."]
        return "\n".join(lines)

    def get_system_health(self) -> str:
        data, used, total, swap, warnings = self.state, self.used(), self.state["memory"]["total"], self.state["swap"], []
        if self.cpu() > 80:
            warnings.append(f"- **CPU** usage is **{self.cpu()}%** (threshold: 80%)")
        if percent(used, total) > 85:
            warnings.append(f"- **Memory** usage is **{percent(used, total)}%** — {size(total - used)} available (threshold: 85%)")
        if percent(swap["used"], swap["total"]) > 70:
            warnings.append(f"- **Swap** usage is **{percent(swap['used'], swap['total'])}%** — may cause slowdowns (threshold: 70%)")
        warnings += [f"- **Disk** `{disk['mountpoint']}` is **{full(disk)}%** full (threshold: 90%)" for disk in data["disks"] if full(disk) > 90]
        if (battery := data.get("battery")) and battery["percent"] < 15 and not battery["plugged"]:
            warnings.append(f"- **Battery** is at **{battery['percent']}%** and not charging")
        if self.uptime() > 14 * 86400:
            warnings.append(f"- **Uptime** is **{self.uptime() // 86400} days** — consider rebooting to clear memory leaks")
        if not warnings:
            return "## System Health: All OK\n\nAll metrics are within normal ranges."
        return "\n".join([f"## System Health: {len(warnings)} warning(s)", "", *warnings])
