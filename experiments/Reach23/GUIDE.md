# Offline verification

Extract this archive in a writable directory. Use standard CPython 3.10+ with assertions and a C++17 compiler supporting 128-bit integers and GNU-style bit operations, on a little-endian 64-bit system with 64-bit file offsets. There is no network, repository, package installation or solver dependency. Defaults are `python3` and `c++`. On the machine used here, from the extracted folder, choose one command.

    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh cases
    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh positive
    PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh all

* **cases** checks hashes, all detailed exceptional proofs and witnesses, a sample of periods, enumeration and verifier log accounting, key decoding, negative controls and published comparison. It does not rerun the whole census.
* **positive** adds geometric verification of **every** periodic quotient and strict-six chain, using just the certificate streams. This omits exhaustive enumeration and the mass exclusions.
* **all** runs the exhaustive computation too. It regenerates the two independent shape streams, verifies their full equality including early exclusion categories, checks the periodic and referral subsequences in their actual places, requires all other candidates to be rejected and checks those rejections again independently.

Require the final PASS line for the requested orders and mode. The fast modes take from minutes to substantially longer for all positive cases. The complete run is a long CPU and disk job. For a conservative allowance provide several GB RAM, at least 20 GiB free for orders 21–23 together or 30 GiB for 24, and allow a day or more on slower hardware. Files live under a fresh `.verify.XXXXXXXX` directory inside the extraction. On success this temporary directory is removed unless `KEEP=1` is specified. On failure the work directory remains for inspection. There is no time-based proof rule. Surface a crash or failed assertion as an incomplete run.

## Records

[PROOF.md](PROOF.md) gives the full argument and array bounds. [HALFGRID.md](HALFGRID.md) handles simultaneous real offsets. [table.tsv](results/table.tsv) gives the numeric ledger. Order N uses the following files in `results`.

* `N.per` and `N.ext` are two subsequences of certified tiling records with the same format. `N.high` is the disjoint subsequence of raw keys for detailed review. `N.checked` has the corresponding decoded shape rows.
* `N.cases.gz` is JSON Lines, one [word key, record] per detailed case. `lift` records all surviving K2 body maps, the digest of the star list, odd star IDs and the full lists of higher IDs. `third` is a witness or a geometric tree. `no3` and `no4` are bottom-up proof graphs. `halo` requests an exhaustive disjoint-cover test on every remaining product, whose full indexing is in the ledger.
* `N.ledger.json` records [key, source tag or null, K counts, odd count, third-or-higher Hc/Hh result or null, layer sizes, back map or null, proof statistics]. The back map takes the canonical **unit** frame to the source frame. For a doubled witness multiply its translation by two when converting frames. In doubled coordinates each six-integer [a,b,c,d,u,v] placement acts on doubled points by (ax+by+u,cx+dy+v). The prototile is first scaled by two. The witness includes the central identity.
* `N.all` and `N.grid` end with the two independent verification summaries. `N.sample` contains the first 32 early angular negatives. `N.sha` fingerprints the full stream of these negatives, excluding the detailed cases. The large regenerable shape and negative streams are not needed in the ZIP. The complete replay checks byte hashes of the regenerated streams as well as the actual pairwise comparison.
* `d*.log` and `g*.log` are enumeration logs. `cmp*.log`, `equal*` and `streams*.sha` record each exact comparison and stream fingerprints. The growth enumeration batches 21 and 22 in one file. The boundary enumerator uses one file per order.

Physical one-based line tags use the coordinate line within [Kaplan's files](https://cs.uwaterloo.ca/~csk/heesch/). Each record takes two lines. These texts under `source` are used for comparison after geometric testing. The order is checked via face count, and the shape via the dihedral key and a full placement on the source triangles. No comparison is taken as a geometric upper bound or a certificate of completeness.

