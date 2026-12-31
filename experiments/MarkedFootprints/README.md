# MarkedFootprints — v0.3.0

[Download the complete reproducible packet](https://github.com/spirosrap/computational-tiling-research/releases/download/v0.3.0/MarkedFootprints-v0.3.0.tar.gz) from the [v0.3.0 release](https://github.com/spirosrap/computational-tiling-research/releases/tag/v0.3.0).

SHA-256: `97753914e8dd81b96f9929f6217fa4a75182887e83b830084e4005bd93e98104`

```sh
shasum -a 256 MarkedFootprints-v0.3.0.tar.gz
mkdir MarkedFootprints
tar -xzf MarkedFootprints-v0.3.0.tar.gz -C MarkedFootprints
cd MarkedFootprints
sh quick_replay.sh
python3.12 replay_components.py --logs /path/to/new-logs
```

The archive includes the original evidence, curated manifests, source checkers, and all 17 successful component replay receipts. The final asset was also freshly extracted and passed the quick structural and final-six replay. Original software is MIT; original documentation and authored certificate records are CC BY 4.0. Third-party materials retain their own licenses; see the archive's notices.


Released verification packet for Computational Tiling Research v0.3.0 (31 December 2026). Research directed by Spiros Raptis, with AI-assisted computation, verification and exposition.

## Scope-limited result
All 4,842,595 canonical ternary edge-marking words of the five fixed refined triangular footprints are classified into one of these evidence categories. No unresolved word remains in this finite domain.

| Footprint | Canonical markings | Necessary NO5 | Verified periodic | Strict six |
|---|---:|---:|---:|---:|
| tri1 (4 fine triangles) | 76 | 58 | 18 | 0 |
| tri3 (12) | 14,884 | 14,233 | 651 | 0 |
| branch4-1 (16) | 44,665 | 43,725 | 940 | 0 |
| branch5-1 (20) | 2,391,485 | 2,386,797 | 4,686 | 2 |
| 5-2 (20) | 2,391,485 | 2,386,804 | 4,681 | 0 |
| Total | 4,842,595 | 4,831,617 | 10,976 | 2 |

Every unit fine-grid boundary side has one sign in {-1,0,+1}. All D6 orientations and integer fine-lattice translations, including offsets from the coarse registration, are admitted. Signs transport unchanged under symmetry; shared edges must have opposite signs; interiors disjoint; point-only contacts are unmarked. Strict coronas use shortest distances in the all-closed-contact graph, with simple disk prefixes and previous vertices interior. Counts quotient genuine footprint stabilizers and global polarity inversion.

NO5 is an exhaustive necessary exclusion for this marked fine-grid definition. Periodic means exact full-plane matching periodic tiling, the frozen non-target category; not a statement that all periodic graph balls are strict disks. Strict six requires an independently verified witness for the all-point model. These are disjoint recorded categories, not claimed mutually exclusive mathematical properties. No claim of a finite H=5 positive control, unrestricted Euclidean or unmarked result, new Heesch record, priority, or peer review. The previously withheld larger-search sensitivity gate remains NO-GO.

The archive includes exact signed geometry and census data, necessary local-star and joint-support proofs, original finite CNFs and LRAT certificates, quotient tilings, strict witnesses and two independent geometric verifiers. It also includes the audit that identified old edge-only six witnesses as insufficient under the stricter point convention; all 101 of those older cases were independently covered by actual periodic certificates, without treating point-contact failure as negative evidence. Reviewer's guide: REVIEWER-GUIDE.md. Machine-readable final counts: FOOTPRINT-CENSUS-FINAL.json, TOTAL.json. 

## Verify
Requirements: Python 3.12+ with assertions enabled, POSIX shell, existing C/C++17 compiler. No network or solver service required by verification. First run sh quick_replay.sh (structural chain plus final six), then python3.12 replay_components.py --logs /path/to/new-logs (all 17 component replays, old finite census regeneration included). Replay builds the native checker from included licensed source in scratch. Per-component caps or failures are not proof. Compare the definitive version's asset hash and per-component manifests, not hashes of arbitrarily repacked archives.

## Publication curation
This release retains all CNF/LRAT and mathematical witness data unchanged. Private original archive hashes are recorded in RELEASE-COMPONENTS.json and original manifests retained within each component; a new curated manifest pins the actual redistributed contents. All prebuilt solver/checker binaries and their discovery-only symlinks, AppleDouble metadata and local home-path prefixes have been omitted or normalized. The one reference key manifest was rehashed solely for source-locator redaction, and its original retained. CURATION.json records every path-normalization or explicit executable omission with exact available old and new hashes. Solver discovery scripts are historical and require a separately acquired compatible CaDiCaL if one chooses to rerun discovery; it is not shipped or invoked by the replay workflow. See LICENSING.md and THIRD-PARTY-NOTICES.md. The original private final proof wrapper remains unchanged; the public archive is a separate derivative, not byte-identical to it.
