# V8 specialist review

**Implementation status: digitally verified for the first ABS joint coupon.
All three independent specialists report no blocking findings for that milestone.
Physical fit, strength, full-case warp and thermal performance remain unverified.**

## Candidate and scope

The review covers the overlapping floor/lid scarfs, growing wall/lip laps,
integral horizontal M3 clamps and paired base-front coupons. Source motherboard
dimensions and the existing alignment skeleton are preserved. Metal insert
dimensions remain provisional.

The frozen round-2 manifest contained 40 source, documentation, native CAD and
export files. Its aggregate SHA-256, calculated over the sorted JSON manifest,
was `90024b57ff6592e5b9be6a31b91b59bb6e988bffd0fcb182dea8f79d225fc530`.
The reviewed native assembly SHA-256 is
`e12a2f44dc33fb0a6f0fdbcc8f41b3ec3464baf42961cb43517ca49b3b259062`;
the generator SHA-256 is
`2fb7f015708144bebdc309a7a3e8f827a72955f324779123e63c273b3f92d478`.

All reviewers verified the frozen fingerprints before and after their probes.
Previews were refreshed separately, without changing reviewed geometry.
README and seam-status edits recording the verdicts were made after review;
they are not represented as the original manifest contents.

## Review and correction

Round 1 found a real printing defect: otherwise valid solids began their wall
and lid-lip overlaps with unsupported 6 mm shelves. The correction replaced
those starts with native 45-degree growing wedges and matching rebates.
The base transition grows over 6 mm; the lid transition uses its actual 2 mm
depth plus a 0.25 mm buried start. Burying the starts also closes tiny
scarf-to-wall/lip corners. The old candidate was not approved.

| Independent specialist | Round-2 verdict for first ABS coupon | Evidence |
|---|---|---|
| 3D printing | No blocking findings | Native sections and STL/3MF facets confirm supported 45-degree growth; former horizontal shelves are absent. Coupon crop, bore geometry and print bounds pass. |
| CAD | No blocking findings | Recompute and persisted parameter edit/revert restore six finished solids and twelve wedges with zero symmetric volume differences. Sampled corner rays remain occluded and coupon crops match exactly. |
| Mechanical/thermal | No blocking findings within scope | Revised transitions have no detected assembly collision or broken load path. Datum stops and empty-part tool paths remain clear; sampled closing/lid-placement motions and coupon equivalence pass. |

Reviewers were independent agents retained across both rounds:
printing `f3d8ae38-5058-4c93-a36c-98059d70cf38`,
CAD `ac19f313-c7aa-4c32-8c11-7414174da53a`, and
mechanical/thermal `ab19cf0a-031c-4878-abdf-838af3c44762`.
Detailed reports and reproducible probe evidence are retained in the originating
Copilot session. This record summarizes their milestone-specific findings.

## Delivered checks

The corrected candidate passed **27 headless tests and two actual FreeCAD GUI
tests**. Checks include measured hole/source preservation, valid solids,
seam occlusion, positive datum stops, horizontal hardware/tool paths, pipe
clearance, exact coupon crops, parameter round trips and unsupported-start
regressions. Twelve matching STL/3MF pairs passed round-trip, watertightness,
connectivity and P2S bounds checks; print files contain plastic only.
GUI tests verify colours and visibility through recompute and save/reopen.
All 99 frozen v4-v7 artifact fingerprints were preserved.

## Physical gates

First print both `06-seam-coupon` 3MF files in the actual black ABS at 100% scale.
Inspect ramps and horizontal bore roofs, match the real insert and M3 x 12
screw, and install the insert from the separated receiver's seam face.
The cooled insert and displaced plastic must not stand proud of the datum.
Check sliding closure, flush stops, retention and engagement without forcing
the laps, bottoming the screw or cracking the boss.

Coupon success does not establish thin lid-lip quality or long-span ABS
flatness. Before installing hardware, cold-fit the full empty case and check
warp, rocking, seam separation, stop contact, lid fit and gentle supported
handling. Check brim and slicer exclusion space around the 242 mm case edge.
Assemble the base empty: the front driver has zero usable clearance to the
populated hardware. Remove electronics before servicing that seam.

Preserve OEM cooler preload and seals. Unpowered hardware fit must precede
supervised powered/thermal tests against a suitable baseline. No review or
nominal clearance establishes readiness for unattended service.
