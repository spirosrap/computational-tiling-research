# Enumeration and proof of the two-corner result

Read [the projection and definitions](HALFGRID.md) first. The calculations are finite. We assume ordinary exact integer, bit and set operations as implemented by the listed programs. This is an executable mathematical proof, with independently checked witnesses and separately written computations for the most sensitive parts. It is not a formal proof in a theorem prover.

## Class and normal form

Take free unmarked polyiamonds with one simple closed boundary and exactly two genuine 60° interior corners. There may be any number of reflex angles. A triangle (x,y,0) has vertices (x,y),(x+1,y),(x,y+1). For (x,y,1) replace (x,y) by (x+1,y+1). The scaled center of a triangle is (a,b)=(3x+1+k,3y+1+k), where k is its last coordinate. Take the three inclusive ranges of a,b,a+b, meaning maximum minus minimum plus one. Our span is the sum of the two smallest ranges. It is unchanged by D6 and translation. The cutoff here is **29 inclusive**.

For any projection let W be the range of the unscaled vertices without adding one. A face incident at each extreme has center at most two scaled units from that supporting line. Thus its inclusive range is at least 3W−3. The pair realizing span at most 29 satisfies 3(W₁+W₂)−6 ≤ 29 and so W₁+W₂ ≤ 11. The two corresponding coordinates are a unimodular coordinate system. Their box contains at most 6×7 lattice vertices, so a simple boundary has length at most 42. The inside has area at most 60 unit triangles. These follow from the span condition. There is no imposed area or run bound.

Normalize a counterclockwise walk to start at an acute corner with outgoing unit vector (1,0). For its other vertices record a digit equal to the signed turn in units of 60° plus two. Thus digits 0,1,2,3,4 mean interior angles 300°,240°,180°,120°,60°. Turn before taking the next step. There must be one more 4, incoming direction (0,−1), closure and total signed turn +6 including the initial +2. No vertex may repeat before closure. Unit grid edges cannot cross away from a vertex, so these tests give a simple counterclockwise polygon with all of its inside faces. Take the lexicographically first word over both tip starts in both senses, preserving the turn at a vertex under reflection followed by traversal reversal. This removes exactly translations, rotations and reflections. Any Euclidean congruence between grid polygons takes a genuine vertex to a genuine vertex and one edge direction to another, hence is of this form.

While walking, record the face immediately to the left of every directed boundary step. Any completion contains all such faces. Their running inclusive ranges cannot decrease. A branch exceeding span 29 is discarded. At closure all three extreme ranges are exact. In each projection every elementary triangle has an adjacent triangle with strictly larger value and one with strictly smaller value. At either extreme such an adjacent triangle is missing, hence the extremal face borders an exposed edge. Only the computed span of these faces is required. Fixed array bounds in the programs are guarded with assertions. In this class the geometry gives finite paths, and any problem with an intermediate bound terminates verification.

The [first traversal](checks/duo.cpp) fills at the heights of triangle centers and checks area by the signed vertex sum. The [second traversal](checks/second.cpp) reserves the penultimate vertex (0,1), normalizes the cyclic turns directly, fills at half-integer heights and reads triangle orientations by the parity of the doubled left interval endpoints. An elementary triangle at that height contributes exactly a half-unit interval. Both visit every admissible word. They enumerate 3,607,618,796 and 1,123,301,382 partial nodes respectively. They give **15,172,690** free shapes and identical output bytes in both groups below.

## Forced tips and the two groups

At a 300° interior corner exactly 60° remains. A saturated corner needs exactly one copy contributing a 60° corner, necessarily registered. There are two possible donor tips, each with two choices of handedness. At each demand branch over all four maps, allowing an already placed physical copy to serve again, rejecting overlap of distinct copies anywhere. Test the root first. For the second test also require all the first donors to have donors of their own. Any actual depth-two packing supplies all these choices.

The first program marks each triangle by its owning body and propagates a queue of distinct donors. The second reconstructs the tip and gap rays from the occupied faces and compares entire sorted cell sets for disjointness or equality. Repeated occurrences of the same donor in the second test can use the same continuations. Equality of the generated groups is checked by `cmp` in the `both` replay. In all replays using the complete class the SHA-256 values below are checked against fresh output.

