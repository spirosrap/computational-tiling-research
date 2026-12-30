# A finite test for continuous side-length variations of 20-15

## Statement

Use axial coordinates on the Euclidean basis (1,0),(1/2,√3/2). The six directions, indexed from 0, are

    (1,0), (0,1), (−1,1), (−1,0), (0,−1), (1,−1).

Start at (0,0). Take the indexed directions and positive lengths

    d = (5,0,5,0,1,3,2,1,2,3,4,3,4)
    L = (1,1,1,2,1,1,1,1,1,1,1,1,1).

This gives the thirteen true corners

    (0,0) (1,−1) (2,−1) (3,−2) (5,−2) (5,−1) (4,−1)
    (3,0) (3,1) (2,2) (1,2) (1,1) (0,1).

Translation by (−2,1) gives the pinned 20-15. The long side of length two is a single side. We keep this cyclic list of directions and take lengths L+t w for a real t. A nonzero change w must satisfy the two closure equations Σ wᵢ dᵢ = 0, with dᵢ read as a vector. Here we cover every w whose support is inclusion-minimal among nonzero solutions. Only positive lengths and simple closed boundaries are included. This is a one-parameter family for each such direction. The parameter can be irrational and has no size cutoff beyond those geometric requirements.

**Result.** Apart from the origin, the only members admitting three saturated contact layers are [19 parameter choices](results/exceptions.tsv). Each has a certified lattice of periods and a strict six-corona disk. Every other nonzero admissible choice has no depth-three saturation, even allowing holes in all layers. The common origin has Hc = Hh = 3. It is the only nontiler in the family with as many as three coronas.

We use closed unmarked polygons, unscaled within a packing. All plane isometries are allowed, including reflection, unrestricted angle and real translation. Interiors must be disjoint. Any common point is contact. Layer 0 consists of the central tile. Each added member touches the previous union, and the whole previous union must be interior to the enlarged union. Hc requires disk prefixes. Hh allows holes in the last layer, as in [Kaplan, §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf). Requiring just hole-free connected prefixes does not weaken the negative results or invalidate the witnesses.

For our upper tests a depth-d packing requires only that every copy at contact distance less than d be saturated, meaning entirely inside the interior of the union. Any chain as above satisfies this. A tile cannot touch a union already made interior at an earlier step. Otherwise a neighborhood contains open points in that tile's interior already occupied by the interiors of earlier tiles. The finitely many earlier polygon edges cannot cover an open set. Thus contacting layers differ by at most one and predecessor contacts give exactly the distance layers. This reasoning retains nonminimal choices and point-only contacts. Even if extra detached tiles were permitted, tiles at distance j must still have arrived by time j. The relaxation would still follow.

Every full plane tiling supplies this relaxation for all depths. Local finiteness follows from fixed positive area and finite diameter. A finite contact ball retains all copies incident at any point of a tile at distance less than its radius. This implication does not require the contact balls of a plane tiling to be disks. The six-layer examples are checked directly.

## Why there are 102 directions

A minimal linear dependence in a rank-two system has two or three nonzero coefficients. No column is zero. In a pair the directions are collinear, so the coefficients have equal magnitude. A triple must contain exactly one direction from each of the three axes. Each two-column determinant then has magnitude one, giving equal absolute values for all three coefficients by the signed minors identity. Conversely every such triple gives a minimal dependence. Normalize the first nonzero entry to +1. Thus all entries are −1,0,+1. Negative t covers the reversed line.

There are 5,4,4 positions on the three unoriented axes. This gives 10+6+6 = 22 pairs and 5·4·4 = 80 triples. Of the 22 pairs, 14 lengthen opposite sides together and eight redistribute lengths on parallel sides. Of the 80 triples, 20 lengthen all three together. The remaining 60 have mixed signs. [The parameter generator](checks/line.py) builds the list by testing signed supports, checks closure and the two range bounds used below, and verifies the count. A code uses `+`, `−` (ASCII minus in the records), and `.` for the three coefficients.

The positivity interval is computed from L and the signs. Its lower endpoint is −1 here. The upper endpoint is 1, 2 or infinity. Simplicity fails only for codes `.+...+.......`, `+....+.+.....` and `..+..+.+.....` at t ≥ 2. This last assertion is a result of the sign partition and both simple-walk checks below. There is no assumption that every variation stays a polyiamond on the original lattice.

