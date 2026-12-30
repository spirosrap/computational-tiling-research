# Three coronas force periodicity or the 20-15 ratio

## Statement

Use axial coordinates on the Euclidean basis (1,0),(1/2,√3/2). Let e₀ through e₅ be the six unit directions (1,0),(0,1),(−1,1),(−1,0),(0,−1),(1,−1). Starting at (0,0), walk successively by positive **real** lengths A,…,M in directions

    5 0 5 0 1 3 2 1 2 3 4 3 4.

Assume closure and a simple polygonal boundary. Keep the order, with each side maximal. Denote the closed polygonal disk by P and its corner at the start of side X by vX. The marked starting point is for coordinates only. Copies are unmarked, rigid, congruent and interior-disjoint. Permit any translation, rotation or reflection. Any common point counts as contact. There is no grid assumption.

Say P admits depth d if some packing with a root copy **saturates** every copy at contact distance less than d from the root. Saturation means that the entire closed tile lies in the interior of the union. No minimality or hole restriction is imposed. This is a relaxation of the finite corona problem.

**Theorem.** Depth three holds exactly for the following lengths, within the stated geometric domain.

1. A member of any of the [33 listed linear subspaces](results/table.tsv). Each admits a doubly periodic tiling and a strict six-corona disk.
2. A positive multiple of (1,1,1,2,1,1,1,1,1,1,1,1,1), the pinned 20-15. This has Hc = Hh = 3 and fails even the depth-four relaxation.

In particular a nontiler with three strict coronas in this direction family is similar to 20-15, and no member has finite Heesch number four or five. The theorem does not assert that every tiling of a tile in the first group is periodic.

**Corona conventions.** Start with the central tile. At each step each new copy meets the preceding union and that whole union becomes interior to the enlarged one. Hc requires every prefix to be a disk. Hh permits holes at the last step. Compare [Kaplan §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf). In a chain no tile can touch an earlier union already made interior before its insertion. Otherwise the tile contributes open interior arbitrarily near that contact inside the earlier enlarged union. Finitely many polygon edges cannot cover that open set, contradicting interior-disjointness. Touching layers therefore differ by at most one, and predecessor paths give actual graph distances. This includes point-only and nonminimal members. If a convention additionally allowed detached fillers, vertices at distance j would still have arrived by step j, enough for the relaxation. No assertion about disk prefixes in a recentered patch is needed.

For a plane tiling, tiles meeting a compact set are contained in its enlargement by one diameter and have equal positive area and disjoint interiors. This proves local finiteness. Every fixed graph ball is finite. At each point of a tile at distance below its radius all incident tiles are present and all others can be avoided locally. A plane tiling therefore gives the depth relaxation for every d, regardless of holes in contact balls. The positive constructions below check strict disks directly.

## 1. Real contacts and promises of saturation

Normalize a tile by its own isometry. Its angles in units of 60° are

    2 2 4 2 2 1 4 4 2 2 2 4 2.

A mark is a point where at least one genuine corner occurs. In a sufficiently small disk about a saturated mark the incident wedges partition the circle up to common rays. There is at most one straight passage, of angle 3. A wedge from a copy meeting another at just the point has the same positive angle it has everywhere. No incident copy is deleted. Following the rays across the angles starting at one given ray forces the six directions locally. This argument does not align any translation grids or determine the other actual positions.

Every ray separating successive wedges belongs initially to an edge on each of its two owners. Follow it to the first genuine endpoint of either edge. The two sides have the same owners up to that endpoint. There cannot be a third wedge strictly in the interior of the segment, where two half-disks already fill the neighborhood. This defines an arc even if the two owners have no guaranteed saturation at the far end. At that end at least one true corner occurs and the sum of the owners' angles is at most six. Other wedges need not be present if there is no saturation promise.

A depth promise k on a specific owner means that all tiles at graph distance below k from that owner are saturated, in the **same** packing. A promise of zero says nothing. A tile meeting this owner has promise k−1 when k>0, by the triangle inequality. The two owners of a ray retain their full promises at the far end of the arc. All additional owners at that end can take one less than the higher promise. They meet that higher owner even when the only contact is a point. If an owner has more than one possible guarantee or label, use the indicated lower bound on each occurrence. No deduction needs uniqueness of the label.

