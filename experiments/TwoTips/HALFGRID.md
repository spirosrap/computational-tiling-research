# A simultaneous half-grid projection for saturated polyiamonds

## Objects and scope

Write Λ for the lattice on the two Euclidean vectors (1,0) and (1/2,√3/2). Coordinates in the proof use this basis. A tile is a closed unmarked disk bounded by a simple polygon on the triangular grid, made from a finite edge-connected union of unit triangles. A packing permits all isometries of this tile, including reflection, any angle and any real translation. Interiors must be disjoint. Contact means nonempty intersection, even a single point. A tile is saturated if all its points lie in the interior of the union. Call a placement registered if its linear part is in D6 and its translation belongs to Λ.

Fix a root tile by an isometry. A layer joins the previous union by contact of every new member and makes the previous union a subset of the interior. Equivalently its whole boundary must be interior. For Hc require all prefixes to be topological disks. For Hh the last may have holes. Compare [Kaplan, §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf). The disk witnesses meet either the disk or the weaker connected and hole-free convention. The hole obstructions below use actual bounded complementary components.

For a depth-d upper bound first relax the problem. Require all tiles of contact-graph distance less than d to be saturated. Holes elsewhere are allowed. No minimum-size assumption is made. This follows from a d-corona chain. Once the old union is interior, no subsequent tile can touch it, because any neighborhood of a contact would contain interior points of the subsequent tile inside the union. Finitely many polygon boundaries cannot cover an open set. Touching layers therefore differ by at most one. By predecessor contact the layer of every tile is its graph distance. A contact at only a point works in this argument. If arbitrary detached extras are also allowed without the contact requirement, each tile of graph distance j is still present by layer j. Only the distance-ball upper bounds generalize automatically to that version. The strict/outer distinction below uses the usual contact requirement.

Local finiteness is automatic even for an infinite packing, by the common area and diameter. In a full plane tiling every tile is saturated. Its finite radius-d contact ball saturates all tiles at distance less than d. All tiles incident at any point of such a tile occur inside the ball, and a sufficiently small neighborhood meets only incident tiles. We use this consequence without assuming that distance balls in a tiling are always disks.

## The rounding lemma

**Proposition.** Fix a finite family C of registered saturated tiles in a packing, all on the same grid. Keep C and every copy meeting a member of C. All kept orientations lie in D6. Simultaneously translate each unregistered kept copy, once as a rigid body, onto the mesh Λ/2. There is a choice for which

1. all registered copies remain fixed, and every moved copy has a nonintegral half-grid translation,
2. all interiors are still disjoint,
3. contacts involving a fixed copy are unchanged as incidence pairs, and
4. each tile of C is still saturated.

The locations of contacts on the moving boundary can change. We draw no conclusion about the topology of the outer union, saturation at moving copies or the complete contact graph among moving copies.

### Common directions and a single axis per copy

At any point p of the boundary of a saturated core tile, choose a small disk meeting only incident tiles and only their local wedges. These wedges partition the circle up to boundary rays. Each has positive angle an integer multiple of 60°, allowing 180° at a straight point. Starting at a boundary ray of the fixed tile, the circular order forces all rays into the six grid directions. Thus each incident tile has linear part in D6. This works at genuine corners, flat-edge junctions, and isolated point contacts along a side. It also covers subdivision points of a long straight edge.

Let e run over (1,0),(0,1),(−1,1), representing the three unoriented axes. Any unregistered copy incident to a core tile has translation

    t = a + s e,    a ∈ Λ,    0 < s < 1.

Indeed, at an integral contact point this copy can only pass through it along the interior of a unit edge. A transported grid vertex there would force registration. If p is in the open unit side of the fixed tile, then either a transported grid vertex lies at p or the other wedge is flat. In the latter case the two half-planes are opposite and their lines coincide. Both cases give the indicated coset along the core side. For distinct axes det(e,f) is ±1, so s e − r f cannot be integral with s,r strictly between 0 and 1. The axis is unique, and the convention on its sign makes both a and s unique. If a copy admits several descriptions from tile symmetries, they give the same translation modulo Λ, since symmetries carry lattice corners to lattice corners.

Replace s by 1/2 for each such copy. All vertices, all edges, all repeated contacts, and all layers of that **one copy** undergo the same displacement. This is done in the root frame. Even when two core centers use different local coordinates they see one consistent placement.

### Why no interiors cross

Every elementary triangle has edges parallel to the three grid axes. Two such full-dimensional triangles with disjoint interiors have a weak separating direction among the three linear functionals x, y, x+y, with either sign. For example, their difference polygon is the Minkowski sum with one triangle negated. Each side is parallel to a side of one summand, and the origin fails to be in its interior precisely when the triangle interiors are disjoint. One supporting inequality at a side then gives the stated separation. The same observation gives the closed intersection test by non-strict overlap of all three projection intervals.

Apply this to each pair of elementary triangles from distinct kept bodies. The extrema before adding the fractional terms are integers. One weak separating inequality already true in the packing has the form

    α s + β r ≤ n,    n ∈ ℤ,    α,β ∈ {−1,0,1}.

