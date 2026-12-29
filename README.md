# Computational Tiling Research

**Release 0.1.0 | 29 December 2026**

An independent, AI-assisted research notebook for exact computational geometry, tiling and Heesch numbers. We publish reproducible witnesses, scope-limited exclusions and methods that can be checked independently. This is not a claim to have solved the general Heesch problem, a new record, or established priority.

## What is in this release?

| Result | Scope |
|---|---|
| [Order20](experiments/Order20/README.md) | Complete computer-assisted classification through 20 triangular cells, arbitrary Euclidean congruences, including reflection. Every shape is a verified periodic tiler with six strict layers or fails the five-layer saturation condition. |
| [TwoTips](experiments/TwoTips/README.md) | Complete classification of 15,172,690 simple free polyiamonds with exactly two 60° corners and inclusive centroid span sum ≤29. Of these 168,378 have explicit periods and 15,004,312 cannot reach four saturated layers. |
| [DepthTwo](experiments/DepthTwo/README.md) and [GapCases](experiments/GapCases/README.md) | Six independently checked strict-corona gains in 985 catalogue cases when arbitrary real translations are permitted. The other 979 keep grid heights (1,2). All 985 fail the third-layer test. |
| [Inspect20](experiments/Inspect20/README.md) | An exact standalone browser inspector for the fourth-corona obstruction of the known 20-15 comparator. [Open the HTML locally](experiments/Inspect20/inspect.html). |

These are separate experiments with overlapping domains. Do **not** add their shape counts.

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

### Catalogue-dependent gap cases

The original packets included whole public catalogue text files from Craig Kaplan; these files are **not redistributed here**. The authored checkers, derived certificates, original manifests and exact source row references are included. Restore pinned data via the public original with `python3 -B fetch_catalogue.py` or supply unchanged catalogue files with `python3 -B fetch_catalogue.py --local /path/to/catalogue`. The helper refuses mismatched hashes. Then:

```sh
(cd experiments/GapCases && sh replay.sh all)
(cd experiments/DepthTwo && sh replay.sh all)
```

The checks are offline after the source files have been restored. Until then, their original full manifests intentionally report the missing inputs. No source document is fetched while testing the other three packets.

## Definitions, provenance, attribution

Closed tiles are congruent copies with disjoint interiors, arbitrary Euclidean isometries including reflections, and contact even at a point. Full-boundary saturation makes the whole preceding union interior after adding the next layer. Strict Hc requires disk prefixes; Hh permits holes only in the last layer. Off-grid rounding can change topology, so the positive strict witnesses are checked separately; distinct conventions must not be conflated. The proof of necessity of the geometric reductions is written mathematics checked by finite programs, not a Lean proof.

Sources: [Craig Kaplan's unmarked Heesch paper](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf) and [catalogue](https://cs.uwaterloo.ca/~csk/heesch/); [Joseph Myers's tiling counts](https://www.polyomino.org.uk/mathematics/polyform-tiling/#polyiamonds); OEIS [A000577](https://oeis.org/A000577), [A070764](https://oeis.org/A070764), [A070765](https://oeis.org/A070765), [A071334](https://oeis.org/A071334). Related public discussions: [Yukon #166](https://github.com/Layr-Labs/heesch/discussions/166) and [#167](https://github.com/Layr-Labs/heesch/discussions/167). The source IDs following a hyphen in the internal packets refer to physical one-based coordinate lines, not record indices.

Some original packet readmes say "private" or refer to earlier private commit IDs. These are provenance records of their creation, not dependencies of the offline replay; this release has fresh history and deliberately does not expose the earlier research archive. Full proof texts, programs and data are preserved byte-for-byte except that external raw catalogue copies are omitted as described above. Original contributors and catalogue authors are credited, not represented as endorsing the conclusions.

## Open questions

- A compact unmarked finite Heesch-5 candidate within the Yukon bounds remains unresolved.
- Historical priority and independent external mathematical review remain open.
- Larger hexapillar constructions, additional continuous-deformation studies and the nonomino packing project remain in the private research notebook and are excluded from this first release.

Research directed by Spiros Raptis with AI-assisted computation, verification and exposition. Feedback on a specific proof step or independently replayed example is welcome. Original software is licensed under MIT; original documentation and authored certificates under CC BY 4.0. Third-party materials are excluded from these grants. See [licensing and attribution](LICENSING.md).