### A finite rule

On a ray record an owner's native side i, whether it passes straight through the mark, and whether the ray points backward along the native side. Number A through M from 0 to 12. The code is

    4 i + 2 [straight] + [backward].

Thus a true corner i has ray codes 4i and 4(i−1 mod 13)+1. A straight passage on i has 4i+2 and 4i+3. A code determines the other ray of its wedge. Both cyclic orders are allowed, accounting for reflections. The polygon has no symmetry interchanging corner names. In fact vF is the only acute vertex and the neighboring angles on its two sides differ. Even in assigning relative frames the real owner can always be labeled consistently.

A state (k,u,h,v) describes the two owners on one ray, with promises k,h and codes u,v. Order the higher promise first. The first checker sorts by code when the promises tie. At the initial marks the root has promise 3, each other owner has 2. The continuation keeps promise differences at most one. A state is tested as follows.

* Two straight owners cannot occur at a mark. Reject a pair with angle sum exceeding six. At the far end keep the side indices, reverse both direction bits, and try no straight owner, the first only, or the second only. Again require angle sum at most six.
* A side is used whole on the arc exactly when it has two true endpoints. If both sides are whole require equal lengths. If just one is whole it must be strictly shorter than the other. In the first enumeration use only their distinctness. If both are partial leave their lengths unconstrained.
* If k = 0 these tests suffice as a necessary continuation. Otherwise at least one owner is saturated. Place **all** ordered lists of true or straight wedges filling the remaining angle. Use all 52 possible incoming codes of the required angles. At a filled junction a second straight passage is impossible since at least one true endpoint is present. On every other ray of this junction require its state, with both old owners retaining their promises and all others receiving k−1. If just two wedges fill the circle there is still the second ray between them. This last detail matters at a reflex vertex.
* For each of the root's thirteen true corners require some full circular list of wedges with that root corner and all the corresponding ray states.

A continuation requires all of its further states. A state requires **some** continuation. Start with every state available and delete those without support until nothing else can be deleted. This is a finite decreasing-set computation. Any actual state survives by induction on deletions, since the same two physical sides and the actual far junction supply one of the alternatives. There is no induction that spends another layer on a ray whenever a retained owner can still guarantee saturation. Cycles in these implications are possible. Survival is not a construction. In particular this part tracks no separate translations, does not demand independently chosen arcs be physically consistent, and does not supply arbitrary new offsets to a tile in a claimed packing. A projection from a single real packing supplies all the data before those constraints are forgotten.

The [separate geometric lemma](LOCAL.md) explains an early shortcut used by the first enumerator. Already with two saturated depths, side G is faced by a whole side and its length must equal one of A,D,I,J,M. A full E match forces D = E = F = G. The first checker verifies these implications in the rule system. It also verifies that when those five equalities with G are all forbidden the local test at depth one alone still has support. The second enumeration does not use the shortcut to reject any pattern.

### An extra equation at a flat junction

At a mark with a straight owner, consider the rays on either side of that owner's wedge. On each ray the other owner starts at a true endpoint. If the **other end of each arc** consists entirely of true endpoints, these two opposite sides are whole and the straight owner's side spans their combined lengths. There is a single equation X = Y + Z. It uses the same real flat side throughout. If a ray could instead lead to another flat mark, omitting that equation is safe.

In the initial sweep apply this to the root's acute corner only. A junction without a straight wedge adds no equation. When any of the viable acute choices has no mandatory equation, keep the entire current subspace once as `free`. Otherwise take the union over the distinct sums. This is a necessary disjunction for actual lengths. No summand is assumed positive unless it is one of the actual positive side lengths.

## 2. Exhausting the equality patterns

There are 27,644,437 set partitions of the thirteen lengths. Each corresponds to equality within classes and **distinctness** between classes. There is no ranking of the different values. The first pass assigns each index either to a previous class or to the next unused letter. The second chooses the entire block containing the least remaining index and recurses on the omitted indices. Both give unique strings in first-occurrence order. The counts are checked against the recurrence S(n,k) = k S(n−1,k)+S(n−1,k−1), with S(0,0)=1.

