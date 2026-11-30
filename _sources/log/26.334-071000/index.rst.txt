:date: 26.334-071000
:author: phiarchitect
:type: log
:categories: curation
:tags: folio-pipeline, steiner, codex, release

Auditable Archival Folio Pipeline & 84-Folio German Compilation (v0.2.0)
========================================================================

.. summary::

   Completed the auditable 4-layer archival folio pipeline for Jakob Steiner's
   *Die geometrischen Constructionen* (1833; Ostwald's Klassiker Nr. 60, 1895),
   visually transcribing all 84 content folios and compiling all 51 German
   ``de.rst`` leaves deterministically from ``src/geometor/steiner/assemble.py``.

Highlights
----------

- **100% Scan Classification & Multimodal Vision**: Classified all 94 scans
  (84 content + 10 non-content) in ``resources/constructionen_1833/structure_map.json``,
  visually transcribed all 84 content folios into ``<NNNN>.rst`` + ``<NNNN>.notes.rst``,
  seeded 24 graphic manifests covering 26 paired plates, and retired stale OCR dumps.
- **Deterministic Compilation & Track Purity**: Added ``src/geometor/steiner/assemble.py``
  and ``tests/test_assemble.py``, added all 6 container ``summary.rst`` pages,
  relocated 4 modern ``/_static/figures/`` embeds into ``summary.rst``, and
  injected GitHub PR provenance tables into all 51 ``notes.rst`` files.

Verification
------------

- ``publish audit-book --strict``: 0 issues, 0 advisories.
- ``publish assemble --check``: 84/94 content folios, 26 graphics, 51 units, ``audit_ok=True``.
- ``publish folio-links``: 94 tracked scans, 250/250 directives, 211/211 badges resolved.
- ``pytest`` (13/13 passed), ``ruff check`` (0 errors), ``publish build --clean`` (0 warnings).