An absent variable has coefficient zero. The coefficients follow by evaluating the three functionals on the three axes. For a nonconstant form its infimum on the open unit square is the integer min(0,α)+min(0,β) and is unattained. Thus n is at least that integer plus one. The midpoint value exceeds the infimum by (|α|+|β|)/2 ≤ 1. The inequality survives. A constant inequality is unaffected. This holds simultaneously for every pair, including two independently shifted bodies. If tile interiors overlapped after the move, the open intersection would contain a point off every elementary edge and give a pair of overlapping open triangles.

For a fixed versus a moving tile all projection comparisons use at most one variable with coefficient 0 or ±1 and integral thresholds, so their signs are constant on the open interval. Pairwise closed-triangle contacts with the fixed body are therefore preserved in both directions. Two moving triangles can gain contact. For example two upward triangles on the same line with left base endpoints 1/3 and 1+2/3 have a gap, and at 1/2 and 1+1/2 they meet. This is why a hole in a rounded picture alone gives no strict obstruction.

### Full saturation after rounding

At an integral core vertex all incident wedges are unchanged. A nonintegral incident tile contains the vertex strictly inside the same translated unit edge throughout the motion. The neighbors around that vertex still fill a disk.

Consider any core boundary unit segment. If a registered neighbor has a positive overlap on the line of this segment, it covers the whole unit interval on the opposite side because both grids agree. Otherwise some shifted tile must have positive overlap, since finitely many point contacts cannot cover a segment. Its overlapping side is parallel to the segment. Its subdivision points along the line occur at an integral spacing with an interior fractional phase. Hence the closure of this overlap includes a transported grid vertex p strictly inside the segment. There is a unique such phase on this unit segment for that side.

At p the core is flat. If the opposite tile is flat there too, these two half-planes already fill the disk. Otherwise all wedges on the opposite side are genuine corners with angles strictly below 180°. All these corners map transported grid vertices to p. Consequently all their translations have the same fractional part along the core edge. They all move together, and p goes to the midpoint. Their angular partition still fills the opposite half-disk there. This includes a corner making only a point contact with the core. Either way the midpoint is saturated.

Thus the vertices and midpoints of every unit side of each core tile are saturated. In the common half mesh, all microtriangles at a saturated mesh vertex must be occupied. Along each remaining open half-segment its incident microtriangle on the outside is one of these. The whole boundary, and hence the whole core, remains interior. This proves the proposition.

## From a depth-d packing to a finite test

In the **original** packing take as C all registered copies reachable from the root by paths of registered copies of length less than d. These are finite and saturated. Apply the proposition once to their entire union of stars. In doubled coordinates write an affine map as [a,b,c,d,u,v] on a vertex (x,y), giving (ax+by+u,cx+dy+v). Even means u,v both even. Parity as a two-component vector may change under a change of frame, but being even does not change between registered frames. Equality of physical bodies also preserves this predicate, since a genuine corner has even coordinates in the doubled prototile.

All required neighbors of the registered centers are present after rounding. Adjacencies involving any even copy are preserved. Every path from the root continuing only through even copies therefore corresponds to an original registered path. When such a path has length less than d the terminal tile is one of the saturated centers. A shifted neighbor at any of these centers is a **whole odd body**, consistent across every affected center. It is taken into account in all overlap and presence checks. The calculation does not require a surrounding for that odd body. Discarding that condition can only admit extra assignments. No layer-wise re-rounding or compatibility of independently chosen movements is assumed.

In particular, if no first star in the lifted enumeration uses an odd body, every actual direct neighbor of that saturated root is registered. With no odd bodies in the necessary depth-two list, every actual center two levels deep in a registered path has only registered neighbors. The last layer may still require the half-grid test.

## Application to 20-15

[The independent calculation](checks/snap.py) starts from the exact source pairs in [the identity record](inputs/identity.json). It uses a point halo, the outside elementary triangles sharing any vertex with the center. For each halo cell take all twelve linear maps and align every source triangle of matching polarity with that cell. Discard overlaps with the center and deduplicate the footprints. Choose one still-required cell, branch on every remaining placement covering it and delete conflicts by occupied cell. Every mesh contact occupies some halo cell, including a point-only contact. Conversely occupying the entire halo saturates the center. Thus no further touching members can be missing at a completed leaf.

| Scale | Halo | Raw neighbor footprints | Complete stars | Stars containing a nonintegral translation |
| --- | ---: | ---: | ---: | ---: |
| Unit | 34 | 332 | 3,998 | 0 by construction |
| Half | 62 | 664 | 3,998 | 0 by enumeration |

After dividing the translations by two, the lists of whole stars agree **entry by entry**. There are odd candidates among the 664, so their absence in every complete star has content. By the proposition no saturated 20-15 admits a shifted contact, at any real offset. This proves the registration step needed for the separate 21-assignment and 16-prefix obstruction by a second route. The two extra angular stars in that proof were formal projections, each with missing physical bodies.

[The controls](results/snap.json) include a genuine free sliding interface. The triangular tiling in the lower half-plane moves along its horizontal boundary while the upper half-plane stays fixed. For representative rational phases the root still has ten neighbors, six touching only at points. The real-interval argument is above. Finite samples are checks of the implementation. The same file includes the two traversal sizes and a digest of the common ordered list. No assumption of global registration for general polyiamonds is used.