## A projection using only genuine corners

A tile need not be on any lattice for this step. At a saturated vertex take a small disk meeting only incident local wedges. All wedge angles are positive integer multiples of 60°, including 180° at a straight boundary point. The wedges partition the angular circle up to common rays. Starting from a ray of the center forces all the incident rays into the same six directions. Every incident tile therefore has a D6 linear part relative to the center. This includes point-only contacts and corners ending against a flat edge. We assume no orientation before doing this.

At each of the center's thirteen corners, put a row for each unoccupied 60° sector. The sum of the numbers of rows is 5+8·4+4·2 = 45. A **corner match** is a neighboring tile with at least one genuine corner coinciding with a genuine corner of the center. For each of 12 linear maps R and each pair of true corners vᵢ,vⱼ, the only such translation matching that pair is

    vᵢ(t) − R vⱼ(t).

Use the entire closed polygon in that pose. Discard interior intersections. A surviving placement covers all its incident rows at **every** sampled corner, including flat contacts at other corners. A single placement cannot choose different offsets at different vertices. Retain every distinct such body in a realized star. Any other incident tile at a sampled point is locally flat, contributing three consecutive sectors. For a necessary test allow any exterior triple as an independent, body-free token. A tile occupying several such triples may contribute several tokens. Contacts avoiding all sampled corners may disappear from the projection. The calculation imposes no equality, continuation, body or offset requirement on those tokens. Consequently this argument covers freely sliding and off-vertex junctions. A set of tokens cannot be presumed realizable.

### The recursion

The known physical placements begin with the root. To test a center with remaining depth k, precover all of its rows contributed by every other known tile, including any flat incidence. Fill each missing row by a legal token or a full corner-match placement. No two real placements may have overlapping interiors anywhere, and no row may be covered twice. Existing physical copies are already accounted for. A new copy is tested against the full known set.

On introducing a new body with k ≥ 2, check that it can satisfy its own depth-one test in the presence of the current physical placements. When the star is filled, require for each newly introduced body that the depth-(k−1) test succeed in the presence of the completed physical star and all older known bodies. These recursive successes are allowed different choices. Already known bodies need not be retested. No previously ignored token is treated as a fixed obstacle.

Induction gives necessity. In a real packing the actual new corner matches and all projected triples fill the rows. A newly chosen neighbor has distance at most one more than its parent, so the same packing witnesses every smaller required test with the current known bodies fixed. If an earlier ignored token came from a tile represented in full later, it was still the same physical tile in the original packing. Forgetting this link relaxes the test. This proves only the direction from an actual packing to survival. A complete negative branching search is conclusive for its tested depth. Survival is not.

## Why one sample proves a whole interval

All coordinates of the 13 corners are affine integer functions of t. Write the three projections as x, y, x+y. At t = 0 each has range at most 5 on the polygon. For each of our directions the coefficients of t on the corners have range at most 1 in each projection. Indeed, on a pair they have only values 0 and one direction vector before projection. On a triple they follow a closed walk of three unit steps summing to zero, a unit equilateral triangle. The code also checks these ranges for every word. D6 permutes the projections up to signs.

A known body has a tree path of consecutive true-corner matches from the root. Every tested body, including those in the preliminary one-level probes, has a path of length at most three. Each placement has a constant linear part from D6. Its translation is affine, by composition of the displayed matches. Compare a vertex on one body with a vertex of another. On going from the first vertex back to the root along its path and then out along the other path, switch bodies at equal matched points. The difference is a sum of at most 3+3+1 = 7 within-body vertex differences, each transported by a D6 matrix. This includes the difference between the two root points. The same bound covers any pair needed by the recursion. In particular every relevant projected comparison is the sign of

    a + b t,     a,b integers,     |a| ≤ 35,     |b| ≤ 7.

This bound uses only paths in the tests. It says nothing about the unmodelled offsets of tokens. Those offsets never appear in a numerical condition. Degenerate matches with several pairs of coincident corners and equality of physical maps are covered by the same comparisons.

