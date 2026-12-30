# Proof of the classification in the ordered eleven-side family

Use the coordinates, hypotheses and statement in [README.md](README.md). Denote the corner at the beginning of side X by vX. A saturated copy lies wholly in the interior of the packing union. A depth-d root requires saturation of all copies of contact distance less than d. This includes the entire boundary of each such copy.

**Corona conventions.** Start with the central tile. At each step each new copy meets the preceding union and that whole union becomes interior to the enlarged one. Hc requires every prefix to be a disk. Hh permits holes at the last step. Compare [Kaplan §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf). In a chain no tile can touch an earlier union already made interior before its insertion. Otherwise the tile contributes open interior arbitrarily near that contact inside the earlier enlarged union. Finitely many polygon edges cannot cover that open set, contradicting interior-disjointness. Touching layers therefore differ by at most one, and predecessor paths give actual graph distances. This includes point-only and nonminimal members. If a convention additionally allowed detached fillers, vertices at distance j would still have arrived by step j, enough for the relaxation. No assertion about disk prefixes in a recentered patch is needed.

For a plane tiling, tiles meeting a compact set are contained in its enlargement by one diameter and have equal positive area and disjoint interiors. This proves local finiteness. Every fixed graph ball is finite. At each point of a tile at distance below its radius all incident tiles are present and all others can be avoided locally. A plane tiling therefore gives the depth relaxation for every d, regardless of holes in contact balls. The positive constructions below check strict disks directly.

## 1. Real contacts and promises of saturation

Normalize a tile by its own isometry. Its angles in units of 60° are

    1 4 4 2 2 2 2 4 2 2 2.

A mark is a point where at least one genuine corner occurs. In a sufficiently small disk about a saturated mark the incident wedges partition the circle up to common rays. There is at most one straight passage, of angle 3. A wedge from a copy meeting another at just the point has the same positive angle it has everywhere. No incident copy is deleted. Following the rays across the angles starting at one given ray forces the six directions locally. This argument does not align any translation grids or determine the other actual positions.

Every ray separating successive wedges belongs initially to an edge on each of its two owners. Follow it to the first genuine endpoint of either edge. The two sides have the same owners up to that endpoint. There cannot be a third wedge strictly in the interior of the segment, where two half-disks already fill the neighborhood. This defines an arc even if the two owners have no guaranteed saturation at the far end. At that end at least one true corner occurs and the sum of the owners' angles is at most six. Other wedges need not be present if there is no saturation promise.

A depth promise k on a specific owner means that all tiles at graph distance below k from that owner are saturated, in the **same** packing. A promise of zero says nothing. A tile meeting this owner has promise k−1 when k>0, by the triangle inequality. The two owners of a ray retain their full promises at the far end of the arc. All additional owners at that end can take one less than the higher promise. They meet that higher owner even when the only contact is a point. If an owner has more than one possible guarantee or label, use the indicated lower bound on each occurrence. No deduction needs uniqueness of the label.

### A finite rule

On a ray record an owner's native side i, whether it passes straight through the mark, and whether the ray points backward along the native side. Number A through K from 0 to 10. The code is

    4 i + 2 [straight] + [backward].

Thus a true corner i has ray codes 4i and 4(i−1 mod 11)+1. A straight passage on i has 4i+2 and 4i+3. A code determines the other ray of its wedge. Both cyclic orders are allowed, accounting for reflections. The polygon has no symmetry interchanging corner names. In fact vA is the only acute vertex and the neighboring angles on its two sides differ. Even in assigning relative frames the real owner can always be labeled consistently.

A state (k,u,h,v) describes the two owners on one ray, with promises k,h and codes u,v. Order the higher promise first. The first checker sorts by code when the promises tie. At the initial marks the root has promise 3, each other owner has 2. The continuation keeps promise differences at most one. A state is tested as follows.

