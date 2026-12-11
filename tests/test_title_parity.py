"""Publication-grade primary-source title-parity tests for ``geometor.steiner``."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = REPO_ROOT / "docsrc" / "constructionen_1833"
ED_DIR = REPO_ROOT / "resources" / "constructionen_1833"

_UNDERLINE_RE = re.compile(r"^([=\-~^+\*])\1{2,}$")
_META_RE = re.compile(r"^:([a-zA-Z0-9_-]+):\s*(.*)$")
_FORBIDDEN_DE_TOKENS = (
    "Problem",
    "Prob.",
    "Notes",
    "Summary",
    "Appendix",
    "Chapter",
    "Editorial",
    "(DE)",
    "(Deutsch",
    "— German",
    "— English",
)
_ALL_CAPS_PREFIX_RE = re.compile(r"^(?:SUMMARY|NOTES|ENGLISH|GERMAN|APPENDIX|CHAPTER)\b")

_EXPECTED_CH3_DE = (
    "Erste Aufgabe",
    "Zweite Aufgabe",
    "Dritte Aufgabe",
    "Vierte Aufgabe",
    "Fünfte Aufgabe",
    "Sechste Aufgabe",
    "Siebente Aufgabe",
    "Achte Aufgabe",
)
_EXPECTED_CH3_EN = (
    "First Problem",
    "Second Problem",
    "Third Problem",
    "Fourth Problem",
    "Fifth Problem",
    "Sixth Problem",
    "Seventh Problem",
    "Eighth Problem",
)
_UNHEADED_SECTIONS = (
    ("overview/sec_01", "§ 1"),
    ("overview/sec_02", "§ 2"),
    ("chapter_01/sec_04", "§ 4"),
    ("chapter_01/sec_05", "§ 5"),
    ("chapter_01/sec_07", "§ 7"),
    ("chapter_02/sec_12", "§ 12"),
    ("chapter_02/sec_13", "§ 13"),
    ("chapter_02/sec_15", "§ 15"),
    ("chapter_02/sec_16", "§ 16"),
    ("chapter_03/sec_18_intro", "§ 18"),
    ("appendix/sec_20", "§ 20"),
)
_HEADED_SECTIONS = {
    "chapter_01/sec_03": (
        "§ 3 — I. Harmonische Strahlen und Punkte, Transversalen",
        "§ 3 — I. Harmonic Rays and Points, Transversals",
    ),
    "chapter_01/sec_06": (
        "§ 6 — II. A. Wenn Parallele, oder rational getheilte Strecken gegeben sind",
        "§ 6 — II. A. When Parallels or Rationally Divided Segments Are Given",
    ),
    "chapter_01/sec_08": (
        "§ 8 — II. B. Wenn zwei Paar Parallele, oder zwei rational getheilte Strecken, "
        "oder Parallele und rational getheilte Strecken zugleich gegeben sind",
        "§ 8 — II. B. When Two Pairs of Parallels, or Two Rationally Divided Segments, "
        "or Parallels and Rationally Divided Segments Together Are Given",
    ),
    "chapter_01/sec_09": (
        "§ 9 — II. C. Wenn ein Quadrat gegeben ist",
        "§ 9 — II. C. When a Square Is Given",
    ),
    "chapter_02/sec_10": (
        "§ 10 — I. Von harmonischen Eigenschaften",
        "§ 10 — I. On Harmonic Properties",
    ),
    "chapter_02/sec_11": (
        "§ 11 — II. Vom Aehnlichkeitspunkt",
        "§ 11 — II. On the Center of Similitude",
    ),
    "chapter_02/sec_14": (
        "§ 14 — III. A. Vom Ort der gleichen Potenzen",
        "§ 14 — III. A. On the Locus of Equal Powers",
    ),
    "chapter_02/sec_17": (
        "§ 17 — III. B. Von der gemeinschaftlichen Potenz",
        "§ 17 — III. B. On the Common Power",
    ),
    "chapter_03/sec_19": (
        "§ 19",
        "§ 19",
    ),
    "appendix/editorial_notes": (
        "Anmerkungen",
        "Annotations",
    ),
}


def _parse_rst(path: Path) -> tuple[dict[str, str], list[tuple[str, str, int]], str]:
    """Extract frontmatter metadata, all underlined headings, and first rubric from ``path``."""
    lines = path.read_text(encoding="utf-8").splitlines()
    meta: dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            if meta:
                break
            idx += 1
            continue
        match = _META_RE.match(stripped)
        if match:
            meta[match.group(1)] = match.group(2).strip()
            idx += 1
            continue
        break

    headings: list[tuple[str, str, int]] = []
    rubric = ""
    i = idx
    while i < len(lines) - 1:
        cur = lines[i].strip()
        nxt = lines[i + 1].strip()
        if not rubric and cur.startswith(".. rubric::"):
            rubric = cur[len(".. rubric::") :].strip()
        # Handle overline + title + underline (e.g., title-de.rst)
        if (
            _UNDERLINE_RE.match(cur)
            and i + 2 < len(lines)
            and lines[i + 1].strip()
            and _UNDERLINE_RE.match(lines[i + 2].strip())
            and lines[i + 2].strip()[0] == cur[0]
        ):
            title_text = lines[i + 1].strip()
            headings.append((title_text, cur[0], min(len(cur), len(lines[i + 2].strip()))))
            i += 3
            continue
        if (
            cur
            and not cur.startswith((":", "..", "*", "-", "|"))
            and _UNDERLINE_RE.match(nxt)
        ):
            headings.append((cur, nxt[0], len(nxt)))
            i += 2
            continue
        i += 1
    return meta, headings, rubric


def test_every_codex_rst_heading_is_structurally_clean() -> None:
    """Verify single H1, valid underline lengths, no :math: in titles, and no ALL-CAPS prefixes."""
    rst_files = sorted(BOOK_DIR.rglob("*.rst"))
    assert len(rst_files) == 217  # 243 total files - 26 SVGs

    for rst_path in rst_files:
        meta, headings, _rubric = _parse_rst(rst_path)
        assert headings, f"Missing heading in {rst_path}"
        h1_entries = [h for h in headings if h[1] == "="]
        assert len(h1_entries) == 1, f"Expected strictly one H1 in {rst_path}, got {h1_entries}"
        h1_text = h1_entries[0][0]

        for text, _ch, ulen in headings:
            assert ulen >= len(text), (
                f"Underline too short ({ulen} < {len(text)}) for {text!r} in {rst_path}"
            )

        title_meta = meta.get("title", "")
        bc_meta = meta.get("breadcrumb_title", "")
        if title_meta:
            assert title_meta == h1_text, (
                f":title: ({title_meta!r}) != H1 ({h1_text!r}) in {rst_path}"
            )
        for field_val in (h1_text, title_meta, bc_meta):
            assert ":math:" not in field_val, f"Forbidden :math: in title metadata of {rst_path}"
            assert not _ALL_CAPS_PREFIX_RE.match(field_val), (
                f"Legacy ALL-CAPS prefix in {field_val!r} ({rst_path})"
            )


def test_primary_source_title_parity_across_all_51_units() -> None:
    """Verify 100% authentic 1833/1895 German headings and exact English parity across 51 units."""
    smap = json.loads((ED_DIR / "structure_map.json").read_text(encoding="utf-8"))
    units = smap["units"]
    assert len(units) == 51

    # 1. Unheaded sections (§ 1, § 2, § 4, § 5, § 7, § 12, § 13, § 15, § 16, § 18, § 20)
    for uid, expected in _UNHEADED_SECTIONS:
        de_meta, de_heads, _ = _parse_rst(BOOK_DIR / uid / "de.rst")
        en_meta, en_heads, _ = _parse_rst(BOOK_DIR / uid / "index.rst")
        assert de_heads[0][0] == expected, f"Expected bare {expected} in {uid}/de.rst"
        assert en_heads[0][0] == expected, f"Expected bare {expected} in {uid}/index.rst"
        assert de_meta["breadcrumb_title"] == expected
        assert en_meta["breadcrumb_title"] == expected

    # 2. Headed sections and Anmerkungen
    for uid, (exp_de, exp_en) in _HEADED_SECTIONS.items():
        de_meta, de_heads, _ = _parse_rst(BOOK_DIR / uid / "de.rst")
        en_meta, en_heads, _ = _parse_rst(BOOK_DIR / uid / "index.rst")
        assert de_heads[0][0] == exp_de, f"DE mismatch in {uid}: {de_heads[0][0]!r}"
        assert en_heads[0][0] == exp_en, f"EN mismatch in {uid}: {en_heads[0][0]!r}"
        assert de_meta["title"] == exp_de
        assert en_meta["title"] == exp_en

    # 3. Chapter III Problems 1–8 (exact spelled German ordinals / English ordinals)
    for idx, (exp_de, exp_en) in enumerate(
        zip(_EXPECTED_CH3_DE, _EXPECTED_CH3_EN, strict=True), start=1
    ):
        uid = f"chapter_03/problem_{idx:02d}"
        de_meta, de_heads, _ = _parse_rst(BOOK_DIR / uid / "de.rst")
        en_meta, en_heads, _ = _parse_rst(BOOK_DIR / uid / "index.rst")
        assert de_heads[0][0] == exp_de
        assert de_meta["breadcrumb_title"] == exp_de
        assert en_heads[0][0] == exp_en
        assert en_meta["breadcrumb_title"] == exp_en
        assert ":" not in de_heads[0][0]
        assert ":" not in en_heads[0][0]

    # 4. Appendix Problems 1–22 (exact Arabic numbering, zero invented subtitles)
    for idx in range(1, 23):
        uid = f"appendix/problem_{idx:02d}"
        exp_de = f"Aufgabe {idx}"
        exp_en = f"Problem {idx}"
        de_meta, de_heads, _ = _parse_rst(BOOK_DIR / uid / "de.rst")
        en_meta, en_heads, _ = _parse_rst(BOOK_DIR / uid / "index.rst")
        assert de_heads[0][0] == exp_de
        assert de_meta["breadcrumb_title"] == exp_de
        assert en_heads[0][0] == exp_en
        assert en_meta["breadcrumb_title"] == exp_en
        assert ":" not in de_heads[0][0]
        assert ":" not in en_heads[0][0]

    # 5. Global German track purity & English excerpt / Summary / Notes colophon checks
    for entry in units:
        uid = entry["id"]
        de_meta, de_heads, _ = _parse_rst(BOOK_DIR / uid / "de.rst")
        en_meta, _en_heads, _ = _parse_rst(BOOK_DIR / uid / "index.rst")
        _sum_meta, sum_heads, sum_rubric = _parse_rst(BOOK_DIR / uid / "summary.rst")
        _not_meta, not_heads, not_rubric = _parse_rst(BOOK_DIR / uid / "notes.rst")

        for field_val in (de_heads[0][0], de_meta["title"], de_meta["breadcrumb_title"]):
            for tok in _FORBIDDEN_DE_TOKENS:
                assert tok not in field_val, (
                    f"Forbidden token {tok!r} in {uid}/de.rst: {field_val!r}"
                )

        assert len(en_meta.get("excerpt", "")) >= 40, f"Missing rich :excerpt: in {uid}/index.rst"
        assert de_meta.get("subtitle"), f"Missing :subtitle: in {uid}/de.rst"
        assert en_meta.get("subtitle"), f"Missing :subtitle: in {uid}/index.rst"
        assert de_meta["subtitle"] != de_meta["title"], f"Duplicate subtitle in {uid}/de.rst"
        assert en_meta["subtitle"] != en_meta["title"], f"Duplicate subtitle in {uid}/index.rst"
        _en_meta2, _en_h2, en_rubric = _parse_rst(BOOK_DIR / uid / "index.rst")
        boilerplate_hdr = "Jakob Steiner — *Die geometrischen Constructionen*"
        assert en_rubric and boilerplate_hdr not in en_rubric, (
            f"Boilerplate or missing .. rubric:: in {uid}/index.rst: {en_rubric!r}"
        )
        assert sum_heads[0][0].endswith(" — Summary"), f"Unexpected summary H1 in {uid}"
        assert sum_rubric, f"Missing .. rubric:: in {uid}/summary.rst"
        assert not_heads[0][0].endswith(" — Notes"), f"Unexpected notes H1 in {uid}"
        assert not_rubric, f"Missing .. rubric:: in {uid}/notes.rst"

        notes_text = (BOOK_DIR / uid / "notes.rst").read_text(encoding="utf-8")
        assert ".. container:: provenance-colophon" in notes_text, (
            f"Missing provenance-colophon in {uid}/notes.rst"
        )
        assert ".. list-table:: Primary-Source Folio Traceability" not in notes_text

    # 6. Verify Appendix Problem 1 excerpt accurately matches Steiner's Dreiecke (triangles)
    p1_en_meta, _, _ = _parse_rst(BOOK_DIR / "appendix" / "problem_01" / "index.rst")
    assert "triangle" in p1_en_meta["excerpt"].lower()

    # 7. Preserve pre-existing sources hygiene (no _stats.rst.inc)
    assert not (REPO_ROOT / "docsrc" / "sources" / "_stats.rst.inc").exists()
