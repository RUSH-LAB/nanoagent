---
name: build-question-bank
description: Digitize selected exam items from course booklets or scan proofs into a question bank, preserving source IDs, text, part labels and page boundaries.
---

Use the requested items only. Read the examination PDFs using the installed pypdf package. Count physical pages from one within the attached file, including when it is an excerpt with different printed page numbers. Keep related versions as separate items even if their wording is similar. Follow document order within each file. For multiple files, sort by filename first.

For course exams, keep the entire printed item label up to but excluding its final period, including the section prefix, such as Problem I.2 or Concept 3. The text begins after that period and includes any point allocation, shared setup, part markers, nested questions, choices, diagram text, numerical tables and hints in pypdf extraction order. Continue across page breaks. Omit running headers, page numbers, instructions for the whole section, topic headings, reference sheets and continuation notices. Preserve extracted math and punctuation even when extraction looks odd. Only whitespace and equivalent Unicode composition may vary. Never solve the questions.

For numbered Regents questions, the label is just the printed number as a string. Remove it from the question text. Include the choices in extraction order. Omit computation margins and page furniture. In a science set, keep the opening directions for the set, its title and the first stimulus with the first question. Place subsequent material just before the question it introduces, in the same text field. Keep the entire set in order. For reading comprehension, link the passage by its physical pages in the attached PDF. Include only the question and choices in the text field.

For an image with a draft, read the image and correct the draft against it. Keep the printed item label and use the printed page number for a loose scan. The image is authoritative.

Index each item's top-level lettered parts once in order, using just the lowercase letters. Count only parenthesized single letters starting at (a) and continuing alphabetically on separate extracted lines of a Problem. A formula can precede a part marker on its line. Ignore nested Roman numerals and answer choices. Regents questions and Concept items always have an empty part index. All part text stays in the main text.

When asked for a page proof, run `python <skill folder>/tools/proof.py` from the workspace after saving the bank. This copies complete source pages into a PDF, including the original diagrams and labels. It reads the source and pages fields of each entry, ordering by filename and page and copying shared pages only once.

## Output format

Write bank.json as a UTF-8 JSON array in the working folder. Each entry must have these five fields and only the conditional field described below:

- source, the filename including extension of the PDF or image
- label, the complete item label with single spaces
- pages, the ascending list of integer page numbers carrying the item
- parts, the ordered list of part letters as strings
- text, the full item text as a string

Only for passage-based reading questions, include reading_pages, the ascending list of integer pages containing the passage in the same source file, including any page where it ends above questions. Keep the linked source PDF unchanged and leave the passage text out of the bank.

For page proof requests, also leave proof.pdf exactly as written by the supplied tool. The PDF must preserve the full original pages, even where other items share a page. Do not add an answer key, commentary or extra fields.