* Two straight owners cannot occur at a mark. Reject a pair with angle sum exceeding six. At the far end keep the side indices, reverse both direction bits, and try no straight owner, the first only, or the second only. Again require angle sum at most six.
* A side is used whole on the arc exactly when it has two true endpoints. If both sides are whole require equal lengths. If just one is whole it must be strictly shorter than the other. In the first enumeration use only their distinctness. If both are partial leave their lengths unconstrained.
* If k = 0 these tests suffice as a necessary continuation. Otherwise at least one owner is saturated. Place **all** ordered lists of true or straight wedges filling the remaining angle. Use all 44 possible incoming codes of the required angles. At a filled junction a second straight passage is impossible since at least one true endpoint is present. On every other ray of this junction require its state, with both old owners retaining their promises and all others receiving k−1. If just two wedges fill the circle there is still the second ray between them. This last detail matters at a reflex vertex.
* For each of the root's eleven true corners require some full circular list of wedges with that root corner and all the corresponding ray states.

A continuation requires all of its further states. A state requires **some** continuation. Start with every state available and delete those without support until nothing else can be deleted. This is a finite decreasing-set computation. Any actual state survives by induction on deletions, since the same two physical sides and the actual far junction supply one of the alternatives. There is no induction that spends another layer on a ray whenever a retained owner can still guarantee saturation. Cycles in these implications are possible. Survival provides only a necessary condition. In particular this part tracks no separate translations, does not demand independently chosen arcs be physically consistent, and does not supply arbitrary new offsets to a tile in a claimed packing. A projection from a single real packing supplies all the data before those constraints are forgotten.

### An extra equation at a flat junction

At a mark with a straight owner, consider the rays on either side of that owner's wedge. On each ray the other owner starts at a true endpoint. If the **other end of each arc** consists entirely of true endpoints, these two opposite sides are whole and the straight owner's side spans their combined lengths. There is a single equation X = Y + Z. It uses the same real flat side throughout. If a ray could instead lead to another flat mark, omitting that equation is safe.

## 2. Two junction derivations and the first sweep

[ports.py](checks/ports.py) grows a list of additional wedges in its remaining angle. [circles.py](checks/circles.py) chooses each nonempty subset of five possible internal cuts in six sectors, discards two flats, then decorates each resulting part by a native wedge of that size in either orientation. This is a complete marked cyclic order. The latter calculation uses 13,272 words, both orders of owners for depth ties, and generates the near endpoints backwards. A root junction must have the given root wedge, retaining every ray. At a non-root junction omit only the incoming arc from the list of further demands. Cases with no promise use only the necessary conditions on the two owners. After pruning states with impossible successor lists, forgetting tie order gives exactly the same rules in the two calculations. There are 5,209 states including eleven root requirements and 72,501 alternatives before duplicate removal in that comparison.

Use restricted growth words, starting with A. At each next position either reuse any earlier class or choose the next new one. Each of the 678,570 equality partitions is produced once, since the order of first appearances is determined. [sweep.cpp](checks/sweep.cpp) independently tests the counts by class number using S(n,k) = k S(n−1,k) + S(n−1,k−1). Per pattern, compare the 55 pairs. Each continuation needs the equality or distinctness specified by its two endpoint types and the survival of all its successor states. The bit array evaluates precisely these intersections and unions starting with all entries live. No sum, positivity or ordering is assumed at this stage. All eleven root states are needed. There are [69,095 survivors](results/partitions.tsv).

## 3. Closure, inequalities and exact disjunctions

[algebra.py](checks/algebra.py) uses an orthant calculation. For one pattern start with the nonnegative indicator ray for each class. Intersect successively with both closure rows, then any extra equations. For each new row retain every old zero ray and add intersections of every positive-negative pair. These generate the cut cone. In any nonnegative expression for a point on the cut, pair off equal amounts of positive and negative row contribution until exhausted. Only inclusion-minimal supports are needed in a linear space intersected with an orthant. A vector containing a strictly smaller support can be reduced by a nonnegative multiple of that smaller vector until a coordinate vanishes. Induct on support size. Two different directions on a minimal support are impossible by the same subtraction. Divide by positive gcd only.

Strict positivity requires collective support on all coordinates. Conversely summing all rays works. Distinct classes must not agree identically, equivalently their columns on these rays must differ. A finite union of proper linear sections cannot cover the relatively open positive region. We thus retain 40,392 patterns. A linear difference positive anywhere must be positive on some ray. A nontrivial sum equation attainable at a strictly positive point must have both signs among the rays. Indeed such a point has an open neighborhood relative to the subspace. A nonzero linear restriction cannot attain a minimum there.

