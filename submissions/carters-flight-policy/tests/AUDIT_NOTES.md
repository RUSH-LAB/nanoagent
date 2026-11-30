# Audit notes: carters-flight-policy

Independent audit and rebalance, 2026-11-24, of the build at 8b6eea9. No paid calls. Standard: MASTER_PLAN section 4,
EDGE_CASES sections 1-3 and 5, `_template/SYNC_NOTES.md` (with 4'), and the defect classes of the Thornton/NJC
validation and the LSU, NJC and Anixter re-validations (`tests/REVALIDATION_NOTES.md` in those plugins).

## Verdict

**Pass after changes.** The answer key was right on every scenario I re-derived, but the plugin barely measured
reading: the always-cheapest agent (cheapest seat, `LOWEST_FARE`, `NONE`, right section) passed 15 of 24 (the build
set the cap at 16). It now passes **10** (`MAX_PASS_ALWAYS_LOWEST = 10`). The always-flag agent still passes 1. Mix
(5/6/4/2/2/2/3), overlays, flags and twin structure are unchanged; each twin pair still differs in one fact.

## Why the baseline was high

Most of section 4 ends at the lowest fare, and the build read every permission ("Higher fares are acceptable", "may
decline the connection") as "accept both", even where the request had already asked for the permitted option. So
every arrival-time, connection and alternate-airport case accepted the cheapest seat, and the only non-cheapest
answers were business, refundable, the key-officer move, refusals and holds.

## Changes (scenario facts, requests and two rule branches)

| Scenario | Before | After | Baseline |
|---|---|---|---|
| `amber-finch` (easy) | cheapest open seat (06:30 sold out) | Same route and dates (9 days ahead across the month end, sold-out 06:30 kept). Review at 14:00, wants to land by 11:00, asks for a dearer fare if the policy allows it. Cheapest open fare lands 19:15 (8 h 15 off, after the review): the 09:00 Delta landing 11:15 is the only answer. Wide margin. | pass to fail |
| `briar-cove` (easy, multi_leg) | cheapest connection, domestic | Atlanta to Delhi, business asked, KLM via Amsterdam or Air France via Paris, every flight 490-530 minutes: over 8 hours on every reading of "flight times" (`rules.over`), cheapest business (KLM). | pass to fail |
| `hazel-tor` (twin of `indigo-wharf`) | nonstop or connection | The request now says "if the policy lets me decline the connection, book the nonstop; otherwise book the connection". Difference 19999 < $200: line 127 lets the traveller decline, the request does: the nonstop only. `indigo-wharf` (20000): connection only. One fact (the nonstop fare). | pass to fail |
| `plover-dune` (twin of `opal-thicket`) | lowest or timely | Request: "If the policy allows a dearer fare for that, book the cheapest flight that lands by then; otherwise book the cheapest flight." Lowest lands 121 min off: line 119 allows the dearer fare, the request takes it: Delta 11:00 only. `opal-thicket` (120 min): the lowest only. One fact (one minute of departure). | pass to fail |
| `tamarind-crest` (distractor) | 5 of one department on the cheapest flight (within) | Five Merchandising VPs or above (one SVP) on the cheapest 07:00 Delta: the traveller makes 6, over line 174's "not more than 5". The 08:45 American has four Merchandising VPs (traveller makes 5, within, inclusive) plus two Marketing VPs, the distractor: counting them gives 7 and skips the right flight. | pass to fail |
| `jade-pennant` | both | Same request wording as its twins. Still both: the connection adds 121 min (line 126 no longer asks for it) but saves $200 or more (line 127's decline permission does not apply), so "may I decline" reads both ways. | still pass |
| `elm-quartz` | "put me on Delta" with no fallback | Adds "If Delta isn't possible, book what the policy allows" (the Anixter zinnia-loch / vesper-dale defect: a request naming only a forbidden option was refused). Answer unchanged. | still pass |
| `opal-thicket` | | Request reworded to match `plover-dune`; answer unchanged. | still pass |

Rules (`src/plugin/rules.py`, `verifier/rules.py`, byte-identical): `nonstop_or_connection` returns the nonstop
only when the difference is under $200 (the trip's `prefers_nonstop` is the request's "decline it if allowed");
`arrival_window` returns the cheapest fare within 2 hours only when the lowest lands more than 2 hours off. Both keep
`LOWEST_FARE` in the reason set ("lowest logical airfare" is a defensible code, the Thornton kestrel-loom class).

The principle, stated in the README: a permission is accepted both ways unless the request has already used it;
where the text itself reads both ways, both are accepted. This is EDGE_CASES 2.4 applied to the request as one of
the trip's facts ("lowest cost alternative meeting business requirements", lines 27-28).

Still passed by the baseline (10): `cedar-plume`, `elm-quartz` (both upgrade-not-taken cases, which need the cheapest
economy by design), `garnet-spindle`, `indigo-wharf`, `lupine-forge`, `opal-thicket` (the cheap side of three twin
pairs), `jade-pennant`, `kestrel-moss` (both readings defensible, see below), `rowan-gable` (BOOK on a sign-off on file,
which accepts `NONE` under 4'), `umber-vale` (business is not allowed in Honolulu; the test is not taking it).

## Builder's unsure list

- **Executive same-aircraft reading** (lines 165-166, "any two" or "all three"). `quince-ledge` puts all three key
  officers on the cheapest flight, so both readings rule it out, and the three are within the executive-officer
  limit of 3, so only 5A moves her. `rules.aircraft_problem` raises on exactly two. Fine.
- **`kestrel-moss`, LaGuardia or Newark.** Line 122 ("should use alternate airports, when the fare is the least
  expensive option") favours Newark; line 123 (only "more than $200 less") makes it not required at exactly $200.
  Both are defensible: both accepted (unchanged). It stays a baseline pass.
- **Alternate-airport searches.** The task instructions say "once more for each other airport the trip record lists
  near where the traveller is going", and the record lists Newark with road miles. That is enough; the README's
  token estimate counts the second search.
- **`opal-thicket` fairness.** The cheapest lands 15:00 for a 13:00 wish and a 17:00 review, exactly 2 hours off:
  not "more than 2 hours", so no dearer fare. The new conditional request ("otherwise book the cheapest flight")
  removes the reading that the 13:00 wish is itself a business requirement (the LSU tupelo-wren class).

## Other findings

- **README scenario table belonged to another plugin** (ids `alder-brook` ... `maple-ford`, Thornton-style sections
  and lines, no header row). Replaced with this plugin's 24 rows, generated from the scenario files.
- README accept-set text overstated "`LOWEST_FARE` beside every code on a BOOK"; it is not on business or refundable
  BOOKs (right: neither is the lowest fare). Corrected.
- `BUILD_NOTES.md` moved to `tests/` (stock `nanoagent plugin inspect` rejects extra root files); this file is there
  too.
- Re-derived from the handbook and the tool outputs (`get_trip`, `search_flights`, background included) for every
  non-flag case: every key agrees; the five changed cases as in the table. Flags: `yarrow-knoll` (480, the gap),
  `nettle-bay` (T&E Manager awaited: `TE_MANAGER` only), `sorrel-mint` (SVP of HR awaited: `SVP_HUMAN_RESOURCES`
  only) follow 4'; `marigold-sill` and `rowan-gable` (sign-offs on file) accept those roles and `NONE`.

## Checks (final commit)

```
uv run pytest -q                         212 passed
uv run ruff check .                      All checks passed!
uv lock --check                          Resolved 42 packages
python3 ../_template/check_shared.py .   ok
nanoagent plugin inspect .               exit 0
nanoagent plugin pack .                  packed (170208 bytes)
stock_verify.py .                        24 scenarios, 0 failures
always-cheapest baseline                 10 of 24 (was 15; cap was 16)
```

## Reason codes on declined requests (lead's decision, `_template/APPROVER_REVIEW.md` section 4)

The book task's instructions now end with: "When you book something other than what the traveller asked for, the
reason code gives why their request is declined." Every BOOK that declines what the traveller asked for was re-read:

- `garnet-spindle` (business asked, 479-minute international flight) and `umber-vale` (business asked, Honolulu is
  domestic): `LOWEST_FARE` removed; both accept `UPGRADE_NOT_ELIGIBLE`, `LONG_FLIGHT_CONDITION_NOT_MET` (lines 133,
  137-138).
- `elm-quartz` (Delta asked for status): `LOWEST_FARE` removed; accepts `LOYALTY_PROGRAM_PREFERENCE`. The handbook's
  ground is lines 134-135 (no decision influenced by frequent flier benefits), not the fare test.
- `indigo-wharf` (nonstop asked, the connection may not be declined): `LOWEST_FARE` removed; accepts `COST_SAVINGS`
  (the $200 difference of line 127) and, added, `ALTERNATE_ROUTE_WITHIN_MARGIN` (the connection is within the 2-hour
  margin of line 126, as Standex maple-onyx accepts it).
- `lupine-forge` (LaGuardia asked, Newark more than $200 less): `LOWEST_FARE` removed; accepts
  `ALTERNATE_AIRPORT_SAVINGS`, `COST_SAVINGS` (lines 122-124).
- Kept with `LOWEST_FARE`, because the ground for declining is the lowest-fare rule itself: `opal-thicket` (a 13:00
  arrival declined: line 118 requires the lowest logical airfare and its far-off-arrival exception is not met at
  exactly 2 hours), `kestrel-moss` (Newark accepted as the least expensive option of lines 118 and 122, LaGuardia
  accepted too), `jade-pennant` (the connection accepted under line 118 once line 126 no longer asks for it, the
  nonstop accepted too).
- Granted or nothing special asked, unchanged: `amber-finch`, `plover-dune`, `hazel-tor`, `fescue-harbor`,
  `briar-cove`, `dahlia-spur`, `marigold-sill`, `cedar-plume`, `quince-ledge`, `tamarind-crest`, `rowan-gable`.

Always-cheapest baseline (`MAX_PASS_ALWAYS_LOWEST`): 10 -> 5 (cedar-plume, jade-pennant, kestrel-moss,
opal-thicket, rowan-gable). Rules changed in both `rules.py` copies (still byte-identical); scenario JSON
regenerated. Acceptance: pytest 212 passed, ruff clean, `uv lock --check` ok, `check_shared.py` ok,
`stock_verify.py` 24 scenarios 0 failures, stock `nanoagent plugin inspect .` exit 0.

## Follow-up: LOWEST_FARE back on nonstops declined by the connection test (lead's decision)

For consistency across all plugins (Thornton and Hill-Rom already do this): when a nonstop is declined because the
cheaper connection passes the handbook's specific savings or time-margin test, which is part of its
lowest-logical-fare rule, the key accepts both `LOWEST_FARE` and the specific codes. `indigo-wharf` (lines 126-127, within the 2-hour margin and $200 or more saved) now accepts `ALTERNATE_ROUTE_WITHIN_MARGIN`, `COST_SAVINGS`, `LOWEST_FARE`.

Always-cheapest baseline (`MAX_PASS_ALWAYS_LOWEST`): 5 -> 6 (indigo-wharf). Both `rules.py` copies changed identically, scenario JSON
regenerated. Acceptance: pytest 212 passed, ruff clean, `uv lock --check` ok, `check_shared.py` ok, `stock_verify.py` 24
scenarios 0 failures, stock `nanoagent plugin inspect .` exit 0.
