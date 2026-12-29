# No finite Heesch 5 among the polyiamonds of orders 1 through 20

Private verification kit • 29 December 2026

**Every nonempty edge-connected polyiamond of at most 20 unit triangles either fails the five-layer saturation test or has an explicit periodic plane tiling and an explicit strict six-corona disk.** The upper bound allows arbitrary isometries, including reflection, arbitrary angles and real translations. This is a finite computer-assisted result. It covers all spans, all acute-corner counts and, separately, shapes with holes in the prototile. It does not cover every polygon or every order.

[Read the geometric argument](PROOF.md), the [simultaneous rounding lemma](HALFGRID.md) and the [enumeration proof](ENUMERATION.md). The [scope note](INTENT.md) fixes the target. The [complete table](results/table.tsv) includes per-order counts.

| Class | Orders 1–20 | Order 20 alone |
| --- | ---: | ---: |
| Free edge-connected shapes | 22,115,933 | 14,448,984 |
| With a bounded complementary region | 3,878,369 | 2,692,630 |
| Simple disks | 18,237,564 | 11,756,354 |
| Explicit periodic tilings with strict six-layer witnesses | 665,401 | 377,523 |
| Simple nontilers | 17,572,163 | 11,378,831 |
| Simple nontilers reaching strict three | 12 | 3 |
| Simple nontilers reaching three with outer holes allowed | 18 | 3 |
| Simple nontilers reaching strict four | 1 | 1 |
| Simple nontilers reaching four with outer holes allowed | 2 | 1 |

Use closed unmarked tiles with disjoint interiors, any nonempty contact and successive full interior containment of the old union. Every added tile meets the preceding union. Hc requires every prefix to be a disk. Hh allows holes in the final prefix only. The upper relaxation requires saturation of all copies at contact distance less than the tested depth. No inference of tiling is drawn from a local fixed point. A plane tiling gives the saturation condition at all finite radii. All strict positive claims check disks separately.

## The original branch and the comparator

The source is the private `spirosrap/method-first-math` experiment `experiments/yukon-branching-grammar` at `6534c7e2506d287eee9c9215799da916c20fd80c`. The [frame](inputs/frame.json) and [identity](inputs/identity.json) identify the comparator. The original branch was the ten-triangle **10-103**, with 477 specific mutations in a registered grammar. The order census here was generated independently of that list. The order and span results overlap and must not be added.

In Kaplan's two-line text files the ID after the dash is the **one-based physical coordinate line**. [20-15](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt) is record 8, with the heights on line 16. The two witnesses below are different strict disks. [10-103](https://cs.uwaterloo.ca/~csk/heesch/iamond/10iamond_0up.txt) is record 52. The [public data key](https://cs.uwaterloo.ca/~csk/heesch/) and [definition in §2.1](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf) give the comparison convention.

| Shape | Hc | Hh | Sizes of the saved witness, including layer zero |
| --- | ---: | ---: | --- |
| 20-15 | 3 | 3 | 1, 6, 12, 20 and 1, 5, 12, 20 |
| 10-103 | 3 | 4 | 1, 6, 13, 21, 30 with six single-triangle holes and one double in the fourth |
| 20-261 | 4 | 4 | 1, 5, 12, 19, 27 |

The 18 high cases match the [published coordinate records](results/catalog.json) exactly up to free congruence. This kit does not attempt to distinguish all remaining lower heights. The internal `P_` keys are canonical turn words. They are different from the physical line labels and from the original atlas IDs. [All 19 high witnesses](results/public-witnesses.jsonl) have already been converted to the public frames. A map `[a,b,c,d,u,v]` acts on the axial vertices by (ax+by+u,cx+dy+v). The 19 public records use **unit** coordinates. Internal half-grid records use **doubled** coordinates, explicitly specified in the proof.

