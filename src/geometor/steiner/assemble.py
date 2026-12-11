"""Source-first auditable folio-to-codex assembly pipeline for GEOMETOR Steiner.

Deterministically compiles EVERY file under ``docsrc/constructionen_1833/`` from
canonical primary and editorial sources under ``resources/constructionen_1833/``:

- Declarative Book Codex ``.. collection::`` containers from
  ``structure_map.json["collections"]`` via ``sync_collection_containers``
- Frontmatter title page (``title-de.rst``) from ``frontmatter/title-de.rst``
- Book-root and chapter container summaries from ``summaries/{book_root,<container>}.rst``
- All 51 German ``de.rst`` leaves from vetted ``folios/<NNNN>.rst`` transcriptions and
  ``structure_map.json["units"]`` via ``assemble_unit_folios``
- All 51 English ``index.rst`` leaves from ``en/<unit>.rst`` with synchronized
  ``:folios:`` frontmatter and stripped superseded diagram PNG references
- All 51 unit ``summary.rst`` tracks from ``summaries/<unit>.rst``
- All 51 unit ``notes.rst`` tracks from ``notes/<unit>.rst`` plus deterministic
  GitHub scholar-audit provenance colophons
- All 26 calibrated ``.euclid-graphic`` ``.g*.svg`` vectors via ``sync_unit_graphics``

Usage::

    python -m geometor.steiner.assemble --check
    python -m geometor.steiner.assemble
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        assemble_unit_folios,
        audit_edition_structure,
        load_structure_map,
        migrate_inline_folios_to_frontmatter,
        parse_folio_rst,
        render_provenance_colophon,
        strip_superseded_png_pictures,
        sync_collection_containers,
        sync_unit_graphics,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        assemble_unit_folios,
        audit_edition_structure,
        load_structure_map,
        migrate_inline_folios_to_frontmatter,
        parse_folio_rst,
        render_provenance_colophon,
        strip_superseded_png_pictures,
        sync_collection_containers,
        sync_unit_graphics,
    )

__all__ = [
    "CONTAINERS",
    "EDITION_SLUG",
    "assemble_edition",
    "collect_edition_folios",
    "compile_unit_notes",
    "default_repo_root",
    "discover_ordered_units",
    "inject_provenance_into_notes",
    "main",
]

EDITION_SLUG = "constructionen_1833"
CONTAINERS = ("overview", "chapter_01", "chapter_02", "chapter_03", "appendix")
DEFAULT_DE_TRACK_LABEL = "German"
DEFAULT_TRACKS = "English: index | German: de | Summary: summary | Notes: notes"
PROVENANCE_BEGIN = ".. BEGIN_FOLIO_PROVENANCE"
PROVENANCE_END = ".. END_FOLIO_PROVENANCE"
_UNIT_BREAK_RE = re.compile(r"^\.\.\s+unit-break::\s*(\S+)\s*$")
_FN_DEF_RE = re.compile(r"^\.\.\s+\[(\*|\d+|#[^\]]*)\]")
_PAGE_MARKER_PREFIX_RE = re.compile(r"^(\[\d+\])\s+(.*)$")
_UNDERLINE_RE = re.compile(r"^([=\-~^+\*])\1{2,}$")
_DEMOTE_UNDERLINE = {"=": "-", "-": "~", "~": "^", "^": "+", "+": "*"}


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/steiner`` repository."""
    return Path(__file__).resolve().parents[3]


def _normalize_unit_id(raw: str) -> str:
    """Strip any leading ``constructionen_1833/`` prefix to canonical relative unit ID."""
    cleaned = raw.strip().strip("/")
    prefix = f"{EDITION_SLUG}/"
    return cleaned[len(prefix) :] if cleaned.startswith(prefix) else cleaned


