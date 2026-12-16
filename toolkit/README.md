# Deterministic digest toolkit

Python 3.9+; install `python3 -m pip install -r toolkit/requirements.txt`.

## Files and format

- `template.html`: exact CSS from approved 7–9 December reference, persistent card/figure/details/rating UI. No science or embedded image payloads.
- `render_digest.py`: deterministic rendering, rejects duplicate IDs, unsafe editorial markup and existing output paths.
- `digest.json`: revised 10–15 December content, schema version 2 (version 1 remains renderable). Edition fields: title, edition, storage_key, intro_html, footer_html; sections contain unique id, title and articles. Articles contain id, title, label, meta_html, summary_html, detail_html, links_html and figures. Arbitrary sections/articles/figures. Figures may use preserved `html` or structured src, alt, source_url, caption. HTML fields are trusted editorial fragments, not arbitrary scripts/styles. Future producers should use structured figures. Missing future-prospects sections must be omitted.
- `collect_arxiv.py`: all titles/authors/metadata from announcement lists; no keyword exclusions. Deduplicates by ID. Recent endpoint has limited coverage: fails closed for missing weekdays, requiring archived lists or explicit holiday reconciliation. It is not a historical backfill service. A subsequent run must compare IDs against a delivered manifest, not just this batch.
- `validate_digest.py`: anchors, IDs, JS targets, optional HTTP link/image checks. Network failures are reported, not silently counted as success.
- `run_log.py`: atomic public progress JSON. Only fixed stage/state/counter/error-code fields; no raw exceptions, recipient addresses, prompts or tokens. Use safe non-personal run IDs and period labels.
- `content_audit.json`: measured source comparison. No scientific re-analysis.

Run from repository root:

```
python3 toolkit/render_digest.py toolkit/digest.json NEW_EDITION.html
python3 toolkit/validate_digest.py NEW_EDITION.html --network
python3 toolkit/run_log.py monitor/demo.json safe-run-id 'edition dates' render ok
```

See [CONTENT_FORMAT.md](CONTENT_FORMAT.md) for the editorial contract and section types. Run `python3 toolkit/check_content.py toolkit/digest.json` before rendering; schema 2 also enforces this automatically.

Rendering and technical validation need no model. Journal event calls should be made at each stage boundary and after batches of scientific analysis (for example 3 articles); use done/total counters. `--publish` commits/pushes ONLY the log path, with existing Git authentication. Publish progress immediately after a stage changes; GitHub Pages builds/caching introduce delay, so this is not a live process heartbeat. The static monitor polls the journal every 30 seconds; it does not create progress events. Missing finish time means unknown outcome, not success. The supplied demo marks unexecuted research/email stages skipped and synthetic workflow stages demo.

## Cloud integration

Cloud worker needs Python, dependencies, approved network to arXiv and image hosts, repository checkout, Git write authentication OR a GitHub connector, and Gmail connector. Do not copy Mac paths or credentials. Public GitHub connector metadata/file writes and Gmail send were previously available; local Git network success does not prove availability inside a future worker. A cloud run previously obtained Library preferences and browsed arXiv, but this session does NOT rerun the worker or prove its Python/network/Git/file-transfer support.

If Git push is unavailable but GitHub connector is present, transport the small text files programmatically through Git data APIs (blob/tree/commit/ref with expected head) or contents API. Never print image base64 in model context. Binary figure blobs require base64 API support or authenticated Git. Without an executor capable of programmatic file/connector transfer, stop and log a capability failure; do not generate CSS again.

Image acquisition should download the exact credited source URL to a repository-relative assets path, verify MIME/size/hash, and retain original source and caption. The content-v2 test caches original images in repository-relative paths and records source/hash provenance. Never invent missing figures.

Email is a separate, explicitly authorized connector stage after publication/HTTP verification. Store the delivery receipt in PRIVATE state; the public journal may only report email ok/failed. A receipt with unknown outcome requires checking Sent before retrying. No email sender, credentials or automatic workflow is installed here. Recipient/preferences/instructions belong in private task configuration, never the public repository. Usage counters are unavailable; time is not a proxy for tokens.

Each future worker must preflight its actual capabilities, publish stage-by-stage logs and verify Gmail receipts/deduplication. Do not infer cloud capabilities from the local Mac. Existing archive/index and published editions must not be overwritten by this toolkit.

`cache_images.py INPUT.json OUTPUT.json --assets assets` downloads exact original image URLs, checks MIME and a 20 MB ceiling, records SHA-256/source provenance, and rewrites only figure image paths. Paths are relative to the output JSON directory; place rendered HTML alongside that JSON or preserve that assets layout. Source links/captions remain unchanged. The content-v2 test uses cached originals. The earlier technical cloud test proved rendering/publication/email for that execution; it does not certify future scientific content quality.
