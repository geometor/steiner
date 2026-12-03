"""Tests for the source-first folio-to-codex assembly pipeline in ``geometor.steiner``."""

from __future__ import annotations

from pathlib import Path

from geometor.steiner.assemble import CONTAINERS, EDITION_SLUG, assemble_edition

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_steiner_auditable_folio_pipeline_dry_run() -> None:
    """Verify all 94 scans, 84 content folios, 26 plates, 6 containers, and 51 units pass check."""
    report = assemble_edition(REPO_ROOT, write=False)
    audit = report["audit"]

    assert audit["has_structure_map"] is True
    assert audit["total_scans"] == 94
    assert audit["content_folios"] == 84
    assert audit["unmapped_scans"] == []
    assert audit["missing_rst"] == []
    assert audit["missing_notes"] == []
    assert audit["missing_crops"] == []
    assert audit["missing_svgs"] == []
    assert audit["ok"] is True
    assert report["collections_count"] == 6
    assert all(not entry["changed"] for entry in report["collections"])
    assert len(report["units"]) == 51
    assert report["diffs"] == []
    assert report["ok"] is True


def test_steiner_cold_rebuild_from_resources_alone(tmp_path: Path) -> None:
    """Prove 100% of ``docsrc/constructionen_1833/`` rebuilds cleanly from ``resources/`` alone."""
    fresh_book = tmp_path / EDITION_SLUG
    live_book = REPO_ROOT / "docsrc" / EDITION_SLUG

    write_report = assemble_edition(REPO_ROOT, write=True, book_dir=fresh_book)
    assert write_report["audit"]["ok"] is True
    assert write_report["ok"] is True
    assert write_report["diffs"] == []
    assert write_report["collections_count"] == 6
    assert len(write_report["units"]) == 51

    # Round-trip check: write=False right after write=True must produce zero diffs
    check_report = assemble_edition(REPO_ROOT, write=False, book_dir=fresh_book)
    assert check_report["audit"]["ok"] is True
    assert check_report["ok"] is True
    assert check_report["diffs"] == []
    assert all(not entry["changed"] for entry in check_report["collections"])

    # Verify every container index/summary, frontmatter title-de, unit 4-track, and SVG matches
    assert (fresh_book / "index.rst").is_file()
    assert (fresh_book / "summary.rst").is_file()
    assert (fresh_book / "title-de.rst").is_file()
    for cname in CONTAINERS:
        assert (fresh_book / cname / "index.rst").is_file()
        assert (fresh_book / cname / "summary.rst").is_file()

    for unit in write_report["units"]:
        udir = fresh_book / unit["unit_id"]
        for fname in ("index.rst", "de.rst", "summary.rst", "notes.rst"):
            assert (udir / fname).is_file(), f"Missing rebuilt track {unit['unit_id']}/{fname}"

    live_files = sorted(
        p.relative_to(live_book).as_posix() for p in live_book.rglob("*") if p.is_file()
    )
    fresh_files = sorted(
        p.relative_to(fresh_book).as_posix() for p in fresh_book.rglob("*") if p.is_file()
    )
    assert fresh_files == live_files
    assert len(fresh_files) == 243

    for rel in live_files:
        assert (fresh_book / rel).read_bytes() == (live_book / rel).read_bytes(), (
            f"Byte mismatch on cold rebuild for {rel}"
        )


def test_steiner_check_mode_detects_and_heals_drift(tmp_path: Path) -> None:
    """Verify ``write=False`` catches drift across compiled artifact classes and heals cleanly."""
    fresh_book = tmp_path / EDITION_SLUG
    assemble_edition(REPO_ROOT, write=True, book_dir=fresh_book)

    mutated_targets = [
        "index.rst",
        "summary.rst",
        "title-de.rst",
        "overview/summary.rst",
        "overview/sec_01/index.rst",
        "overview/sec_01/de.rst",
        "overview/sec_01/summary.rst",
        "overview/sec_01/notes.rst",
    ]
    for rel in mutated_targets:
        path = fresh_book / rel
        path.write_text(path.read_text(encoding="utf-8") + "\n.. drift\n", encoding="utf-8")

    missing_svg = "chapter_03/problem_01/0055.g1.svg"
    (fresh_book / missing_svg).unlink()

    drifted = assemble_edition(REPO_ROOT, write=False, book_dir=fresh_book)
    assert drifted["ok"] is False
    expected_diffs = set(mutated_targets) | {missing_svg}
    assert expected_diffs.issubset(set(drifted["diffs"]))

    healed = assemble_edition(REPO_ROOT, write=True, book_dir=fresh_book)
    assert healed["ok"] is True
    assert healed["diffs"] == []

    rechecked = assemble_edition(REPO_ROOT, write=False, book_dir=fresh_book)
    assert rechecked["ok"] is True
    assert rechecked["diffs"] == []