[supports.py](checks/supports.py) applies these stronger tests. For each state retain a second bit recording availability of a continuation with a flat far end. On a flat at a filled junction, the sum above is required unless one of the two incident arcs can have a flat at its other end. For an incoming arc the earlier flags are already known. For every other incident arc consult its second bit. Iterate both bits together to stability. At promise zero infer no further gap filling. The actual choices, with flags from one packing, survive every deletion. It is safe to test different signs or sums separately because that only weakens necessity.

At the root's acute corner A, keep the whole space if some surviving option can avoid a sum, otherwise take the union of its possible equations. Of 28,643 choices, 6,569 leave no positive lengths respecting the pattern and 20,827 have every ray in one of the first sixteen proved periodic subspaces. The latter test is only linear containment. Keep all 1,247 other cases.

Try all permutations of the distinct classes in increasing length order. Use a fresh orthant whose coordinates are the shortest length followed by all successive increments. All must be strictly positive. Reapply closure and the named sums to these variables. Send each extreme ray back to the original side coordinates. There are 39,093 chambers before merging identical ray sets and 37,413 after. The chamber interior here is exactly the relative interior of that cone, so merging is legitimate. Repeating the strong support test leaves 2,476 starting cones.

[resolve.py](checks/resolve.py) treats [cuts.jsonl.gz](results/cuts.jsonl.gz) as hints, one node per distinct ordered extreme-ray list. A code such as AFK means A = F + K. At a split require a contradiction in the support test when none of the listed equations holds. The verifier disables sums having those same ray-evaluation vectors after division by positive gcd. This is safe since either restriction is a positive multiple of the other on the span. Every child adds exactly its stated equation and recomputes all rays. Both signs must occur on the parent and the dimension must drop by one. Overlapping children cause no loss. Each reachable node is checked and no unused nodes are allowed.

| Record | Count |
| --- | ---: |
| Split with all children checked | 2,455 |
| No support even without a new equation | 618 |
| Fixed pair of nonconsecutive sides intersects | 645 |
| Linear containment in a periodic space | 2,363 |
| Original 20-261 ray | 1 |
| Sent to full geometry | 13 |

There are 6,095 nodes and 3,772 child references. The label T100 maps into space 102 and is checked directly there. A fixed intersection is verified on every ray. For nonparallel directions the determinant has magnitude one, so the two segment parameters are linear and must lie between zero and the corresponding length. Parallel cases require collinearity and overlapping projected intervals. These are also linear constraints. Endpoints count as intersections for nonadjacent sides. A strictly positive simple polygon cannot have any of these obstructions.

## 4. Full geometry on the remaining rays and intervals

### Which contacts are sampled?

At a saturated center sample **all eleven genuine corners**. A neighbor sharing any true corner with a true corner of the center has relative map

    x ↦ Mx + vᵢ − Mvⱼ.

The saturated wedge argument implies M belongs to D6. Try all twelve possibilities and every pair of true corners. Discard interior overlaps with the center, merge repeated maps and record every sector occupied by the entire placement at every sample, including flat passages. There are 39 outside sectors among the 66 positions. A neighbor with no such corner match can contribute three consecutive sectors at a sampled mark where it goes straight through. Use an independent body-free token for each such occurrence and ignore any invisible contacts. This permits every real offset. It does not require the same shifted tile to be chosen separately at each mark. It projects its actual positions to sectors and then drops all binding and continuation constraints on those tokens.

Branch on an unfilled sector, trying every nonconflicting option supplying it. Every actual cover supplies exactly one such option. At a child joined by a true-corner match the parent already supplies a known mask. Prefill that entire mask. The new anchored options must avoid every known other body whenever a conflict is certified. Allow repeated appearances of a single physical copy through different paths, even with different labels. In particular the test never rejects two placements as overlapping if they might be the same physical copy at the chosen parameter. Recursively ask for extensions around new anchored children while holding the chosen bodies fixed. It is enough to test children separately with their common earlier context. Their extensions need not be glued together by this negative test. An early one-depth child test is necessary whenever the child will itself have to extend. At path length r the real copy has contact distance at most r, so the required saturation at every recursive step follows. This proves necessity by induction, including in the presence of point-only contacts and all real motions. It does not rely on sufficiency of the angular test.