def _split_folio_sequential(
    rec: FolioRecord,
    active_unit: str,
) -> tuple[list[tuple[str, FolioRecord]], str]:
    """Split a folio on ``.. unit-break::`` markers, handling carryover from ``active_unit``."""
    rec_unit = _normalize_unit_id(rec.unit) if rec.unit else ""
    first_break_idx: int | None = None
    first_break_unit = ""
    for idx, blk in enumerate(rec.body_blocks):
        m = _UNIT_BREAK_RE.match(blk.strip())
        if m:
            first_break_idx = idx
            first_break_unit = _normalize_unit_id(m.group(1))
            break

    # If the first unit-break occurs mid-page and targets rec_unit, leading blocks belong
    # to the previous folio's active_unit (carryover text).
    if (
        first_break_idx is not None
        and first_break_idx > 0
        and active_unit
        and first_break_unit == rec_unit
    ):
        current_unit = active_unit
    else:
        current_unit = rec_unit or active_unit

    segments: list[tuple[str, list[str]]] = []
    buf: list[str] = []
    for blk in rec.body_blocks:
        m = _UNIT_BREAK_RE.match(blk.strip())
        if m:
            if buf and current_unit:
                segments.append((current_unit, buf))
            current_unit = _normalize_unit_id(m.group(1))
            buf = []
        else:
            buf.append(blk)
    if buf and current_unit:
        segments.append((current_unit, buf))

    if not segments:
        return [], current_unit or active_unit

    if (
        len(segments) == 1
        and segments[0][0] == rec_unit
        and len(segments[0][1]) == len(rec.body_blocks)
    ):
        return [(segments[0][0], rec)], segments[0][0]

    out: list[tuple[str, FolioRecord]] = []
    for seg_unit, seg_blocks in segments:
        seg_text = "\n\n".join(seg_blocks)
        seg_graphics = [
            g
            for g in rec.graphics
            if g.file in seg_text or (g.svg_file and g.svg_file in seg_text)
        ]
        seg_footnotes: list[str] = []
        for fn in rec.footnote_blocks:
            m_fn = _FN_DEF_RE.match(fn.strip())
            if m_fn and f"[{m_fn.group(1)}]_" in seg_text:
                seg_footnotes.append(fn)
        seg_rec = FolioRecord(
            folio_id=rec.folio_id,
            rst_path=rec.rst_path,
            png_path=rec.png_path,
            notes_path=rec.notes_path,
            json_path=rec.json_path,
            page=rec.page,
            book=rec.book,
            section=rec.section,
            title=rec.title,
            language=rec.language,
            status=rec.status,
            unit=seg_unit,
            kind=rec.kind,
            signature=rec.signature,
            frontmatter=rec.frontmatter,
            body_blocks=seg_blocks,
            footnote_blocks=seg_footnotes,
            graphics=seg_graphics,
        )
        out.append((seg_unit, seg_rec))

    return out, out[-1][0]


def collect_edition_folios(repo_root: Path) -> dict[str, list[FolioRecord]]:
    """Load all transcribed content folios and group them by canonical relative unit ID."""
    edition_dir = repo_root / "resources" / EDITION_SLUG
    smap = load_structure_map(edition_dir)
    mapped = smap.get("folios", {}) if isinstance(smap, dict) else {}
    fdir = edition_dir / "folios"

    grouped: dict[str, list[FolioRecord]] = {}
    active_unit = ""
    for rst_path in sorted(fdir.glob("[0-9][0-9][0-9][0-9].rst")):
        if rst_path.name.endswith(".notes.rst"):
            continue
        fid = rst_path.stem
        rec = parse_folio_rst(rst_path, structure_entry=mapped.get(fid))
        if rec.kind in ("archive_boilerplate", "blank", "bound_with"):
            continue
        segs, active_unit = _split_folio_sequential(rec, active_unit)
        for seg_unit, seg_rec in segs:
            grouped.setdefault(seg_unit, []).append(seg_rec)
    return grouped


def discover_ordered_units(edition_dir: Path) -> list[str]:
    """Return the 51 canonical leaf unit paths in treatise order from ``structure_map.json``."""
    smap = load_structure_map(edition_dir)
    raw_units = smap.get("units")
    if not isinstance(raw_units, list) or not raw_units:
        raise ValueError(
            f"Missing declarative 'units' registry in {edition_dir / 'structure_map.json'}"
        )
    return [_normalize_unit_id(str(entry["id"])) for entry in raw_units]


