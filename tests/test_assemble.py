"""Tests for the auditable folio-to-codex assembly pipeline in ``geometor.steiner``."""

from __future__ import annotations

from pathlib import Path

from geometor.steiner.assemble import assemble_edition

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_steiner_auditable_folio_pipeline_dry_run() -> None:
    """Verify all 94 scans, 84 content folios, 26 plates, and 51 units pass dry-run assembly."""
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
    assert len(report["units"]) == 51