| First failure | Shapes | File and row format |
| --- | ---: | --- |
| First generation | 10,786,700 | `rejected.txt`, `T word 1` |
| Second generation | 1,621,067 | `rejected.txt`, `T word 2` |
| Neither | 2,764,923 | `survived.txt`, `T word area span a1 b1 ...` |

    9b2c8e845f432f663fe9da52ddb5333e6dcc47a1b14f34da6f00441ef50fa294  rejected.txt
    b3fa2bc77b02464bb583fcc523fd8999afc7c619d92d197c271f7982ac58b596  survived.txt

Here `T_word` is the unique case key. See [counts by notch count](results/first.log) and [second counts](results/second.log). Temporary streams are regenerated instead of shipping nearly a gigabyte of verbose coordinates. Neither digest stands in for rerunning a proof.

## Partition of the 2,764,923 remaining shapes

| Disjoint proof group | Cases | Evidence |
| --- | ---: | --- |
| Explicit periodic tilings | 168,378 | [HNF records](results/periods.jsonl.gz) |
| No relaxed depth three by recursive supports | 2,584,088 | All unlisted surviving keys and [support digest](results/support-summary.json) |
| No angular F2 | 10,982 | [Angular records](results/angular.txt.gz) |
| F2 present, no angular F3 | 1,238 | Same records |
| F3 present, escalated | 237 | Same records and [exact coordinates](results/high.txt) |

[The partition checker](checks/ledger.py) requires distinct keys, confirms all period and angular records occur in the freshly enumerated stream, and checks coordinate equality of the escalations. The stream is strictly ordered. Every other key is submitted to the uncapped support checker. All 2,584,088 must return zero with their own key, no omitted or extra rows. The expected total is 1,669,699,681 search nodes. The angular solver also runs without a search cap. A preliminary limit of 32,000 support nodes helped select which method to try first. All capped cases were passed on to other methods. The replay contains no such budget. One regression fixture reaches the answer only after 44,165 nodes.

### Positive plane tilings

A period [w,b,h] represents translations by (w,0) and (b,h) with w,h positive and 0 ≤ b < w. Each map [a,b,c,d,u,v] acts by (ax+by+u,cx+dy+v). Maps in the period records act on the original vertex lattice. For each triangle (x,y,k) in each representative write y=qh+r with 0 ≤ r < h. Its residue is ((x−qb) mod w,r,k). All 2wh residues must occur once. Translates tile the plane because each individual triangular cell has a unique representative and translating vector. No existence claim is based on failure of another method.

| Number of representatives | 1 | 2 | 3 | 4 | 6 | 8 | 10 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Certified shapes | 10,697 | 136,943 | 2,082 | 16,316 | 2,271 | 50 | 2 | 17 |

The periods need not be minimal. There is no bound on the periods of hypothetical tilings in the exclusion arguments. The records are constructive and can be verified without the exploratory torus finder.

### Angular projection with body-free half-planes

At each triangle-grid vertex of a saturated registered center make a row for each exterior 60° sector. As in the [rounding lemma](HALFGRID.md), all incident frames align in direction. A registered copy touching the center occupies every one of its incident rows and its entire footprint participates in overlap tests. Such contact always contains at least one common grid vertex. An unregistered copy through a sampled vertex lies straight across it and contributes three consecutive sectors. For an upper test allow **any** such exterior triple as a separate token with no physical body. No common offset, continuation, overlap or equality constraints are imposed on tokens, even across two vertices of the same shifted copy. A contact between sampled vertices may be invisible to this test. Keeping the registered bodies and projecting an actual offset to a token wherever it occurs gives a necessary row cover. It is not a physical reconstruction.

[Recursive support](checks/support.cpp) lists all registered contacts by aligning a transformed face to every exterior face of matching polarity. The same difference table flags complete overlaps. Known touching bodies precover their actual rows. Branch on a still-missing row, using any compatible registered footprint or token. On adding a new registered neighbor with at least one layer left, the checker requires an immediate one-ring row cover of that neighbor in the presence of the currently known bodies. At a completed star it separately probes depth one less at every newly introduced registered neighbor, keeping all known bodies. It does not demand consistent choices between these probes, and known bodies need not be probed again. Induct on remaining depth. Given a realization, choose its rows and bodies at every node. Every new neighbor has distance at most one more, hence all probes have realizations extending the same known subset. The early check uses only a subset of those requirements. Thus a zero excludes an actual chain of that depth.

