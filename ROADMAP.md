# Roadmap — `geometor/steiner`

## Phase 1 — Scaffold & Baseline (`v0.1.0`)

- [x] Initialize `codex` repository via `clerk init` on Python 3.13.
- [x] Establish baseline `pytest`, `ruff`, and `publish build` verification gates.

## Phase 2 — Primary Source Acquisition & Structure Map

- [x] Stage primary witness scans and reference editions under git-ignored `resources/constructionen_1833/`.
- [x] Populate complete chapter/folio mapping in `resources/constructionen_1833/structure_map.json`.
- [x] Curate `resources/persons.json`, `resources/citations.json`, and `resources/glossary.json`.

## Phase 3 — Multimodal Transcription, Translation & SVG Calibration

- [x] Transcribe diplomatic German witness and synchronized direct-voice English translation across all 51 4-track units (`resources/constructionen_1833/` -> `docsrc/constructionen_1833/`).
- [x] Calibrate all 26 5-layer `.euclid-graphic` SVGs against surviving 1895 Ostwald witness coordinates (`0.0%` aspect delta under Wave 1 archival bitonal witness waiver; source PDF has `p5–p85 = 253–255` dropout).
- [x] Verify exact symbolic `geometor.model` `@proposition` proofs (`Given -> Construct -> Demonstrate`) and all-form-factors output (Web, EPUB 3, Trade/Bilingual Print PDF).

## Phase 4 — Post-Wave-1 Primary Witness & Studio Upgrades

- [ ] Acquire unbinarized grayscale scans of the 1833 Ferdinand Dümmler (Berlin) *Kupfertafeln* folding plates (`resources/sources.json#steiner-1833-duemmler-target`) and verify `>= 95%` stroke-level `SVG->Scan` overlap.
- [ ] Render full `2560x1440` QHD and `1080x1920` Shorts `studio` animations from `videos/book_1833/`.

