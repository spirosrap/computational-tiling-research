# Four positive controls in fine coordinates

From this directory run `python3 -I -OB verify.py`. It reads just the copied witness data and the two local output records. It checks pinned input digests, verifies all four witnesses, runs ten semantic corruptions in memory, and compares freshly calculated results and poses with the supplied files. To regenerate the two JSON outputs use `python3 -I -OB verify.py --write`. Both normal Python and optimized Python gave the same log on this machine. No package implementation or table of candidate poses is imported.

| Control | Depth | Copies | Pairs requiring a row | Unpaired outer rods | Point-only contact pairs | Distances changed by ignoring points |
|---|---:|---:|---:|---:|---:|---:|
| n4 | 5 | 99 | 25 | 17 | 4 | 1 |
| n5 | 5 | 122 | 32 | 14 | 9 | 6 |
| n6 | 6 | 171 | 46 | 25 | 23 | 10 |
| n6changed | 6 | 171 | 46 | 25 | 23 | 10 |

## Data and scope

The input JSON files contain exact mathematical pose records. Source attribution: n4 to the 99-copy weak audit, n5 to the converted XyraSinclair five, n6 to a normalization of the Heesch Atlas LS6 control credited to Anton Bakker's programme; see ../../SOURCES.md. Only zero-based position 120 differs between the two n6 inputs.

The mathematical specification is Máté Benyovszky, *Two infinite families of polyiamonds with Heesch number exactly six*, version 1.0.0, Definitions 1 and 3 and the mate and row conventions of Lemmas 4 and 7. The word chart follows the package's stated convention. I build the triangles from the six unit directions about each star, tooth and between, adding the six star tips and removing the lower half of the final between by its triangle centroids. I check the boundary in word coordinates under the involution B(x,y) = (x+y−2,4−y) against the supplied n4 word and its repeated motif at n5 and n6. Only n4 carries an explicit word in the input. The mathematical tests depend directly on the Definition 3 shape, so the word checks only help catch chart errors.

In `witnesses.json`, each key listed in the table maps to n, K, poses and distances. Poses preserve source order. Each [a,b,c,d,u,v] sends (x,y) to (ax+by+u,cx+dy+v) in the Definition 3 frame. The root is the identity at index 0. Each pose comes from B composed with the word-frame motion and B. I test the three squared lengths of the unit basis triangle and star-lattice translation membership. I check exact triangle triples for interior overlap, and shared vertices for closed contact including point-only adjacency. These tests work because the copies use a common primitive triangulation. Breadth-first distances must equal each input label. Every vertex of every rod closer than K must have all six incident faces, occupied by depth at most one greater than that rod's depth. This also covers open edges. Every noncentral rod has a predecessor by the graph distances. These checks establish the prescribed finite weak controls.

For every rod at d < K I check its reflected mate, with reflection in y = 2−4n in the source frame. For each pair with both distances < K I require one complete translated pair at source-frame shift (−2,−2) or (−4,2), from either member's frame. I check every actual directed contact from a surrounded seed to an owner, including the mate requirement when d ≤ K−2 and the adjacent pair when d ≤ K−3. In `results.json` the width counts are such directed contacts, deduplicated across sectors. These checks test implications in the given witnesses. They do not enumerate all counterfactual choices, prove the general geometric lemmas or verify a negative trace. No upper bound is inferred from the positives.

## Sensitivity

The topology diagnostics use 1 minus the Euler characteristic for holes of each connected planar prefix, and non-degree-two boundary vertices for pinches. There is one hole and a pinch at (−21,15) at the n4 final prefix. Neither condition excludes a weak witness. The other prefixes have zero holes and pinches. Omitting n4 #97 exposes an inner sector. With edge-only adjacency the level of n6 #92 changes from five to six. The n4 #98 mate would overlap #88 on 90 triangles. The replacement n6 #120 mate would overlap #118 on 90 triangles. Neither outer mate is compulsory. The unchanged n6 has no absent mate overlapping any installed rod. This last check considers each hypothetical mate individually.

The ten corruptions cover a duplicated pose, a Boolean coefficient, a singular map, an off-lattice translation, a disconnected pose, a missing outer rod, a wrong distance, a distance from edge-only adjacency, a requested sixth layer of the five-layer n5 witness and the colliding extra n6 mate. The deliberate errors bypass the digest check. Each must trigger its designated semantic rejection.
