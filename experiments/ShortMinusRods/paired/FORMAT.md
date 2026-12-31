# How to inspect a paired/1 trace

Use the two **full** files for the exclusions. The format carries the data used in each inference. The verifier makes no choice of branch, menu representative, deletion order or stopping condition on behalf of the producer. A label or count alone cannot close a node.

## File and coordinates

Each global file is a gzip stream containing one JSON array.

```text
["paired/1", n, K, mode, poses, options, menus, cases]
```

Indices start at zero. Lists in the three tables are interned for space. Scalar data are integers or strings. The verifier checks references, uniqueness, exact pose membership in options, distinct poses within a bundle, internal disjointness, duplicate alternatives and unused entries. Physical equality means the whole affine pose is the same. The twelve transformed bodies have different normalized face sets.

* A pose is `[r,s,u,v]`. Its linear columns are the paper’s unit rays Dᵣ and Dᵣ₊ₛ with r in 0…5 and s equal to ±1. The translation is (u,v). The verifier independently generates the matrices from a rotation and reflection. A face written as `[x,y]` in an event is the **sum of the three vertices**. Both coordinates must have the same residue 1 or 2 modulo 3. Their floor quotients give the lower corner of the axial unit rhombus. Residue 1 selects the lower triangle, 2 the upper.
* An option lists one, two or four pose IDs. A menu lists distinct option IDs. These are unordered sets except that splits explicitly give their option order.
* A case is `[side,f,initial_pose_ids,events]`. The side is `first` or `last`, f is zero-based. Independently checked paired-owner sets at four faces give 2n offsets on each side. In mode `close` the checker insists on every case exactly once for the specified n at K = 6. In mode `path` it tests one identified witness at its own K.
* The local traces use a different format. The standalone description is in [local/README.md](local/README.md). Their ordering hashes do not justify erasing a single candidate.

## Events

The stack starts with the six reconstructed poses. An event consumes the next state. Its common prefix is `[path, size, distances, operation, ...]`. The path is a string of child digits, initially empty. Size is the number of distinct installed rods. Distances are digits for the installed poses in lexicographic order of their four encoded coordinates, independent of the ID order. They must match a fresh breadth-first traversal of the closed-contact graph. A collision ends a state before this traversal and uses an empty distance string.

* `mate` has one remaining field, the complete list of `[d,source_id,mate_id]` triples for missing mates of installed rods at d < K. This batch takes precedence. Demands are evaluated after remeasuring the enlarged state.
* `overlap` has four remaining fields `p,q,x,y`. The two IDs must denote different installed poses sharing the indicated triangle. No arbitrary installation step is available.
* All other operations have three remaining fields `refs, batches, result`. The first is the list of distinct unsatisfied menus **before** support deletion. A row entry is `[menu_id,d,seed_id]` with d the maximum of the two inner distances. A face entry is `[menu_id,d,seed_id,x,y]` at the actual distance of its requester. The witness for a repeated menu can be any valid occurrence. The checker reconstructs every required row and every vacant face incidence. The menu at each cited occurrence must match exactly, and the set of all reconstructed distinct menus must equal the supplied set. Thus one cannot hide a missing row by presenting only valid faces.

The owner of a vacant face is drawn from all independently retained relative contacts whose transformed body contains it. At d = K−1 include just that owner. At d = K−2 include the owner and its mate. At smaller distances include both and either adjacent row. A pair already installed needs a row only if both members have distance less than K. A fully present row discharges the demand. A placed pose can be reused. A distinct pose sharing even one body triangle with an installed pose cannot be included. No branch condition enforces disk topology.

Each support batch is `[support_ref_index, option_ids_to_delete]`. The index is local to the current event’s refs. Every listed option must be live, and **every** still-live choice in that nonempty support menu must collide with it on distinct physical copies. Only after checking a batch is it applied to all occurrences. The implication follows by induction on the batches because an extension realizes compatible choices in every menu. A different index of conflicting option pairs is built from face incidence to check the fixed point when a nonempty reduced state is used.

| Operation | Required result and continuation |
|---|---|
| `empty` | Index of an actually empty original demand. No batches. Stop. |
| `unit` | Exact new poses forced by all singleton menus. No batches. Install and check again. |
| `unsupported` | Index of an actually empty demand after verified deletions. Stop. |
| `common` | Union over reduced menus of the intersections of their alternatives, less installed poses. Require the exact nonempty set. Install and check again. |
| `split` | `[ref_index,ordered_option_ids,child_indices]`. No common force remains. Require every remaining alternative exactly once. In negative mode require all their children in the given order, each strictly larger. Visit depth first. |
| `target` | Empty result list, no demands or batches, and the exact complete control witness. Only legal in positive mode. |

A split in control mode lists all alternatives and follows only the ones contained in the witness. The witness must contain a live choice for every required menu, and deletions cannot remove any realized option. **No control path can refute an instance.** A disconnected set, bad label, pending child, extra event, exhaustion of input or unrecognized operation fails the check. Output per-case columns are side, f, passes, splits, immediate empties, exhausted menus, overlaps and targets.

## Read an example

```sh
python3 -I -OB explain.py
```

This follows only the checked prefix of n5, first, f = 3, path 0001. It prints the selected children and all six whole-body conflicts responsible for the empty menu. Use `python3 -I -OB verify.py` for exhaustive checking. The negative verifier never imports a producer or reads any catalogue, old tree, control or stored result.