### Cells of the interval

Let X be the set of real linear forms obtained by projecting every difference between two native vertices onto either coordinate or their sum. It contains both signs and zero. D6 permutes these projections with signs. For a direct anchored pair the projected differences between vertices are sums of two members of X, by telescoping through the anchor. Split at **every** zero in the open interval of a nonidentically zero such sum. Keep singleton roots as well as all intervening intervals. [lines.py](checks/lines.py) derives the same cuts independently by comparing the orders of all projected differences. Side lengths are among these native projections up to sign. Extra forbidden ties of classes are thus constant on each cell. The [39 resulting cells](results/cases.jsonl) include all singleton walls and all intervals in the thirteen cones. The supplementary checks enforce the required class equalities and inequalities.

Simplicity, anchor coincidences and incidences at sampled corners are fixed within a cell. Each edge is along one of the three axes, so the tests use equalities and inequalities of just these projections and fixed directions. Interior overlap of two anchored simple polygons is also fixed. It is open by continuity. For relative closedness take common interior points approaching a limiting parameter in the cell and extract a convergent subsequence. If the limit is interior to either polygon, or a transverse edge crossing, there is interior overlap at the limit. Otherwise a contact would have to be a vertex-vertex, vertex-edge or collinear edge contact. These persist locally by the fixed signs, with the same local wedge directions. Around the contact point a common neighborhood of uniform positive radius can be used along the sequence, after recentering at the corresponding contact. The simple boundary and positivity keep nonincident features and other endpoints away. For an interior point of a collinear overlap track a point strictly inside the overlap. Interior-intersecting wedges on the sequence would therefore overlap at the limit as well. Each cell is connected.

The rational sample for an open cell is the sum of its two primitive length rays. This is a strictly positive combination. For a singleton use its one primitive ray. Only the root-to-child list, masks and simplicity are transported by this sign argument. **Conflicts further along a path require separate uniform tests.**

### Uniform overlaps

Slice the simple polygon between consecutive distinct vertex heights. Inside each band all edges crossing it have horizontal coordinate of slope zero or −1 as a function of height. Their order cannot change in a cell without losing simplicity. Pair consecutive lines by parity to obtain triangles or trapezoids. Their vertices are linear in the lengths, and they have positive area on the relative interior. These pieces cover the polygon up to boundaries.

For two such transformed convex pieces, strict overlap of the projection intervals on the two coordinate forms and their sum is equivalent to intersecting interiors. Indeed the difference polygon has only those three edge directions, so these are all its possible supporting normals, allowing signs. Each piece's extrema are linear on the closed length cell. In the original frame the least first coordinate is at the upper left and the greatest at the lower right, the least coordinate sum is at the lower left and the greatest at the upper right, and the height bounds are the band levels. D6 permutes these signed forms. The weak versions persist at degenerate endpoints by continuity.

Reject a pair of labeled placements only under the following conditions.

1. Some fixed pair of their pieces has all six comparisons weakly at every extreme ray and strictly at the interior sample. This proves strict overlap on the whole relative interior. With the first implementation even the specific attaining vertices at the sample suffice, since they stay in the pieces. The second uses the actual extrema.
2. The placements cannot coincide in the cell. Different linear parts suffice by asymmetry. When the linear parts agree, require a translation difference having a definite nonzero sign in some coordinate throughout the cell. Undetected conflicts are deliberately left possible. This protection includes a copy already seen in another part of the same branch.

[geometric.cpp](checks/geometric.cpp) compares two complete implementations. The [affine version](checks/field.hpp) uses exact segment and wedge tests, with [recursive conflict checking](checks/motion.hpp) by translated linear forms. The [other implementation](checks/mesh.hpp) independently computes a triangular mesh at the rational sample. It traces unit boundary steps and pairs crossing coordinates at half-integer heights in doubled horizontal units. The walk repeats a grid vertex at any self-intersection. Each elementary triangle contributes an interval of length one at its row's mid-height. Thus the mesh gives both exact interior intersection and six sector tests. This mesh evaluates anchored placements at the sample. It imposes no grid on arbitrary physical neighbors. For conflicts across the cell it works with the coordinates of the pieces at both length rays. A change in search order after 150,000 calls restarts that search with an uncapped order. A restart cannot count as exhaustion.

