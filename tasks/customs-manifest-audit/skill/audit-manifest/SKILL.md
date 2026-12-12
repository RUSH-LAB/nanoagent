---
name: audit-manifest
description: Audit a US import manifest against the 2025 Basic Edition of the Harmonized Tariff Schedule, flag the lines that can't be entered as declared and work out the duty.
---

# Audit an import manifest

Before an entry goes to US Customs (CBP), go through the manifest line by line: check that each line can be entered as declared, then work out the duty the importer owes. The manifests we audit are for goods entered in January 2025, so everything is rated under the **Harmonized Tariff Schedule of the United States, 2025 Basic Edition** (USITC release `2025HTSBasic`, in force for entries from January 1 to February 4, 2025). Later revisions, and the tariffs added from February 2025 on, don't apply to these entries.

The manifest has one row per line: the line number, a description, the HTS number, the country of origin (two-letter ISO code), the special program indicator (SPI) claimed, if any, the quantity and its unit, the net weight in kg and the value in USD.

## The tariff reference

`reference/hts_2025_basic_ch42_69_95.json`, beside this file, holds the rows of the 2025 Basic Edition for chapters 42 (bags, luggage, leather goods), 69 (ceramics) and 95 (toys, games, sporting goods), plus the four chapter 99 headings their footnotes cite (9903.88.03, 9903.88.15, 9903.88.69, 9903.90.08). They are USITC's own rows, unchanged, taken from its JSON export of that edition (`hts_2025_basic_edition_json.json`, published at usitc.gov/sites/default/files/tata/hts/ and archived by the Wayback Machine on January 13, 2025).

Each row has `htsno`, `indent`, `description`, `units`, `general` (column 1 General), `special` (column 1 Special), `other` (column 2) and `footnotes`. A row with an empty `htsno` is a description that groups the rows indented under it. A statistical reporting number is a row whose `htsno` has ten digits (`4202.21.90.00`). Its rates are on the row of its eight-digit subheading (`4202.21.90`), or on the ten-digit row itself when its suffix is `00` and no separate eight-digit row exists. Its footnotes are those of both rows.

## Can the line be entered as declared?

Check every line for these three problems.

- **invalid HTS number**: the line's HTS number is not a statistical reporting number in the reference. Compare the ten digits only, ignoring dots and spaces. Eight digits without the suffix, a suffix that doesn't exist under its subheading, or a number that isn't in this edition are all invalid. Don't guess the right number: the line can't be rated until the importer corrects it.
- **embargoed origin**: US sanctions prohibit importing any goods of Cuba (CU, 31 CFR 515.204), Iran (IR, 31 CFR 560.201) or North Korea (KP, 31 CFR 510.205). A line of one of these origins can't be entered at all. Sanctions also ban some Russian-origin goods by kind (seafood, alcoholic beverages, non-industrial diamonds, gold, energy products and certain metals, under Executive Orders 14066 and 14068), but none of these kinds falls in the reference's chapters, so a Russian line here is never embargoed.
- **invalid preference claim**: the line claims an SPI, and either the symbol isn't listed in the Special column of its subheading or the origin is not a party to that program (General Note 3(c)(i) and the notes cited below). Check this only on a line whose HTS number is valid. A rejected claim doesn't stop the entry: the line is rated as if nothing were claimed.

The program symbols you'll meet in these chapters, and who may claim them in this edition:

| SPI | Program | Origins that may claim it |
|---|---|---|
| A, A*, A+ | Generalized System of Preferences | none: Congress has not renewed GSP, which lapsed on December 31, 2020 (General Note 4) |
| AU, BH, CL, CO, IL, JO, JP, KR, MA, OM, PA, PE, SG | the free trade agreements with Australia, Bahrain, Chile, Colombia, Israel, Jordan, Japan, South Korea, Morocco, Oman, Panama, Peru, Singapore | the country of the same code |
| B | Automotive Products Trade Act | CA |
| D | African Growth and Opportunity Act (General Note 16) | AO, BJ, BW, CV, TD, KM, CG, CD, CI, DJ, SZ, GM, GH, GW, KE, LS, LR, MG, MW, MR, MU, MZ, NA, NG, RW, ST, SN, SL, ZA, TZ, TG, ZM |
| E | Caribbean Basin Economic Recovery Act (General Note 7) | AG, AW, BS, BB, BZ, CW, DM, GD, GY, HT, JM, MS, KN, LC, VC, TT, VG |
| NP | Nepal Preference Program | NP |
| P | CAFTA-DR | CR, DO, SV, GT, HN, NI |
| R | Caribbean Basin Trade Partnership Act (General Note 17) | BB, BZ, CW, GY, HT, JM, LC, TT |
| S | USMCA | CA, MX |

## The duty on each line

A line flagged invalid HTS number or embargoed origin pays nothing here. Every other line pays:

1. **The subheading's duty**, at one rate:
   - Column 2 (`other`) when the origin is Belarus (BY), Cuba, North Korea or Russia (RU), the countries of General Note 3(b). But a Russian line whose footnotes cite 9903.90.08 pays 35% ad valorem instead of the column 2 rate (U.S. note 30 to subchapter III of chapter 99).
   - Otherwise the Special rate of the program claimed, when the claim is valid. The Special column lists one or more rates, each followed by the symbols it applies to in parentheses, as in `Free (AU,BH,CL) 16.6% (E)`.
   - Otherwise the General rate (column 1 General).
2. **Section 301 duty on products of China** (CN): when the line's footnotes cite 9903.88.03 or 9903.88.15, the line also pays that heading's additional ad valorem rate (+25% and +7.5% in this edition, U.S. note 20 to subchapter III of chapter 99), on top of the subheading's duty, whatever rate that is. A Chinese line whose footnotes cite neither pays no Section 301 duty. The product exclusion 9903.88.69 applies only when the importer claims it on the line, which none of our manifests do, so ignore it.

A rate is applied to the line as its form says: a percentage of the value (`33 1/3%` is a third of 100%), a rate per kg on the net weight, a rate per unit (`each`, `/pack`) on the quantity, `Free` as nothing, and a compound rate such as `12.1¢/kg + 4.6%` as the sum of its parts. Work out the subheading's duty and the Section 301 duty of each line separately, each rounded half up to the cent.

## De minimis

Under 19 U.S.C. 1321 and 19 CFR 10.151, a shipment imported by one person on one day whose total value is $800 or less passes free of duty. Take the total of the manifest's values, every line included. When it is $800.00 or less, the total duty is 0.00, whatever the lines would otherwise pay; the problems found on the lines still stand. (19 CFR 10.153 excludes alcohol, tobacco and goods under a quota from the exemption; none of them is in the reference's chapters.)

Otherwise the total duty is the sum of every line's duties.

## Output format

End your reply with `<answer>` on a line of its own, then one line for each line that has a problem, in manifest order, then the total duty, then `</answer>` on a line of its own:

```
Line <n>: <problem>, <problem>
Total duty: <amount>
```

`<n>` is the line's number as the manifest gives it. The problems are written exactly `invalid HTS number`, `embargoed origin` and `invalid preference claim`, in that order. Leave out the lines with no problem. The amount is in USD with two decimals and no thousands separator or currency sign, e.g. `Total duty: 1234.56`.
