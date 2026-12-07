=========
changelog
=========

0.2.5 (2026-12-06)
------------------

- **Publication-Grade Title & Track-Language Parity**: Verified all 6 containers and 51 units directly against the 300-DPI Ostwald Nr. 60 / 1833 scans (``0005``–``0089``, including *Inhalt* on ``0089``), restoring Steiner's authentic 1833 chapter/subdivision headings (fixing ``chapter_01`` range ``§§ 3–10`` → ``§§ 3–9``), replacing invented/mismatched German and English problem subtitles with pure printed ordinals (``Erste Aufgabe``–``Achte Aufgabe`` / ``First Problem``–``Eighth Problem``, ``Aufgabe 1``–``Aufgabe 22`` / ``Problem 1``–``Problem 22``, correcting Appendix Problem 1 to *triangle*/*Dreieck*), restoring pure ``§ 1``–``§ 20`` on unheaded sections, eliminating ``(DE)`` breadcrumbs and ``Notes (Notes)``, and moving all scannable problem descriptions into ``:excerpt:`` cards and ``.. rubric::`` headers inside ``summary.rst`` and ``notes.rst``.
- **Provenance Colophon & Hygiene**: Upgraded ``src/geometor/steiner/assemble.py`` to use shared ``render_provenance_colophon`` and single-H1 ``_clean_de_body_blocks``, preserved clean ``docsrc/sources/`` without ``_stats.rst.inc``, and added ``tests/test_title_parity.py``.
- **Verification**: Passed ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` errors/warnings), ``publish folio-links`` (359/359 badges resolved), ``pytest`` (17 passed), ``ruff`` (``0`` issues), title-parity validation (``0`` issues), and ``publish build --clean`` (``0`` warnings).

0.2.4 (2026-12-03)
------------------

- **100% Source-First Codex Architecture**: Migrated all editorial tracks (51 English ``en/``, 57 unit + container ``summaries/``, 51 prose-only ``notes/``, and ``frontmatter/title-de.rst``) and the declarative 51-unit registry in ``structure_map.json["units"]`` into ``resources/constructionen_1833/``. Upgraded ``src/geometor/steiner/assemble.py`` so ``publish assemble`` deterministically compiles all 243 files under ``docsrc/constructionen_1833/`` strictly from ``resources/`` (0 diffs under ``--check``), verified by a full cold-rebuild round-trip test in ``tests/test_assemble.py``.

0.2.3 (2026-12-01)
------------------

- **Declarative Collection Container Assembly**: Wired all 6 Book Codex ``.. collection::`` container pages into ``structure_map.json["collections"]`` so ``publish assemble`` deterministically builds every book/chapter container and live ``docsrc/sources/_stats.rst.inc`` coverage stats from source (0 diffs under ``--check``).

0.2.2 (2026-12-01)
------------------

- **changed**: Refine Book Codex collection navigation (removing contrived manual TOCs while preserving authentic historical printed tables of contents), enrich collection cards with curated plain-text ``:excerpt:`` descriptions and representative ``:card_image:`` graphics, and wire Euclid references to canonical ``geometor/euclid`` InterSphinx records via ``publish v0.11.0``.

0.2.1 (2026-11-30)
------------------

- **changed**: Adopted ``photon-platform/publish`` ``v0.9.0``–``v0.10.0`` across all 26 geometric construction diagram manifests and ``src/geometor/steiner/assemble.py``: replaced all 26 routine diagram PNGs in ``docsrc/constructionen_1833/`` with calibrated ``.euclid-graphic`` ``.g*.svg`` vectors (preserving original archival crops untouched in ``resources/``), removed inline ``.. folio::`` body milestones for unbroken reading prose, and moved all source-folio links into ``:folios:`` frontmatter for the bottom navigation bar.

0.2.0 (2026-11-30)
------------------

- **added**: Complete auditable archival folio layer in ``resources/constructionen_1833/`` classifying all 94 300-DPI scans (84 content + 10 non-content) via ``structure_map.json``, with page-by-page visually verified ``<NNNN>.rst`` diplomatic transcriptions, ``<NNNN>.notes.rst`` philological logs, 24 graphic manifests covering 26 paired plates (``.g*.png`` + ``.g*.svg``), and ``resources/folio_reviews.json`` (84/84 verified).
- **added**: Deterministic ``src/geometor/steiner/assemble.py`` compiler (wired to ``publish assemble``) and ``tests/test_assemble.py`` compiling all 51 German ``de.rst`` leaves with cross-folio hyphenation/paragraph healing, synchronized English/German ``.. folio::`` milestones, and GitHub PR provenance tables in every ``notes.rst``.
- **added**: Universal ``summary.rst`` coverage across all 6 container nodes; relocated 4 modern ``/_static/figures/*.svg`` diagrams out of primary authorial tracks into sibling ``summary.rst`` files.
- **removed**: Retired stale OCR ``resources/constructionen_1833/extracted_text/`` dumps.

0.1.0 (2026-11-15)
------------------

- Initialize ``geometor.steiner`` (codex archetype): the Swiss synthetic geometer whose 1833 treatise proved that every Euclidean construction can be performed with a straightedge alone given a single fixed circle and its center.