[The angular checker](checks/quickangles.cpp) instead uses vertex-pair alignments. A first star is any complete angular row cover with disjoint real bodies. F2 requires each real neighbor to admit some first star compatible with the full known root star. The witnesses may be chosen independently. A registered body touching a saturated center must be present and cannot be replaced by a token. The solver enforces this by disallowing all options including tokens that compete with that body's rows, except the body itself. Noncontacting known bodies rule out intersections. Test this condition even on partial stars. Removing registered bodies only relaxes the requirement, so no genuine F2 star is lost. For F3 and higher, each real neighbor must have a compatible star at the preceding level. A true packing supplies the required witnesses. Each angular record gives the key, raw physical count, token-free F2 count, total F2 count and the subsequent computed counts up to failure, stationarity or F5. Only failure by F3 is used at this stage. A positive count, even a stable one, proves no extension.

## The 237 escalations

[High-case table](results/high.tsv) lists the word, area, span, necessary half-grid counts, third-layer result and any match in the copied [pinned frame](inputs/frame.json). These counts begin with K2. Pinned IDs are matched by free congruence of the full triangle sets. No catalog height is used to eliminate a branch.

Lift all coordinates to twice their values and subdivide every original triangle into four. [The doubled-grid checker](checks/halves.cpp) aligns every pair of vertices under each linear isometry, deduplicating by footprint. Every neighbor of a center must occupy an outside microtriangle sharing some point with the center. The set of these microtriangles is its point halo. A whole first star covers the entire point halo and has pairwise disjoint footprints, with **no** tokens. A point-only contact appears in this test. Every possible translated neighbor on the half-grid is included by a vertex-pair alignment.

K2 keeps a first star if every even neighbor has some compatible first star, independently, in the presence of all known footprints, odd ones included. Search exactly as for F2 but require whole microtriangles, and never impose a surrounding on an odd neighbor. At each higher level Kd keep a K(d−1) star when its even neighbors admit **simultaneous** compatible K(d−1) assignments. Merge identical full footprints. Disallow intersection between any two distinct assigned bodies. A fixed body touching any center must occur in its star because covering the halo with anything else would overlap it.

This is necessary by the single simultaneous rounding of the entire registered core, followed by induction on depth. Previous-level membership is necessary since the same packing works at any smaller depth. Different choices of an isometry for a symmetric tile merely permute the geometric stars. The chosen physical frame can always be used to express the actual neighborhood. A copied label at two different centers is not assumed to enforce any extra relation.

[Joint records](results/joint.jsonl.gz) include the supported motions in canonical footprint order, the hash of the K2 stars, the indices with odd members, and all higher surviving indices. Sort the vertex triples of each footprint, then the footprints lexicographically. Sort the pose indices within each star, then the stars lexicographically. Indices begin at zero. The [Python verifier](checks/joint.py) regenerates the stars from the C++ search, reconstructs all positions by vertices, and repeats the joins using a different coordinate implementation from discovery. It tests all assignments, including simultaneous constraints across neighbors, using complete bodies as dictionary keys. It uses exact integer masks to remove incompatible options. Every tested choice either extends the assigned set, empties a required menu, or reaches a joint assignment. No inference is made from a partial search.

| First empty level | Shapes |
| --- | ---: |
| K3 | 80 |
| K4 | 153 |
| K5 | 2 |
| K6 | 2 |

No K3 star uses an odd body. For the two K5 survivors separately check every K5 root, every joint K4 assignment at distance one and all possible simultaneous K3 choices at distance two. Five roots give nineteen assignments through layer two. None allows the next required choices. A prefix able to extend to five would occur here. The fourth-layer proof below is stronger.

## Fourth-layer exclusions

All four cases with a nonempty K4 have only even K2 stars and no nontrivial symmetry. Both facts are checked. By the rounding lemma every true realization through four layers has all copies through distance three registered. A fourth layer could still involve arbitrary shifts.

For each K4 root fix all distance-one bodies. Assign K3 states to them and K2 states to every distance-two body, in any order. A newly discovered body is at distance two exactly when it is new and touches some first neighbor, otherwise it is at distance three. A new body cannot touch the already saturated root. The list of first neighbors is fixed from the start. Every assigned star includes all the contacts already present and avoids all other overlaps. Partial choices can therefore be checked with masks of states containing a required body or avoiding its cells. Testing all such choices covers every real prefix extendible to four. The program runs on actual affine maps so equal copies from different paths have only one identity.

A local obstruction is a list of m simultaneously present even bodies, the first k of which must be saturated. Form the union of the point halos of those k and discard any microtriangles already covered by the m bodies. Align every microtriangle of identical polarity in every orientation to each remaining row, drop overlapping placements and solve the disjoint exact-cover problem. Failure prohibits every occurrence of the whole list when those k centers need saturation. This is valid for arbitrary placements by the rounding lemma. Additional known bodies only impose more conditions. [The verifier](checks/obstruction.py) uses halo-cell alignments, independently of the discovery search by vertex-pair contacts. The 176 instances take 45,083 exact-cover nodes in this verification. The largest instance has 38 fixed bodies.