Sum the thirteen direction vectors separately in each class. For closure these class vectors must have a strictly positive dependence. With rank two, the determinants against each nonzero vector must take both signs. In rank one the vectors must point both ways. Rank zero is allowed. The second checker uses a different equivalent test. Each vector must be covered by a positive dependence on one, two or three vectors. A zero vector works alone. For any nonzero vector express its negative in the cone of the others. A linear dependence among more than two summands allows adjustment of coefficients until one becomes zero with all the others still nonnegative. This leaves one or two summands. Conversely adding dependences covering the classes gives a strictly positive dependence. All signs are exact integers.

The first calculation obtains a basis for the real null space by solving for one or two pivot variables and clearing determinants. An additional sum is imposed by eliminating one free variable if necessary. The second performs independent elimination on the equation rows. A class forced to vanish or an unintended equality of classes rules a case out. At either stage set aside a space covered by one of the first thirty constructions in the **subspace** table. The required equalities must hold and any extra sum in the table must follow identically. Every admissible point on such a space tiles by the positive proof. No numerical feasibility solver is used.

[ports.py](checks/ports.py) and [sweep.cpp](checks/sweep.cpp) generate possible continuations forward and update 512 patterns at once by intersections and unions of bits. The other calculation [circles.py](checks/circles.py) first chooses cuts among six consecutive angular sectors, places all wedges of those angles on the complete circle and then takes a designated seam as the incoming arc at its far end. It enumerates the possible earlier endpoint flags backwards. With no far-end saturation it uses the angle bound only. The 17,760 ordered full circles include every possible far junction. It keeps both orders at equal promises. The checker compares all reduced continuation alternatives including their conditional sums after converting to the first convention. Swapping owners negates the strict comparison sign. [blocks.cpp](checks/blocks.cpp) uses the second representation directly. Only the first program filters by the G lemma. Both use equality and inequality bits independently for each partition. The fixed points are recomputed from scratch.

| Step | Count |
| --- | ---: |
| All patterns | 27,644,437 |
| Pass G test | 15,340,440 |
| Also pass linear checks | 11,484,493 |
| Not already covered | 11,449,055 |
| All thirteen root marks supported | 355,470 |
| Acute choices, one if free | 372,570 |
| Linear checks after acute choice | 259,876 |
| Remaining choices | 1,069 |
| Remaining distinct patterns | 964 |

The second program tallies the rows using G to make the counts comparable, while still continuing with every linearly possible uncovered pattern. Both must agree on the [totals by class count](results/partitions.tsv) and the entire sorted [residual list](results/residual.txt). Each residual line gives a partition, a possible sum or `free`, and a real dimension before removing scale. This already handles every case with eight or more distinct lengths. The calculation so far has **no plane hypothesis**.

## 3. Refining the 1,069 remaining cases

Read [proofs.json](results/proofs.json) as a proposed tree per line. A branch node names a finite list of sums and one child per sum. Check two things. First, the rule system has a contradiction if **none** of these sums holds. Second, each individual equation added to the present homogeneous subspace is covered by its child. There is no need to remove intersections of children, or to choose a generic numerical sample. Each branch equation crosses the present positive cone, so the dimension strictly drops. Other records are terminal. The checkers reconstruct the homogeneous spaces from the input line and the actual equations on the path.

### Positivity and comparisons

The first program [reduction.py](checks/reduction.py) uses an exact reduced rational row basis and an integer basis K for its kernel. In dimension d at most five, choose d−1 active coordinate constraints, form a kernel vector by signed minors, test both orientations and keep every nonzero nonnegative primitive extreme ray in length coordinates. In the presence of a positive point the cone is full-dimensional in K. Its section of total length one is compact. Each vertex has d−1 independent active coordinates in the homogeneous space. Every point is a convex combination of vertices, by passing to endpoints along lines in successive faces. Hence the rays suffice. Strict positivity requires support on every coordinate and at least d rays. Conversely summing all rays with full support gives a strictly positive point. A forced additional equality is tested on K.

The second program [reverse.py](checks/reverse.py) starts with the nonnegative indicator ray for each class. Intersect this cone successively with the two closure rows and then each additional equation, retaining all old zero rays and adding intersections of every positive-negative pair. These generate the cut cone. For example, in a nonnegative expression for a point on the cut, pair equal amounts of positive and negative row contribution until exhausted. Keeping only minimal supports suffices in a linear space intersected with an orthant. A vector containing a strictly smaller support can be reduced by a nonnegative multiple of the smaller vector until a coordinate vanishes. Induct on support size. On a minimal support two different directions are impossible by the same subtraction argument. This checker evaluates forced coincidences, the seed, positive spaces and cuts directly on the resulting rays.

