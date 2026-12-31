# Computational Tiling Research

**Release v0.4.0 | 31 December 2026**

An independent, AI-assisted research notebook for exact computational geometry, tiling and Heesch numbers. We publish reproducible witnesses, scope-limited exclusions and methods that can be checked independently. This is not a claim to have solved the general Heesch problem, a new record, or established priority.

## What is new in v0.4.0?

[ShortMinusRods](experiments/ShortMinusRods/README.md) provides a reproducible computer-assisted argument for exact Heesch five for the known minus rods of 69, 93 and 117 triangular cells. Strict five-corona witnesses are checked separately from complete primitive-grid exclusion certificates for six, including holes and pinches. The arbitrary-isometry upper bound depends on the included informal registration and saturation argument; the finite certificates are independently replayable, not formally verified or externally peer reviewed.

| Rod | Unit triangles | Strict five witnesses (copies) | No-six certificate |
|---|---:|---|---|
| T₃⁻ | 69 | 91, 92, 98 | 710 nodes |
| T₄⁻ | 93 | 115, 110 | 7,916 nodes |
| T₅⁻ | 117 | 122 | 372,337 nodes |

The weaker upper-bound convention used here allows holes in any prefix, but still requires full preceding-layer interior containment and all-point contact. It is not the earlier Hh convention limited to outermost holes. Known geometry and relevant prior claims are credited in the [source ledger](experiments/ShortMinusRods/SOURCES.md). No novelty, priority, record or minimality is claimed. These rods exceed the compact challenge's span limit; the frozen compact evaluator remains NO-GO. Earlier census and marked-footprint counts are unchanged.