Partition the length domain at **all** numbers p/q in it with −35 ≤ p ≤ 35, 1 ≤ q ≤ 7. Include each breakpoint as its own singleton. Between consecutive endpoints take the mediant of their reduced fractions. Beyond the final endpoint on an unbounded line take that endpoint plus one. These representatives lie strictly inside the corresponding open intervals. Every relevant sign is constant on each such interval. Identically zero comparisons remain zero.

### Stability of the geometric predicates

A side lies on a line of constant x, y or x+y. Vertex incidence with such a line is a sign comparison, and position along the segment is given by comparing a projection nonconstant on the line with its endpoint values. Two nonparallel segments intersect according to the side-of-line tests on their two pairs of endpoints. Collinear segment overlap uses endpoint ordering. Thus self-contact, simplicity, coincidence of matched points, vertex-on-edge incidence, and the local wedge at every sampled corner are fixed on an open interval. The turn sequence stays counterclockwise for a simple member.

Interior overlap also stays fixed, including when some contacts persist. Here is a continuity argument that avoids any assumption of general position. For two symbolic copies on an open interval where the polygons are simple, having an interior intersection is an open condition. A common interior point at positive distance from both boundaries stays inside for all sufficiently small changes, for example by constancy of the winding number there. Disjointness of interiors is relatively open too. Otherwise take common interior points converging along parameters tending to one with disjoint interiors, and pass to a convergent subsequence using local boundedness. The limit lies on both boundaries. A boundary point interior to the other polygon would force a common open region.

If the limit is a vertex of either polygon, the vertex-to-vertex or vertex-to-open-edge contact persists by the sign tests. A uniformly small disk around the moving vertex sees only the same two local wedges. At the original parameter they have disjoint interiors, and their directions stay fixed. This rules out the convergent intersection. If the limit is inside two sides, they must be collinear since transverse crossing would overlap. The supporting line coincidence persists, as does an interior subsegment near the point. The opposite half-planes there have disjoint interiors throughout a small parameter neighborhood, again a contradiction. The interval is connected, so the overlap predicate is constant.

It follows that every symbolic branch, including all collision tests with previously known copies, has the same status on an open cell. One can transport any putative positive choice tree to the representative by retaining the matching corner indices, orientations, token sectors and labels of equal bodies. Conversely an exhausted negative at that representative rules out the entire cell. Isolated breakpoints undergo fresh calculations, which is essential here. The artificial cuts in a polygon triangulation or strip decomposition need not themselves be stable. They are only ways of evaluating a geometric predicate at the representative.

## Two calculations of the finite tests

For a rational representative m/n in lowest terms, multiply the whole configuration by n. This uses the same scale on every body. All matched placements have integral vertex translations at this one sample, since the vertices are integral and D6 acts by integral matrices. Arbitrary nonmatched placements are still handled by tokens. No assertion that the real polygon is lattice-registered is involved.

* [Strip program](checks/strips.cpp). Check all nonadjacent boundary segments. Cut at all vertex y coordinates. Between consecutive levels the boundary order is fixed. Alternating slices of interior between successive crossings form full-dimensional triangles or trapezoids parallel to the three grid axes. Two such convex pieces have disjoint interiors precisely when one of x,y,x+y weakly separates them. This is the separating-axis test, equivalently the supporting lines of their Minkowski difference. Open overlap between the two complete polygons must include a point off all piece boundaries. Wedges are obtained at true corners from the directions and on a segment from the side itself.
* [Cell program](checks/cells.cpp). Trace unit steps, testing for repeated vertices. Unit edges of this grid cannot cross away from a vertex. For each orientation slice the polygon at every height y+1/2, storing intervals in doubled horizontal coordinates. Every mesh triangle contributes one unit interval there. The number of these intervals agrees with twice the coordinate area by the vertex sum. Transformed polygons have overlapping interiors exactly when some interval interiors overlap. On this common integral mesh a positive-area intersection contains a whole open elementary triangle. Read sector occupancy directly from the six incident triangle intervals at each of the original 13 selected corners. The search uses a different order of options and neighbor tests.

Both align every genuine corner pair, compare all known real bodies, cover every row exactly once and stop positively only with all necessary probes present. Negative decisions exhaust every branch. Node budgets are absent from both replays. Exact agreement is required on simplicity, the number of raw corner matches and the result at every tested depth. The two node totals differ as expected. The archived [strip transcript](results/strips.txt.gz) and [cell transcript](results/cells.txt.gz) include the original input word and reduced sample, then `non` or the raw count followed by `result.nodes` for each depth. The dot separates integers. The programs test depths one through three, stopping at the first negative.

