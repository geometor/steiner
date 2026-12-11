r"""Symbolic DAG constructions for Jakob Steiner's *Geometrische Constructionen* (1833).

Provides 100% exact symbolic implementations of Steiner's straightedge-with-fixed-circle
constructions using :class:`geometor.model.Model` (``auto_intersect=False``),
``@proposition`` subroutines, and exact ``assert_*`` / ``conclude`` proof checks over
$\mathbb{Q}$ and quadratic fields $\mathbb{Q}(\sqrt{d})$ without floating-point values:

- **Erste Aufgabe (§ 18, [68]–[71])**: Parallel line through an arbitrary point using a
  pure straightedge complete quadrangle on a bisected diameter of fixed circle $\Omega$.
- **Dritte Aufgabe (§ 18, [71]–[75])**: Perpendicular line via inscribed chords and the
  orthocenter of a triangle on a diameter of $\Omega$.
- **Harmonic Conjugate (§ 6, [14]–[17])**: Complete quadrangle construction of the fourth
  harmonic point $D$ satisfying $(A, B; C, D) = -1$ via pure straightedge incidence.
- **Polar & Straightedge Tangents (§ 10, [25]–[32])**: Complete-quadrangle polar of an
  external pole $P$ and straightedge tangents $PT_1, PT_2$ to $\Omega$ over
  $\mathbb{Q}(\sqrt{d})$.
- **Sechste & Siebente Aufgabe (§ 18, [76]–[82])**: External $A$ and internal $I$ centers of
  similitude and homothetic transfer reducing line $\cap$ virtual circle to $\Omega$.
- **Achte Aufgabe (§ 18, [82]–[85])**: Radical axis and circle–circle intersection via
  fixed circle $\Omega$.
- **Center Indispensability Theorem (§ 19, [85]–[88])**: Explicit projective collineation
  preserving $\Omega$ while displacing center $M \mapsto M' \ne M$.
- **Pappus–Steiner Star Points** (:math:`S_+, S_-`): The two 3-fold concurrency Steiner star
  points and Steiner line :math:`[S_+ S_-]` of Pappus's configuration.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import sympy as sp
import sympy.geometry as spg
from geometor.model import Model, cross_ratio, is_harmonic, proposition, quadrance
from geometor.model.algebra import zero_test


def clean_expr(expr: sp.Expr) -> sp.Expr:
    """Simplify an exact algebraic expression to its canonical form."""
    return sp.cancel(sp.together(expr))


def _as_point(pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int]) -> spg.Point:
    """Coerce an exact coordinate pair or Point into a SymPy Point."""
    return spg.Point(pt[0], pt[1]) if isinstance(pt, tuple) else pt


def _register_given_point(model: Model, pt: spg.Point, point_id: str) -> spg.Point:
    """Register a point as a ``given`` element in ``model`` if not already present."""
    return model.given_point(clean_expr(pt.x), clean_expr(pt.y), ID=point_id)


def exact_line_meet(line_1: spg.Line, line_2: spg.Line) -> spg.Point | None:
    r"""Compute the exact intersection point of two lines in the plane.

    Args:
        line_1: First SymPy line.
        line_2: Second SymPy line.

    Returns:
        Exact intersection :class:`sympy.geometry.point.Point`, or ``None`` if parallel.
    """
    a1, b1, c1 = line_1.coefficients
    a2, b2, c2 = line_2.coefficients
    det = sp.cancel(a1 * b2 - a2 * b1)
    if zero_test(det):
        return None

    x_coord = clean_expr(sp.cancel((b1 * c2 - b2 * c1) / det))
    y_coord = clean_expr(sp.cancel((c1 * a2 - c2 * a1) / det))
    return spg.Point(x_coord, y_coord)


@dataclass(frozen=True)
class SteinerParallelResult:
    r"""Output from :func:`steiner_parallel_through_point`.

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        diameter: Line passing through center $M$.
        diameter_points: Endpoints $(a, b)$ of the diameter on circle $\Omega$.
        point: Given external point $P$.
        parallel_line: Resulting straight line through $P$ parallel to $ab$.
        quadrangle_lines: Tuple of the 6 straight lines drawn in the construction.
    """

    model: Model
    diameter: spg.Line
    diameter_points: tuple[spg.Point, spg.Point]
    point: spg.Point
    parallel_line: spg.Line
    quadrangle_lines: tuple[spg.Line, ...]


@proposition("Ch.III.1", kind="problem", title="Straightedge Parallel via Bisected Diameter")
def steiner_parallel_through_point(
    center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius: sp.Expr | int,
    point: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    *,
    diameter_direction: tuple[sp.Expr | int, sp.Expr | int] = (1, 0),
    apex: spg.Point | tuple[sp.Expr | int, sp.Expr | int] | None = None,
    model: Model | None = None,
) -> SteinerParallelResult:
    r"""Construct the parallel through ``point`` to a diameter via straightedge (§ 18).

    Given diameter $ab$ bisected at $M$, draws $Pa$ with an auxiliary point $S$ beyond
    $P$ on $Pa$, meets $Pb \cap SM = O$, and meets $aO \cap Sb = Q$. In the resulting
    trapezoid $abQP$, diagonals $aQ$ and $bP$ meet on the median $SM$, forcing $PQ \parallel ab$.
    """
    mdl = (
        model
        if model is not None
        else Model("Steiner Erste Aufgabe — Parallel Line", logger=False, auto_intersect=False)
    )

    m_raw = _as_point(center)
    p_raw = _as_point(point)
    rad = sp.sympify(radius)

    dx = sp.sympify(diameter_direction[0])
    dy = sp.sympify(diameter_direction[1])
    norm = sp.sqrt(dx**2 + dy**2)
    ux, uy = clean_expr(dx / norm), clean_expr(dy / norm)

    # Given: fixed circle Omega = (M, a), diameter aMb, and external point P
    M = _register_given_point(mdl, m_raw, "M")
    a = mdl.set_point(
        clean_expr(M.x - rad * ux),
        clean_expr(M.y - rad * uy),
        classes=["given", "diameter"],
        ID="a",
    )
    b = mdl.set_point(
        clean_expr(M.x + rad * ux),
        clean_expr(M.y + rad * uy),
        classes=["given", "diameter"],
        ID="b",
    )
    P = _register_given_point(mdl, p_raw, "P")

    mdl.construct_circle(M, a, classes=["fixed_circle"], ID="Omega", intersect=False, by="Given")
    diam_line = mdl.construct_line(
        a, b, classes=["diameter_line"], ID="ab", intersect=False, by="Given"
    )

    # Construct: choose auxiliary apex S on line Pa distinct from P and a
    if apex is not None:
        s_raw = _as_point(apex)
    else:
        s_raw = spg.Point(clean_expr(2 * P.x - a.x), clean_expr(2 * P.y - a.y))
    S = mdl.set_point(s_raw.x, s_raw.y, classes=["auxiliary", "apex"], ID="S")

    line_Sa = mdl.construct_line(S, a, classes=["quad_ray"], ID="Sa", intersect=False, by="Post.1")
    line_SM = mdl.construct_line(S, M, classes=["quad_ray"], ID="SM", intersect=False, by="Post.1")
    line_Sb = mdl.construct_line(S, b, classes=["quad_ray"], ID="Sb", intersect=False, by="Post.1")
    line_Pb = mdl.construct_line(
        P, b, classes=["cross_chord"], ID="Pb", intersect=False, by="Post.1"
    )

    o_pt = mdl.intersect(line_Pb, line_SM, ID="O", classes=["quad_meet"], by="Meet")
    line_aO = mdl.construct_line(
        a, o_pt, classes=["cross_chord"], ID="aO", intersect=False, by="Post.1"
    )
    q_pt = mdl.intersect(line_aO, line_Sb, ID="Q", classes=["quad_meet"], by="Meet")

    parallel_line = mdl.construct_line(
        P, q_pt, classes=["parallel", "result"], ID="PQ", intersect=False, by="Ch.III.1"
    )

    # Demonstrate: PQ is parallel to diameter ab and incident to P
    mdl.assert_incident(P, parallel_line, by="Def")
    mdl.assert_parallel(parallel_line, diam_line, by="Ch.I.8")
    mdl.conclude(parallel_line, kind="qef", by="Ch.III.1")

    quad_lines = (line_Sa, line_SM, line_Sb, line_Pb, line_aO, parallel_line)

    return SteinerParallelResult(
        model=mdl,
        diameter=diam_line,
        diameter_points=(a, b),
        point=P,
        parallel_line=parallel_line,
        quadrangle_lines=quad_lines,
    )


@dataclass(frozen=True)
class SteinerPerpendicularResult:
    r"""Output from :func:`steiner_perpendicular_to_diameter`.

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        diameter: Line passing through center $M$.
        diameter_points: Endpoints $(a, b)$ of the diameter on circle $\Omega$.
        point: Given point $P$.
        orthocenter: Concurrency point $H$ of the triangle altitudes.
        perpendicular_line: Resulting line through $P$ perpendicular to $ab$.
    """

    model: Model
    diameter: spg.Line
    diameter_points: tuple[spg.Point, spg.Point]
    point: spg.Point
    orthocenter: spg.Point
    perpendicular_line: spg.Line


@proposition(
    "Ch.III.3", kind="problem", title="Straightedge Perpendicular via Orthocenter on Diameter"
)
def steiner_perpendicular_to_diameter(
    center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius: sp.Expr | int,
    point: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    *,
    diameter_direction: tuple[sp.Expr | int, sp.Expr | int] = (1, 0),
    model: Model | None = None,
) -> SteinerPerpendicularResult:
    r"""Construct the perpendicular through ``point`` to a diameter via straightedge (§ 18).

    Uses the orthocenter $H$ of triangle $Sab$ on diameter $ab$ of $\Omega$, where Thales
    angles at $c, d \in \Omega$ furnish two altitudes $ad \perp Sb$ and $bc \perp Sa$,
    making the third altitude $SH$ perpendicular to $ab$, then transfers the direction
    through $P$ by Problem 1 (or directly uses $SH$ when $P$ lies on $SH$).
    """
    mdl = (
        model
        if model is not None
        else Model(
            "Steiner Dritte Aufgabe — Perpendicular Line", logger=False, auto_intersect=False
        )
    )

    m_raw = _as_point(center)
    p_raw = _as_point(point)
    rad = sp.sympify(radius)

    dx = sp.sympify(diameter_direction[0])
    dy = sp.sympify(diameter_direction[1])
    norm = sp.sqrt(dx**2 + dy**2)
    ux, uy = clean_expr(dx / norm), clean_expr(dy / norm)

    # Given: fixed circle Omega = (M, a) and point P
    M = _register_given_point(mdl, m_raw, "M")
    a = mdl.set_point(
        clean_expr(M.x - rad * ux),
        clean_expr(M.y - rad * uy),
        classes=["given", "diameter"],
        ID="a",
    )
    b = mdl.set_point(
        clean_expr(M.x + rad * ux),
        clean_expr(M.y + rad * uy),
        classes=["given", "diameter"],
        ID="b",
    )
    P = _register_given_point(mdl, p_raw, "P")

    omega = mdl.construct_circle(
        M, a, classes=["fixed_circle"], ID="Omega", intersect=False, by="Given"
    )
    diam_line = mdl.construct_line(
        a, b, classes=["diameter_line"], ID="ab", intersect=False, by="Given"
    )

    # Construct: non-degenerate apex S above diameter so Sa and Sb cut Omega at c, d
    S = mdl.set_point(
        clean_expr(M.x - rad * uy / 2),
        clean_expr(M.y + 2 * rad * ux),
        classes=["auxiliary", "apex"],
        ID="S",
    )
    line_Sa = mdl.construct_line(S, a, classes=["ray"], ID="Sa", intersect=False, by="Post.1")
    line_Sb = mdl.construct_line(S, b, classes=["ray"], ID="Sb", intersect=False, by="Post.1")

    c = mdl.intersect(line_Sa, omega, other_than=a, ID="c", classes=["circumference"], by="Meet")
    d = mdl.intersect(line_Sb, omega, other_than=b, ID="d", classes=["circumference"], by="Meet")

    alt_ad = mdl.construct_line(a, d, classes=["altitude"], ID="ad", intersect=False, by="Post.1")
    alt_bc = mdl.construct_line(b, c, classes=["altitude"], ID="bc", intersect=False, by="Post.1")
    H = mdl.intersect(alt_ad, alt_bc, ID="H", classes=["orthocenter"], by="Meet")
    line_SH = mdl.construct_line(
        S, H, classes=["altitude_S"], ID="SH", intersect=False, by="Post.1"
    )

    if line_SH.contains(P):
        perpendicular_line = line_SH
    else:
        # Transfer direction SH through P via bisected-segment straightedge parallel (Ch.I.8)
        S_mid = spg.Point(clean_expr((S.x + H.x) / 2), clean_expr((S.y + H.y) / 2))
        M_sh = mdl.set_point(S_mid.x, S_mid.y, classes=["auxiliary", "midpoint"], ID="Msh")
        par_apex = spg.Point(clean_expr(2 * P.x - S.x), clean_expr(2 * P.y - S.y))
        A0 = mdl.set_point(par_apex.x, par_apex.y, classes=["auxiliary", "apex"], ID="A0")
        l_AM = mdl.construct_line(A0, M_sh, guide=True, intersect=False, ID="A0Msh")
        l_AH = mdl.construct_line(A0, H, guide=True, intersect=False, ID="A0H")
        l_PH = mdl.construct_line(P, H, guide=True, intersect=False, ID="PH")
        O0 = mdl.intersect(l_PH, l_AM, ID="O0", guide=True)
        l_SO = mdl.construct_line(S, O0, guide=True, intersect=False, ID="SO0")
        Q0 = mdl.intersect(l_SO, l_AH, ID="Q0", guide=True)
        perpendicular_line = mdl.construct_line(
            P, Q0, classes=["perpendicular", "result"], ID="perpP", intersect=False, by="Ch.III.3"
        )

    # Demonstrate: altitudes bc perp Sa, ad perp Sb, SH perp ab, and result perp ab
    mdl.assert_perpendicular(alt_bc, line_Sa, at=c, by="Euclid III.31")
    mdl.assert_perpendicular(alt_ad, line_Sb, at=d, by="Euclid III.31")
    mdl.assert_perpendicular(line_SH, diam_line, by="Orthocenter")
    mdl.assert_perpendicular(perpendicular_line, diam_line, by="Ch.III.3")
    mdl.assert_incident(P, perpendicular_line, by="Def")
    mdl.conclude(perpendicular_line, kind="qef", by="Ch.III.3")

    return SteinerPerpendicularResult(
        model=mdl,
        diameter=diam_line,
        diameter_points=(a, b),
        point=P,
        orthocenter=H,
        perpendicular_line=perpendicular_line,
    )


@dataclass(frozen=True)
class HarmonicFourthResult:
    r"""Output from :func:`steiner_harmonic_conjugate`.

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        a: First base point $A$.
        b: Second base point $B$.
        c: Internal division point $C$.
        d: Fourth harmonic conjugate point $D$ satisfying $(A, B; C, D) = -1$.
        cross_ratio: Exact value of $(A, B; C, D)$ (always $-1$).
    """

    model: Model
    a: spg.Point
    b: spg.Point
    c: spg.Point
    d: spg.Point
    cross_ratio: sp.Expr


@proposition("Ch.I.6", kind="problem", title="Fourth Harmonic Point via Complete Quadrangle")
def steiner_harmonic_conjugate(
    a_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    b_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    c_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    *,
    apex: spg.Point | tuple[sp.Expr | int, sp.Expr | int] | None = None,
    model: Model | None = None,
) -> HarmonicFourthResult:
    r"""Construct the fourth harmonic conjugate $D$ satisfying $(A, B; C, D) = -1$ (§ 6).

    Pure straightedge quadrangle construction: draws rays $SA, SB, SC$ from an arbitrary
    perspective center $S \notin AB$, picks an auxiliary point $P$ on $SC$, joins
    $AP \cap SB = Q$ and $BP \cap SA = R$, and recovers $D = QR \cap AB$.
    """
    mdl = (
        model
        if model is not None
        else Model("Steiner Harmonic Fourth Point", logger=False, auto_intersect=False)
    )

    A = _register_given_point(mdl, _as_point(a_pt), "A")
    B = _register_given_point(mdl, _as_point(b_pt), "B")
    C = _register_given_point(mdl, _as_point(c_pt), "C")

    line_AB = mdl.construct_line(A, B, classes=["carrier"], ID="AB", intersect=False, by="Given")
    mdl.assert_collinear(A, B, C, by="Given")

    if apex is not None:
        s_raw = _as_point(apex)
    else:
        dx, dy = B.x - A.x, B.y - A.y
        s_raw = spg.Point(clean_expr(C.x - dy), clean_expr(C.y + dx + 1))
    S = mdl.set_point(s_raw.x, s_raw.y, classes=["auxiliary", "apex"], ID="S")

    line_SA = mdl.construct_line(S, A, classes=["ray"], ID="SA", intersect=False, by="Post.1")
    line_SB = mdl.construct_line(S, B, classes=["ray"], ID="SB", intersect=False, by="Post.1")
    mdl.construct_line(S, C, classes=["ray"], ID="SC", intersect=False, by="Post.1")

    P = mdl.set_point(
        clean_expr((S.x + 2 * C.x) / 3),
        clean_expr((S.y + 2 * C.y) / 3),
        classes=["quad_pt"],
        ID="P",
    )
    line_AP = mdl.construct_line(
        A, P, classes=["transversal"], ID="AP", intersect=False, by="Post.1"
    )
    line_BP = mdl.construct_line(B, P, classes=["diagonal"], ID="BP", intersect=False, by="Post.1")

    Q = mdl.intersect(line_AP, line_SB, ID="Q", classes=["quad_pt"], by="Meet")
    R = mdl.intersect(line_BP, line_SA, ID="R", classes=["quad_pt"], by="Meet")

    line_QR = mdl.construct_line(Q, R, classes=["diagonal"], ID="QR", intersect=False, by="Post.1")
    D = mdl.intersect(line_QR, line_AB, ID="D", classes=["harmonic_fourth", "result"], by="Meet")

    cr = clean_expr(cross_ratio(A, B, C, D))
    if not is_harmonic(A, B, C, D):
        raise AssertionError(
            f"Constructed point D failed harmonic range check: (A, B; C, D) = {cr}"
        )

    mdl.assert_collinear(A, B, D, by="Ch.I.6")
    mdl.conclude(D, kind="qef", by="Ch.I.6")

    return HarmonicFourthResult(
        model=mdl,
        a=A,
        b=B,
        c=C,
        d=D,
        cross_ratio=cr,
    )


@dataclass(frozen=True)
class SteinerTangentsResult:
    r"""Output from :func:`steiner_polar_tangents`.

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        circle: Fixed circle $\Omega$.
        pole: Given external pole $P$.
        polar: Polar line $p = [QR]$ constructed by complete-quadrangle diagonals.
        tangent_points: Pair $(T_1, T_2)$ of exact tangency points on $\Omega$.
        tangent_lines: Pair of tangent lines $([PT_1], [PT_2])$.
    """

    model: Model
    circle: spg.Circle
    pole: spg.Point
    polar: spg.Line
    tangent_points: tuple[spg.Point, spg.Point]
    tangent_lines: tuple[spg.Line, spg.Line]


@proposition(
    "Ch.II.10", kind="problem", title="Straightedge Tangents to Circle via Polar Involution"
)
def steiner_polar_tangents(
    center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius: sp.Expr | int,
    pole: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    *,
    secant_targets: tuple[
        spg.Point | tuple[sp.Expr | int, sp.Expr | int],
        spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    ]
    | None = None,
    model: Model | None = None,
) -> SteinerTangentsResult:
    r"""Construct exact straightedge tangents from ``pole`` to fixed circle $\Omega$ (§ 10).

    Draws two secants from external pole $P$ meeting $\Omega$ at $(A, B)$ and $(C, D)$,
    intersects diagonal pairs $Q = AC \cap BD$ and $R = AD \cap BC$ to trace the polar
    line $[QR]$, meets $[QR] \cap \Omega$ at exact tangency points $T_1, T_2$ in
    $\mathbb{Q}(\sqrt{d})$, and verifies $MT_k \perp PT_k$ and $Q(P, T_1) = Q(P, T_2)$.
    """
    mdl = (
        model
        if model is not None
        else Model("Steiner Polar Tangents (§ 10)", logger=False, auto_intersect=False)
    )

    m_raw = _as_point(center)
    p_raw = _as_point(pole)
    rad = sp.sympify(radius)
    if zero_test((p_raw.x - m_raw.x) ** 2 + (p_raw.y - m_raw.y) ** 2 - rad**2) or (
        (p_raw.x - m_raw.x) ** 2 + (p_raw.y - m_raw.y) ** 2 - rad**2 < 0
    ):
        raise ValueError("Pole P must lie strictly outside circle Omega.")

    M = _register_given_point(mdl, m_raw, "M")
    a_rad = mdl.set_point(
        clean_expr(M.x + rad), clean_expr(M.y), classes=["given", "radius_ref"], ID="Mrad"
    )
    P = _register_given_point(mdl, p_raw, "P")
    omega = mdl.construct_circle(
        M, a_rad, classes=["fixed_circle"], ID="Omega", intersect=False, by="Given"
    )

    if secant_targets is not None:
        u_raw = _as_point(secant_targets[0])
        v_raw = _as_point(secant_targets[1])
    else:
        # Pick two distinct targets near M so both rays cut Omega transversely
        u_raw = spg.Point(
            clean_expr(M.x + rad * sp.Rational(1, 3)), clean_expr(M.y + rad * sp.Rational(1, 5))
        )
        v_raw = spg.Point(
            clean_expr(M.x - rad * sp.Rational(1, 4)), clean_expr(M.y - rad * sp.Rational(1, 3))
        )
        if spg.Line(P, M).contains(u_raw) or spg.Line(P, u_raw).contains(v_raw):
            u_raw = spg.Point(
                clean_expr(M.x + rad * sp.Rational(1, 5)), clean_expr(M.y - rad * sp.Rational(2, 5))
            )
            v_raw = spg.Point(
                clean_expr(M.x - rad * sp.Rational(2, 5)), clean_expr(M.y + rad * sp.Rational(1, 5))
            )

    U = mdl.set_point(u_raw.x, u_raw.y, classes=["auxiliary"], ID="U", guide=True)
    V = mdl.set_point(v_raw.x, v_raw.y, classes=["auxiliary"], ID="V", guide=True)

    sec1 = mdl.construct_line(P, U, classes=["secant"], ID="PU", intersect=False, by="Post.1")
    sec2 = mdl.construct_line(P, V, classes=["secant"], ID="PV", intersect=False, by="Post.1")

    A = mdl.intersect(sec1, omega, index=0, ID="A", classes=["secant_meet"], by="Meet")
    B = mdl.intersect(sec1, omega, other_than=A, ID="B", classes=["secant_meet"], by="Meet")
    C = mdl.intersect(sec2, omega, index=0, ID="C", classes=["secant_meet"], by="Meet")
    D = mdl.intersect(sec2, omega, other_than=C, ID="D", classes=["secant_meet"], by="Meet")

    l_AC = mdl.construct_line(A, C, classes=["chord"], ID="AC", intersect=False, by="Post.1")
    l_BD = mdl.construct_line(B, D, classes=["chord"], ID="BD", intersect=False, by="Post.1")
    l_AD = mdl.construct_line(A, D, classes=["chord"], ID="AD", intersect=False, by="Post.1")
    l_BC = mdl.construct_line(B, C, classes=["chord"], ID="BC", intersect=False, by="Post.1")

    Q = mdl.intersect(l_AC, l_BD, ID="Q", classes=["diagonal_meet"], by="Meet")
    R = mdl.intersect(l_AD, l_BC, ID="R", classes=["diagonal_meet"], by="Meet")

    polar = mdl.construct_line(Q, R, classes=["polar"], ID="QR", intersect=False, by="Ch.II.10")
    T1 = mdl.intersect(polar, omega, index=0, ID="T1", classes=["tangent_pt"], by="Meet")
    T2 = mdl.intersect(polar, omega, other_than=T1, ID="T2", classes=["tangent_pt"], by="Meet")

    tan1 = mdl.construct_line(
        P, T1, classes=["tangent", "result"], ID="PT1", intersect=False, by="Ch.II.10"
    )
    tan2 = mdl.construct_line(
        P, T2, classes=["tangent", "result"], ID="PT2", intersect=False, by="Ch.II.10"
    )
    rad1 = mdl.construct_line(M, T1, classes=["radius"], ID="MT1", intersect=False, guide=True)
    rad2 = mdl.construct_line(M, T2, classes=["radius"], ID="MT2", intersect=False, guide=True)

    # Demonstrate: tangents perpendicular to radii at T1, T2 and equal quadrance
    mdl.assert_incident(T1, omega, by="Def.15")
    mdl.assert_incident(T2, omega, by="Def.15")
    mdl.assert_perpendicular(rad1, tan1, at=T1, by="Euclid III.18")
    mdl.assert_perpendicular(rad2, tan2, at=T2, by="Euclid III.18")
    mdl.assert_equal((P, T1), (P, T2), by="Ch.II.10")
    mdl.conclude(tan1, tan2, T1, T2, kind="qef", by="Ch.II.10")

    return SteinerTangentsResult(
        model=mdl,
        circle=omega,
        pole=P,
        polar=polar,
        tangent_points=(T1, T2),
        tangent_lines=(tan1, tan2),
    )


def steiner_centers_of_similitude(
    center_1: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_1: sp.Expr | int,
    center_2: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_2: sp.Expr | int,
) -> tuple[spg.Point, spg.Point]:
    r"""Compute exact external $A$ and internal $I$ centers of similitude (§§ 11–13).

    Args:
        center_1: Center $M_1$ of the first circle.
        radius_1: Radius $R_1$ of the first circle.
        center_2: Center $M_2$ of the second circle.
        radius_2: Radius $R_2$ of the second circle.

    Returns:
        Tuple ``(A, I)`` of external and internal centers of similitude.
    """
    M1 = _as_point(center_1)
    M2 = _as_point(center_2)
    R1 = sp.sympify(radius_1)
    R2 = sp.sympify(radius_2)

    Ax = clean_expr((R1 * M2.x - R2 * M1.x) / (R1 - R2))
    Ay = clean_expr((R1 * M2.y - R2 * M1.y) / (R1 - R2))
    A = spg.Point(Ax, Ay)

    Ix = clean_expr((R1 * M2.x + R2 * M1.x) / (R1 + R2))
    Iy = clean_expr((R1 * M2.y + R2 * M1.y) / (R1 + R2))
    int_pt = spg.Point(Ix, Iy)

    return A, int_pt


def steiner_radical_axis(
    center_1: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_1: sp.Expr | int,
    center_2: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_2: sp.Expr | int,
) -> spg.Line:
    r"""Compute the exact radical axis (line of equal powers) of two circles (§§ 14–17)."""
    M1 = _as_point(center_1)
    M2 = _as_point(center_2)
    R1 = sp.sympify(radius_1)
    R2 = sp.sympify(radius_2)

    a_coeff = clean_expr(2 * (M2.x - M1.x))
    b_coeff = clean_expr(2 * (M2.y - M1.y))
    c_coeff = clean_expr((M1.x**2 + M1.y**2 - R1**2) - (M2.x**2 + M2.y**2 - R2**2))

    if not zero_test(b_coeff):
        p1 = spg.Point(0, clean_expr(-c_coeff / b_coeff))
        p2 = spg.Point(1, clean_expr(-(c_coeff + a_coeff) / b_coeff))
    else:
        p1 = spg.Point(clean_expr(-c_coeff / a_coeff), 0)
        p2 = spg.Point(clean_expr(-c_coeff / a_coeff), 1)

    return spg.Line(p1, p2)


@dataclass(frozen=True)
class SteinerLineCircleResult:
    r"""Output from :func:`steiner_line_circle_intersection` (Problem 7, § 18).

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        fixed_circle: Fixed circle $\Omega = (M, a)$.
        similitude_center: Similitude center $A$ projecting $\Omega \leftrightarrow (M_1, a_1)$.
        transferred_line: Homothetic image line $G'$ intersecting $\Omega$ at $g', h'$.
        intersections: Exact intersection points $(g, h)$ of $G$ with virtual circle $(M_1, a_1)$.
    """

    model: Model
    fixed_circle: spg.Circle
    similitude_center: spg.Point
    transferred_line: spg.Line
    intersections: tuple[spg.Point, spg.Point]


@proposition(
    "Ch.III.7", kind="problem", title="Line Intersection with Virtual Circle via Fixed Circle"
)
def steiner_line_circle_intersection(
    fixed_center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    fixed_radius: sp.Expr | int,
    virtual_center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    virtual_radius_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    line_pts: tuple[
        spg.Point | tuple[sp.Expr | int, sp.Expr | int],
        spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    ],
    *,
    model: Model | None = None,
) -> SteinerLineCircleResult:
    r"""Intersect line $G$ with an un-drawn virtual circle $(M_1, a_1)$ via $\Omega$.

    Problem 7 (§ 18, [78]–[82]): Never constructs the virtual circle $(M_1, a_1)$. Transfers
    radius $M_1 a_1$ onto a parallel radius $Ma$ of $\Omega$, locates the similitude center
    $A = [M M_1] \cap [a a_1]$ (or uses parallel homothety when $R = R_1$), projects $G$
    onto the homothetic line $G'$, solves $G' \cap \Omega = \{g', h'\}$ on the single fixed
    circle, and projects $g', h'$ back onto $G$ via rays $A g', A h'$.
    """
    mdl = (
        model
        if model is not None
        else Model(
            "Steiner Siebente Aufgabe — Line-Circle via Omega", logger=False, auto_intersect=False
        )
    )

    m_raw = _as_point(fixed_center)
    m1_raw = _as_point(virtual_center)
    a1_raw = _as_point(virtual_radius_pt)
    u_raw = _as_point(line_pts[0])
    v_raw = _as_point(line_pts[1])
    rad = sp.sympify(fixed_radius)

    # Given: fixed circle Omega, virtual (M1, a1), and target line G = [UV]
    M = _register_given_point(mdl, m_raw, "M")
    M1 = _register_given_point(mdl, m1_raw, "M1")
    a1 = _register_given_point(mdl, a1_raw, "a1")
    U = _register_given_point(mdl, u_raw, "U")
    V = _register_given_point(mdl, v_raw, "V")

    r_ref = mdl.set_point(
        clean_expr(M.x + rad), clean_expr(M.y), classes=["given", "radius_ref"], ID="Mrad"
    )
    omega = mdl.construct_circle(
        M, r_ref, classes=["fixed_circle"], ID="Omega", intersect=False, by="Given"
    )
    line_G = mdl.construct_line(
        U, V, classes=["given", "target_line"], ID="G", intersect=False, by="Given"
    )

    # Parallel radius Ma on Omega along direction M1 -> a1, intersected directly with Omega
    l_M1a1 = mdl.construct_line(
        M1, a1, classes=["radius_dir"], ID="M1a1", intersect=False, by="Post.1"
    )
    dx_v, dy_v = clean_expr(a1.x - M1.x), clean_expr(a1.y - M1.y)
    p_dir = mdl.set_point(
        clean_expr(M.x + dx_v), clean_expr(M.y + dy_v), classes=["auxiliary"], ID="Mdir", guide=True
    )
    l_Mdir = mdl.construct_line(
        M, p_dir, classes=["parallel"], ID="MdirLine", intersect=False, by="Ch.III.1"
    )
    mdl.assert_parallel(l_Mdir, l_M1a1, by="Ch.III.1")

    a = mdl.intersect(
        l_Mdir, omega, on_ray=(M, p_dir), ID="a", classes=["circumference"], by="Meet"
    )

    # Similitude center A = [M M1] meet [a a1]
    l_MM1 = mdl.construct_line(
        M, M1, classes=["center_line"], ID="MM1", intersect=False, by="Post.1"
    )
    l_aa1 = mdl.construct_line(
        a, a1, classes=["homothety_ray"], ID="aa1", intersect=False, by="Post.1"
    )
    A = mdl.intersect(l_MM1, l_aa1, ID="A", classes=["similitude_center"], by="Meet")

    # Ensure two points on G away from line M1 U degeneration
    pt_p = U if not spg.Line(M1, M).contains(U) else V
    if spg.Line(M, pt_p).contains(M1):
        pt_p = spg.Point(clean_expr((U.x + V.x) / 2), clean_expr((U.y + V.y) / 2))
        P0 = mdl.set_point(pt_p.x, pt_p.y, classes=["auxiliary"], ID="P0", guide=True)
    else:
        P0 = pt_p

    # Transfer P0 on G -> P0' on homothetic line G' via parallel to M1 P0 through M meeting A P0
    l_AP0 = mdl.construct_line(
        A, P0, classes=["homothety_ray"], ID="AP0", intersect=False, by="Post.1"
    )
    p_shift = mdl.set_point(
        clean_expr(M.x + (P0.x - M1.x)),
        clean_expr(M.y + (P0.y - M1.y)),
        classes=["auxiliary"],
        ID="Mshift",
        guide=True,
    )
    l_Mshift = mdl.construct_line(
        M, p_shift, classes=["parallel"], ID="MshiftLine", intersect=False, by="Ch.III.1"
    )
    mdl.assert_parallel(l_Mshift, (M1, P0), by="Ch.III.1")
    P0p = mdl.intersect(l_AP0, l_Mshift, ID="P0p", classes=["homothetic_pt"], by="Meet")

    # Second point on G' by parallel to G through P0'
    g_shift = mdl.set_point(
        clean_expr(P0p.x + (V.x - U.x)),
        clean_expr(P0p.y + (V.y - U.y)),
        classes=["auxiliary"],
        ID="Gshift",
        guide=True,
    )
    line_Gp = mdl.construct_line(
        P0p, g_shift, classes=["transferred_line"], ID="Gp", intersect=False, by="Ch.III.1"
    )
    mdl.assert_parallel(line_Gp, line_G, by="Ch.III.1")

    # Intersect G' with the single fixed circle Omega -> gp, hp over Q(sqrt(d))
    gp = mdl.intersect(line_Gp, omega, index=0, ID="gp", classes=["omega_meet"], by="Meet")
    hp = mdl.intersect(line_Gp, omega, other_than=gp, ID="hp", classes=["omega_meet"], by="Meet")

    # Project gp, hp back onto target line G from similitude center A
    l_Ag = mdl.construct_line(
        A, gp, classes=["homothety_ray"], ID="Agp", intersect=False, by="Post.1"
    )
    l_Ah = mdl.construct_line(
        A, hp, classes=["homothety_ray"], ID="Ahp", intersect=False, by="Post.1"
    )
    g = mdl.intersect(l_Ag, line_G, ID="g", classes=["result"], by="Ch.III.7")
    h = mdl.intersect(l_Ah, line_G, ID="h", classes=["result"], by="Ch.III.7")

    # Demonstrate: g and h lie on target line G and have exact quadrance equal to M1 a1
    mdl.assert_incident(g, line_G, by="Def")
    mdl.assert_incident(h, line_G, by="Def")
    mdl.assert_equal((M1, g), (M1, a1), by="Ch.III.7")
    mdl.assert_equal((M1, h), (M1, a1), by="Ch.III.7")
    mdl.conclude(g, h, kind="qef", by="Ch.III.7")

    return SteinerLineCircleResult(
        model=mdl,
        fixed_circle=omega,
        similitude_center=A,
        transferred_line=line_Gp,
        intersections=(g, h),
    )


@dataclass(frozen=True)
class SteinerCircleCircleResult:
    r"""Output from :func:`steiner_circle_circle_intersection` (Problem 8, § 18).

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        fixed_circle: Fixed circle $\Omega$.
        radical_axis: Constructed radical axis $\ell_{\text{rad}}$ of the two virtual circles.
        intersections: Exact intersection points $(P_1, P_2)$ via Problem 7.
    """

    model: Model
    fixed_circle: spg.Circle
    radical_axis: spg.Line
    intersections: tuple[spg.Point, spg.Point]


@proposition(
    "Ch.III.8", kind="problem", title="Circle-Circle Intersection via Radical Axis and Fixed Circle"
)
def steiner_circle_circle_intersection(
    fixed_center: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    fixed_radius: sp.Expr | int,
    center_1: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_1_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    center_2: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    radius_2_pt: spg.Point | tuple[sp.Expr | int, sp.Expr | int],
    *,
    model: Model | None = None,
) -> SteinerCircleCircleResult:
    r"""Intersect two un-drawn virtual circles using radical axis + Problem 7 on $\Omega$ (§ 18).

    Computes the radical axis $\ell_{\text{rad}} \perp [M_1 M_2]$ of virtual circles
    $(M_1, a_1)$ and $(M_2, a_2)$, reduces the system to $\ell_{\text{rad}} \cap (M_1, a_1)$
    via :func:`steiner_line_circle_intersection` (Problem 7), and certifies exact equal
    quadrances to both un-drawn centers $M_1, M_2$ without ever tracing either virtual circle.
    """
    mdl = (
        model
        if model is not None
        else Model(
            "Steiner Achte Aufgabe — Circle-Circle via Omega", logger=False, auto_intersect=False
        )
    )

    m_raw = _as_point(fixed_center)
    m1_raw = _as_point(center_1)
    a1_raw = _as_point(radius_1_pt)
    m2_raw = _as_point(center_2)
    a2_raw = _as_point(radius_2_pt)

    r1_sq = clean_expr((a1_raw.x - m1_raw.x) ** 2 + (a1_raw.y - m1_raw.y) ** 2)
    r2_sq = clean_expr((a2_raw.x - m2_raw.x) ** 2 + (a2_raw.y - m2_raw.y) ** 2)
    r1 = sp.sqrt(r1_sq)
    r2 = sp.sqrt(r2_sq)

    rad_line_raw = steiner_radical_axis(m1_raw, r1, m2_raw, r2)
    r_p1 = rad_line_raw.p1
    r_p2 = rad_line_raw.p2

    M1 = _register_given_point(mdl, m1_raw, "M1")
    a1 = _register_given_point(mdl, a1_raw, "a1")
    M2 = _register_given_point(mdl, m2_raw, "M2")
    a2 = _register_given_point(mdl, a2_raw, "a2")
    mdl.construct_line(M1, M2, classes=["center_line"], ID="M1M2", intersect=False, by="Post.1")

    rp1 = mdl.set_point(
        clean_expr(r_p1.x), clean_expr(r_p1.y), classes=["radical_pt"], ID="R1", guide=True
    )
    rp2 = mdl.set_point(
        clean_expr(r_p2.x), clean_expr(r_p2.y), classes=["radical_pt"], ID="R2", guide=True
    )
    rad_line = mdl.construct_line(
        rp1, rp2, classes=["radical_axis"], ID="radAxis", intersect=False, by="Ch.II.15"
    )

    # Apply Problem 7 subconstruction: intersect radAxis with virtual circle (M1, a1) via Omega
    p7 = steiner_line_circle_intersection(
        m_raw,
        fixed_radius,
        m1_raw,
        a1_raw,
        (r_p1, r_p2),
        model=mdl,
    )
    p1, p2 = p7.intersections

    # Demonstrate: radical axis is perpendicular to M1M2, and p1, p2 lie on BOTH virtual circles
    mdl.assert_perpendicular(rad_line, (M1, M2), by="Ch.II.15")
    mdl.assert_equal((M1, p1), (M1, a1), by="Ch.III.7")
    mdl.assert_equal((M2, p1), (M2, a2), by="Ch.III.8")
    mdl.assert_equal((M1, p2), (M1, a1), by="Ch.III.7")
    mdl.assert_equal((M2, p2), (M2, a2), by="Ch.III.8")
    mdl.conclude(p1, p2, rad_line, kind="qef", by="Ch.III.8")

    return SteinerCircleCircleResult(
        model=mdl,
        fixed_circle=p7.fixed_circle,
        radical_axis=rad_line,
        intersections=(p1, p2),
    )


@dataclass(frozen=True)
class SteinerCenterTheoremResult:
    r"""Output from :func:`steiner_center_indispensability_theorem` (§ 19).

    Attributes:
        model: Populated :class:`~geometor.model.Model`.
        circle: Fixed unit circle $\Omega: x^2 + y^2 = 1$ with true center $M = (0, 0)$.
        true_center: True Euclidean center $M = (0, 0)$.
        transformed_center: Projective image $M' = \Phi(M) = (0, -4/5) \ne M$.
        displacement_quadrance: Exact quadrance $Q(M, M') = 16/25 > 0$.
    """

    model: Model
    circle: spg.Circle
    true_center: spg.Point
    transformed_center: spg.Point
    displacement_quadrance: sp.Expr


@proposition("Ch.III.19", kind="theorem", title="Indispensability of Fixed-Circle Center M")
def steiner_center_indispensability_theorem(
    *,
    model: Model | None = None,
) -> SteinerCenterTheoremResult:
    r"""Prove § 19: straightedge + uncentered circle $\Omega$ cannot recover its center $M$.

    Exhibits the exact rational projective collineation
    $\Phi(x, y) = \left(\frac{3x}{5 - 4y},\, \frac{5y - 4}{5 - 4y}\right)$ over $\mathbb{Q}$,
    which preserves all straight lines and maps the unit circle $\Omega: x^2 + y^2 = 1$
    bijectively onto itself while shifting its Euclidean center $M = (0, 0)$ to
    $M' = (0, -4/5) \ne M$. Because every straightedge incidence on $\Omega$ is invariant
    under $\Phi$, no straightedge algorithm without an additional datum can distinguish $M$
    from $M'$.
    """
    mdl = (
        model
        if model is not None
        else Model("Steiner § 19 Center Indispensability", logger=False, auto_intersect=False)
    )

    def phi(pt: spg.Point) -> spg.Point:
        denom = clean_expr(5 - 4 * pt.y)
        return spg.Point(clean_expr(3 * pt.x / denom), clean_expr((5 * pt.y - 4) / denom))

    M = _register_given_point(mdl, spg.Point(0, 0), "M")
    a = mdl.set_point(1, 0, classes=["given", "circumference"], ID="a")
    omega = mdl.construct_circle(
        M, a, classes=["fixed_circle"], ID="Omega", intersect=False, by="Given"
    )

    # Four rational sample points on Omega (Pythagorean triples) and one collinear triple
    samples = [
        ("P1", spg.Point(sp.Rational(3, 5), sp.Rational(4, 5))),
        ("P2", spg.Point(sp.Rational(-3, 5), sp.Rational(4, 5))),
        ("P3", spg.Point(sp.Rational(5, 13), sp.Rational(-12, 13))),
        ("P4", spg.Point(sp.Rational(0), sp.Rational(-1))),
    ]
    for pid, pt in samples:
        p_node = mdl.set_point(pt.x, pt.y, classes=["circumference"], ID=pid)
        mdl.assert_incident(p_node, omega, by="Given")
        img = phi(p_node)
        q_node = mdl.set_point(img.x, img.y, classes=["image_circumference"], ID=f"Phi{pid}")
        mdl.assert_incident(q_node, omega, by="Ch.III.19")

    # Demonstrate line preservation on three collinear points through M
    col_pts = [
        spg.Point(0, 0),
        spg.Point(sp.Rational(1, 2), sp.Rational(1, 3)),
        spg.Point(1, sp.Rational(2, 3)),
    ]
    img_col = [phi(p) for p in col_pts]
    mdl.assert_collinear(col_pts[0], col_pts[1], col_pts[2], by="Given")
    mdl.assert_collinear(img_col[0], img_col[1], img_col[2], by="Projective map")

    m_prime_raw = phi(M)
    Mp = mdl.set_point(
        m_prime_raw.x, m_prime_raw.y, classes=["transformed_center", "result"], ID="Mp"
    )
    q_disp = clean_expr(quadrance(M, Mp))
    if zero_test(q_disp):
        raise AssertionError("Center failed to move under non-Euclidean collineation Phi.")

    mdl.conclude(omega, M, Mp, kind="qed", by="Ch.III.19")

    return SteinerCenterTheoremResult(
        model=mdl,
        circle=omega,
        true_center=M,
        transformed_center=Mp,
        displacement_quadrance=q_disp,
    )


def pappus_steiner_star_points(
    a_points: Sequence[spg.Point | tuple[sp.Expr | int, sp.Expr | int]],
    b_points: Sequence[spg.Point | tuple[sp.Expr | int, sp.Expr | int]],
) -> tuple[spg.Point | None, spg.Point | None, spg.Line | None]:
    r"""Compute the two Steiner Star points (S+, S-) in Pappus's six-line configuration."""
    from geometor.pappus.constructions import construct_pappus_configuration

    res = construct_pappus_configuration(
        a_points=a_points,
        b_points=b_points,
    )
    return res.steiner_even, res.steiner_odd, res.steiner_line


__all__ = [
    "SteinerParallelResult",
    "SteinerPerpendicularResult",
    "HarmonicFourthResult",
    "SteinerTangentsResult",
    "SteinerLineCircleResult",
    "SteinerCircleCircleResult",
    "SteinerCenterTheoremResult",
    "exact_line_meet",
    "clean_expr",
    "steiner_parallel_through_point",
    "steiner_perpendicular_to_diameter",
    "steiner_harmonic_conjugate",
    "steiner_polar_tangents",
    "steiner_centers_of_similitude",
    "steiner_radical_axis",
    "steiner_line_circle_intersection",
    "steiner_circle_circle_intersection",
    "steiner_center_indispensability_theorem",
    "pappus_steiner_star_points",
]
