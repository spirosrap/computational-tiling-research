# Two unavoidable small holes and a continuous family with Hc = 2, Hh = 3

Private research • December 2026

Let a,b be **any two positive real numbers**, and put s = a+b. In the triangular basis (1,0), (1/2,√3/2), write the six unit directions in order as (1,0),(0,1),(−1,1),(−1,0),(0,−1),(1,−1). The closed polygon X has this boundary, starting at the origin.

    side         A B C D E F G H I J K
    direction    3 2 1 2 3 4 5 4 5 0 1
    length       a b s s s b s s s s s

It has the same turns as 20-261, the 20-triangle strict-four control. It is a separate deformation family. **Every X admits two strict coronas and a third with holes. None admits a strict third, a fourth even in a weaker saturation test, or a plane tiling.** The equal case is a 37-triangle polygon. This computer-assisted proof has not been externally refereed.

## Replay

Extract the archive and run `sh replay.sh` with CPython 3.10+ and assertions enabled. If needed use `PYTHON=/opt/homebrew/bin/python3 sh replay.sh`. Standard library only. No installation, compiler, network, repository or external solver is used. Expect tens of seconds. It must end with `PASS Pockets11`. Any interruption or failed check leaves verification incomplete.

[Exact affine chain](results/chain.json) · [Full star and decision records](results/records.json) · [Verifier](checks/replay.py) · [Geometry](checks/geometry.py) · [Joint enumeration](checks/projection.py) · [Manifest](SHA256SUMS)

## Conventions

Closed, rigid, unmarked copies may translate, rotate and reflect arbitrarily. Do not scale copies relative to one another. Interiors are disjoint. Any common point counts as contact. In a corona chain every new copy meets the previous union, and that union becomes interior to its enlargement. Require each prefix to be a disk for Hc and permit holes in the final prefix only for Hh. Compare [Kaplan §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf). All witnesses are disks where required, and every hole obstruction gives a bounded component of the open complement.

A copy is saturated when all its points are interior to the packing union. The upper test at depth d requires this at distance less than d from the root in the contact graph, with no hole or minimality condition. The extra pair prohibitions below are used only when ruling out a hole-free final union. In a chain a later tile cannot meet a union already made interior before its arrival. The open interior of the later tile near such a point would intersect an earlier interior, since finitely many polygon boundaries cannot cover an open set. Touching layers differ by at most one. Paths to predecessors show that layers equal graph distances. Even if detached extras were allowed, every tile at distance j would have been added by step j. Only the contact ball is needed for the relaxation. Infinite packings are locally finite by area and diameter. A tiling would saturate every copy, so its finite contact balls pass the depth test regardless of holes at the frontier.

## Lower bound and intervals

In [chain.json](results/chain.json) an entry [m,n,p,q,i,j,k,l] acts by (mx+ny+ia+kb, px+qy+ja+lb). The layers have sizes **1,4,10,16**. The whole outer union has three holes. For each of (a,b) = (1,1), (1,2), (2,1), the verifier triangulates X by crossing parity at triangle centroids, checks disjointness, all contact distances, coverage of the whole point halo for each previous prefix, edge connectivity, connected vertex links and complement flood fills. Mesh vertices cover every side by the incident triangle tests. The complement flood uses edge adjacency of open triangular faces, which exactly captures the open complement by a small perturbation off vertices. A connected hole-free planar surface with these links is a disk.

These are representatives of **three complete parameter ranges**. Across the entire collection of vertices in the patch, the checker compares every pair of projections on each of x, y and x+y. All difference forms are identically zero, strictly one-signed for a,b positive, or multiples of a−b. The edge directions are fixed. Segment intersections can change only when a vertex hits a supporting line or collinear endpoints change order. The projection signs fix both tests, including exact ties. Thus within each open range the simple boundaries and pairwise absence of interior intersections persist. At a first transition into an overlap there must be such an edge event, including a collinear slide to or through an endpoint. Along each edge the subdivision by all incident vertices and all point contacts is fixed, with the same order and the same wedge angles. In a packing no proper transverse crossing of two boundary edges is possible. This preserves all incidences, cyclic links and saturated boundaries. It also preserves each prefix as a planar cell complex and hence its disk and hole tests. The remaining positive ray a=b is checked separately. This proves existence for all real lengths, including irrational ratios.

## Why two particular pairs cannot occur in a disk

The consecutive vertices of X are

    (0,0), (−a,0), (−s,b), (−s,b+s), (−2s,b+2s), (−3s,b+2s),
    (−3s,2s), (−2s,s), (−2s,0), (−s,−s), (0,−s).

Use area units of one elementary triangle. X has area 7a²+18ab+12b² by the shoelace formula. Each of the following two relative maps seals a bounded open pocket.

* With the glide g(x,y) = (−y−s, −x+b+s), use the loop D, g(B), g(C), E, D. The edge g(C)g(D) contains E. The three first segments are on the moved copy since g(A)=D. The closing segment is on X. In coordinates based at D the four corners are (0,0), (0,a), (−b,s), (−s,s). Area is a(a+2b).
* With the half-turn h(x,y) = (−x−s, −y+b), the loop A,B,C,h(B),A uses h(A)=C and h(C)=A. Area is 2ab.

