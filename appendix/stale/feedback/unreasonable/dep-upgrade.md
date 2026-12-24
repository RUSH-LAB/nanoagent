# [ ] dep-upgrade

**Decision: Drop. The checker trusts a verdict that only the plugin's own judge writes after installing, building and testing the whole project, and a fair check would have to repeat all of that (submissions/invalid.json: not verifiable by design)**

Author: N/A (sahiljoshi515)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, software upgrades

Skill summary: It upgrades one library a real software project depends on to its next major version, and changes the project's code so it still works
