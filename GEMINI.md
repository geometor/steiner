# GEOMETOR • `steiner`

the Swiss synthetic geometer whose 1833 treatise proved that every Euclidean construction can be performed with a straightedge alone given a single fixed circle and its center

---

## 1. Repository Identity & Archetype

- **Organization**: `geometor` (`GEOMETOR`)
- **Package**: `geometor.steiner` (`src/geometor/steiner/`)
- **Archetype**: `codex`
- **Work**: *Die geometrischen Constructionen, ausgeführt mittelst der geraden Linie und Eines festen Kreises* — Jakob Steiner

---

## 2. Architectural & Editorial Mandates

1. **Python 3.13 & Exact Symbolic Standards**:
   - Every Python module begins with a module docstring followed immediately by `from __future__ import annotations`, built-in generic types (`list`, `dict`, `tuple`, `X | Y`), Google-style docstrings, and an explicit `__all__`.
   - Zero `float` or `sympy.Float` approximations in symbolic geometry constructions.
2. **Digital Scriptorium Codex Discipline (`codex`)**:
   - **Multimodal Scan Vision Over OCR**: Always inspect 300 DPI archival page scans directly via `view_file`; never rely on `pdftotext`, `pypdf`, or embedded OCR text layers for transcription, formulas, or geometric labels.
   - **Strict Content / Code Separation**: Keep `docsrc/constructionen_1833/` (`:layout: book`) dedicated to faithful source transcription, translations, scholarly apparatus, and calibrated `.euclid-graphic` SVGs—never embed executable `py_file` scripts inside historical treatise tracks.
   - **Auditable Source-First Pipeline**: Visually vetted per-folio transcriptions (`resources/constructionen_1833/folios/<NNNN>.{rst,notes.rst,json}`), canonical `structure_map.json` (94 scans = 84 content + 10 non-content, 6 declarative `collections`, 51 `units`), `resources/folio_reviews.json`, and sibling editorial tracks (`en/`, `summaries/`, `notes/`, `frontmatter/`) compile deterministically into 100% of `docsrc/constructionen_1833/` (all 243 files) via `src/geometor/steiner/assemble.py` (`publish assemble`).
   - **Git Hygiene**: Never commit `.pdf` files or raw raster scan directories (`resources/**/scans/*.png`) to git.

---

## 3. Verification Commands (Offline Sandbox Safe)

```bash
uv run --no-sync pytest
ruff check src tests demos
publish build
```
