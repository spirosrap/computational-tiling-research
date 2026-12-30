# All simple polyiamonds of orders 21, 22 and 23

Private research, December 2026. **No finite Heesch-5 shape occurs among these 392,535,299 simple shapes** under arbitrary Euclidean isometries. Each has either an explicit periodic tiling and six strict coronas, or a hole-independent obstruction to the fourth. This computer-assisted result covers every free shape at these orders with simple boundary. The 123,764,990 perforated free shapes are counted separately, without a Heesch claim.

[Full verification instructions](GUIDE.md) · [Proof](PROOF.md) · [Real-offset projection](HALFGRID.md) · [Table](results/table.tsv) · [SHA-256](SHA256SUMS)

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh cases

Use `positive` for every periodic witness and `all` for the complete enumeration and two negative tests as well. See the guide before the long run.

| Order | Free | Simple | Certified tiling and strict six | Nontiling | Strict three among nontilers | Outer three only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 21 | 41,835,738 | 33,174,451 | 499,672 | 32,674,779 | 2 | 2 |
| 22 | 121,419,260 | 93,795,220 | 788,726 | 93,006,494 | 2 | 0 |
| 23 | 353,045,291 | 265,565,628 | 845,130 | 264,720,498 | 1 | 2 |
| Total | 516,300,289 | 392,535,299 | 2,133,528 | 390,401,771 | 5 | 4 |

A chain uses closed congruent copies, reflections allowed, disjoint interiors, any contact including a point, each new member meeting the previous union and that whole union becoming interior. Hc requires every prefix to be a disk. Hh permits a hole in the last. No minimum number of members is required. Actual tilings and the topology of the six prefixes are checked separately.

The three-corona results agree with all corresponding entries in [order 21](https://cs.uwaterloo.ca/~csk/heesch/iamond/21iamond_2up.txt), [order 22](https://cs.uwaterloo.ca/~csk/heesch/iamond/22iamond_2up.txt) and [order 23](https://cs.uwaterloo.ca/~csk/heesch/iamond/23iamond_2up.txt). This does not assert that all lower-height rows agree under continuous motions.

* Hc = Hh = 3 for 21-205, 21-231, 22-5, 22-11 and 23-571.
* Hc = 2, Hh = 3 for 21-215, 21-233, 23-333 and 23-469.

After the two inward-sector tests, 106,309,533 negative cases are checked by two additional geometric routes. There are 79 detailed referrals. Their [21](results/21.ledger.json), [22](results/22.ledger.json) and [23](results/23.ledger.json) ledgers have 31,833 K2 stars, 3,608 K3 states and 240 K4 states overall. Only 21-205, 21-231, 22-5 and 23-571 reach the K4 test with nonempty output. All four require and receive additional proof graphs. Local survival is insufficient. In particular 23-571 has seven K5 states and a strictly three-layer witness of sizes 1,5,11,25. All 220 K4 states are refuted by the complete proof graph.

23-669 required special handling. It has two shifted K2 stars among 16. The ordinary no-odd assumption for the proof graph is unavailable. All eight possible joint prefixes of the two K3 roots have empty whole-body halo cover lists. They are checked directly. The replay also rejects 395 corruptions of the detailed data and 79 malformed period examples, exercises positive shapes against both negative procedures and checks that exhaustion is distinguished from referral.