def compile_unit_notes(
    prose_text: str,
    folios: list[FolioRecord],
    *,
    repo_root: Path,
    unit_rel_docsrc: str,
) -> str:
    """Combine clean source notes prose with a deterministic GitHub provenance colophon."""
    colophon_rst = render_provenance_colophon(
        folios,
        repo_root=repo_root,
        gh_org="geometor",
        gh_repo="steiner",
        gh_branch="main",
        unit_rel_docsrc=unit_rel_docsrc,
    ).strip()
    block = f"{PROVENANCE_BEGIN}\n\n{colophon_rst}\n\n{PROVENANCE_END}\n"
    if PROVENANCE_BEGIN in prose_text and PROVENANCE_END in prose_text:
        pattern = re.compile(
            re.escape(PROVENANCE_BEGIN) + r".*?" + re.escape(PROVENANCE_END) + r"\n?",
            re.DOTALL,
        )
        return pattern.sub(block, prose_text, count=1)
    sep = "\n\n----\n\n" if prose_text.strip() else ""
    return prose_text.rstrip() + sep + block


def inject_provenance_into_notes(
    notes_path: Path,
    folios: list[FolioRecord],
    *,
    repo_root: Path,
    unit_rel_docsrc: str,
    write: bool = True,
) -> str:
    """Insert or refresh the GitHub scholar-audit provenance colophon in ``notes_path``."""
    existing = notes_path.read_text(encoding="utf-8") if notes_path.is_file() else ""
    updated = compile_unit_notes(
        existing,
        folios,
        repo_root=repo_root,
        unit_rel_docsrc=unit_rel_docsrc,
    )
    if write:
        notes_path.parent.mkdir(parents=True, exist_ok=True)
        notes_path.write_text(updated, encoding="utf-8")
    return updated


def _sync_text_file(
    target_path: Path,
    content: str,
    *,
    book_dir: Path,
    write: bool,
    diffs: list[str],
    written: list[str],
) -> bool:
    """Compare ``content`` with ``target_path``, writing or recording drift."""
    rel = target_path.relative_to(book_dir).as_posix()
    existing = target_path.read_text(encoding="utf-8") if target_path.is_file() else None
    changed = existing != content
    if changed:
        if write:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(content, encoding="utf-8")
            written.append(rel)
        else:
            diffs.append(rel)
    return changed


def _is_two_line_heading(block: str) -> bool:
    """Return True if ``block`` is a 2-line underlined RST heading."""
    lines = block.splitlines()
    return (
        len(lines) == 2
        and bool(lines[0].strip())
        and not lines[0].lstrip().startswith((":", ".."))
        and bool(_UNDERLINE_RE.match(lines[1].strip()))
    )


def _strip_heading_punct(text: str) -> str:
    """Normalize a heading string for duplicate detection."""
    cleaned = text.strip().rstrip(".").strip()
    m = _PAGE_MARKER_PREFIX_RE.match(cleaned)
    return m.group(2).strip() if m else cleaned


_COLLAPSE_HEAD_RE = re.compile(r"^\.\.\s+collapse::\s+.*$")


def _strip_empty_collapse_blocks(rst_text: str) -> str:
    """Remove orphaned ``.. collapse::`` directives that contain no indented body."""
    lines = rst_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if _COLLAPSE_HEAD_RE.match(lines[i].strip()):
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j >= n or not lines[j].startswith(("   ", "\t")):
                i = j
                continue
        out.append(lines[i])
        i += 1
    cleaned = "\n".join(out)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).rstrip()
    return cleaned + "\n"


