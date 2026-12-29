# Two acute corners and a simultaneous rounding lemma

Private research supplement to the 20-15 audit • 29 December 2026

**Theorem in the specified class.** Among 15,172,690 free polyiamonds with simple boundary, exactly two 60° corners and span at most 29, 168,378 have explicit periodic plane tilings. The other 15,004,312 have **no fourth saturated contact layer**, even allowing arbitrary translations, rotations, reflections and holes. In particular there is no finite Heesch-5 nontiler in this class. No claim is made about larger spans, more tips, pinched or perforated prototiles, marked, scaled or differently defined tiles, or priority.

[The geometry proof](HALFGRID.md) defines contact and the strict and outer-hole conventions. It shows how to round all arbitrary neighbors of an entire fixed registered core **at once**, while preserving disjoint interiors and saturation of the core. It makes no assertion about preserving holes made by moving copies. [The enumeration proof](ENUMERATION.md) gives the span, shape encoding, completeness arguments, searches, certificate formats and exact counts.

This is a second route to the registration step for the original **20-15**. Its unit and half-unit searches have the same 3,998 complete first stars. Every contact in those half-grid stars is integral. This verifies that no offset, isolated point contact or flat junction evades that step. For the 21 assignments and 16 prefixes, the exact three-corona witnesses, and the separate one-or-zero-tip theorem, use the companion Heesch20 package. Both three-corona layer profiles 1,6,12,20 and 1,5,12,20 have valid examples. The supplementary replay here is standalone.

## Evidence

* The [identity](inputs/identity.json) and [43-record frame](inputs/frame.json) refer to the private pinned commit `6534c7e2506d287eee9c9215799da916c20fd80c`, experiment `yukon-branching-grammar`. The 20-triangle comparator corresponds to physical lines 15–16 of [Kaplan’s published file](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt). Its recorded Hc and Hh are both 3. The original branching seed is 10-103. These data are inert inputs. No borrowed programs run.
* The new class was chosen to allow each 300° gap four candidate tip alignments. [Original scope note](inputs/INTENT.md). Each enumeration uses the two smallest inclusive ranges of a,b,a+b at the scaled triangle centers (a,b). A case key begins with `T_` and encodes the complete oriented boundary. The convention is defined in the enumeration proof.
* The [table](results/high.tsv) names the 237 shapes requiring the strongest test. [The height data](results/third.jsonl.gz) give strict third witnesses for 42 shapes, a third with holes plus a strict exclusion for 41, and exclusions for the remaining 74 survivors of the third local test. Every other nontiler in the class also fails at three. Hc/Hh below three are left open except where forced by a last-hole witness. All 15 shapes matching the pinned frame have Hc = Hh = 3 in this calculation.
* The four shapes requiring a further [geometric obstruction](results/fourth.json) are 11-223, 13-103, 17-349 and 22-5. The two hardest pass a necessary depth-five test but are already blocked at four. Those periodic shapes that occur elsewhere have [exact residue covers](results/periods.jsonl.gz). No period or impossibility is inferred from a local fixed point. A periodic cover establishes a tiling. The topology of every unmodified distance ball in such a tiling is a separate question.
* Across this class and the companion's disjoint zero-or-one-tip class, the combined totals are 16,356,071 shapes, 185,534 verified tilers and 16,170,537 nontilers. Just one of the nontilers reaches four, 20-261 from the earlier class. Subject to the stated shape and corona conventions, a nontiler of finite Heesch number five inside this span would need **at least three** acute corners. The present package checks the two-tip contribution. The earlier contribution has its own complete replay.

## Offline replay

Use a fresh extraction, standard CPython 3.10 or later with assertions enabled, a POSIX shell, and for modes other than `seed` a C++17 compiler supporting unsigned 128-bit integers and the GCC or Clang count-bit builtins. No package installation, network, external solver or live repository is required. Use the command corresponding to the desired extent.

```sh
sh replay.sh seed
sh replay.sh high
sh replay.sh all
sh replay.sh both
```

Each mode includes the earlier ones.

| Mode | Verified work |
| --- | --- |
| `seed` | [Manifest](SHA256SUMS), half-grid proof for the seed, a genuine sliding-interface control, and the integer inequality checks |
| `high` | Also 25 deliberately corrupted records, positive and negative solver controls, all 237 high cases, all upper obstructions and third witnesses |
| `all` | Also complete first boundary generation, two-generation forced tips, all periods, 2,584,088 uncapped support exclusions and 12,457 angular replays |
| `both` | Also an independent traversal, filling and donor calculation, with byte comparison of both full lists |

Use `PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh both` to choose the tools explicitly on the original machine. Allow several minutes for `high`, about 12 minutes for `all` and around half an hour for `both` on that machine. Allow 3 GB free disk space for `both`. Scratch files stay under the extracted directory and are removed on exit. The final line must be `PASS` followed by the mode. Any exception, compiler failure, interrupted run, mismatch or timeout means the relevant verification is incomplete.

For manual inspection, one JSON-lines entry is [key,record]. Use the exact key from the table. This example prints the 17-349 strict certificate in doubled vertex coordinates.

```sh
python3 -B - <<'PY'
import gzip, json
with gzip.open('results/third.jsonl.gz','rt') as f:
    row = next(v for k,v in map(json.loads,f) if k == 'T_131313314330313133')
print(json.dumps(row['strict'],indent=2))
PY
```

The proofs use only the supplied inputs and rederived finite sets. Discovery sometimes used limited runs to select a check or a branch order. Any unresolved branches were re-examined. No exploration cutoff is accepted as a contradiction. The verification of the 237 cases recomputes the half-grid stars, all necessary sets and branch coverage. It does not rely on the discovery order. The [controls](checks/controls.py) deliberately invalidate periods, poses, flags, star digests, mandatory contacts, layer disks, branch coverage, and obstruction demands.