A linear form nonnegative on all extreme rays and positive on some is strictly positive at every **strictly positive** point. Indeed such a point has a relatively open neighborhood in the homogeneous space. A nonzero form cannot attain a minimum there. Strict comparisons are therefore possible only with the appropriate sign on some ray. A sum can hold only if its difference vanishes identically or takes both signs. In checking a branch under the none-of-these-sums assumption, also disallow any difference proportional on the current space to one of the named differences, with nonzero multiplier. The two checkers use restrictions to K and values on the extreme rays, respectively.

### Applying the stronger rule everywhere

At every saturated junction implied in the continuation tests, allow an action containing a flat mark if the associated sum is still possible **or** one of the two arcs of the flat can end at another flat. For an incoming arc the earlier flags are already specified. For every other such arc maintain an additional bit recording whether any supported continuation with a flat far end is available. Iterate the two sets of bits together. A real packing supplies the actual near flags and the actual continuations for all other rays, proving necessity by the same finite deletion argument. At promise zero there is no inference that a gap will be filled. The tests include the root's other twelve corners as well as the acute vertex.

For a `blocked` record at least one whole root corner is unsupported. For a `branch` the same must hold when excluding its named equalities. The first checker propagates surviving instances, the second propagates rejections in simultaneous rounds on the independently enumerated far circles. Both start anew, including all physically possible choices.

| Record | Number |
| --- | ---: |
| No support, no extra cut | 668 |
| No support off named cuts, every child checked | 301 |
| No positive vector or forced forbidden equality | 382 |
| Contained in a listed tiling space | 67 |
| Original ratio | 1 |
| One-dimensional cone sent to geometry | 11 |
| Two-dimensional cone sent to geometry | 5 |

Counts include descendants. All 969 contact contradictions and every other terminal condition are checked. No property of the algorithm used to select the cuts is needed.

## 4. The remaining real geometry

Each one-dimensional cone gives a single ratio. For a two-dimensional cone let A₀,B₀ be the two primitive nonnegative extreme length vectors. Properly positive points have the form, up to scale,

    (1−t) A₀ + t B₀,    0 < t < 1.

Both boundary rays have a zero length. Infinite ratios in any other choice of normalization are thus covered. The proposed generators at all sixteen terminal nodes are checked independently by both cone methods.

### Which contacts are sampled?

At a saturated center sample **all thirteen genuine corners**. A neighbor sharing any true corner with a true corner of the center has relative map

    x ↦ Mx + vᵢ − Mvⱼ.

The saturated wedge argument implies M belongs to D6. Try all twelve possibilities and every pair of true corners. Discard interior overlaps with the center, merge repeated maps and record every sector occupied by the entire placement at every sample, including flat passages. There are 45 outside sectors among the 78 positions. A neighbor with no such corner match can contribute three consecutive sectors at a sampled mark where it goes straight through. Use an independent body-free token for each such occurrence and ignore any invisible contacts. This permits every real offset. It does not require the same shifted tile to be chosen separately at each mark. It projects its actual positions to sectors and then drops all binding and continuation constraints on those tokens.

Branch on an unfilled sector, trying every nonconflicting option supplying it. Every actual cover supplies exactly one such option. At a child joined by a true-corner match the parent already supplies a known mask. Prefill that entire mask. The new anchored options must avoid every known other body whenever a conflict is certified. Allow repeated appearances of a single physical copy through different paths, even with different labels. In particular the test never rejects two placements as overlapping if they might be the same physical copy at the chosen parameter. Recursively ask for extensions around new anchored children while holding the chosen bodies fixed. It is enough to test children separately with their common earlier context. Their extensions need not be glued together by this negative test. An early one-depth child test is necessary whenever the child will itself have to extend. At path length r the real copy has contact distance at most r, so the required saturation at every recursive step follows. This proves necessity by induction, including in the presence of point-only contacts and all real motions. It does not rely on sufficiency of the angular test.

