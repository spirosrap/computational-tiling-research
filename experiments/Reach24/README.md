# Simple polyiamonds of order 24

**No finite Heesch-5 example occurs among these 753,060,469 simple shapes.** There are 4,998,370 explicit periodic plane tilings with six strict disk layers and 748,062,099 nontilers with a hole-independent fourth-depth obstruction. These are computer-assisted results under arbitrary Euclidean isometries, including reflections. No claim is made for the 275,392,248 perforated prototiles counted alongside the simple ones.

[Geometric and enumeration proof](PROOF.md) · [Simultaneous offsets](HALFGRID.md) · [Verification guide](GUIDE.md) · [Full table](results/table.tsv) · [Detailed cases](results/cases.tsv) · [Audit ledger](results/24.ledger.json)

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh cases

Use `positive` to verify every period and strict six, or `all` for complete regeneration including both enumerations and the two early negative checks. The latter is a long calculation. See the guide before running it.

The tiles are closed, rigid and interior-disjoint. Every new tile touches the old union, even if only at a point. The entire old union must become interior after each addition. Hc requires disk prefixes. Hh allows holes only in the last layer. The fourth-depth upper test drops all hole conditions. It applies to a contact ball in a plane tiling. The positive tests certify both tilings and actual strict six-layer disks. They do not infer either conclusion from local survival.

| Stage | Number |
| --- | ---: |
| All free edge-connected shapes | 1,028,452,717 |
| Perforated, counted only | 275,392,248 |
| Simple, compared by exact keys | 753,060,469 |
| No possible donor at an inward sector | 231,334,952 |
| No simultaneous inward donors | 373,861,529 |
| Certified periodic and strict six | 4,998,370 |
| Two early upper checks exclude depth three | 142,865,270 |
| Detailed referrals | 348 |
| Detailed cases without three | 249 |
| Strict three among nontilers | 26 |
| Three with outer holes only | 73 |

Among the 348 detailed referrals, 2,804 necessary first stars survive K2 and 432 survive K3 on 267 shapes. No K4 state survives. The proof of this last step applies even when all four layers may have holes. A nonempty K3 still requires a separate third-layer decision. These records account for 249 failures of three in the detailed table. The check includes 2,098 deliberate rejections of corrupted records.

One referral already has empty K2. Another 80 have empty K3 after positive K2. Among 267 positive K3 cases, 168 require additional joint refutations and 99 have witnesses. No detailed K2 choice contains a shifted first member. This is a result of the computation. The tests still admit shifted neighbors and outer contacts. The largest K2 set occurs at 24-851 with 287 first rings and just two K3 choices.

The [case index](results/cases.tsv) gives the one-based JSON Lines record number inside `24.cases.gz`, canonical turn word, one-based coordinate-line label if present, local sizes, outcome at three, witness profile, unit frame map and proof type. A dash for K3 or K4 means the preceding list was already empty. All three-layer positives agree by full placement with the entries at that threshold in [Kaplan’s file](https://cs.uwaterloo.ca/~csk/heesch/iamond/24iamond_2up.txt). The [data key](https://cs.uwaterloo.ca/~csk/heesch/) explains the threshold. The source labels do not prove any upper bound and there is no extrapolation to lower printed heights. See the separate DepthTwo and Second24 proofs for two-corona comparisons.

The complete proof is finite but not formally verified in a proof assistant. Other orders mentioned as examples in the general proof are covered in Reach23. This folder is self-contained for order 24.
