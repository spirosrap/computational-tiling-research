# Optional corrected paired proof at n4/n5

This directory contains independent local and global event checkers, two corrected full closed traces, four positive paths, and adverse controls. The mathematical reduction is in [../PROOF.md](../PROOF.md), historical sources in [../SOURCES.md](../SOURCES.md), event format in [FORMAT.md](FORMAT.md). Source-instrumented producer and earlier weaker traces are not included.

```sh
python3 -I -OB verify.py
python3 -I -OB controls/verify.py
python3 -I -OB verify.py --paths
python3 -I -OB local/mutations.py
python3 -I mutations.py
```

The negative checker reads only full-n4/full-n5 and local/deletions.json. It reconstructs geometry and complete menus, checks all force/deletion/branch/contradiction events; no producer, earlier upper result, fixed witness or topology predicate. Both finite traces close at six: n4 16 starts,20 splits,496 steps,36 leaves (11 empty,24 unsupported,1 overlap); n5 20 starts,55 splits,1158 steps,75 leaves (41 empty,33 unsupported,1 overlap). The old representative-face shortcut in n5 delayed eight contradictions; full trace tests every actual vacant face before deduplication. 
Positive paths n4 weak99, n5 strict122, n6 strict171 and one-changed strict171; modified n6 final-layer rod120's hypothetical mate overlaps rod118 on90 triangles. Scope of controls in [controls/README.md](controls/README.md); local certificates in [local/README.md](local/README.md). Counts from replay, not evidence of general length results. Informal continuum and geometric dependencies remain outside the code. These optional traces do not discharge the original compact search gate.
