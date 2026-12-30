# Reaching two coronas at order 24

Private offline supplement. The primary order kits classify the simple tiles by tiling and by depth three or higher. This kit completes the two-corona threshold for the remaining simple nontilers. The scope is free edge-connected polyiamonds with simple boundary. No classification of perforated prototiles or separation of heights zero and one is intended here.

**There are no additional Hh ≥ 2 nontilers at order 24 beyond the 524 listed shapes.** Every outside simple nontiler fails the two-corona test even with holes permitted in its second layer. This leaves zero versus one undecided. For strictness, 24-129 still changes from the registered (1,2) to (2,2) under arbitrary isometries, as verified in DepthTwo. The additional-shape table here contains only its header.

Every member must meet the preceding union, even at a point. The entire preceding union becomes interior. Require closed congruent copies with disjoint interiors and permit reflections. Hc requires disk prefixes, and Hh allows a final layer with holes. The comparison uses the Hh≥2 records in [Kaplan’s files](https://cs.uwaterloo.ca/~csk/heesch/), matched by the full geometry. Absence from a thresholded file is not a published claim of an exact smaller height. See the [definition and registered assumptions](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf).

[Proof](PROOF.md) · [Simultaneous rounding](HALFGRID.md) · [Topology](REAL.md) · [Replay guide](GUIDE.md) · [Stage totals](results/table.tsv) · [Additional shapes](results/additional.tsv)

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh cases

Use `independent` for a second enumeration of every outside first-ring list. Use `all` for the long census checks too. See the guide for disk space, record formats and dependencies.

| Order | After inward and periodic tests | Detailed referrals | Listed Hh≥2 | Additional Hh=2 |
| --- | ---: | ---: | ---: | ---: |
| [24](results/24.details.json) | 142,865,618 | 2,023 | 524 | 0 |

The two early routes reject 142,863,595 of 142,865,618 retained cases. The replay accounts for every one of the 2,023 detailed referrals and checks 311 listed (2,2) examples directly. Deliberate corruptions and inadmissible stronger interpretations account for 3 rejections. Positive controls exercise both early routes and require a deliberately tiny budget to return a referral. An uncapped rejection-only run must abort on an unresolved positive control.

Of the 1,499 referrals outside the list, 731 have no K2 choice. The other 768 have 1,382 necessary first rings in all. None of those rings uses a shifted first-layer member. The check allows shifts and obtains this result by enumeration. The 5,792 proof clauses rule out an outer second layer for these 1,382 roots. In particular the exclusion does not rely on a hole in the final layer. See the [audit totals](results/24.details.json) and the proof records in [24.extra.gz](results/24.extra.gz).

## Upstream proof dependencies

* `DepthTwo.zip` · `7a54c0f3b5f2f7263164707d77d819af58b575957a608d99a38a02aa2360e76e`
* `Reach24.zip` · `1db56edd77970f0c03777854109e239eda2b9db53ec27db54737c74aba072a78`

These are local archives. The present replay has all of its inputs inside its own folder. To verify the inherited periodic classification, published (1,2) decisions and higher heights as well, replay the upstream proofs separately.
