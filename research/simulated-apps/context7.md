# Context7 app

Folder apps/context7, branch app-shopping. The app's docstring, with sources, rules, own choices and data form:

Context7, up-to-date documentation of code libraries, through the two tools of its MCP server.

The tools, their descriptions, the server's instructions and the form of the answers are those of https://github.com/upstash/context7 at 767eb78d (its
packages/mcp 4.9.19, MIT, see LICENSE). Left out are its experimental tools, off by default, and all about accounts and limits.

The rules are those of docs/api-guide.mdx and docs/openapi-enterprise.json there, read on 2026-12-25: an id is /owner/repo or
/websites/name, maybe with /version or @version. A version gets the newest release with its numbers, else the newest of the same line
(the guide has both a newer and the closest one), else the current documentation, and a note says so when it is not the one asked for; a
name that is no release, such as canary, is an error. A version named in the question counts when the id and ``version`` give none, but
not when it names several or a migration "from" one. A bare number for which there is no release says nothing. A snippet has its
title, source and text.

Context7 ranks with models of its own, so these are ours:

  * a library is found by any word of ``libraryName`` in its title, id or description, or the beginning of one in title and id. First
    comes the same name, without a js at its end, an npm scope or a version, then a title that begins with it (postgres), then those
    with the most words, then with the most words of ``query``, then in the data's order;
  * a snippet is a part of a page under one heading. Those with any word of the question count, best first: a word is worth more the
    fewer snippets have it, and double in the title, and the library's own name and version count only when nothing else is asked;
    code in ``language`` makes a snippet count three times. At most 10 are given, equals in the data's order. When none has a word of
    it, the answer lists the headings;
  * the name beside a version may be written as nextjs, Next or next.js@14; "in v14" counts like "version 14", and the next 15
    minutes are no version. Limits such as >=14 <16 or 14 || 15 get the newest release within them;
  * a line is the releases with the same first number, and a pre-release (15.0.0-rc.1) is served only when asked for by name;
  * the version note's words; an id in capitals or not is the same.

The data: ``libraries``, each with ``id``, ``title``, ``description`` and ``pages``, its current documentation, and maybe the ``version`` this is of,
``versions``, {"v14.2.0": pages} for other releases, ``trust_score`` (0 to 10, shown as High from 7 and Medium from 4), ``benchmark_score`` (up
to 100) and ``snippets``, the number shown, else counted. A page has its ``source``, an address, and ``text``, Markdown with # headings, maybe
a file beside the data ({"file": ...}).

## Example data

```python
from datetime import date
D=date(2026,3,2)
def pg(v): return [{"source":f"https://nextjs.org/docs/{v}/caching","text":f"# Caching\nIntro {v}.\n\n## Revalidate a fetch\nUse `revalidate` {v}.\n\n```ts\n# not a heading\nfetch(u, {{ next: {{ revalidate: 60 }} }})\n```\n\n## Python client\n```python\nrevalidate()\n```\n"},{"source":f"https://nextjs.org/docs/{v}/routing","text":f"Routing overview {v}\n\n# Route handlers\nStream a response from a route handler.\n"}]
def data():
    return {"libraries":[{"id":"/vercel/next.js","title":"Next.js","description":"The React framework","trust_score":10,"benchmark_score":92.1,"snippets":4300,"version":"v16.5.1","pages":pg("16.5.1"),"versions":{"v15.4.8":pg("15.4.8"),"v15.1.0":pg("15.1.0"),"v14.2.0":pg("14.2.0"),"v17.0.0-canary.1":pg("17c")}},
     {"id":"/facebook/react","title":"React","description":"Library for user interfaces","trust_score":5,"pages":[{"source":"https://react.dev/reference/react/useEffect","text":"# useEffect\n## Cleanup\nReturn a cleanup function from the effect."}]},
     {"id":"/facebook/react-native","title":"React Native","description":"Mobile apps with React","trust_score":2,"pages":[{"source":"https://reactnative.dev","text":"# View\nA view."}]}]}
```