### Cells of the interval

Let X be the set of real linear forms obtained by projecting every difference between two native vertices onto either coordinate or their sum. It contains both signs and zero. D6 permutes these projections with signs. For a direct anchored pair the projected differences between vertices are sums of two members of X, by telescoping through the anchor. Split at **every** zero in the open interval of a nonidentically zero such sum. Keep singleton roots as well as all intervening intervals. [lines.py](checks/lines.py) derives the same cuts independently by comparing the orders of all projected differences. Side lengths are among these native projections up to sign. Extra forbidden ties of classes are thus constant on each cell. Ten incompatible tie cells are recorded in [ties.json](results/ties.json). The [geometry table](results/geometry.tsv) has the other 138 cells.

Simplicity, anchor coincidences and incidences at sampled corners are fixed within a cell. Each edge is along one of the three axes, so the tests use equalities and inequalities of just these projections and fixed directions. Interior overlap of two anchored simple polygons is also fixed. It is open by continuity. For relative closedness take common interior points approaching a limiting parameter in the cell and extract a convergent subsequence. If the limit is interior to either polygon, or a transverse edge crossing, there is interior overlap at the limit. Otherwise a contact would have to be a vertex-vertex, vertex-edge or collinear edge contact. These persist locally by the fixed signs, with the same local wedge directions. Around the contact point a common neighborhood of uniform positive radius can be used along the sequence, after recentering at the corresponding contact. The simple boundary and positivity keep nonincident features and other endpoints away. For an interior point of a collinear overlap track a point strictly inside the overlap. Interior-intersecting wedges on the sequence would therefore overlap at the limit as well. Each cell is connected.

The rational sample for an open cell is the sum of its two primitive length rays. This is a strictly positive combination. For a singleton use its one primitive ray. Only the root-to-child list, masks and simplicity are transported by this sign argument. **Conflicts further along a path require separate uniform tests.**

### Uniform overlaps

Slice the simple polygon between consecutive distinct vertex heights. Inside each band all edges crossing it have horizontal coordinate of slope zero or −1 as a function of height. Their order cannot change in a cell without losing simplicity. Pair consecutive lines by parity to obtain triangles or trapezoids. Their vertices are linear in the lengths, and they have positive area on the relative interior. These pieces cover the polygon up to boundaries.

For two such transformed convex pieces, strict overlap of the projection intervals on the two coordinate forms and their sum is equivalent to intersecting interiors. Indeed the difference polygon has only those three edge directions, so these are all its possible supporting normals, allowing signs. Each piece's extrema are linear on the closed length cell. In the original frame the least first coordinate is at the upper left and the greatest at the lower right, the least coordinate sum is at the lower left and the greatest at the upper right, and the height bounds are the band levels. D6 permutes these signed forms. The weak versions persist at degenerate endpoints by continuity.

Reject a pair of labeled placements only under the following conditions.

1. Some fixed pair of their pieces has all six comparisons weakly at every extreme ray and strictly at the interior sample. This proves strict overlap on the whole relative interior. With the first implementation even the specific attaining vertices at the sample suffice, since they stay in the pieces. The second uses the actual extrema.
2. The placements cannot coincide in the cell. Different linear parts suffice by asymmetry. When the linear parts agree, require a translation difference having a definite nonzero sign in some coordinate throughout the cell. Undetected conflicts are deliberately left possible. This protection includes a copy already seen in another part of the same branch.

[geometric.cpp](checks/geometric.cpp) compares two complete implementations. The [affine version](checks/field.hpp) uses exact segment and wedge tests, with [recursive conflict checking](checks/motion.hpp) by translated linear forms. The [other implementation](checks/mesh.hpp) independently computes a triangular mesh at the rational sample. It traces unit boundary steps and pairs crossing coordinates at half-integer heights in doubled horizontal units. The walk repeats a grid vertex at any self-intersection. Each elementary triangle contributes an interval of length one at its row's mid-height. Thus the mesh gives both exact interior intersection and six sector tests. This mesh evaluates anchored placements at the sample. It imposes no grid on arbitrary physical neighbors. For conflicts across the cell it works with the coordinates of the pieces at both length rays. A change in search order after 150,000 calls restarts that search with an uncapped order. A restart cannot count as exhaustion.