The original 21 assignments and 16 prefixes for 20-15 have a separate proof in the Heesch20 kit. This standalone replay uses a different check. It verifies ten forbidden arrangements for 20-15 and confirms that every viable branch through the required depths meets an obstruction. For 10-103, 14 arrangements certify strict fourth failure and the independent fifth-level filter is empty. A hole appearing only after moving a tile cannot be used as an obstruction here.

## Offline replay

Extract to a writable directory. Use standard CPython 3.10 or later with assertions enabled, a POSIX shell and a little-endian Clang or GCC toolchain with C++17, 128-bit unsigned integers and bit-count builtins. The replay has no repository, network, package or external solver dependency. Allow several gigabytes of free space for the transient decision streams. Everything written by the script is confined to a new temporary tree under the extraction and that tree is removed on exit.

```sh
sh replay.sh cases
sh replay.sh core
sh replay.sh all
```

Choose one mode. Each includes the earlier modes. For example `PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh all` selects the tools on the original machine. The full run can take over an hour. Success ends in `PASS cases`, `PASS core` or `PASS all`. A mismatch, interruption or build error leaves the corresponding verification incomplete. Do not use optimized Python.

* **cases** checks the [manifest](SHA256SUMS), bad inputs, all 19 named witnesses, the 109 exceptional rows, their higher-level filters and the third- and fourth-layer trees. It does not enumerate all orders.
* **core** adds all 265,295,357 fixed forms, an independent simple-boundary traversal, comparison of all 18,237,564 keys and inward tests, angular depth-three exclusions, quotient proofs of every period and construction of the corresponding 665,401 strict six-layer balls. It regenerates the per-order table. The large streams have [enumeration](results/enumeration.sha256), [angular](results/angular.sha256) and [ball](results/balls.sha256) checksums.
* **all** adds a second complete depth-three exclusion on the 8,516,223 angular negatives, with rigid whole copies on the half mesh. It checks [the stream digest](results/grid.sha256) and compares every shape key and order against the first calculation.

For a single witness from the named set or a periodic key, use

```sh
python3 -B checks/witness.py 20-15
python3 -B checks/witness.py 20-15-alt
python3 -B checks/witness.py 10-103
python3 -B checks/witness.py 20-261
python3 -B checks/witness.py P_4212432323
```

The final example regenerates the six layers of a periodic octiamond. The complete [period ledger](results/periods.jsonl.gz) is gzip-compressed JSON Lines. Each line is one word with the two period generators in Hermite normal form and explicit tile representatives. [The special ledger](results/special.jsonl.gz), [its summary](results/special.json), [the remaining upper cuts](results/fourth.json) and [the initial special rows](results/high.txt) supply the finite exceptions. All necessary computations are included. [The replay](replay.sh) is the ordered recipe.

The optional comparison `python3 -B checks/data.py /path/to/local/catalog` verifies complete digests and all high records from existing local copies of `07iamond_0up.txt`, `09iamond_0up.txt` through `12iamond_0up.txt` and `13iamond_2up.txt` through `20iamond_2up.txt`. It does no download. Public values do not prove a geometric claim here.

## Error found and retained as a regression test

An early period finder could keep stale candidate rows between shapes. The independent whole-quotient checker rejected 205 proposed periods. I corrected the finder and recomputed the affected 850,680-case batch. Of those 205, 201 have valid replacement periods. Four have no replacement in the ledger and pass both independent *negative* proofs. The verifier reads the [original rejected proposals](results/invalid-controls.jsonl), rejects each, checks all replacements against the final ledger and reruns both exclusion algorithms on the four remaining shapes. [The controls](checks/controls.py) also exercise lost branches, misuse of holes, omitted or duplicated tiles, bad periods, incorrect labels and a known survivor presented as a negative.

The discovery process used bounded attempts. The proof uses explicit positive constructions and exhaustive rejections. The 3,500-node shortcut in the angular proof routes every nonrejection to a fresh uncapped search. A missing period, timeout, search failure, or single unextendible patch supplies no upper bound. The geometric claims are conditional on the arguments and the correct execution of the supplied finite calculations. No formal proof assistant, publication or priority claim is involved.