Both loops enclose open points outside the two tiles. For the first, directions immediately above DE near D, strictly between the rays to g(B) and E, are outside both local wedges. X at D fills directions 2 through 4 in the sense of the two sectors starting at 2 and 3. The reflected copy at g(A) lies on the other side of the ray to g(B). For the second use an open sector at A between AB and the ray to h(B). X fills only sector 3 there, and h(C) contributes its reflex wedge outside the pocket. Equivalently the verifier checks both pairs by the same exact incidence and flood calculation at the three representatives. The projection order for the pairs follows from their corner matches as below.

Either pocket has area smaller than one X. The connected interior of any other tile meeting the open pocket cannot cross its enclosing loop in a packing. Any interior point on a prior closed tile would force an interior overlap. Thus no additional tile can cover an open patch of the pocket, even if the new placement is wholly unregistered. A finite hole-free union cannot contain either pair. Both directions of each map are tested.

## Upper proof

Normalize a saturated copy by its own isometry. Each incident polygon at a genuine corner has one wedge, possibly a straight passage. The circle partitions into positive integer multiples of 60 degrees. Starting from the fixed tile forces all local directions and every incident linear part to be in D6, including a tile touching at a point only. These angle arguments impose no restriction on real translations.

Retain every actual neighbor sharing a genuine corner position with a genuine corner of the center. This determines a whole rigid map by alignment of one of 11×11 corner pairs and one of twelve orientations. The acute vertex is unique with different adjacent angles, so X has no nonidentity symmetry. At each of the center's eleven true corners, record the sectors covered by the entire retained set. For any other incident owner use an identity-free half-plane covering three consecutive sectors for its flat passage. An owner incident at several positions supplies all its actual contributions before identities are forgotten. Unrecorded contacts away from these corners are ignored. No converse reconstruction from half-planes is used.

For geometry on a range use the pair of generating rays of its closed cone. For the equality point use it twice. An entry in an internal map holds the linear part and the two translations evaluated at these rays. A physical map is their positive linear combination in the translation coordinates. All vertices, contacts and true-corner alignments are stable in the relative interior. The verifier tests all comparisons between two projected native vertex differences. Those differences include zero, negatives and all three axes. A D6 linear part only permutes these axes with possible signs. Thus the comparisons cover all relative alignments of one vertex pair. The same edge and incidence argument as for the witness establishes the masks on every parameter in the range.

For more distant compositions no such uniformity is assumed. Use vertical strips of X cut at all vertex x coordinates. Crossing order pairs successive boundary intersections into convex pieces with affine corners. Only a single piece pair that overlaps **throughout** the open range can be used to reject. For polygons with these three edge axes the separating-axis test is exact on convex pieces. The difference polygon has no other edge normals. Require both overlap inequalities on each of x, y, x+y to be nonnegative at both generators and strict at at least one for each inequality. An identical linear part demands extra care. Require at least one coordinate of the relative translation to be nonzero throughout before rejecting the two bodies for an overlap. This allows coincident copies to be reused across several local diagrams. For a pocket exclusion the exact relative map must hold identically. Missed exclusions only weaken the test.

### Complete finite steps

1. Branch on a missing angular row and try every column covering it. Disallow repeated sectors and definite pair conflicts. A chosen real anchor must admit a local cover of its own with the parent anchored and other known bodies as blockers. Use no recursion beyond this one step to construct S, the necessary first states at depth two. Earlier failure on a subset of blockers persists under adding blockers. Bodyless triples cannot occupy the same vertex twice since the central tile already has positive angle. For a fixed set of anchors the remaining triples are therefore determined.
2. For each root in S, all its retained real neighbors at depth three must themselves have states in S. Consider the fixed set of real rooted bodies. Require a known true-corner alignment at any assigned center to be explicitly present there. Forbid every detected conflict against the assigned state's whole anchors. Take the full product of choices with those tests, updating all remaining domains after each assignment. These choices all come from a single actual packing if such a packing exists. Simultaneous survival is necessary even when no disk is required of recentered patches.
3. Eight root states survive this joint test. At depth four each retained neighbor would need one of the same eight states compatible with the known first bodies. Every root fails at some neighbor. This part permits holes everywhere.
4. For a strict third layer use both pocket prohibitions at all steps. Every new whole anchor introduced by the neighbor choices has distance at most two. Its corner C has angle four units. In the remaining two units no straight owner can occur. Demand just the first missing 60-degree sector there. Its owner is necessarily another true-corner alignment. Try all candidates jointly against all known bodies and one another, permitting shared candidates. Failure on even a partial assignment is definitive because adding requirements and blockers cannot enable a prohibited actual choice. All eight roots fail. With either pocket prohibition disabled the same eight pass this necessary test. No physical completion is inferred from that survival.

For each of the three ranges the uncut menu has 276 whole candidates and 17 triples. S has 337 states, 63 with a triple, using 40 distinct whole neighbors. Separate neighbor tests leave 35 states. Joint tests leave eight. Both pocket bans reduce the initial 276 to 273. The code checks all lists and end results in [records.json](results/records.json) and runs 47 rejection controls. Record order per range is no bans, glide only, half-turn only, both. The final three lists in each result are joint roots, depth-four survivors, and roots that also pass the extra sector demand.

The projection weakens conditions on real offsets and never relies on lattice registration for the upper bound. The nonexistence proof concerns arbitrary Euclidean motions of this particular family. It yields no finite Heesch-5 claim or general classification of polygons.