def _clean_de_body_blocks(blocks: list[str], heading: str) -> list[str]:
    """Remove leading body headings that duplicate H1, empty collapse stubs, and demote H1."""
    out = [
        b
        for b in blocks
        if not (_COLLAPSE_HEAD_RE.match(b.strip()) and "\n" not in b.strip())
    ]
    heading_parts = [_strip_heading_punct(p) for p in heading.split("—")]
    pending_marker = ""

    # Strip leading heading block(s) that strictly duplicate the page H1 (e.g., `Aufgabe 1.`,
    # `Erste Aufgabe.`, `§ 2.`, `Anmerkungen.`, or `§ 19.` + `Schlussbemerkung.`).
    while out and _is_two_line_heading(out[0]):
        raw_title = out[0].splitlines()[0].strip()
        m_page = _PAGE_MARKER_PREFIX_RE.match(raw_title)
        norm = _strip_heading_punct(raw_title)
        if norm == _strip_heading_punct(heading) or (
            len(heading_parts) == 2 and norm in heading_parts and "[*]" not in raw_title
        ):
            if m_page and not pending_marker:
                pending_marker = m_page.group(1)
            out.pop(0)
            continue
        break

    if pending_marker and out:
        placed = False
        for idx, blk in enumerate(out):
            s = blk.lstrip()
            if s.startswith("..") or _is_two_line_heading(blk):
                continue
            lead = blk[: len(blk) - len(s)]
            out[idx] = f"{lead}{pending_marker} {s}"
            placed = True
            break
        if not placed:
            out.insert(0, pending_marker)

    # Ensure strictly one H1 (`=`) per compiled de.rst: demote any body heading hierarchy
    # that still contains an `=` underline by one level.
    has_body_h1 = any(
        _is_two_line_heading(b) and b.splitlines()[1].strip()[0] == "=" for b in out
    )
    if has_body_h1:
        demoted: list[str] = []
        for blk in out:
            if _is_two_line_heading(blk):
                title_ln, under_ln = blk.splitlines()
                ch = under_ln.strip()[0]
                new_ch = _DEMOTE_UNDERLINE.get(ch, ch)
                demoted.append(f"{title_ln}\n{new_ch * max(3, len(title_ln))}")
            else:
                demoted.append(blk)
        out = demoted

    return out


def _compile_unit_de(
    unit_spec: dict[str, Any],
    folios: list[FolioRecord],
) -> str:
    """Compile a leaf unit's ``de.rst`` purely from vetted folios and ``structure_map.json``."""
    heading = str(unit_spec["de_title"])
    subtitle = str(unit_spec.get("de_subtitle") or "")
    order_val = int(unit_spec["order"])
    canonical_id = str(unit_spec["canonical_id"])
    breadcrumb_title = str(unit_spec["de_breadcrumb_title"])
    anchors = [str(a) for a in unit_spec.get("de_anchors") or []]
    track_label = str(unit_spec.get("de_track_label") or DEFAULT_DE_TRACK_LABEL)
    tracks = str(unit_spec.get("tracks") or DEFAULT_TRACKS)

    compiled = assemble_unit_folios(
        folios,
        edition_slug="",
        heading=heading,
        subtitle=subtitle,
        canonical_id=canonical_id,
        order=order_val,
        track_type="de",
        rst_class="",
        anchor="",
        skip_leading_headings=False,
    )

    parts = compiled.split("\n\n")
    # parts[0] = frontmatter, parts[1] = H1 block, parts[2:] = body + optional footnotes
    if len(parts) > 2:
        parts = parts[:2] + _clean_de_body_blocks(parts[2:], heading)
        compiled = "\n\n".join(parts).rstrip() + "\n"

    head_meta, rest = compiled.split("\n\n", 1)
    extra_fields = (
        ("breadcrumb_title", breadcrumb_title),
        ("track_label", track_label),
        ("tracks", tracks),
        ("title", heading),
    )
    extra_meta = [f":{key}: {val}" for key, val in extra_fields if f":{key}:" not in head_meta]
    if extra_meta:
        compiled = head_meta + "\n" + "\n".join(extra_meta) + "\n\n" + rest

    if anchors:
        anchor_block = "\n".join(f".. _{a}:" for a in anchors)
        underline = "=" * max(3, len(heading))
        target_head = f"{heading}\n{underline}"
        compiled = compiled.replace(target_head, f"{anchor_block}\n\n{target_head}", 1)

    return compiled