The runs compare **all** initial maps, both sector masks including the one in the child frame, all tokens, and the first rejection depth. They agree at all cells and on seven additional controls. The full count is

| Kind | Rejected at depth 2 | Rejected at depth 3 | Survive |
| --- | ---: | ---: | ---: |
| Point | 53 | 13 | 1 |
| Open interval | 58 | 13 | 0 |

The one surviving point is (4,4,2,4,3,2,4,2,4,2,3,2,4), the ratio of **subspace 31**, construction 39. Its tiling is checked independently. The sample and uniform tests therefore leave no unaccounted parameter.

## 5. The original vector

Translation by (−2,1) brings the original polygon to the [source frame](results/identity.json). See [the included finite proof](RealLengths/PROOF.md) and [seed checker](RealLengths/checks/verify.py). In that calculation every unit subdivision vertex is sampled, in addition to all genuine corners. A neighbor with a grid vertex coincident at a sample is fully registered. Any other occurrence at a sample contributes a straight half-plane token. Registration is relative to the actual center. One shifted copy may project to several tokens, with the correlations then forgotten. If no token occurs, the whole point halo of elementary triangles is occupied, leaving no room for any additional touching copy, even one invisible at samples.

Of 4,000 first states, two have tokens and neither can occur at a center of depth at least two, by a failed neighboring support. In a four-deep packing this already registers the entire ball through contact distance three. Recenter the same packing at each registered neighbor. Its shared physical footprints agree across every path. Thus a putative four-chain must enter one of the 21 simultaneous assignments and one of the 16 resulting prefixes. Eight have an empty frontier menu and eight have conflicting pairs, including all the 39 product overlaps. The fourth-layer test still allows the two formal token states. This proves the upper bound. The [39-copy witness](RealLengths/results/seed3.json) and [38-copy witness](RealLengths/results/alternate3.json) give strict disks with respective layer sizes 1,6,12,20 and 1,5,12,20. These are different patches. Similarity carries both the proof and the existence result to the entire ray.

## 6. Proving the constructions

[models.json](results/models.json) contains the exact side conditions, one integer example, a model and a list of seven successive contact layers per row. Model IDs in the table count from one. In the model, r lists 2×2 linear maps in row-major order. They permute the six unit directions. Number the directed boundary edges of representative j by 13j+i, keeping the **native** side index i while traversing in positive boundary order. Reflections therefore reverse the edge and traverse side indices in reverse. n gives the number of internal subdivision points on each edge. The initial representative is the identity.

Each row of x is a linear form with thirteen integral coefficients. Evaluate on the length vector in order to obtain, in sequence,

1. two period vectors U,V in axial coordinates, two entries each,
2. all representative translations, two entries each,
3. the ordered distances of subdivision points from the start of each positively traversed side, edge by edge.

The pieces of subdivided edges are called atoms. Each entry [i,j,k,l,h,q] of p pairs atom j of edge i with atom l of edge k, the latter translated by hU+qV and reversed. All indexing begins at zero. Physical placements range over every translate by the two periods.

The checker reconstructs every endpoint. Evaluating on the thirteen coordinate vectors gives all linear matching equations, including closure and the initial translation. Their reduced row space is required to equal the specified equations for the model. In dimensions above one every primitive atom length on the space agrees with one of the positive side lengths or the indicated positive difference. A positive common factor in the coefficient vector has been divided out. On a one-dimensional ray it suffices to check positivity at the given positive example. Every atom is used once. Finally

    2 det(U,V) = number of representatives × sum of consecutive vertex determinants.

Both sides are quadratic. They agree on a null-space basis and on every pairwise sum of basis vectors, so by polarization they agree over the full real equation space. The signed polygon area is positive by simplicity and total tangent turn +360°. Hence the periods are independent.

For any admissible real parameters consider the periodic collection of all these copies. Away from the edges count multiplicity. At a generic crossing of an edge this count is unchanged, since the paired atom on the other tile has the opposite orientation and identical support. Even with several coincident arcs the signed jump cancels in pairs. Any two generic points are joined by a perturbed path avoiding the locally finite set of endpoints and transverse junctions. Multiplicity is therefore constant off the edges. Its average over a period cell is one by the determinant identity. An interior overlap or an open uncovered patch would give generic points with a different count. The collection is locally finite and closed, so there is no leftover uncovered boundary point. This proves a plane tiling. In particular a successful neighborhood test alone was never used as a proof of a tiling.

