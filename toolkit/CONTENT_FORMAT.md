# Scientific content format, version 2

The reference presentation is the expanded edition for 7–9 December 2026. Its CSS stays in `template.html`. The renderer handles presentation; each edition supplies only content and source metadata.

## Sections

Each section has `id`, `title`, `kind`, and `articles`. Supported kinds are `main`, `more`, `people`, `imageweek`, and `optional`. Keep distinct purposes visible: main analyses, useful shorter results/data releases, relevant work by familiar authors, and a scientifically informative original image. Do not fill sections with unrelated material to meet a quota. If no suitable new image exists, record `image_section_exception` explicitly instead of dropping the section silently. Do not repeat an old paper just to populate a section.

## Main article

- `title`: a concrete result with its object or method; avoid enigmatic questions and unexplained shorthand.
- `summary_html`: a self-contained Russian paragraph, usually 55–130 words, explaining object/sample, data or calculation, result with key numbers, and the qualification that changes its meaning. Typically 3–5 connected sentences. Name the object again when switching between several objects. Avoid chains of numbers with unclear referents.
- `why_html`: a brief relevance statement. Label proposed applications as applications, not results of the paper.
- `detail_html`: a full-text-based analysis 3–5 times the summary length, separated into data, method, quantitative results, and limitations. Add scientific information beyond the summary; never expand by paraphrasing it repeatedly. Distinguish direct measurement, a fitted model parameter, and physical interpretation. Report confidence levels and assumptions. Future tests appear only when actually proposed in the paper.
- `full_text_status: reviewed` and `source_url`: provenance for a completed full-text analysis. If full text is unavailable, state that explicitly and use a shorter item; do not simulate a main analysis.
- `figures`: one or more original scientific figures, visible outside details. Each has `src`, `alt`, `source_url`, and `caption` containing author attribution, figure/panel number, what is shown, and relevant caveats. Use multiple panels when comparing objects or methods; a PDF link is not a displayed figure. A genuinely unavailable or unsuitable figure requires a documented `figure_exception`.
- `meta_html`, `links_html`: announcement/date metadata and original source links.

Do not introduce a textbook background section, universal future-work boilerplate, invented numbers, or generic relevance claims. Read the actual figure caption, axes, units, and panel labels. Fetch the exact source image; do not redraw it. SVG `<object data>` in arXiv HTML can reference an original figure just as an `<img src>` does.

## Checks and reproducibility

`check_content.py` checks structure, lengths/ratios, provenance fields and figure presence. `render_digest.py` runs those checks automatically for schema 2. Mechanical checks do not certify scientific validity: a final editorial review must verify facts against the source, numerical attribution to the correct object, and intelligible Russian prose. Figures can be cached without any model involvement with `cache_images.py`.

After rendering, run `validate_digest.py` and inspect desktop/mobile presentation, image loading, section navigation, and expand/collapse. Network failures make validation fail. Preserve previous editions and archive entry points when publishing a content test.

`fixtures/digest_2026-12-10_15_v1.json` preserves the old extracted content for regression comparisons. `digest.json` contains the revised content test. Image provenance and SHA-256 hashes are in `content_v2_images.json`; `content_v2_checks.json` records structural metrics. Local revisions to this test do not imply a new search of all arXiv announcements.
