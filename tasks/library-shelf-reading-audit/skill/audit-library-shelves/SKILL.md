---
name: audit-library-shelves
description: Compare a completed library shelf scan with the catalog export and make a list of books to look for, circulation discrepancies, and breaks in shelf order.
---

# Audit a library shelf scan

Use the catalog and scan exports from the same shelf check. The catalog export is `Catalog shelf list.csv`, with one row per physical copy and columns `Barcode`, `Title`, `Collection`, `Call Number`, and `Status`. Barcodes identify individual copies, even when the titles and call numbers are the same. Keep the full barcode as text, including any leading zeros.

The handheld scans are in files named `Shelf scan 01.csv`, `Shelf scan 02.csv`, and so on, with `Collection` and `Barcode` columns. The collection in the scans is the collection we walked. Read the scan files in number order and keep the rows in the order recorded. Number the data rows in each file starting at 1, after the header. Ignore blank rows and trim whitespace around input cells.

## Check what was on the shelf

- For a barcode's first scan, report `Unknown barcode` if it has no catalog record, or `Wrong collection` if its catalog record belongs to another collection. Include the catalog title when there is a record.
- For a first scan from the right collection, report `Status mismatch` if the catalog status is anything other than `Available`. It was physically scanned, so include it in the shelf-order check.
- Report every scan after a barcode's first appearance as `Duplicate scan`. Use its catalog title if known. Skip these repeat scans for the other checks, even when the first scan was in another file.
- After the scan, report `Missing from scan` for every `Available` copy in the walked collection whose barcode never appeared. A different copy of the same title does not count. Items with any other status, or from another collection, are outside the missing check.

## Check shelf order

Compare each first scan of a cataloged copy from the walked collection with the previous such scan. Skip repeats, unknown barcodes, and other collections without resetting the comparison. The order continues across scan files.

For this part of the nonfiction collection, the call numbers use a Dewey number, a three-letter author mark and a publication year, sometimes followed by a volume and copy number. For example, `641.5 HEN 2022 v. 2 c. 1` has volume 2 and copy 1. Compare the Dewey number by decimal value, then the author mark alphabetically ignoring case, then year, volume and copy number numerically. A missing volume sorts before numbered volumes, and a missing copy number counts as copy 1. Equal keys can appear in either order.

When a call number belongs before the previous one, report `Out of order` on the later scan and give the previous barcode. This flags where the order breaks so a librarian can check the shelf. Compare the next eligible scan with the current one, even when the current one broke the order.

## Output format

Save `Shelf audit.csv` with this exact header.

```csv
Finding,Barcode,Title,Scan File,Scan Row,Previous Barcode
```

Write one row per finding using the finding names above and the exact barcode and catalog title. Leave the title blank when the barcode is unknown. Use the scan's filename and data row number for scan findings. Leave both scan fields blank for missing copies. Fill `Previous Barcode` only for `Out of order`.

List scan findings in scan order. If a scan has both `Status mismatch` and `Out of order`, write the status finding first. Put missing copies last, sorted by barcode as text. If the shelf is clear, write only the header. Keep the input files intact. The final reply can just point to the report.