[Download the standalone packet](https://github.com/spirosrap/computational-tiling-research/releases/download/v0.4.0/ShortMinusRods-v0.4.0.zip) (SHA-256 `01340b883080382c77411e01dbd9083847cd5c2b82d14601633d695779c173ff`). Replay from its extracted directory with Python 3.9+:

```sh
python3 -I -B replay.py
```

See the [mathematical proof](experiments/ShortMinusRods/PROOF.md), [review checklist](experiments/ShortMinusRods/REVIEW.md) and [full clean-extraction replay receipt](receipts/ShortMinusRods-v0.4.0-replay.log).

## What was in v0.3.0?

[MarkedFootprints](experiments/MarkedFootprints/README.md) classifies all **4,842,595 canonical ternary boundary-marking words** on five fixed refined triangular-grid footprints: 4,831,617 necessary no-five exclusions, 10,976 explicit periodic tilings, and two checked strict six-corona witnesses. No unresolved word remains in this finite marked domain. These are not additional unmarked shape counts.

The new model admits D6 orientations and integer fine-grid translations, including mixed coarse-registration cosets; shared fine edges require complementary signs and point contacts are unmarked. Strict coronas use the all-point contact graph with disk prefixes. Periodic tiling certificates do not imply strict graph-ball regularity. The finite Heesch-5 positive control is still missing; the larger-search evaluator gate remains NO-GO. No general Heesch-5 claim, priority or external peer review.

[Download the verification packet](https://github.com/spirosrap/computational-tiling-research/releases/download/v0.3.0/MarkedFootprints-v0.3.0.tar.gz) (SHA-256 `97753914e8dd81b96f9929f6217fa4a75182887e83b830084e4005bd93e98104`). All 17 curated components passed fresh computational replay. See its reviewer guide for the proof scope and exact replay commands.

## What was in v0.2.0?

The five packets published in v0.1.0 are retained unchanged.

| Result | Scope |
|---|---|
| [Order20](experiments/Order20/README.md) | Complete computer-assisted classification through 20 triangular cells, arbitrary Euclidean congruences, including reflection. Every shape is a verified periodic tiler with six strict layers or fails the five-layer saturation condition. |
| [TwoTips](experiments/TwoTips/README.md) | Complete classification of 15,172,690 simple free polyiamonds with exactly two 60° corners and inclusive centroid span sum ≤29. Of these 168,378 have explicit periods and 15,004,312 cannot reach four saturated layers. |
| [DepthTwo](experiments/DepthTwo/README.md) and [GapCases](experiments/GapCases/README.md) | Six independently checked strict-corona gains in 985 catalogue cases when arbitrary real translations are permitted. The other 979 keep grid heights (1,2). All 985 fail the third-layer test. |
| [Inspect20](experiments/Inspect20/README.md) | An exact standalone browser inspector for the fourth-corona obstruction of the known 20-15 comparator. [Open the HTML locally](experiments/Inspect20/inspect.html). |
| [Reach23](experiments/Reach23/README.md) | Orders 21–23: 392,535,299 simple free polyiamonds, 2,133,528 periodic with six strict coronas and 390,401,771 excluded from a fourth saturated layer. |
| [Reach24](experiments/Reach24/README.md) | Order 24: 753,060,469 simple free polyiamonds, 4,998,370 periodic with six strict coronas and 748,062,099 excluded from a fourth saturated layer. |
| [Second23](experiments/Second23/README.md) and [Second24](experiments/Second24/README.md) | Complete two-layer threshold classification of the remaining simple nontilers through 24 reported in production checks. Eight additional exact off-grid final-hole witnesses in orders ≤23, no additional Hh ≥ 2 nontilers at order 24 outside the threshold comparison list. These are distinct from the six strict improvements in v0.1.0. |
| [Collars13](experiments/Collars13/README.md) | All simple polygons with the ordered 13 directions of 20-15 and arbitrary positive real edge lengths: only the original similarity class is a nontiler admitting depth three. Other members fail depth three or have explicit periodic tilings and strict six. |
| [Collars11](experiments/Collars11/README.md), including [Pockets11](experiments/Collars11/Pockets11/README.md) | Entire ordered 11-direction family of 20-261 at depth three: 23 linear tiling subspaces, the original strict-four similarity class, and the two-parameter family with (Hc,Hh)=(2,3). No finite Heesch-5 in these ordered-direction families. |

These are separate experiments with overlapping domains. Do **not** add their shape counts. Only the disjoint order census classes may be summed.

### Updated census accounting (orders 1–24)

| Orders | Simple free shapes | Verified periodic tilers and strict six | Reported finite exclusions |
|---|---:|---:|---:|
| 1–20 (previous release) | 18,237,564 | 665,401 | 17,572,163 |
| 21–23 | 392,535,299 | 2,133,528 | 390,401,771 |
| 24 | 753,060,469 | 4,998,370 | 748,062,099 |
| **Total** | **1,163,833,332** | **7,797,299** | **1,156,036,033** |

These are reported exhaustive production calculations for simple, free, edge-connected polyiamonds with arbitrary congruences (including reflections) and the full-boundary conventions below. The 403,035,607 perforated shapes counted alongside are **not** included in the combined Heesch claim. The two off-grid threshold studies overlap the primary census and cannot be counted as another population. The two older maximal nontilers remain distinct: strict Hc=4 for 20-261 and outer Hh=4 for 10-103. Other simple nontilers through order 24 fail a fifth saturated layer; those in orders 21–24 already fail a fourth.

The exact four higher-order simple, periodic and non-tiling counts agree with [Myers's census](https://www.polyomino.org.uk/mathematics/polyform-tiling/#polyiamonds), a count check only. Prior production computations include two complete shape traversals, exact stream comparisons, positive certificates and negative tests. Fresh-extraction receipts for Reach23/24 are **positive mode** (all detailed referrals and periods), not a complete independent census regeneration. Second23/24 receipts are **independent mode** (all detailed outside first-ring assignments checked by two implementations), not all-mode population reruns. The two Collars receipts are full replays from clean extraction, not external peer review. See [receipt scope](receipts/release-0.2-originals.tsv); raw original archives remain private and their checksums are pinned there.

The full aggregate ledger is [COUNTS.tsv](COUNTS.tsv), regenerated by the [join checker](join_counts.py) after catalogue restoration. This reconciles the distinct height categories and validates the eight additional witnesses and six strict gains against the constituent ledgers; it does not rerun the geometric proofs.

### Replaying new packets

First restore the deliberately omitted source catalogue files using the helper below, or your own matching local copies. Use a writable clean extraction and Python 3.10+ with assertions and a little-endian 64-bit system, C++17 and 128-bit integer support.

```sh
export PYTHON=/opt/homebrew/bin/python3  # replace with a local Python 3.10+ path
export CXX=c++
"$PYTHON" -B fetch_catalogue.py --local /path/to/catalogue
"$PYTHON" -B join_counts.py | cmp COUNTS.tsv -
"$PYTHON" -B join_counts.py --controls
(cd experiments/Reach23 && sh replay.sh cases)
(cd experiments/Reach24 && sh replay.sh cases)
(cd experiments/Second24 && sh replay.sh cases)
(cd experiments/Collars13 && sh replay.sh examples)
(cd experiments/Collars11 && sh replay.sh)
```

Use `positive` for Reach23/24 to check every positive period and strict-six prefix; `independent` for Second23/24 to check both first-ring enumerations; `all` for all four census kits to regenerate full populations and negative proofs. Read each GUIDE before long runs; full Reach24 requires at least 30 GiB free, Second24 at least 25 GiB, and all four full runs may take days. Run sequentially, not concurrently. Collars13's `all` mode independently regenerates the complete partition; `examples` checks only witnesses and controls. Collars11 includes Pockets11. A partial run, failed assertion or time cap is not an exclusion.


### Order20 accounting

| Class | Count |
|---|---:|
| Free edge-connected polyiamonds, orders 1–20 | 22,115,933 |
| Holed prototiles (excluded separately under full-boundary saturation) | 3,878,369 |
| Simple disks | 18,237,564 |
| Periodic tilers with strict six-layer witnesses | 665,401 |
| Simple non-tilers, finite exclusions | 17,572,163 |
| Independent whole-copy geometric rechecks of angular negatives (subset) | 8,516,223 |

The totals agree with the published counts; their agreement alone proves no geometry. See the full [enumeration proof](experiments/Order20/ENUMERATION.md), [geometric proof](experiments/Order20/PROOF.md) and [table](experiments/Order20/results/table.tsv). The exact original full replay ended in `PASS all`. Neither the census counts nor historical priority are claimed as new.

### Try a quick replay

Use Python 3.10+ with assertions enabled, C++17 with unsigned 128-bit integers and POSIX shell. For the inspector tests use Node.js. No package installation is required when these tools are already available. On the original Mac, the system Python is 3.9, so select a newer interpreter explicitly (e.g. `export PYTHON=/opt/homebrew/bin/python3`, and run Python commands with that interpreter). On other machines use your own Python 3.10+ path.

```sh
(cd experiments/Inspect20 && "${PYTHON:-python3}" -B manifest.py && "${PYTHON:-python3}" -B build.py --check && node test.cjs)
(cd experiments/TwoTips && sh replay.sh seed)
(cd experiments/Order20 && sh replay.sh cases)
```

The full `sh replay.sh all` in Order20 can take over an hour. TwoTips supports `sh replay.sh both` and took about 24 and 27 minutes in two earlier clean replays on the original machine. The preserved logs are observations from those runs, not formal proof-assistant certificates. A different computer may take longer. No timeout or partial attempt counts as an exclusion.

### Catalogue-dependent packets

The DepthTwo, GapCases, Reach23/24 and Second23/24 original packets included whole public catalogue text files from Craig Kaplan; these files are **not redistributed here**. The authored checkers, derived certificates, original manifests and exact source row references are included. Restore pinned data via the public original with `python3 -B fetch_catalogue.py` or supply unchanged catalogue files with `python3 -B fetch_catalogue.py --local /path/to/catalogue`. The helper refuses mismatched hashes. Then:

```sh
(cd experiments/GapCases && sh replay.sh all)
(cd experiments/DepthTwo && sh replay.sh all)
```

The checks are offline after the source files have been restored. Until then, their original full manifests intentionally report the missing inputs. No catalogue document is needed for Order20, TwoTips, Inspect20 or the two Collars packets. The original manifests remain byte-identical, so intentionally absent inputs must be restored before replay. The source omission ledger is [here](receipts/catalogue-omissions-0.2.tsv). Authored geometric proof objects with cited source row labels and coordinates are retained; no license grant is made over third-party materials.

## Definitions, provenance, attribution

Closed tiles are congruent copies with disjoint interiors, arbitrary Euclidean isometries including reflections, and contact even at a point. Full-boundary saturation makes the whole preceding union interior after adding the next layer. Strict Hc requires disk prefixes; Hh permits holes only in the last layer. Off-grid rounding can change topology, so the positive strict witnesses are checked separately; distinct conventions must not be conflated. The proof of necessity of the geometric reductions is written mathematics checked by finite programs, not a Lean proof.

Sources: [Craig Kaplan's unmarked Heesch paper](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf) and [catalogue](https://cs.uwaterloo.ca/~csk/heesch/); [Joseph Myers's tiling counts](https://www.polyomino.org.uk/mathematics/polyform-tiling/#polyiamonds); OEIS [A000577](https://oeis.org/A000577), [A070764](https://oeis.org/A070764), [A070765](https://oeis.org/A070765), [A071334](https://oeis.org/A071334). Related public discussions: [Yukon #166](https://github.com/Layr-Labs/heesch/discussions/166) and [#167](https://github.com/Layr-Labs/heesch/discussions/167). The source IDs following a hyphen in the internal packets refer to physical one-based coordinate lines, not record indices.

Some original packet readmes say "private" or refer to earlier private commit IDs. These are provenance records of their creation, not dependencies of the offline replay; this release has fresh history and deliberately does not expose the earlier research archive. Full proof texts, programs and data are preserved byte-for-byte except that external raw catalogue copies are omitted as described above. Four new replay logs have their local temporary work-directory line replaced; the original log hashes and candidate log hashes are both pinned in the receipt ledger. Original contributors and catalogue authors are credited, not represented as endorsing the conclusions.

## Open questions

- A compact unmarked finite Heesch-5 candidate within the Yukon bounds remains unresolved.
- Historical priority and independent external mathematical review remain open.
- Larger hexapillar constructions, other exploratory deformation studies, raw census streams and the nonomino packing project are not included in these published packets.

Research directed by Spiros Raptis with AI-assisted computation, verification and exposition. Feedback on a specific proof step or independently replayed example is welcome. Original software is licensed under MIT; original documentation and authored certificates under CC BY 4.0. Third-party materials are excluded from these grants. See [licensing and attribution](LICENSING.md).
