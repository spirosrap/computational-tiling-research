# Reaching two coronas at orders 1 through 23

Private offline supplement. The primary order kits classify the simple tiles by tiling and by depth three or higher. This kit completes the two-corona threshold for the remaining simple nontilers. The scope is free edge-connected polyiamonds with simple boundary. No classification of perforated prototiles or separation of heights zero and one is intended here.

**There are 8 additional shapes with Hh = 2 outside the comparison list of 1,486 nontilers with reported Hh ≥ 2.** Each additional shape has (Hc,Hh) = (1,1) on the registered unit lattice and (1,2) with arbitrary Euclidean congruences. Every successful second layer needs shifted copies. Each admits an exact witness on the half mesh, has no strict two-corona extension and cannot reach three. These gains are different from the strict improvements in the DepthTwo kit.

Every member must meet the preceding union, even at a point. The entire preceding union becomes interior. Require closed congruent copies with disjoint interiors and permit reflections. Hc requires disk prefixes, and Hh allows a final layer with holes. The comparison uses the Hh≥2 records in [Kaplan’s files](https://cs.uwaterloo.ca/~csk/heesch/), matched by the full geometry. Absence from a thresholded file is not a published claim of an exact smaller height. See the [definition and registered assumptions](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf).

[Proof](PROOF.md) · [Simultaneous rounding](HALFGRID.md) · [Topology](REAL.md) · [Replay guide](GUIDE.md) · [Stage totals](results/table.tsv) · [Additional shapes](results/additional.tsv)

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh cases

Use `independent` for a second enumeration of every outside first-ring list. Use `all` for the long census checks too. See the guide for disk space, record formats and dependencies.

| Order | After inward and periodic tests | Detailed referrals | Listed Hh≥2 | Additional Hh=2 |
| --- | ---: | ---: | ---: | ---: |
| [1–20](results/20.details.json) | 8,516,332 | 3,917 | 813 | 6 |
| [21](results/21.details.json) | 12,209,250 | 1,083 | 178 | 1 |
| [22](results/22.details.json) | 28,536,220 | 1,111 | 149 | 0 |
| [23](results/23.details.json) | 65,564,142 | 2,408 | 346 | 1 |

The two early routes reject 114,817,425 of 114,825,944 retained cases. The replay accounts for every one of the 8,519 detailed referrals and checks 588 listed (2,2) examples directly. Deliberate corruptions and inadmissible stronger interpretations account for 48 rejections. Positive controls exercise both early routes and require a deliberately tiny budget to return a referral. An uncapped rejection-only run must abort on an unresolved positive control.

| Order | Boundary key | First star | Witness sizes | Half-mesh completions | Min shifted | Min shifted point only |
| ---: | --- | ---: | --- | ---: | ---: | ---: |
| 16 | `P_4021342312341233` | 0 | 1,5,13 | 3 | 2 | 0 |
| 17 | `P_4040413233411213413` | 0 | 1,7,16 | 20 | 2 | 2 |
| 17 | `P_4130314314303143033` | 0 | 1,8,15 | 32 | 1 | 1 |
| 19 | `P_41133332133133411` | 10 | 1,5,14 | 9372 | 1 | 1 |
| 20 | `P_4034123021432412331133` | 0 | 1,7,13 | 3 | 2 | 2 |
| 20 | `P_4112122412432123223233` | 0 | 1,7,13 | 38 | 1 | 1 |
| 21 | `P_41132224313133133` | 5 | 1,6,19 | 12 | 2 | 0 |
| 23 | `P_411313333213133133411` | 4 | 1,5,18 | 5776 | 1 | 1 |

Counts of completions refer to rounded bodies with the indicated first star. Every real completion projects there. No count of continuous real offsets is asserted. See the linked details files for all unit faces, exact witnesses and hole obstructions.

## Upstream proof dependencies

* `DepthTwo.zip` · `7a54c0f3b5f2f7263164707d77d819af58b575957a608d99a38a02aa2360e76e`
* `Order20.zip` · `385a3b41a28a08f6769b2c9e1aad21006f0f72e40f1e9c3cf6ac66f0b3d13cf0`
* `Reach23.zip` · `c400a122952d1d41c0a0aebf8803d26be9ad397435789129858d24b8e8a348e7`

These are local archives. The present replay has all of its inputs inside its own folder. To verify the inherited periodic classification, published (1,2) decisions and higher heights as well, replay the upstream proofs separately.
