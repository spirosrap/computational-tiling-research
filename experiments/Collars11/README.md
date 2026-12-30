# Depth three for the ordered turns of the strict-four 20-261 polygon

Private, offline, December 2026. This is a computer-assisted proof. It does not classify all undecagons.

In the triangular basis (1,0),(1/2,√3/2) write the six unit directions as (1,0),(0,1),(−1,1),(−1,0),(0,−1),(1,−1). Follow **positive real lengths** A to K in this order.

    side         A B C D E F G H I J K
    direction    3 2 1 2 3 4 5 4 5 0 1
    20-261       1 2 2 1 1 2 2 1 1 2 1
    X(a,b)       a b s s s b s s s s s     where s = a+b

Assume closure and a simple polygonal boundary. Use all Euclidean congruences including reflections, disjoint interiors and any common point as contact. Every new copy must touch the preceding union and that whole union must become interior. Hc requires every prefix to be a disk and Hh allows final holes. Depth three just requires saturation at contact distances zero, one and two, allowing holes everywhere.

**Exactly three kinds of lengths admit depth three** in this geometric domain.

| Length condition | Verified result |
| --- | --- |
| One of 23 linear subspaces in [the table](results/tilings.tsv) | A doubly periodic plane tiling and six strict coronas |
| A positive multiple of 20-261 | Hc = Hh = 4 |
| X(a,b), a,b positive | Hc = 2, Hh = 3 |

In particular this entire nine-dimensional closure space, within the geometric domain, gives no finite Heesch-5 solution. The third line explains why looking only at the strict-four seed or at depth four misses a continuous family. Even in the equal case the distinction between depth three and three disks matters. The proof gives no classification below depth three. It does not say all plane tilings are periodic.

## Replay

Extract locally, then run from the folder containing this file.

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh

Any normal CPython 3.10+ with assertions, and a C++17 compiler with 128-bit integers, GNU-style overflow trapping and builtins, should suffice. Defaults are `python3` and `c++`. Uses the standard libraries. No network, special solver or repository is needed. Expect a few minutes on a desktop. The supplied checks use temporary space under this extraction and clean only their own temporary directory. Require the final line `PASS Collars11`.

[Proof and code correspondence](PROOF.md) · [Half-grid projection](seed/HALFGRID.md) · [Positive models](results/models.json) · [Partition ledger](results/partitions.tsv) · [All cutting records](results/cuts.jsonl.gz) · [Terminal cones](results/open.jsonl) · [39 cells](results/cases.jsonl) · [Strict-four chain](results/control-20-261.json) · [Pocket family and controls](Pockets11/README.md) · [SHA list](SHA256SUMS)

In the table each line gives model ID, homogeneous dimension, representative count, ball center index, layer sizes and extra length equations beyond closure. A block of letters denotes equality. A dash indicates an auxiliary construction. Rows 1, 28, 62 and 105 are auxiliary. IDs are labels, with gaps. The three changes of construction and their ties are in the proof. The archived inputs also include all 27 examples and gluing data. The verifier recomputes links and all 189 disk-prefix tests.

## Identity

[Kaplan’s order-20 data](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt) gives the coordinates at **physical one-based line 261**, i.e. record 131, and Hc = Hh = 4 on line 262. [seed.json](results/seed.json) includes the normalized coordinate line, a search row and the obstruction. On vertices the map **from this document to Kaplan** is (x,y) ↦ (−y−1,−x), with inverse (x,y) ↦ (−y,−x−1). The verifier tests both directions by triangulation. The unit turn key is `P_4121233323213323`. The separate 20-15 comparator has thirteen maximal sides.

