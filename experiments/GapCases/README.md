# Six changes from a strict grid collar to a real one

Private research evidence • 29 December 2026

**All six shapes have (Hc,Hh) = (1,2) on the unit grid and (2,2) under arbitrary plane congruences.** The last ring must be a disk in Hc and may have holes in Hh. The root and all earlier stages must be disks. See [the detailed proof](PROOF.md) for definitions, continuous translations, the exclusion of any third ring and what the data certify. No extension of this conclusion to untested shapes is implicit. In particular these are different records from 20-15, which has (3,3).

## Identity and minimum numbers

The links in column one point to the actual coordinate files on [Kaplan’s dataset page](https://cs.uwaterloo.ca/~csk/heesch/). A suffix is the physical coordinate line starting at 1. The following physical line reports `Hc = 1 Hh = 2` in every case. The file is already thresholded. Compare [the paper, §§2.1 and 4.2](https://cs.uwaterloo.ca/~csk/heesch/unmarked.pdf) for the geometric problem and the finite search assumptions. The restricted calculation agrees with these six labels. The difference in the arbitrary model arises from actual unregistered copies with flat contacts. This is a distinction between placement conventions. No priority claim is intended.

| File and line | K2 necessary first rings | First rings permitting strict two | Strict profile with minimum shifts | Minimum shifts | Registered witness with holes |
| --- | ---: | ---: | --- | ---: | --- |
| [15-93](https://cs.uwaterloo.ca/~csk/heesch/iamond/15iamond_2up.txt) | 2 | 1 | 1,6,12 | 1 | 1,6,14 |
| [17-125](https://cs.uwaterloo.ca/~csk/heesch/iamond/17iamond_2up.txt) | 1 | 1 | 1,8,14 | 1 | 1,8,14 |
| [20-205](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt) | 4 | 2 | 1,8,13 | 1 | 1,8,15 |
| [20-273](https://cs.uwaterloo.ca/~csk/heesch/iamond/20iamond_2up.txt) | 3 | 1 | 1,6,17 | 1 | 1,6,17 |
| [22-33](https://cs.uwaterloo.ca/~csk/heesch/iamond/22iamond_2up.txt) | 1 | 1 | 1,5,11 | 1 | 1,5,12 |
| [24-129](https://cs.uwaterloo.ca/~csk/heesch/iamond/24iamond_2up.txt) | 2 | 1 | 1,5,15 | 2 | 1,5,16 |

Fix the physical root in the published frame. Count first rings as sets of footprints without ordering and without quotienting by any remaining root symmetry. Minimum here refers to the number of copies with nonintegral translations, not a minimum over population sizes. The strict witnesses saved in the individual files for 20-205 and 22-33 are additional examples, with two shifts and profiles 1,8,15 and 1,5,12. The minimum witnesses are in [minimal.json](results/minimal.json).

## The forced contacts

* For 15-93 the shifted member must have the rounded pose [0,−1,1,1,−14,9]. Its contact with the old union spans (−7,4) to (−7,5) in **unit** axial coordinates. For 17-125 the pose is [1,1,0,−1,1,−8] with contact (0,−4) to (1,−4).
* For 20-205 one viable first ring forces one of four rounded poses meeting the old union at (−3,7) or (0,7). The other forces one of four at (6,−2) or (6,1). Every listed alternative has a witness.
* For 20-273 the point (−9,9) is obligatory with two alternatives. For 22-33 the point (−9,6) and the rounded pose are obligatory.
* For 24-129 the two points (8,4) and (−8,3) are **both** obligatory. Each has two possible poses in the required disjunction. The two axes are (−1,1) and (0,1). All four orientation combinations work with the same remaining bodies. Both translations can vary independently by less than half a unit in either direction along their respective axes. In each of those families both contacts with the old union consist only of the named points.

The last four cases force a point-only member even if extra members are allowed to touch the old patch. Each group is a requirement that at least one listed option be present. No bound is imposed on additional shifts in the necessity proof.

## Reading the records

In [source](source) each consecutive coordinate pair (u,v) means the triangle (floor(u/3),floor(v/3),u mod 3), using nonnegative remainders. Both remainders are equal and either 0 or 1. The upward triangle on (x,y) has the other vertices (x+1,y),(x,y+1). The downward triangle uses (x+1,y+1) in place of (x,y). On vertices [a,b,c,d,u,v] acts by (ax+by+u,cx+dy+v). In the registered fields all translations are unit coordinates. In doubled fields and [minimal.json](results/minimal.json) multiply the source vertices by two, apply the map, and divide both outputs by two. Contact marks there are also in half units.

For each tag in [results](results) the plain file holds the source hash, lines, decoded cells, positive witnesses and registered branch trees. The proof file contains the two lists of necessary neighborhoods, third-layer menus and cuts, and contact marks. The 2,204 registered rows have 5,409 trials, 3,218 area failures and 490 empty rows. The 278 conditional deductions in [doors.json](results/doors.json) independently localize the shifts. [The proof](PROOF.md) explains each rule and which inferences use strictness. A separate check uses projection intervals and exposed edges in place of a triangle halo for the witnesses.

## Offline replay

Run in the extracted directory. CPython 3.10+ with assertions enabled and the standard library suffices for the proof.

```sh
sh replay.sh
PYTHON=/opt/homebrew/bin/python3 CXX=c++ sh replay.sh all
```

The second command additionally verifies K2 by vertex alignment using a C++17 compiler with unsigned 128-bit and bit-count builtins. Each mode checks the SHA-256 manifest and source rows, regenerates the exact searches, checks the hole and disk witnesses, verifies the minimum-shift records and rejects 78 corrupted examples. Success ends with `PASS GapCases`. No downloads, solvers or external data files are needed. A failed test, damaged file or interruption is an incomplete replay.