The [fourth-layer file](results/fourth.json) contains the obstruction groups and checked counts by root. Each group holds k, doubled-lattice maps and the independently reproduced counts of uncovered cells, available physical placements and visited nodes. Each root line gives its index, total nodes, empty-menu terminations and geometric terminations. [The branch verifier](checks/fourth.py) recognizes an obstruction by aligning each possible member to a newly introduced body and testing all remaining relative maps. All present bodies are at distance at most three and must be saturated, so each match supplies the requisite witnesses for impossibility. If no state is left to assign and no cut applies, the checker fails. This second search uses its own order of choices.

| Pinned shape | K2, K3, K4, K5, and K6 if needed | Groups | Branch nodes | Empty | Geometric |
| --- | --- | ---: | ---: | ---: | ---: |
| 11-223 | 1513, 155, 2, 0 | 4 | 44 | 17 | 3 |
| 13-103 | 3274, 318, 27, 1, 0 | 14 | 1205 | 478 | 149 |
| 17-349 | 9010, 1330, 84, 4, 0 | 158 | 70869 | 1628 | 60542 |
| 22-5 | 6, 3, 1, 0 | 0 | 11 | 1 | 0 |

Each of these four shapes has a separately checked strict three-corona witness. None has a fourth even with holes allowed at every layer.

## Third-layer classification

After K3, 157 shapes need additional evidence. The [third-layer records](results/third.jsonl.gz) supply either an explicit strict packing, a last-hole packing plus cuts blocking every strict one, or cuts blocking any third corona in the chain convention. Maps here use **doubled** vertex coordinates, and layer zero is the singleton identity. Every positive witness is checked directly for congruence, disjointness, all halo inclusions, graph distances, connected prefixes, vertex links, and a complementary flood. A triangulated connected region whose vertex links are disks or half-disks locally and whose complement has no bounded component is a disk.

For a negative, take each K3 root and every simultaneous K2 assignment at distance one. The root has only even neighbors. Three cases have some odd choices in K2, but their 536, 2,051 and 15 compatible assignments all use only even bodies, checked directly. Thus in each retained prefix relevant here the actual bodies through distance two are registered. Earlier holes can be rejected by an actual complement flood. For all remaining prefixes the last layer must cover the doubled point halo of the known union, by the simultaneous projection. No copy from the original predecessor-touching chain can evaporate in projection since contacts to fixed bodies are preserved.

At a cut select one uncovered halo microtriangle. Enumerate all disjoint placements containing it, aligning every matching face in every orientation. The children must use exactly these footprints. An empty set is a terminal failure. If the last layer is allowed holes, no pruning by its topology is used. For strict exclusions only, the following additional cuts are valid.

* A bounded component made by **even bodies alone** containing fewer microtriangles than one tile cannot be filled. These bodies are physically fixed in the original packing. A connected tile interior entering the component would be entirely contained there, which the area forbids. Such a component persists as a hole in every completion. A recorded point starts an edge flood of the omitted microtriangles, and the checker verifies the component size. Open complement components correspond to these floods because paths can avoid vertices. No closure caused solely by rounding an odd body is used.
* If every selected body is even and the whole halo is covered, the earlier union is saturated. Any remaining member required to touch it would overlap. A bounded hole of the full all-even union is then final. This additional rule is implemented for completeness.

The negative records use 3,257 prefix checks and 28,594 cell choices. They include 9,950 empty rows, 4,708 small permanent holes, 30 earlier holes and 63 choices with odd translation. [The tree verifier](checks/third.py) reconstructs each choice from geometry. The summary is [here](results/summary.json). A test may classify a third corona less strongly than a saturation proof for arbitrary perforated prefixes would. The global fourth exclusions are independent of these hole cuts.

Exactly 42 shapes have Hc = Hh = 3. Another 41 have Hc = 2 and Hh = 3 because those witnesses include two strict layers. The other 74 here do not have a third even with holes permitted last. Adding the earlier failures gives 15,004,229 nontilers with Hh ≤ 2, without assigning their exact smaller numbers. All 168,378 tilers are accounted for separately. No height or upper bound in this study comes from a failed period search, a timeout or a stable recurrence.
