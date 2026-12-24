# [ ] path-probe

**Decision: Drop. Finding the path OSPF picks is Dijkstra's shortest path on the link costs, a textbook graph exercise any model can do without the skill; the routers already report the path they use (show ip route, traceroute), the networks are made up, and it is network admin work, not an everyday need**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, network routing

Skill summary: Network routers pick the cheapest path to send data; from the list of links between routers and their costs, it works out which path is picked between two routers and its total cost, skipping links that are down

Background (non-technical general description): OSPF is a routing protocol that routers inside a large organisation's network use to find the cheapest route for traffic, where each link is given a cost. Network engineers study these costs in their network documentation to predict which route traffic will take, for example when planning maintenance

## [ ] Task prompt

- Example: What path will OSPF pick from br-east to dc-edge? Topology export with the costs attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the network documentation's own topology export, with its Side A, Interface A, Side B, Interface B and OSPF cost columns
    - Why bundle: Anyone who runs an OSPF network can use it, and it can work together with other network skills
- Unique and specific to the task prompt: No
  - Reason: It works for any OSPF best-path question on a topology export, not just these routers
- Reasonable: No
  - Reason: It is a textbook shortest-path exercise on a made-up network, and the routers already report the path
- Why this specific skill: It turns the documentation's link export into the lowest-cost path, with down links left out and ties named by any one path
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the path and the cost the prompt asks for. The expected cost comes from a solver (maps.py, Dijkstra) run over topology.csv with the down link removed (ospf.py expected and links). It accepts any loop-free path over working links whose own cost equals the lowest, so ties are fine. The Path and Cost lines are both stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the cost is compared exactly and the path is replayed link by link, so a path that is not the cheapest, uses the downed link or skips a router is rejected
- Corner cases: Lenient on spaces around ">" (check_path splits on ">" and strips). Router names are case sensitive. If an export had two links between the same routers with different costs, check_path's cost map keeps the last one while the solver takes the cheapest, so a right answer could be rejected; the five cases have no such pair

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Decision (drop: Dijkstra on link costs, a textbook exercise, made-up networks): not addressed. Verifier: the 10-case check passes on the merged branch
- Your update:
