Counting status codes in an nginx log
=====================================

*Originally written for the old blog. Partly updated for Python 3, still working through the rest.*

Every few weeks someone asks me how many 404s the site served yesterday. The answer is always a few lines of
Python away, so here is the script I keep coming back to.

Reading the log
---------------

Each line of the access log looks like this:

```text
203.0.113.9 - - [12/Mar/2014:06:25:24 +0000] "GET /about HTTP/1.1" 200 3141 "-" "Mozilla/5.0"
```

The status code is the ninth field when you split on spaces:

```python
def status_of(line):
    parts = line.split()
    return parts[8] if len(parts) > 8 else None
```

Counting
--------

```python
from collections import Counter

counts = Counter()
with open("access.log") as log:
    for line in log:
        status = status_of(line)
        if status:
            counts[status] += 1

for status, n in counts.most_common():
    print "%s %d" % (status, n)
```

Handling a missing file
-----------------------

```python
import sys

try:
    log = open(sys.argv[1])
except IOError, e:
    sys.stderr.write("cannot open log: %s\n" % e)
    sys.exit(1)
```

Only the errors
---------------

This part I already moved to Python 3:

```Python
errors = {status: n for status, n in counts.items() if status.startswith(("4", "5"))}
print(f"{sum(errors.values())} errors out of {sum(counts.values())} requests")
```

A quick percentage
------------------

```python
total = float(sum(counts.values()))
for status in sorted(counts):
    share = counts[status] / total * 100
    print("{0}: {1:.1f}%".format(status, share))
print 'done'
```

Running it from cron
--------------------

```bash
0 6 * * * /usr/bin/python /home/deploy/bin/status_counts.py /var/log/nginx/access.log.1
```