The two searches agree on all initial maps, masks, tokens, outside rows and first rejection depth up to three. Three cells fail at depth two and 26 fail at depth three. The value 4 in [decisions.jsonl](results/decisions.jsonl) means only survival through depth three. Each line records zero-based cell index, number of generators, verdict and number of whole options. [endings.py](checks/endings.py) checks the remaining ten cells as follows.

* Three give exactly X(a,b), with a=b and the two strict orders. See [the full pocket proof](Pockets11/README.md). It checks a 31-copy outer chain, two smaller impossible-to-fill pockets, impossibility of a strict third and failure of the relaxed fourth. It allows arbitrary placements. No endpoint with a or b equal to zero belongs to the domain.
* Seven partition Y(a,d) = (a,a,a+d,d,a,a,a+d,d,a,a,a), 0 < d < a. Use the same joint star procedure as in the pocket proof without either pocket restriction. For each cell the 22 two-deep states shrink to four roots under individual neighbor requirements. No root passes simultaneous assignment. This excludes even the relaxed third layer. No conclusion from sampling these intervals is needed.

## 5. The isolated strict-four seed

[seed/verify4.py](seed/verify4.py) verifies the public identity, the strict witness and the sequence of upper tests. [The half-grid lemma](seed/HALFGRID.md) proves the simultaneous projection for the integer seed. Start from the system of registered centers reachable from the root by registered paths with the required depth. All their neighbors have one simultaneous realization on the half mesh in which any shifted body remains shifted, the centers retain saturation and every contact involving a registered copy is preserved.

On the doubled mesh [halves.cpp](seed/halves.cpp) enumerates every neighbor by the twelve orientations and every mesh vertex match, rejecting common open microtriangles and identifying equal bodies. A closed mesh contact has a common vertex. The halo consists of all outside microtriangles incident at a central mesh vertex. Cover every halo cell once with mutually disjoint bodies. This is equivalent to saturation on that mesh since it fills all local sectors and both sides of every boundary edge. Rows try every available column, excluding all interior conflicts. For every even neighbor require a halo solution there respecting the other current bodies. Failure on a partial star persists as more bodies are imposed. No surrounding is required at odd neighbors.

The resulting necessary list K2 has 656 stars and no odd neighbors. In [joint.py](seed/joint.py) require each even neighbor to admit a K2 star jointly with all other even neighbors in one frame, retaining the old bodies. Recurse on possible choices, checking all visible bodies against each pending star, merging equal tiles and rejecting interior overlap. Any physical depth-three packing supplies such choices by the simultaneous projection. Iterate this same necessary operator to get K3, K4, K5. The common projection and the distance inequality justify every step by induction. The counts are 112, 19 and zero. Even with holes there is no fifth. The witness has successive layer sizes 1,5,12,19,27 with disk prefixes checked by triangle disjointness, whole halos, contact distances, connected vertex links, connectivity and exterior flood fill. Positive scalar multiplication changes neither proof.

## 6. Proving all periodic cases

[models.json](results/models.json) has one integer example and one model per ID. In the model, r lists 2×2 linear maps in row-major order. They permute the six unit directions. Number the directed boundary edges of representative j by 11j+i, keeping the native side index i while traversing in positive boundary order. Reflections therefore reverse the edge and traverse side indices in reverse. n gives the number of internal subdivision points on each edge. The initial representative is the identity.

Each row of x is a linear form with eleven integral coefficients. Evaluate on the length vector in order to obtain, in sequence,

1. two period vectors U,V in axial coordinates, two entries each,
2. all representative translations, two entries each,
3. the ordered distances of subdivision points from the start of each positively traversed side, edge by edge.

The pieces of subdivided edges are called atoms. Each entry [i,j,k,l,h,q] of p pairs atom j of edge i with atom l of edge k, the latter translated by hU+qV and reversed. All indexing begins at zero. Physical placements range over every translate by the two periods.

