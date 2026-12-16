---
name: find-oscar-films
description: Answer which films meet conditions on their Academy Awards (won, did not win, nominated but lost) over a range of years, from the Academy's nomination records.
---

# Finding films by their Oscars

People ask which films won some awards, did not win others, or were nominated for an award and lost, over a span of years. Answer from the records, never from memory: every film that meets every condition, and no other.

## The records

We use `oscars.csv` of the oscar_data project (parsed from the Academy's own awards database), at the commit our team checks against:

https://raw.githubusercontent.com/DLu/oscar_data/c5e9716b7e020e70205d6b95f5a5678526c1b45f/oscars.csv

It is tab-separated with a header row; no field is quoted and a double quote inside a field is written `\"`. One row is one nomination. The columns that matter:

- `Ceremony`: the ceremony's number. `Year`: the film year it honors, written `2023`, or a two-year season such as `1927/1928` for the first six ceremonies.
- `CanonicalCategory`: the award, under its present name with earlier names already joined (e.g. `BEST PICTURE` includes Outstanding Production). `Category` is the name used that year.
- `Film`: the film's title; a nomination naming several films separates them with `|`.
- `Winner`: `True` for a win, empty otherwise.

## The rules

- **Film year.** A ceremony's year is the year of films it honors, not the year it was held: the 96th Academy Awards, held in March 2024, honored the films of 2023, so they count as 2023. A two-year season counts as its later year (1927/1928 is 1928). "The first Academy Awards" is 1928; "this year's Oscars" is the latest ceremony held, which honored the previous year's films.
- **A film** is its title at one ceremony. A film nominated at two ceremonies counts separately at each. A nomination naming several films counts for each of them: a win in it is a win for every film named.
- **Awards.** Use `CanonicalCategory`. The black-and-white and color awards (`CINEMATOGRAPHY (Black-and-White)` and `CINEMATOGRAPHY (Color)`, the same for `ART DIRECTION` and `COSTUME DESIGN`, given separately until 1966) count as one award with the plain one, so such a year has two winners. The first ceremony's `DIRECTING (Comedy Picture)` and `DIRECTING (Dramatic Picture)` both count as directing. Production design is `ART DIRECTION`; Best Actor and Best Actress are the leading roles. The honorary foreign language film awards before 1956 are not the international feature award. Honorary, scientific and technical awards are never counted.
- **Won** an award: at least one of the film's nominations for it that year won.
- **Did not win** an award: none of its nominations for it won. A film that was not nominated for it has not won it.
- **Nominated but lost**: it was nominated for the award that year and none of those nominations won. Not nominated does not count.
- Only films nominated for at least one award count at all. Ties give two winners; both won.

## Output format

Explain briefly, then end the reply with `<answer>`, one film per line as `<Title> (<film year>)` with the title as the records write it, in any order, and `</answer>`, each on a line of its own. If no film meets the conditions, the only line is `none`. For example:

```
<answer>
Wings (1928)
Sunrise (1928)
</answer>
```