| Outcome | Parameter cells |
| --- | ---: |
| Not simple | 780 |
| First failure at depth one | 5,144 |
| First failure at depth two | 11,214 |
| First failure at depth three | 227 |
| Common origin, repeated once per line | 102 |
| Other survivors | 19 |
| Total | 17,486 |

The two traversal totals are 10,281,488 and 11,496,236 nodes. These figures count parameter cells, not shapes or measures. [The sweep table](results/sweep.tsv.gz) lists each interval or singleton, representative, decision and raw count. Only necessary upper decisions occur in this table.

## Existence and the common origin

For each of the 19 nonzero survivors [the witness file](results/period-six.json) gives the word and reduced (m,n), a period cover and six layers. All coordinates are in the integer frame obtained **after multiplying lengths by n**. To view a placement on the actual polygon divide the translational part by n. The matrices are unchanged. All maps use the convention [a,b,c,d,u,v] sending (x,y) to (ax+by+u,cx+dy+v).

The verifier floods from the triangle to the left of the first unit edge without crossing the traced boundary. It checks the area. An upward triangle (x,y,0) has vertices (x,y),(x+1,y),(x,y+1), and (x,y,1) has the other half of that unit parallelogram. A period [w,b,h] denotes the lattice generated by (w,0),(b,h). Reduce each triangle of every representative by writing y=qh+r, 0 ≤ r < h, and taking ((x−qb) mod w,r,k). Requiring all 2wh residues exactly once proves disjoint coverage of the entire plane. The numbers of representatives are one for two cases, two for eleven, four for five and six for one. These are exhibited periods without a minimality claim.

The separate disks are checked by disjointness and a point halo at every prefix. This halo consists of outside triangles sharing a vertex with the previous union. Covering it leaves the whole previous union interior. Point contacts and predecessor layers are checked again by the contact graph. A flood checks connectivity and absence of bounded complementary components, and each occupied vertex link must be a connected interval or a full circle. These properties give planar disks. Eighteen profiles are 1,6,12,18,24,30,36 and one is 1,8,17,27,36,45,54.

At t = 0 the corner-only test survives. The [seed check](checks/verify.py) instead samples **every unit-grid vertex**. In the root grid retain all registered bodies, with body-free triples where a nonregistered tile is flat at a sampled point. A true corner or a transported subdivision point at a grid vertex forces integral translation, since the orientations are already aligned. A registered neighbor touching anywhere shares a lattice vertex and is retained with all its rows. Any one shifted copy therefore contributes its actual triples consistently before their relations are forgotten. A completed state without triples covers the whole point halo by registered bodies. No unrecorded contact is possible since that would overlap the already filled collar. This rules out invisible point-only additions and sliding junctions at such a center.

Let J1 be all angular states and recursively retain J(k−1) states with simultaneous J(k−1) assignments at every registered neighbor, requiring full agreement on the known registered placements and no overlap of distinct bodies. This is necessary by the same projection and distance induction. The two formal token states out of 4,000 have empty neighbor support at depth two. Hence a true depth-four packing registers its entire ball through distance three. The counts for J1 through J6 are 4000,31,11,7,5,5. Enumerate J4 roots and simultaneous J3 first-neighbor choices, then J2 choices at distance two. Every putative chain supplies such choices. The [seed records](results/seed-cut.json) are checked by regenerating all 21 assignments and 16 prefixes. At eight prefixes a distance-three center has no J1 choice. At eight more every option for one of two centers conflicts with every option at the other by overlap of distinct registered bodies, still allowing tokens in J1. No fourth is possible. The two actual strict witnesses in [seed3](results/seed3.json) and [alternate3](results/alternate3.json) prove the lower bound. This independent origin check avoids using a positive corner-only result as an existence claim.

The conclusion applies to all the specified one-dimensional variations and no more. A linear combination of two minimal dependencies need not inherit either conclusion. The analysis supplies neither a classification of arbitrary unmarked polygons nor a new finite Heesch-5 example.
