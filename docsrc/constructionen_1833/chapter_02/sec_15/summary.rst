:layout: book
:canonical_id: § 15 (Summary)
:breadcrumb_title: Summary
:order: 6
:folio: 0048
:track_label: Summary
:tracks: English: index | German: de | Summary: summary | Notes: notes
:title: § 15 — Summary

§ 15 — Summary
==============

.. rubric:: Power of a Point and the Line of Equal Powers (Radical Axis) · Radical Axis Equation & Equal Tangents — Folio 0048 (p. 44)

Introducing the power of a point :math:`\mathrm{Pow}_M(P) = PM^2 - R^2 = \overrightarrow{PA} \cdot \overrightarrow{PB}` with respect to a circle :math:`(M, R)`, Steiner applies § 14 to prove that the locus of points having equal power with respect to any two non-concentric circles :math:`(M, R)` and :math:`(M_1, R_1)` is a unique straight line perpendicular to :math:`MM_1`, the *Line of Equal Powers* or radical axis (:math:`2dx = d^2 + R^2 - R_1^2`, implemented symbolically in :func:`geometor.steiner.constructions.steiner_radical_axis`).

Whenever two circles intersect or touch, their radical axis coincides with their common secant or common tangent; when they are disjoint, it equals the line joining the midpoints of their common tangents and remains directly constructible from external equal-tangent points.