def _check_unit_graphics(
    folios: list[FolioRecord],
    unit_dir: Path,
    *,
    book_dir: Path,
    diffs: list[str],
) -> None:
    """Record any missing, outdated, or stale graphic assets under ``unit_dir`` during dry-run."""
    for rec in folios:
        if not rec.json_path:
            continue
        src_dir = rec.json_path.parent
        for gfx in rec.graphics:
            if gfx.svg_file:
                src_svg = src_dir / gfx.svg_file
                dst_svg = unit_dir / gfx.svg_file
                if src_svg.is_file() and (
                    not dst_svg.is_file() or dst_svg.read_bytes() != src_svg.read_bytes()
                ):
                    diffs.append(dst_svg.relative_to(book_dir).as_posix())
            dst_png = unit_dir / gfx.file
            if gfx.publish_png:
                if (src_dir / gfx.file).is_file() and not dst_png.is_file():
                    diffs.append(dst_png.relative_to(book_dir).as_posix())
            elif dst_png.is_file():
                diffs.append(dst_png.relative_to(book_dir).as_posix())


def _read_source_rst(src_path: Path, label: str) -> str:
    """Read a required canonical RST source file under ``resources/``."""
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing {label} source file: {src_path}")
    return src_path.read_text(encoding="utf-8")