For each integer example an independent calculation finds the elementary triangles by crossing parity at triangle centroids. It checks every quotient residue exactly once, using the two determinants against the lattice basis modulo its determinant and the triangle polarity. These residues agree exactly for translations differing by a period. The examples have the stated number of distinct values and satisfy the conditions. This also exhibits a positive simple point of each parameter space. Positivity, strict order, distinctness of the prescribed classes and nonintersection of nonadjacent edges persist in a neighborhood in that space.

### How the six strict layers are checked

A contact is any common point. At each stage require every new tile to contact the previous union and require the previous union to be interior to its enlargement. Every strict prefix must be a topological disk. This is the stricter Hc convention, with Hh allowing final holes. See [Kaplan §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf).

At each atom start follow the opposite atom and then the next positive-boundary atom of its owner, with the full unreduced lattice translation. Repeat until back at the start. [tiles.py](checks/tiles.py) checks original and subdivision angles in each cycle. Distinct owners and total angle six force the entire local link, including contacts only at the point. A further vertex or edge meeting the interior of an already paired atom is impossible because the two adjacent half-disks fill it. This determines all physical adjacencies, independently of the lengths within the parameter space.

The listed layers are verified as the successive contact-distance spheres. The previous union becomes interior, by completeness of the links and sides and local finiteness. Each prefix is connected. It has a single occupied interval or a full circle at every link, and Euler characteristic one by counting translated vertex cycles, paired atoms and tiles. This gives a compact connected planar surface with boundary and no hole, hence a disk. The checker verifies all seven prefixes for every model. The implication from a tiling to disks is used here only after these checks.

### Covering whole subspaces and all ties

[algebra.py](checks/algebra.py) reconstructs each subspace from the equal groups in the table together with closure and its optional extra sum. For the three isolated ratios use just the homogeneous equations for proportionality. The equation space of each unrestricted construction is exactly the indicated one. For the order cases, the two displayed models have the same equations and opposite strict inequalities. The tie is covered by an additional construction, checked by containment of the null space after adding the tie equation.

| Subspace | Positive difference in first model | Strict alternatives | Equality model |
| --- | --- | --- | --- |
| 19 | F−J | 19, 20 | 27 |
| 20 | E−K | 21, 22 | 27 |
| 21 | F−M | 23, 24 | 33 |
| 22 | E−L | 25, 26 | 33 |
| 29 | A−C | 35, 36 | 27 |
| 30 | A−C | 37, 38 | 27 |

No distinction between groups is assumed on the sufficient side. All additional accidental equalities are covered as well. This matters even for input with very few distinct lengths. In particular, the vector (1,2,1,1,2,1,1,1,1,1,2,1,1) is in seven of the spaces and in all four of the ties using model 27. It has a simple boundary and is included in the controls.

The checker verifies both directions of the finite list comparison, including that every construction belongs to a listed space, and that **each** of the 33 spaces has a simple positive example on none of the other 32. These examples are in the last column of the table and are individually checked. Positivity and simplicity are relatively open at such examples, since disjoint nonadjacent edges of a finite simple polygon have positive separation. Thus none of the spaces can be discarded. The largest dimension is seven, attained by nine spaces. The other counts in dimensions six, five, three, two and one are respectively fifteen, three, one, two and three. The positive simple slice in a space of dimension d has local dimension d, or d−1 after dividing by scale. The full closure space has dimension eleven.


## 7. Scope

The reasoning excludes depth three off the union of the 33 positive spaces and the original ray, then excludes depth four on that ray, all for arbitrary Euclidean isometries. It does not determine whether one or two coronas are attained at each of the remaining parameter values. The ordered angles, positive lengths and simple polygon are assumptions. Inserting new turns, changing the angles, marked matching rules and nonsimple boundaries change the problem. No upper assertion depends on a timeout, on deciding disk topology of a recentered patch, on assuming a lattice, or on an inference from local survival to plane tiling. All computations used in this proof are exact and can be rerun offline. The proof is computational and has not been externally refereed or published.
