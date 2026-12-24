# [ ] git-bisect-forensics

**Decision: Drop. The natural input is a code repository, which a case cannot hold, and nobody hands over their history as an exported file (submissions/invalid.json: not natural without a repository)**

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, finding when a bug started

Skill summary: It searches a small project's history of changes to find the first change that broke its tests, with a limited number of test runs
