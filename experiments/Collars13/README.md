# Three coronas in the full 20-15 direction family

Private offline research • December 2026

**Among all simple polygons with the thirteen ordered directions of 20-15, the only nontiler admitting three coronas is 20-15 itself up to similarity.** This includes arbitrary positive real lengths, unlimited aspect ratios and arbitrary Euclidean congruence. The upper proof allows holes everywhere. Every other polygon in this family either fails by depth three or has an explicit doubly periodic tiling and six strict coronas.

This is a scoped negative result for the Heesch-5 search. Even changing all thirteen lengths simultaneously cannot succeed if the side directions and their order are kept. There is no claim for other angle words, or that all tilings are periodic. The proof is computer-assisted, privately checked and unrefereed.

[Full proof and conventions](PROOF.md) · [Short geometric lemma](LOCAL.md) · [Table of all 33 tiling spaces](results/table.tsv) · [Exact period and disk constructions](results/models.json)

## The shape

Use the equilateral basis (1,0), (1/2,√3/2). Number the six unit directions 0 to 5 as (1,0), (0,1), (−1,1), (−1,0), (0,−1), (1,−1). Start the boundary at the origin.

    side          A B C D E F G H I J K L M
    direction     5 0 5 0 1 3 2 1 2 3 4 3 4
    original      1 1 1 2 1 1 1 1 1 1 1 1 1

Translating by (−2,1) gives the [identified tile](results/identity.json) from the private method-first-math revision `6534c7e2506d287eee9c9215799da916c20fd80c`, experiment `yukon-branching-grammar`. The branching seed there is 10-103. The distinct 20-15 is Kaplan's [20iamond_2up.txt](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt) at physical lines 15–16, the eighth record, with Hc = Hh = 3. The embedded [original proof](RealLengths/PROOF.md) verifies its two different three-corona patches and the 21-assignment, 16-prefix obstruction to a fourth.

## How to apply the result

Require a positive closed simple boundary in the stated directions. Use [the table](results/table.tsv) as a union of tests. Each group of letters in the second column requires equality within that group. Distinct groups are allowed to coincide. A dash imposes nothing further. Three letters XYZ in the next column mean X = Y + Z. A list of thirteen values requires proportionality to those values. Thus the first row requires A = C, E = M, G = I and J = F + L. All witnesses include equality cases, including the six rows with sign-dependent constructions.

* If a row holds, the polygon admits a periodic tiling and strict disks through six.
* Otherwise, if proportional to the original, Hc = Hh = 3.
* In every other case Hc and Hh are at most 2. Their exact smaller values are not generally determined here.

The [proof](PROOF.md) follows the two owners of each segment to its other end, keeping the original guarantees about which copies are surrounded. At an internal straight-edge junction, two forced whole sides can give an exact length sum. This propagates finite information through point contacts and flat junctions without assuming an aligned lattice. The final implication uses actual geometric exclusions and tilings. A stable list of possible contacts would be insufficient.

## Offline verification

After extracting the ZIP, use a POSIX shell, CPython 3.10+ with assertions, and Clang or GCC supporting C++17, `__uint128_t`, bit-count builtins and `-ftrapv`. No external solver, library, repository or network is needed.

```sh
sh replay.sh all
```

On the research machine the corresponding invocation is `PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh all`. Expect several minutes. Temporary files are confined to a fresh directory under the extraction and removed by the script. A full successful run ends with `PASS Collars13 all`. A timeout, interruption, failed comparison or missing tool means incomplete verification.

* `examples` checks all tiling spaces, example residues, all disk layers, 75 rejection tests and the original seed. This is useful for quick inspection.
* `audit` adds both arithmetic checks on all [proof trees](results/proofs.json) and both placement programs on all [remaining parameter cells](results/geometry.tsv). It assumes the [residual list](results/residual.txt) is exhaustive.
* `first` adds the full first partition sweep, establishing exhaustiveness.
* `all` also regenerates junctions backwards and repeats the full partition proof by an independent enumeration. [Stage counts](results/partitions.tsv) and every residual record must agree.

The [manifest](SHA256SUMS) covers the program and its inputs. The independent enumerations share the mathematical implications, input records, witnesses and proposed cuts. The second one checks the same implied facts by a separate derivation. The positive general gluing proof is common to both. The embedded RealLengths directory contains an optional wider replay of the earlier one-parameter work. Only its seed verification is required here.

## Rational queries

After verification, the following examples inspect the original, a periodic isolated ratio and another nontiler, respectively.

```sh
python3 -B checks/query.py 1 1 1 2 1 1 1 1 1 1 1 1 1
python3 -B checks/query.py 4 4 2 4 3 2 4 2 4 2 3 2 4
python3 -B checks/query.py 4 7 4 13 10 2 1 12 1 15 6 9 10
```

The evaluator accepts rational inputs including fractions. It outputs all matching subspaces, and for a tiler it expands a model into periods and layer maps. A map [a,b,c,d,u,v] means (x,y) ↦ (ax+by+u,cx+dy+v) in the specified basis. Translations are exact strings. For a nontiler it outputs one failed equation from each of the 33 spaces and the finite upper bound implied by the proof. The evaluator itself does not establish that the list of spaces is complete. The mathematical proof applies to arbitrary real lengths.

## What remains open

This result is restricted to simple unmarked polygons with this ordered direction list. It does not give a Heesch-5 example. A new search in this neighborhood needs to change the turns, alter the angles or leave this geometry in some other way. The new finite local argument uses no assumption about asymptotic mark frequencies or global extension.
