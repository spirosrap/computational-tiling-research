# What happens to the 985 catalogue cases labeled 1/2?

Private offline evidence • 29 December 2026

**Six shapes gain a strict second corona when translations are unrestricted. The other 979 retain (Hc,Hh) = (1,2). None of the 985 can have a third corona, even allowing holes throughout, so none tiles the plane.** This is a result about the selected records. It does not check shapes omitted by the published thresholds. It also does not treat a published height as a proof.

The six are 15-93, 17-125, 20-205, 20-273, 22-33 and 24-129. Their unrestricted pairs are all (2,2). See [their witnesses, minimum shifts and obligatory contacts](six/README.md). They are different shapes from 20-15, whose unrestricted pair is (3,3) in the separate comparator proof. The two coordinates Hc and Hh respectively forbid holes or allow them only in the final corona. A point contact counts. Copies may be reflected, arbitrarily rotated or translated. Successive enlargements make the entire previous union interior. [Proof with conventions and assumptions](PROOF.md).

## Inputs and results

The public [catalogue key](https://cs.uwaterloo.ca/~csk/heesch/) and [Kaplan §§2.1 and 4.2](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf) explain the comparison. I used the files in [source](source) from the Waterloo dataset, with filenames ending in 0up at orders 7 and 9 to 12, and 2up at orders 13 to 24. The index after a dash is the one-based **physical coordinate line**. The next line gives the heights. Every occurrence of the label `Hc = 1 Hh = 2` in these files is included. There is no order-8 input in this cohort.

| Order | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selected | 7 | 19 | 3 | 27 | 17 | 56 | 22 | 91 | 48 | 100 | 88 | 103 | 85 | 205 | 114 |
| Gained strict two | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 2 | 0 | 1 | 0 | 1 |

The search frame uses the [axial definitions](six/README.md). A public pair (u,v) decodes to (floor(u/3),floor(v/3),u mod 3) with nonnegative remainder. For an internal `row` the fields are P, the unit boundary word, number of triangles, an unused span field and actual centroid numerators at denominator 3. Thus use the public formula after subtracting (1,1) from each numerator pair. The `public` motion recovers the source footprint. A motion [a,b,c,d,u,v] acts by (ax+by+u,cx+dy+v). For internal placement lists, double all vertices before applying these maps, then divide the result by two. The public change of frame itself is in unit coordinates. Indices inside proof objects start at zero.

* [counts.json](results/counts.json) gives number of file records, selected records and gains at each order.
* [resolved.gz](results/resolved.gz) is gzip-compressed JSON. It contains the 979 cases with their exact source maps, registered witnesses, necessary K2 stars, odd IDs, empty K3 lists and the proofs for the registered first rings. The 8,912 all-even first rings take 54,736 deductions including 17,854 fixed cavity terminals, 118 stable partial cavity terminals and four complete stable holes. The third-layer exclusion uses the full simultaneous calculation, including every mixed first ring.
* [mixed.json](results/mixed.json) contains 182 shifted first choices in 14 shapes. Their 394 shifted first neighbors are forced to have one common translation class within each such ring. The trees use 47 first holes, 1,106 angular demands, 456 area exclusions including 31 genuinely changing areas, and six failed one-class covers. The area check also recomputes every relevant component multiset on the quarter grid.
* [six](six) is the self-contained sub-proof of the gains. The six plus the other 979 have 9,107 necessary first choices in total. K2 is an upper test. A retained choice alone has no existence implication.

## Offline verification

Require CPython 3.10+ with assertions, C++17 with unsigned 128-bit and bit-count builtins, and a POSIX shell. No installation, network call, external proof solver, credentials or live repository is needed.

```sh
sh replay.sh core
PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh all
```

Choose one command. Both validate the [manifest](SHA256SUMS), select the raw records, check the 46 corruption controls, verify both categories of first rings, run the six-case subproof with its 78 corruptions and reconstruct the third-level filters. The all mode additionally recomputes the 979 lists with a second enumerator based on face alignments. Expect minutes for core, longer for all. A temporary compiler directory under the extraction is removed on exit. Success ends with `PASS DepthTwo core` or `PASS DepthTwo all`. Failure or interruption is incomplete validation. These files should stay private.
