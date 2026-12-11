---
name: trace-packet
description: Trace one packet hop by hop through a network's saved Cisco router configs, with routes, access lists and static NAT, and say the path it takes and whether it gets through.
---

# Tracing a packet through router configs

Someone can't reach something and gives you the saved running configurations of the routers involved, Cisco IOS `show running-config` output, one file per router, and says what they tried: where from, where to, and the service. Trace that one packet, in the direction they ask about, through the configs exactly as below. Many lines across several files decide the answer, so parse the configs with a short script rather than reading them by eye.

## The packet

A packet has a source address, a destination address, a protocol and, for TCP and UDP, a destination port. When the person names a service rather than a port: ping is ICMP; SSH is TCP 22; telnet TCP 23; web or HTTP TCP 80; HTTPS TCP 443; a Windows file share or SMB TCP 445; remote desktop or RDP TCP 3389; DNS UDP 53. Trace only the packet they send, never the reply.

## What matters in a config

- `hostname`, the router's name.
- `interface` blocks: `ip address` with its mask (the interface's subnet), `shutdown`, `ip access-group <list> in` or `out`, and `ip nat inside` or `ip nat outside`.
- Static routes, `ip route <prefix> <mask> <next hop>`, with an optional distance after the next hop (1 when not given).
- Access lists: numbered `access-list <number>` lines (1 to 99 standard, 100 to 199 extended), and named `ip access-list standard` or `extended` blocks.
- Static NAT, `ip nat inside source static <local address> <global address>`.

Nothing else (descriptions, banners, `line` settings, logging, NTP) changes where a packet goes. These networks run no routing protocol.

## Interfaces and links

An interface is up unless it is shut down. A link is down when either end of it is shut down: when an interface is shut down, every other router's interface in the same subnet is down too.

## Where the packet starts

The packet starts at the router with an up interface whose subnet holds the source address, arriving on that interface. A source that is in no router's subnet comes from outside: it arrives at the router whose default route's next hop belongs to no router in the configs, on the interface whose subnet holds that next hop.

## At each router, in this order

1. **Inbound access list** of the interface it arrived on, if that interface has one.
2. **Destination NAT**: if it arrived on an `ip nat outside` interface and its destination is the global address of a static NAT entry, the destination becomes that entry's local address.
3. **Route lookup** for the destination. The candidates are the subnets of the router's up interfaces (connected routes, distance 0) and its static routes whose next hop is in the subnet of one of its up interfaces; a static route whose next hop is not is not used. The route with the longest matching prefix wins (the default route, 0.0.0.0 0.0.0.0, matches everything with prefix length 0); among routes with the same prefix length, the lowest distance wins. With no candidate, the packet is dropped: no route. The exit interface is the connected route's interface, or for a static route the up interface whose subnet holds its next hop.
4. **Source NAT**: if it arrived on an `ip nat inside` interface and leaves through an `ip nat outside` interface, and its source is the local address of a static NAT entry, the source becomes that entry's global address.
5. **Outbound access list** of the exit interface, if it has one. It sees the addresses after any NAT above.
6. **Forward.** On a connected route the packet is delivered. On a static route it goes to the next hop: if a router in the configs has an interface with that address, the packet arrives at that router on that interface and the steps start again; otherwise it leaves the network, handed to a device whose config you don't have.

A packet that arrives at a router it has already passed through is in a loop: stop there.

## Access lists

- Entries are checked in order, and the first entry that matches decides: `permit` lets the packet through, `deny` drops it. A packet that matches no entry is dropped by the implicit deny at the end of every list.
- An access list applied to an interface but not defined anywhere in that router's config permits everything.
- An address is `any`, `host` and an address, or an address and a wildcard mask. The packet's address matches when it agrees with the given address on every bit where the wildcard has a 0; a 1 means that bit doesn't matter. In a standard list, an address alone means that host.
- A standard list matches the source address only.
- An extended entry is `permit` or `deny`, a protocol, the source, the destination, and for `tcp` or `udp` an optional condition on the destination port: `eq`, `neq`, `lt`, `gt` or `range` (both ends included). The protocol `ip` matches every packet; `tcp`, `udp` and `icmp` match only that protocol. IOS prints some ports by name: ftp is 21, telnet 23, smtp 25, domain 53, www 80 and pop3 110. A trailing `log` changes nothing.
- Each entry has a sequence number. In a named list it may be written before the entry; an entry without one gets the previous entry's number plus 10, the first 10, so a numbered list's entries are 10, 20, 30 and so on. `remark` lines are not entries.

## Output format

Explain the trace briefly, hop by hop. Then end the reply with `<answer>`, these four lines, and `</answer>`, each on a line of its own:

- `Result: ` and `delivered`, `left the network`, `dropped` or `loop`;
- `Path: ` and the hostname of every router the packet reached, in order, separated by `, `; for a loop, ending with the router it reached a second time;
- `Stopped at: ` and, for a drop by an access list, the router, the interface, `in` or `out`, a comma, then `access list` with the list's name and either `line` and the entry's sequence number or `implicit deny`; for no route, the router and `no route`; for a loop, the router reached again and `loop`; `none` when the packet was delivered or left the network. Write the router, interface and list names exactly as the config does;
- `Final addresses: ` and, when the packet was delivered or left the network, its source, `to`, and its destination as it has them then, after any NAT; otherwise `none`.

For example:

```
<answer>
Result: dropped
Path: EDGE-1, CORE-2, DC-1
Stopped at: DC-1 GigabitEthernet0/2 out, access list SERVERS-OUT line 30
Final addresses: none
</answer>
```

or

```
<answer>
Result: left the network
Path: OFFICE-1
Stopped at: none
Final addresses: 203.0.113.37 to 198.51.100.20
</answer>
```
