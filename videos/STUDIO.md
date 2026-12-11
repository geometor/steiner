# GEOMETOR Steiner — Video Studio Context (`STUDIO.md`)

Project-specific conventions for producing native **`2560x1440` QHD (`16:9`)** and **`1080x1920` (`9:16` Shorts)** animated straightedge-with-fixed-circle proofs in **`geometor/steiner`**, targeting `@geometor`.

---

## 1. Directory & Package Layout

Every animated proof package lives under `videos/book_1833/<unit>/` (e.g., `videos/book_1833/problem_07/`):

### Tier 1 — Git-Tracked Storyboards
- `script.scr` — Single source of truth compiled directly in memory by `photon_platform.studio.script_compiler`, linking directly to the canonical calibrated 5-layer `.euclid-graphic` SVG (`../../../resources/constructionen_1833/folios/<NNNN>.g<k>.svg`).
- `youtube.json` — Channel broadcast metadata (`@geometor`).

### Tier 2 — Local Git-Ignored Master Media (No Symlinks)
- `<prefix>_1080p.mp4` (`2560x1440` QHD, 30 fps CFR, H.264 + AAC) and `<prefix>_short.mp4` (`1080x1920`, 30 fps CFR) live locally inside `videos/book_1833/<unit>/` and are archived via `studio archive sync videos/ geometor/steiner/videos --direction push`.

---

## 2. Mode 1 Stage Conventions (`script.scr`)

- Every storyboard uses the 3-act Euclidean/Steiner structure (`=== intro ===`, `=== enunciation ===`, `=== construction ===`, `=== demonstration ===`, `=== review ===`, `=== outro ===`).
- `[screen: ...]` blocks reference canonical SVG `data-ref` selectors (`( M a )` for fixed circle $\Omega$, `( M1 a1 )` for virtual circle, `[ G1 ]` for target line, `/ M1 a1 /`, `A`, `I`, `g`, `h`, `g1`, `h1`) paired with `[sfx:...]` harmonic cues.
