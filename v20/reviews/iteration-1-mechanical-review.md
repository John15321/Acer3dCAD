# V20 iteration 1: independent mechanical/thermal review

## Verdict and identity

**Verdict: no-blocking-findings**

**Named milestone: DETACHED UNPOWERED FASTENER COUPON PREPARATION, using a loose 1 mm NONCONDUCTIVE notched dummy only.**

This verdict is not approval for board installation, full-case printing, socket registration, card insertion, antenna routing, powered thermal testing or unattended service. No digitally reproducible defect was found that blocks this narrow milestone.

- Candidate SHA256: `036e60c2bf7ca545a7b64a5f774dcaebe7f5065bb73d350de43f071cb36350e0`
- Native `v20/acer-homelab.FCStd` SHA256: `766a28150fd169e7de1da6b2265f4467c3c649a04daf6d55d42198d2cf25b3ab`
- Generator `cad/build_homelab.py` SHA256: `91c52685a7461647c31f97fb9380de06bc8e0ba2ffb201efe8c1cc5e6a6e34d7`

Independently recomputed all 82 file hashes in `v20/review-candidate.json`. All match. SHA256 of its `files` mapping serialized with sorted keys and compact JSON separators equals the candidate hash above. Rechecked after native probing, unchanged.

## Method and evidence

Read the Wi-Fi design document, generator, parameters, validation/verification records, relevant source tests, photo-registration evidence, actual GUI detail/support/coupon images and archived test results. Supplied logs show 58 passing headless tests and three passing private GUI tests; these were inspected, not independently rerun.

Executed an independent FreeCAD/Part/Mesh probe against the saved native file in the specified Flatpak headless environment, importing FreeCAD before Mesh. All native comparisons use shape copies with `Placement = getGlobalPlacement()`. No native file was saved or canonical repository artifact changed.

Reproducer: `v20-r1-mechanical-probe.py`; full numeric output: `v20-r1-mechanical-probe.json`, alongside this report. The probe completed successfully. It tests face-bearing areas rather than treating zero overlap as proof of support.

## Actual modeled load path

| Interface or dimension | Independent result |
|---|---:|
| Screw-head underside to notched card top, Z5 | 5.70199 mm² planar bearing |
| Card underside to riser top, Z4 | 5.02754 mm² planar bearing |
| Riser shoulder to finished right-base plastic, Z-2 | 6.78782 mm² planar bearing |
| Riser shoulder to insert top, Z-2 | 4.90088 mm² planar bearing |
| Riser versus base solid overlap | 0 mm³ |
| Riser versus card solid overlap | 0 mm³ |
| Screw versus card/riser overlap | 0 mm³ each |
| Anchor radius / top | 3.1 mm / Z-2 |
| Case floor | Z-11 to Z-8 |

These are finite contact areas, not point tangencies. Insert/plastic interference means the shoulder-contact areas must not be added as independent effective load-bearing areas or converted into a strength rating. The anchor joins the existing floor, and the coupon is one valid connected native solid.

The compression path is screw head, notched card tail, metal riser shoulder, insert/plastic anchor, case floor. The retention path assumes actual purchased female riser threads, male stud and heat-set insert grip. The source models smooth thread envelopes, not functional helical threads. In particular, the retaining screw has 0.1 mm radial clearance inside the modeled female bore, so CAD does not prove thread flank engagement or pullout strength.

### Complete fastener stack

- M2x4 shank spans Z1..5. Its 1 mm card grip is Z4..5, leaving 3 mm nominal female engagement at Z1..4.
- Riser female bore spans Z0..4, leaving 1 mm nominal screw-tip clearance. Riser body is Z-2..4, with a 2 mm blind web below the female bore.
- Male stud extends nominally Z-5..-2, aligned with the insert at Z-5..-2: 3 mm nominal axial engagement. The model's additional 0.1 mm is a fusion overlap into its own riser body, not extra usable thread length.
- Insert pocket is diameter 3 mm and extends to Z-5.5, providing 0.5 mm below the nominal 3 mm insert. Screw relief is diameter 2.4 mm and ends at Z-7. The male stud therefore has 2 mm to the relief bottom.
- Relief bottom leaves 4 mm of material above the Z-11 underside, not a through-hole or protruding metal tip.
- Insert/plastic overlap is exactly 2.921681 mm³, consistent with the annular band between radii 1.5 and 1.6 over Z-5..-2. None lies outside the radius-1.6, length-3 insert envelope. Remaining nominal radial wall to the boss outside is 1.5 mm.