The checker reconstructs every endpoint. Evaluating on the eleven coordinate vectors gives all linear matching equations, including closure and the initial translation. Their reduced row space is required to equal the specified equations for the model. In dimensions above one every primitive atom length on the space agrees with one of the positive side lengths or the indicated positive difference. A positive common factor in the coefficient vector has been divided out. On a one-dimensional ray it suffices to check positivity at the given positive example. Every atom is used once. Finally

    2 det(U,V) = number of representatives × sum of consecutive vertex determinants.

Both sides are quadratic. They agree on a null-space basis and on every pairwise sum of basis vectors, so by polarization they agree over the full real equation space. The signed polygon area is positive by simplicity and total tangent turn +360°. Hence the periods are independent.

For any admissible real parameters consider the periodic collection of all these copies. Away from the edges count multiplicity. At a generic crossing of an edge this count is unchanged, since the paired atom on the other tile has the opposite orientation and identical support. Even with several coincident arcs the signed jump cancels in pairs. Any two generic points are joined by a perturbed path avoiding the locally finite set of endpoints and transverse junctions. Multiplicity is therefore constant off the edges. Its average over a period cell is one by the determinant identity. An interior overlap or an open uncovered patch would give generic points with a different count. The collection is locally finite and closed, so there is no leftover uncovered boundary point. This proves a plane tiling. In particular a successful neighborhood test alone was never used as a proof of a tiling.

For each integer example an independent calculation finds the elementary triangles by crossing parity at triangle centroids. It checks every quotient residue exactly once, using the two determinants against the lattice basis modulo its determinant and the triangle polarity. These residues agree exactly for translations differing by a period. The examples satisfy their model conditions. This also exhibits a positive simple point of each parameter space. Positivity, any required strict order and nonintersection of nonadjacent edges persist in a neighborhood in that space.

### How the six strict layers are checked

A contact is any common point. At each stage require every new tile to contact the previous union and require the previous union to be interior to its enlargement. Every strict prefix must be a topological disk. This is the stricter Hc convention, with Hh allowing final holes. See [Kaplan §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf).

At each atom start follow the opposite atom and then the next positive-boundary atom of its owner, with the full unreduced lattice translation. Repeat until back at the start. [tiles.py](checks/tiles.py) checks original and subdivision angles in each cycle. Distinct owners and total angle six force the entire local link, including contacts only at the point. A further vertex or edge meeting the interior of an already paired atom is impossible because the two adjacent half-disks fill it. This determines all physical adjacencies, independently of the lengths within the parameter space.

The listed layers are verified as the successive contact-distance spheres. The previous union becomes interior, by completeness of the links and sides and local finiteness. Each prefix is connected. It has a single occupied interval or a full circle at every link, and Euler characteristic one by counting translated vertex cycles, paired atoms and tiles. This gives a compact connected planar surface with boundary and no hole, hence a disk. The checker verifies all seven prefixes for every model. The implication from a tiling to disks is used here only after these checks.

### Length conditions and ties

[models.py](checks/models.py) derives equations from the 23 lines having side constraints in [tilings.tsv](results/tilings.tsv). These are **only** equalities and sums, in addition to closure. Undeclared equalities are allowed. Each main template has exactly that equation space. All atom lengths are positive multiples of sides, or of one indicated difference under the following strict conditions.

| Space | First model | Opposite model | Equality model |
| --- | --- | --- | --- |
| 9 | 9 if A > E | 28 if E > A | 1 |
| 36 | 36 if F > K | 62 if K > F | 1 |
| 103 | 103 if A > B | 105 if B > A | 102 |

For each tie the whole equality section is checked to be contained in the equation space of the corresponding equality model. There are six homogeneous spaces of dimension six, seven of dimension five, three of dimension four, one of dimension three, three of dimension two and three of dimension one. Each space has a positive simple example and is contained in none of the others. A positive simple example may itself be shared. Nearby positive simple points form a relatively open set, which cannot be covered by finitely many proper subspaces. Thus none of the 23 can be omitted.

## 7. Limits

The other parameters cannot even pass the relaxed depth-three condition, so a tiling would be impossible there. The positive tilings and balls are verified independently of how the models were found. No fifth-exclusion claim uses a timeout or an unproved reconstruction of actual copies from independent half-planes. Nothing here tests different angle sequences, zero lengths or nonsimple shapes. These are private computational results without external review.
