:layout: book
:canonical_id: § 7
:breadcrumb_title: § 7
:order: 5
:folio: 0019
:folios: 0019, 0020, 0021
:track_label: English
:tracks: English: index | German: de | Summary: summary | Notes: notes
:title: § 7
:subtitle: Parallels from a Single Rationally Divided Segment
:excerpt: When two adjacent segments on one straight line have a given rational ratio, repeated harmonic conjugation reduces the ratio by Euclidean subtraction until equal segments arise, yielding parallels by the straightedge alone.

§ 7
===

.. rubric:: § 7 — Rationell getheilte Strecke

.. enunciation::

   When on a straight line two adjacent segments :g:`BD, DC <0019.g2:/ B D />` (Fig. 6) are given having any given rational ratio to one another, to draw (by means of the straightedge alone) through any arbitrary point a parallel to the given straight line.

.. picture:: 0019.g2.svg
   :alt: Figure 6 — Segments BD, DC in rational ratio and construction of a parallel (§ 7)
   :caption: Fig. 6 — Adjacent segments BD and DC in given rational ratio a : b (§ 7)

Since this problem may well have more theoretical interest than practical utility, I wish here only to indicate briefly the possibility of its solution, leaving the finding of the easiest and most convenient construction to others.

The problem is to be regarded as solved as soon as one has found on the given straight line any three points, one of which is equidistant from the other two (§ 6, I).

The given rational ratio of the given segments :g:`BD <0019.g2:/ B D />`, :g:`DC <0019.g2:/ D C />` can always, in whatever form it may be given, be expressed by two whole numbers :math:`a, b` which are relatively prime. Suppose :math:`a > b`. Construct to the three given points :g:`B <0019.g2:B>`, :g:`D <0019.g2:D>`, :g:`C <0019.g2:C>` the fourth harmonic point :g:`E <0019.g2:E>` conjugate to :g:`D <0019.g2:D>` (§ 5, I); then we have:

.. math::

   BD : CD = BE : CE

or, putting instead of the lines the numbers corresponding to them, and expressing :math:`CE` by the number :math:`x`:

.. math::

   a : b = (a + b + x) : x

and consequently

.. math::

   x = \frac{b(a + b)}{a - b}.

Setting :math:`BC = a + b = y`, we have

.. math::

   x : y = \frac{b(a + b)}{a - b} : (a + b)

or

.. math::

   1.\qquad x : y = b : (a - b),

that is: *from the given segments* :g:`BD <0019.g2:/ B D />`, :g:`DC <0019.g2:/ D C />`, *standing as the numbers* :math:`a, b`, *two new segments* :math:`BC`, :math:`CE` *or* :math:`y, x` *can be found, standing as the difference of the given numbers* :math:`a - b` *to the smaller number* :math:`b`. Hence, by repeated application of this procedure, one will at last arrive at two segments that are equal to one another—i.e., one will have three points of which one lies midway between the other two, whereby the proposed problem is then reduced to the preceding (§ 6, I). For if, say, the difference :math:`a - b` is greater than :math:`b`, one obtains by a new construction two segments standing as :math:`b : (a - 2b)`; and thus one can proceed until one arrives at two segments standing as :math:`b : (a - nb)`, where the remainder :math:`a - nb` is smaller than :math:`b`, and say :math:`= c`. Then one finds further two segments standing as :math:`c : b - c`, and so forth—which must necessarily lead at last, since :math:`a, b, c, \dots` are integers becoming successively smaller, to two segments standing as :math:`1 : 1`.

Setting :math:`DE` or :math:`b + x = z`, we have, substituting the above value for :math:`x`:

.. math::

   a : z = a : b + \frac{b(a + b)}{a - b}

or

.. math::

   2.\qquad a : z = (a - b) : 2b,

that is: by the very same constructions one arrives at two segments :math:`BD`, :math:`DE` standing as the difference of the given numbers :math:`a - b` to twice the smaller number :math:`2b`, whereby in certain cases one can approach the required ratio :math:`1 : 1` somewhat more quickly.

If, for example,

.. math::

   \alpha)\qquad a = 2 \text{ and } b = 1,

then :math:`x = 3`, and hence :g:`C <0019.g2:C>` is midway between :g:`B <0019.g2:B>` and :g:`E <0019.g2:E>`; and if

.. math::

   \beta)\qquad a = 3 \text{ and } b = 1,

then :math:`x = 2`, and hence :g:`D <0019.g2:D>` is midway between :g:`B <0019.g2:B>` and :g:`E <0019.g2:E>`. Each of these two cases therefore requires only a single auxiliary construction.

.. toctree::
   :hidden:

   de
   summary
   notes
