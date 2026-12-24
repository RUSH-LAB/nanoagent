# Algebra II grading packets

The [NYSED Algebra II archive](https://www.nysedregents.org/algebratwo/) publishes an item rubric and a scored Model Response Set for each administration. These are selected training examples, so their score distribution does not estimate class performance. The [task freeze](../tasks.md) separates the initial pilot from the additional questions. Public examples could already be familiar to a model.

| Exam | Model responses | Rating guide | Task cases |
|---|---|---|---|
| June 2025 | [Scans](https://www.nysedregents.org/algebratwo/625/algtwo-62025-mrs.pdf) | [Guide](https://www.nysedregents.org/algebratwo/625/algtwo-62025-rg.pdf) | 001 amplitude and justification, 002 polynomial multiplication, 006 cosine sketches |
| August 2025 | [Scans](https://www.nysedregents.org/algebratwo/825/algtwo-82025-mrs.pdf) | [Guide](https://www.nysedregents.org/algebratwo/825/algtwo-82025-rg.pdf) | 003 factor theorem, 004 two-page tide modeling, 007 GDP modeling, 009 complex roots |
| January 2026 | [Scans](https://www.nysedregents.org/algebratwo/126/algtwo-12026-mrs.pdf) | [Guide](https://www.nysedregents.org/algebratwo/126/algtwo-12026-rg.pdf) | 005 radical equations, 008 free throws, 010 driving plans |

Keep the original filenames under `.cache/regents/YYYY-MM/algebra-ii/scoring/`. Run from the repository root.

```sh
uv run reports/cf57/algebra/prepare.py
```

The script renders the response area above the printed score divider, joins continuation pages to their first page, and builds a local archive in `.cache/regents-prepared/algebra/`. Its source page numbers and references are private to preparation. Only lettered PNGs in a different order, general marking rules and the item rubric go to the model. Each scan is a raster with no hidden PDF text. The task requires image input.

The original NYSED awards are external observations indexed by a digest of each paper's ordered PNG bytes. The verifier reads the original attachments, resolves each paper's award, computes the batch total, and checks all lines. A changed scan requires regeneration of the index. A single missed score or wrong total fails the case.
