# A finite obstruction on the side with two reflex endpoints

Use the side names and orientation of [the main proof](PROOF.md). Write vX for the corner at the start of side X in the polygon's native numbering, including on reflected copies. In units of 60° the angles are

    corner     A B C D E F G H I J K L M
    angle      2 2 4 2 2 1 4 4 2 2 2 4 2

**Lemma.** Suppose a tile T and all its touching neighbors are saturated. Along the whole side G of T one neighboring tile supplies a single complete side A, D, E, I, J or M. If it supplies E, the lengths satisfy D = E = F = G. In particular

    G = A  or  G = D  or  G = I  or  G = J  or  G = M.

These are length equalities. They hold without any hole assumptions. The finite calculation in [ports.py](checks/ports.py) independently checks the unsplit conclusion and the disjunction. The following argument explains the geometry.

Two contacting sides start on a ray if at a common mark they both extend in that direction, with the interiors on opposite sides. Follow them along that ray. If both are headed toward reflex endpoints, their coexistence is impossible. At the nearer endpoint the angle sum would be at least 4+3, or 4+4 for simultaneous ends. A straight boundary passage counts 3. This test also applies when one of the sides starts at an internal mark.

**An obstruction at the end of F.** Follow F, or any terminal piece of F, toward vG. Suppose a facing side leads to an angle-2 endpoint whose next side beyond it leads to a reflex vertex. Assume the junction at the first endpoint reached is saturated, for example because one of the two owners is saturated. The facing side cannot extend past vG. If it ends at vG, the 4 and 2 fill the circle, and the two continuing sides would head toward reflex vertices, since G goes to vH. If it ends sooner, angle 1 remains and must be supplied by a vF. One of that acute wedge's rays carries its own F toward a reflex vertex. Whichever ray this is, it faces a side also headed toward a reflex vertex. This proves impossibility.

**Internal changes along G.** At either endpoint of G only angle 2 is available, so an opposite interval cannot extend past the endpoint. In the open side of T the opposite intervals can change only at true corners. Consequently every interval along G is a full side of its owner with two nonreflex endpoints. This gives exactly A, D, E, I, J and M. Only E has an acute end.

At an internal change the opposite angle 3 must be filled by three acute corners or by one acute and one angle-2 corner. With three acutes, the outer two face G along their E sides. Both present F to the middle acute corner, which must itself present F to one of them. The two far reflex endpoints are impossible.

In the other case the acute belongs to U and presents E along G. Its F faces a side of the angle-2 neighbor V. The other side of V at that mark lies along G. Hence both rays of V must lead to nonreflex endpoints, giving vA, vE or vJ. The following table lists the side of V that might face F of U, with the distant endpoint in parentheses.

| Corner of V | First possibility | Second possibility |
| --- | --- | --- |
| vA | M (vM) | A (vB) |
| vE | D (vD) | E (vF) |
| vJ | I (vI) | J (vK) |

Every entry except E goes to an angle-2 vertex whose next side on that path goes to a reflex vertex. The obstruction at F applies because U is saturated. This leaves E of V, starting at vE. It cannot go farther than F of U. If the two sides end together, vF of V and vG of U leave a single acute gap bounded by F of V and G of U, both leading to reflex vertices. A filling acute is impossible.

If E of V ends first, vF of V sits on F of U and the remaining angle is 2. The bounding rays are F of V and the terminal part of F of U, both toward vG. Two new acute wedges would each have to present E on these rays, hence F against F between them. A single angle-2 wedge again has to be in the table. At least one of its two sides is an entry other than E, forbidden by the obstruction at F. Both U and V are saturated neighbors of T. This exhausts all internal changes.

**The complete E case.** If U supplies E against the whole G, then G = E. At vF of U on an endpoint of G a second acute V is necessary. It must present E against F of U, as F against F toward two reflex endpoints is impossible. This time that E starts at vF of V. If E > F, the edge extends past vG of U, which is impossible. If E < F, vE of V meets the interior of F of U, leaving a single acute gap. Its F cannot oppose the terminal piece of F of U. It would have to oppose D of V toward vD, again impossible by the obstruction at F. Here saturation of **V** suffices at the first endpoint, even if the newly required acute does not itself belong to the first corona.

Thus E = F. At vG of U and vE of V the angles fill the circle, so G of U faces D of V starting from vE. D cannot extend past vH of U. If it ends strictly before vH, vD of V against the straight G of U leaves a single acute gap. Its rays are C of V toward vC and the rest of G of U toward vH, both reflex endpoints. This is impossible. Hence D = G as well.

This derivation uses just two saturated contact depths. It makes no appeal to average counts in the plane, to a common lattice or to independent motions of a repeated tile.
