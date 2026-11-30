=========
changelog
=========

0.2.0 (2026-11-30)
------------------

- **added**: Complete auditable archival folio layer in ``resources/constructionen_1833/`` classifying all 94 300-DPI scans (84 content + 10 non-content) via ``structure_map.json``, with page-by-page visually verified ``<NNNN>.rst`` diplomatic transcriptions, ``<NNNN>.notes.rst`` philological logs, 24 graphic manifests covering 26 paired plates (``.g*.png`` + ``.g*.svg``), and ``resources/folio_reviews.json`` (84/84 verified).
- **added**: Deterministic ``src/geometor/steiner/assemble.py`` compiler (wired to ``publish assemble``) and ``tests/test_assemble.py`` compiling all 51 German ``de.rst`` leaves with cross-folio hyphenation/paragraph healing, synchronized English/German ``.. folio::`` milestones, and GitHub PR provenance tables in every ``notes.rst``.
- **added**: Universal ``summary.rst`` coverage across all 6 container nodes; relocated 4 modern ``/_static/figures/*.svg`` diagrams out of primary authorial tracks into sibling ``summary.rst`` files.
- **removed**: Retired stale OCR ``resources/constructionen_1833/extracted_text/`` dumps.

0.1.0 (2026-11-15)
------------------

- Initialize ``geometor.steiner`` (codex archetype): the Swiss synthetic geometer whose 1833 treatise proved that every Euclidean construction can be performed with a straightedge alone given a single fixed circle and its center.