This is a coherent nominal coupon stack. Actual supplier thread lead-ins, usable blind depth, stud length, insert knurl and heat-setting effects remain physical gates.

## Coupon and registration

Coupon 21 is the exact 16 x 16 mm base crop: both directional Boolean differences are zero. Native volume is 917.61835 mm³. Its exported STL is one closed component, with oriented bounds X0..16, Y0..16, Z0..9 mm. It contains the local floor/anchor, not the OEM socket. The assembly's socket, card, riser and screws are references, not extra printed coupon geometry.

Card bounds are X149.5..171.5, Y85.5..115.5, Z4..5. Mouth centre is (160.5,114); open notch centre is (160.5,85.5). The card points in negative Y toward the unchanged heat pipe. The 1.5 mm insertion and 0.15 mm socket-slot clearance are schematic geometry, not evidence that the actual card seats or rotates correctly. Photo-derived mouth/tail residuals are approximately 0.351/0.083 mm. The 2.5 mm regression bound is not a manufacturing tolerance.

Independently compared prior STL bytes: 21 unchanged, only existing `02-base-right.stl` changed, with coupon 21 added. Independent native symmetric differences are zero for measured PCB, pipe, main SSD card/socket/riser, RJ45 envelope, fan cable/header and radiator. No PCB drilling, second SSD or adapter capability is established.

## Integration, access and thermal boundary

All independently sampled Wi-Fi-to-neighbour pairs have zero intersecting volume and positive distance, except the expected OEM socket/PCB mounting contact. Selected minimum distances, in mm:

| Object | PCB | Pipe | Blower | Cable | Plug | Header |
|---|---:|---:|---:|---:|---:|---:|
| Anchor | 2.693 | 51.746 | 22.527 | 23.873 | 20.202 | 16.931 |
| Riser | 3.600 | 52.330 | 23.232 | 24.285 | 20.811 | 17.905 |
| Card | 4.000 | 47.907 | 14.637 | 8.902 | 7.500 | 6.500 |

Card-to-RAM clearance is 47.5 mm, to SSD 117.958 mm, to SSD socket 116.474 mm, to radiator 64.919 mm. Fan cover, impeller and hub also have positive clearance. The header actually spans X178..184, centred on X181, not X160.

A radius-3, length-30 vertical driver envelope beginning above the screw head at Z6.5 clears the modeled lid-off assembly. Its closest separate obstruction is the PCB at 7.0007 mm. This establishes only the modeled straight driver approach; omitted shields, antenna connectors and human/tool access remain unverified.

There is no new modeled contact that transfers cooler preload through this anchor or bends the pipe. Unchanged cooler geometry is not proof of actual brackets, backplate, preload or blower sealing. The detached coupon has no powered thermal milestone. Its nominal separation from hot geometry does not establish ABS service temperature or system cooling performance.

## Required physical gates, not current digital blockers

1. Before coupon assembly, measure actual insert OD/length and supplier bore guidance; measure riser body, male stud, female usable depth and screw under-head length. Revise editable assumptions if mismatched.
2. Print the detached coupon in the intended black ABS. Heat-set the insert with the coupon away from electronics; check flush entry, no cracking, tilt, breakthrough or distorted shoulder. Do not force a bottomed screw.
3. Use the specified loose 1 mm nonconductive open-notched dummy. Confirm finite seating, screw-tip clearance and retention at gentle assembly torque. Hold the riser flats when fastening so tightening does not unknowingly disturb the insert. No washer is assumed in the 1 mm grip calculation.
4. Do not stack this duplicate floor crop below a real board. Coupon success does not register either the motherboard or socket.
5. Before populated installation, measure actual socket/seat height, tail notch, underside components, OEM carrier/post/shield/brackets and antenna connectors/leads. Check board seating, insertion/removal angle, riser installation order and anti-rotation tool access without drilling or removing OEM structure to fit an estimate.
6. Require unpowered full cold fit before any separately approved powered test. Preserve OEM cooler mounting/preload/seals, then obtain supervised baseline/comparison temperatures and fan/routing evidence. No unattended-operation approval is granted.

**Smallest useful fixes:** none required for this frozen digital milestone. Stock-dependent changes must follow measurements and coupon results, not speculative edits. Approval ends at detached dummy-coupon preparation.
