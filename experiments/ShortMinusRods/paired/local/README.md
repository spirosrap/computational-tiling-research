# Angular registration, mate and row checks

This directory covers the finite local prerequisites only. It has no input from the paired search, an earlier catalogue, a complete patch or a stated answer. The mathematical specification comes from Benyovszky Definition 3 and the local angular relaxation and omissions in ../../PROOF.md. These are new implementations of those tests. The prior paper's Proposition 5 and Lemmas 4 and 7 motivate the implications. Neither its Lean proof nor a theorem for all lengths is replayed here.

## Replay

From this directory with the existing Python 3 standard library, run

```sh
python3 -I -OB fan.py | cmp - summary.json
python3 -I -OB mutations.py | cmp - mutations.log
```

For a direct run with exceptions visible, omit the pipe and comparison. The function `fan.verify_all()` checks every length afresh and returns the actual result. It reads only `deletions.json`. The committed `summary.json` is a convenience output. The untrusted producer is not included. It used centroid arithmetic, reverse face offsets and bit vectors. The verifier uses vertex triples, projection bounds and literal set conflicts. Neither program imports the other or any supplied code.

## What is checked

For each star, tooth and between, the verifier builds elementary triangles from the six specified lattice rays. The final between retains faces on or above the horizontal cut. A face is indexed by its containing unit square and the choice of diagonal half. The two isometry basis vectors and their difference have norm squared one for the metric x² + xy + y². All lattice unit vectors have coordinates in {−1,0,1}, since the form is at least 3/4 of the square of either coordinate. Enumerating all such basis images gives 12 matrices, with distinct shapes up to translation. For each, a necessary condition for closed contact is overlap of the x, y and x+y projection intervals, including endpoints. Scan **all** integral translations in these bounds, discard any shared face and require contact via some face in the vertex halo. On the primitive mesh any disjoint touching bodies share at least one mesh vertex. Conversely every occupied halo face gives contact. All conflicts use complete bodies, including triangles far from the seed.

A pose `[a,b,c,d,h,k]` acts by `(ax+by+h,cx+dy+k)`. At length n set y₀ = 2−4n. The candidate mate J is `[1,1,0,-1,-y₀,2y₀]`, reflection across the terminal cut. Verify its involution, the disjoint pair, each disjoint four-rod configuration using R = (−2,−2) or L = (−4,2), and that J conjugates the two translations. Also verify invariance of the star lattice under the enumerated orientations. Membership is equivalent to integrality of both (x−y)/6 and (2x+y)/6, the coefficients in the supplied generating basis.

* **Single surrounded rod.** Every exterior angular slot (mesh vertex, incident exterior face sector) must be filled. A registered guest uses its whole body and all slots corresponding to faces in it. A formal straight guest uses just three consecutive exterior slots at one vertex. Permit different formal guests at different vertices, even if they could represent one copy. The unrestricted deletion sequence leaves only registered poses on the star lattice. A second sequence beginning with all alternatives except J ends at an empty demand. Thus J is compulsory for a surrounded rod under the geometric reduction below.
* **Both rods of the pair surrounded.** Use all primitive disjoint contacts of the union, with one obligation per exterior face. This uses the preceding registration implication. There is no filter by the survivors of the single-rod test and no mate condition on a guest. Omit one rod of the R pair and one of the L pair in all four combinations. All four produce empty demands. Consequently one of the two whole rows is present. Its constituents need not be surrounded.

The direct geometry and absence tests establish only these fixed-length implications. Nothing requires the mate of a rod known only to lie on the exposed outer layer. The initial plug and subsequent depth and global branch accounting belong to the parent check.

## Certificate

For each of `4`, `5`, `6`, the trace has `single` and `pair` sections. Each has `full` as an unrestricted control. Additional keys are `withoutMate` and `00`, `01`, `10`, `11`, respectively. The bits name the absent R and L constituents (0 for translated identity, 1 for translated J). Indices start at zero and remain fixed across erasures and omissions.

Real alternatives are sorted affine tuples, then formal alternatives are sorted (x,y,first sector). Sectors use the counterclockwise rays of Definition 3 starting at (1,0). Demands are sorted (x,y,sector) for single, sorted sums of the three vertices for pair. The `index` digest checks the producer and verifier agree on the ordering and owner incidence. The verifier computes every incidence and conflict itself. The digest has no role in justifying deletions.

Each `erase` entry [i,h] must name a live alternative i and a nonempty current demand h with **every** remaining owner incompatible with i. Distinct objects conflict at a shared interior triangle or shared angular slot. The same object is always compatible with itself. Erasures take effect sequentially in every incident demand. A real simultaneous choice supplies support for each of its members throughout by induction. Each omission case must end with `empty` naming an actually empty demand. An unrestricted control must end with `empty` null and a nonempty owner set in every demand, and every live option must have support in every demand. That is a fixed point of this necessary test. It does not certify a globally realizable surround or the extendibility of any individual survivor.

| n | Body | Exterior faces | Slots | Primitive guests | Formal | Live registered | Pair faces required | Pair guests | Pair live | Erasures across seven runs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 93 | 101 | 159 | 997 | 64 | 52 | 188 | 1430 | 78 | 8343 |
| 5 | 117 | 123 | 195 | 1213 | 78 | 62 | 232 | 1756 | 92 | 10348 |
| 6 control | 141 | 145 | 231 | 1429 | 92 | 72 | 276 | 2082 | 106 | 12353 |

The in-memory mutations cover a missing row case, incomplete or repeated deletions, allowing a false rejection of a reused pose, malformed indices, open and empty endpoints, missing absence assumptions, suppressing body overlap away from a demand, suppressing conflicts with a formal straight guest, and a duplicate JSON key. All 40 tests rejected. These are sampled fault tests.

## Geometric implication still argued by hand

The verifier reasons about a finite relaxation. To apply it to arbitrary Euclidean copies, the following bridge is needed.

At a primitive boundary vertex of the surrounded seed, take a disk small enough to miss all nonincident features in the finite polygonal patch. The seed has an incident sector of positive angle and the full disk is covered. Interior disjointness partitions a small circle up to endpoints. Every incident wedge angle is a multiple of 60°, including the straight case. Following the fan from a seed boundary ray therefore fixes all its delimiting rays in seed directions. A guest having a mesh vertex at the point then has a lattice orientation and integral shift. Otherwise the contact there must be in the interior of a boundary edge and contributes exactly a straight half-plane. A guest interior containing the point is impossible because the seed has interior points arbitrarily near it. Thus the true incident family yields a simultaneous selection in the finite model, even for point-only contacts. An actual guest touching multiple vertices with an unregistered shift may be represented by several independent formal alternatives, which only relaxes requirements.

Once no formal alternatives survive, actual registered owners fill every exterior face incident to each seed vertex, as an aligned copy occupying a slot fills its whole mesh face. This also covers a neighborhood of every open boundary edge, since the exterior unit triangle on its other side has been filled. Any further guest touching only the interior of a boundary edge would put interior points into that covered neighborhood. The finitely many mesh edges cannot contain an open set, so an interior overlap would follow. Hence all actual neighbors occur among the live registered alternatives. The same argument applies in each surrounded rod's frame. Composing registrations gives the common lattice along appropriate contact paths.

This argument uses finiteness, polygonal regular closure, disjoint interiors and full neighborhood coverage. Those Euclidean facts, the translation from the paper into coordinates, and this hand argument remain outside the finite verifier. No disk condition, prior global obstruction, novelty assessment or change of release status is inferred.
