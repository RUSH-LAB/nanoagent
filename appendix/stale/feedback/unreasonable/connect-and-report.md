# [ ] connect-and-report

**Decision: Drop. The natural input is live data services reached with real login keys, which the benchmark cannot hold, and a saved record of the attempts would be a stand-in (submissions/invalid.json: needs an account)**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data connections, error reporting

Skill summary: It connects to several data services using the names of stored keys, retries when a connection fails, and reports what it got from each and what is missing