def assemble_edition(
    repo_root: Path | None = None,
    *,
    write: bool = True,
    notes_only: bool = False,
    book_dir: Path | None = None,
) -> dict[str, Any]:
    """Audit and deterministically compile ``docsrc/constructionen_1833/`` from ``resources/``."""
    root = (repo_root or default_repo_root()).resolve()
    edition_dir = root / "resources" / EDITION_SLUG
    target_book_dir = (book_dir or (root / "docsrc" / EDITION_SLUG)).resolve()
    smap = load_structure_map(edition_dir)
    audit = audit_edition_structure(edition_dir)
    grouped = collect_edition_folios(root)

    raw_units = smap.get("units")
    if not isinstance(raw_units, list) or not raw_units:
        raise ValueError(
            f"Missing declarative 'units' registry in {edition_dir / 'structure_map.json'}"
        )

    diffs: list[str] = []
    written: list[str] = []
    collections_report: list[dict[str, Any]] = []

    if not notes_only:
        # 1. Sync all declarative `.. collection::` container pages
        collections_spec = smap.get("collections") or []
        collections_report = sync_collection_containers(
            target_book_dir,
            collections_spec,
            write=write,
        )
        for entry in collections_report:
            if entry["changed"]:
                if write:
                    written.append(str(entry["path"]))
                else:
                    diffs.append(str(entry["path"]))

        # 2. Sync static frontmatter title page (title-de.rst)
        title_de_src = _read_source_rst(
            edition_dir / "frontmatter" / "title-de.rst",
            "frontmatter title-de",
        )
        _sync_text_file(
            target_book_dir / "title-de.rst",
            title_de_src,
            book_dir=target_book_dir,
            write=write,
            diffs=diffs,
            written=written,
        )

        # 3. Sync Book Root and section container summaries
        book_root_summary = _read_source_rst(
            edition_dir / "summaries" / "book_root.rst",
            "book root summary",
        )
        _sync_text_file(
            target_book_dir / "summary.rst",
            book_root_summary,
            book_dir=target_book_dir,
            write=write,
            diffs=diffs,
            written=written,
        )
        for cname in CONTAINERS:
            cont_summary = _read_source_rst(
                edition_dir / "summaries" / f"{cname}.rst",
                f"container summary ({cname})",
            )
            _sync_text_file(
                target_book_dir / cname / "summary.rst",
                cont_summary,
                book_dir=target_book_dir,
                write=write,
                diffs=diffs,
                written=written,
            )

    # 4. Compile all 51 leaf units (de, en, summary, notes, graphics)
    units_report: list[dict[str, Any]] = []
    for unit_spec in raw_units:
        rel_unit = _normalize_unit_id(str(unit_spec["id"]))
        unit_dir = target_book_dir / rel_unit
        folios = grouped.get(rel_unit, [])
        if not folios:
            raise ValueError(f"No transcribed folios found for unit {rel_unit}")
        folio_ids = [r.folio_id for r in folios]

        synced_en: list[str] = []
        synced_graphics: list[str] = []

        if not notes_only:
            # 4a. German primary-witness track (`de.rst`) from vetted folios
            de_compiled = _compile_unit_de(unit_spec, folios)
            _sync_text_file(
                unit_dir / "de.rst",
                de_compiled,
                book_dir=target_book_dir,
                write=write,
                diffs=diffs,
                written=written,
            )

            # 4b. English primary track (`index.rst`) from `resources/.../en/`
            en_raw = _read_source_rst(
                edition_dir / "en" / f"{rel_unit}.rst",
                f"English track ({rel_unit})",
            )
            en_compiled = _strip_empty_collapse_blocks(
                migrate_inline_folios_to_frontmatter(
                    strip_superseded_png_pictures(en_raw, folios),
                    explicit_folios=folio_ids,
                )
            )
            en_changed = _sync_text_file(
                unit_dir / "index.rst",
                en_compiled,
                book_dir=target_book_dir,
                write=write,
                diffs=diffs,
                written=written,
            )
            if en_changed:
                synced_en = folio_ids

            # 4c. Unit summary track (`summary.rst`) from `resources/.../summaries/`
            summary_raw = _read_source_rst(
                edition_dir / "summaries" / f"{rel_unit}.rst",
                f"unit summary ({rel_unit})",
            )
            _sync_text_file(
                unit_dir / "summary.rst",
                summary_raw,
                book_dir=target_book_dir,
                write=write,
                diffs=diffs,
                written=written,
            )

            # 4d. Calibrated graphics sync/check
            if write:
                synced = sync_unit_graphics(
                    folios,
                    unit_dir,
                    invert_art_pngs=True,
                    prune_superseded_pngs=True,
                )
                synced_graphics = synced["copied"]
            else:
                _check_unit_graphics(folios, unit_dir, book_dir=target_book_dir, diffs=diffs)

        # 4e. Unit notes (`notes.rst`) from `resources/.../notes/` + GitHub provenance
        notes_raw = _read_source_rst(
            edition_dir / "notes" / f"{rel_unit}.rst",
            f"unit notes ({rel_unit})",
        )
        notes_compiled = compile_unit_notes(
            notes_raw,
            folios,
            repo_root=root,
            unit_rel_docsrc=f"{EDITION_SLUG}/{rel_unit}",
        )
        _sync_text_file(
            unit_dir / "notes.rst",
            notes_compiled,
            book_dir=target_book_dir,
            write=write,
            diffs=diffs,
            written=written,
        )

        units_report.append(
            {
                "unit_id": rel_unit,
                "folios": folio_ids,
                "synced_en_folios": synced_en,
                "synced_graphics": synced_graphics,
            }
        )

    return {
        "edition": EDITION_SLUG,
        "audit": audit,
        "collections": collections_report,
        "collections_count": len(collections_report),
        "units": units_report,
        "diffs": diffs,
        "written": written,
        "ok": bool(audit.get("ok")) and (not diffs),
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for the GEOMETOR Steiner auditable folio assembler."""
    parser = argparse.ArgumentParser(
        description="GEOMETOR Steiner auditable folio-to-codex assembler"
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=default_repo_root(),
        help="Path to steiner repository root",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and assembly without writing files",
    )
    args = parser.parse_args(argv)

    report = assemble_edition(args.repo, write=not args.check)
    audit = report["audit"]
    mode = "DRY-RUN" if args.check else "ASSEMBLED"
    print(
        f"[{mode}] {report['edition']}: {audit['content_folios']}/{audit['total_scans']}"
        f" content folios, graphics={audit['total_graphics']},"
        f" collections={report['collections_count']}, units={len(report['units'])},"
        f" diffs={len(report['diffs'])}, audit_ok={audit['ok']}"
    )
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
