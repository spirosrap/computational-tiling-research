# Three short minus rods: a reproducible Heesch-five verification

**v0.4.0 — Computational Tiling Research.** Research directed by Spiros Raptis with AI-assisted computation, checking and exposition.

This package studies the three previously introduced minus rods T₃⁻, T₄⁻ and T₅⁻ of Máté Benyovszky's Definition 3 (the family is due to whitelok). It supplies a computer-assisted argument that each has Heesch number five under arbitrary plane isometries, including reflections. The lower bounds are strict, disk-prefix coronas; the upper bounds exclude six even under the weaker full-enclosure convention allowing holes and pinches.

| Length | Unit triangles | Strict five witnesses (copies) | Primitive-grid upper certificate |
|---|---:|---|---|
| 3 | 69 | 91, 92, 98 | 710 nodes, 103 empty menus |
| 4 | 93 | 115, 110 | 7,916 nodes, 2,167 empty menus |
| 5 | 117 | 122 | 372,337 nodes, 79,418 empty menus |

These are conditional mathematical conclusions from the geometric reduction in [PROOF.md](PROOF.md) and the independently replayable finite checks. The continuum argument is informal, not formalized or externally peer reviewed. The polygons are known; **no novelty, priority, minimality, or record claim** is made. Related historical grid claims and witness sources are identified in [SOURCES.md](SOURCES.md). This is not an established solution to the separate compact Heesch-5 challenge: the frozen small marked-footprint evaluator and its NO-GO gate are unchanged.

A separate corrected structural proof for n4 and n5 uses pairing and row obligations. The new full trace closes 16/20 initial cases in 36/75 genuinely contradictory leaves. Neither this optional proof nor a fixed five witness is used to prune the primitive upper certificates.

## Replay

Extract the archive, then run from the directory containing this README:

```sh
python3 -I -B replay.py
```

Python 3.9+ and its standard library are sufficient. No dependency installation, network, external solver, source PDF or user-specific paths. The script checks the archive manifest and executes all finite checkers, positive controls and sampled mutations. The full replay can take several minutes; a timeout or nonzero result is **unresolved**, never a proof. To omit the lengthy mutation suites while retaining every principal negative proof, positive witness and paired control, use `python3 -I -B replay.py --core`. The core still runs the small built-in mutation checks in n3/n4.

- `verify_geometry.py`: exact Definition 3 and n4/n5 fractional-incidence relaxation, strict witnesses and weak/fractional controls.
- `n3/audit.py`: independent direct-geometry catalogue, relaxed registration, full supported-star trace, all three strict fives and sampled adverse controls.
- `n4/validators/all88_replay.py`: all 88 complete neighborhoods; exact, unfiltered full menu replay of the negative transcript.
- `n5/check.py`: distinct individual halo-face owner trace; complete primitive contacts, exact branch sets, true openings checked separately; `tests/mutate.py` supplies the adverse cases.
- `paired/`: independent event checker for corrected full n4/n5 structural traces, local geometry and omission checks, four positive paths, corrupted controls. See [paired/README.md](paired/README.md).

These finite certificates are compact evidence, not a formal proof-assistant development. They require mathematical justification of the finite models and the correspondence with real Euclidean packings; that argument and its limitations are stated explicitly in PROOF.md. A genuine six in the common grid must follow a surviving branch; no capped search or failed extension of one saved five serves as a certificate. The expected result and each input are bound by SHA-256.

Original code and authored documentation are released under MIT and CC BY 4.0 respectively; see [LICENSING.md](LICENSING.md). No third-party paper, raw Atlas chart, source-code attachment, copyrighted illustration or precompiled program is distributed. Numerical mathematical records derived from public sources are explicitly credited and excluded from claims of ownership.
