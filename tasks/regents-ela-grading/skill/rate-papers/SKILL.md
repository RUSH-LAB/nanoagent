---
name: rate-papers
description: Rate handwritten Regents English language arts practice papers with the supplied holistic rubrics and summarize each packet for a scoring workshop.
---

Each packet contains an exam booklet and one or both writing parts. Read the relevant task and passages in exam.pdf with pypdf. Review the corresponding rubric image and all handwritten pages of each paper. In P2-A-1.png, P2 identifies the argument essay, A is the paper and 1 is its first page. P3 identifies text analysis. Letters restart in each part and do not identify the same writer across parts.

Apply the rubric holistically, including its scoring caps, and estimate the official integer level for each paper. Part 2 ranges from 0 to 6 and Part 3 from 0 to 4. Use the raw level before any exam weighting. For each part also count the papers at each level, including levels with zero papers.

## Output format

End with an <answer> block closed by </answer>. For each supplied part in numerical order, give one line per paper in alphabetical order with its identifier and level separated by whitespace, such as P2-A 3. Then give one line starting with the part and the word counts followed by the counts from level zero through the maximum, all separated by whitespace. Include no other text inside the block.
