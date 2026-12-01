---
name: page-translate
description: Translates virtual memory addresses to physical ones with fault detection. Use it when given a page table and a list of memory accesses.
---

# Page translate

## Task

Given a page size, the number of virtual pages, a page table, and a list of memory access requests, compute for each request its status and, when successful, its physical address. Write the results to a JSON file named `result.json` in your working directory root. The workspace starts empty; you create the file.

## Input Data

- **Page size**: the number of bytes per page.
- **Number of virtual pages**: the total count of virtual pages. Valid addresses range from zero up to (but not including) the product of the page size and the number of virtual pages. Any address outside this range is an `address_fault`.
- **Page table**: for each virtual page, it states whether the page is resident (mapped) or not. For a resident page, it gives the physical frame number (starting from zero) and whether the page is writable. Nonresident pages are unmapped.
- **Requests**: a list of accesses, each with an address and a read or write operation.

## Rules for Each Request

Determine the status and the physical address using the following priority:

1. **Address is out of range** → the status is `address_fault`, and the physical address is a sentinel value indicating a fault.
2. **Page is not resident** (no entry or marked nonresident) → the status is `page_fault`, and the physical address is the same sentinel value.
3. **Write to a read‑only page** (the request is a write and the resident page is not writable) → the status is `protection_fault`, and the physical address is the same sentinel value.
4. **Otherwise** → the status is `ok`. The physical address is the frame number multiplied by the page size plus the remainder of the address divided by the page size.

Reading a read‑only page is always allowed. Aliasing (multiple virtual pages mapping to the same physical frame) is permitted.

## Output File

Write a JSON file named `result.json` in your working directory root. It must contain exactly two keys:

- `statuses`: an array of strings, one per request in the same order as the input. Each string is one of `ok`, `address_fault`, `page_fault`, or `protection_fault`.
- `physical`: an array of integers, one per request in the same order. For `ok` requests, the value is the computed physical address; for any fault, the value is the sentinel fault indicator.

The file must be valid JSON, with only these two keys and no other keys or extra data.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "result": {
    "statuses": [
      "<one of ok, address_fault, page_fault, protection_fault>"
    ],
    "physical": [
      <a whole number: integer>
    ]
  }
}
```

Its fields:

- `path` (text): path
- `result` (object): result
  - `statuses` (list): statuses
  - `physical` (list): physical
