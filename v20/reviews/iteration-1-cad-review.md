# Independent CAD review: v20, iteration 1

**Verdict: no-blocking-findings**

**Milestone: DETACHED UNPOWERED TAIL FASTENER COUPON PREPARATION, using a loose 1 mm NONCONDUCTIVE dummy.**

This verdict does not approve installation beneath populated hardware, full-case printing, powered operation or unattended service.

## Frozen identity

- Candidate SHA256: `036e60c2bf7ca545a7b64a5f774dcaebe7f5065bb73d350de43f071cb36350e0`
- Native `v20/acer-homelab.FCStd` SHA256: `766a28150fd169e7de1da6b2265f4467c3c649a04daf6d55d42198d2cf25b3ab`
- Generator `cad/build_homelab.py` SHA256: `91c52685a7461647c31f97fb9380de06bc8e0ba2ffb201efe8c1cc5e6a6e34d7`

Independently recomputed the candidate digest from the sorted compact JSON file map and verified all 82 mapped fingerprints. All 782 historical v4-v19 fingerprints match the existing `pre-v20-frozen-manifest.json`, not merely a new review-time snapshot. All eight archived build sources match their current source files. Candidate files remained byte-identical after the probes.

## Independent checks

Read the Wi-Fi design document, parameters, validation, verification, photo registration, relevant generator and headless/GUI tests. Executed independent FreeCAD 1.1.4 probes, without GUI, Git changes or canonical saves.

| Area | Reproduced evidence |
|---|---|
| Coordinate frame | SourceHardware translation `(0,135,0)` and 180-degree X rotation. Global shapes evaluated using copied shape plus `getGlobalPlacement()`. PCB bounds approximately X0..210.1, Y0..135, Z-2..1. |
| Source fidelity | Measured PCB bidirectional solid differences against v4 below 0.00001 mm3; sketch geometry/constraint counts and serialized constraints retained. Cooler shape unchanged against v19; global board/pipe overlap below 0.00001 mm3. |
| Unrelated geometry | Main SSD socket, card, riser, retention fixture, left base and RJ45 bench solids unchanged against v19. Right-base differences in both directions confined to the new Wi-Fi boss. No second-SSD objects or floating WifiOemStandoff. |
| Wi-Fi pose | Card X149.5..171.5, Y85.5..115.5, Z4..5. Mouth Y114, tail Y85.5, direction negative Y toward the unchanged heat pipe. Open tail-notch probe is empty. Socket remains linked to motherboard, with a slot/roof and 0.15 mm nominal card clearance. |
| Photo registration | Three-landmark affine registration independently reconstructed. Nominal mouth/tail residuals 0.35115/0.08325 mm. This is placement evidence, not manufacturing tolerance or measured card geometry. |
| Load path | Boss integrated into right-base floor; riser contacts base with zero penetration. A 0.01 mm downward bearing probe produces positive overlap, confirming real bearing rather than a nearby floating post. Riser top meets card seat. |
| Clearance/stack | Boss/PCB 2.69258 mm, riser/PCB 3.6 mm, card/PCB 4 mm. New Wi-Fi parts have positive measured distances and no overlaps against the selected board, cooler, SSD and fan references. Screw-tip reserve 1 mm; blind relief leaves 4 mm above underside. |
| Native validity | All eleven installed printable parts valid single solids. New Wi-Fi references and coupon also valid single solids. No infinite datum planes used in volume booleans. |
| Exact coupon | Coupon equals `BaseRight common WifiRetentionCouponRegion` in both directions. Bounds X152.5..168.5, Y77.5..93.5, Z-11..-2, exactly 16 x 16 x 9 mm; volume 917.61835 mm3. |
| STL/3MF | Both are connected watertight 768-facet meshes, oriented bounds 0..16, 0..16, 0..9 mm; 3MF declares millimeters. Bidirectional vertex/face-centroid distance between formats is 0.0000413 mm. Maximum sampled distance to oriented native surfaces is 0.00347 mm; retessellated volume differences below 0.0004 mm3. |
| STEP scope | All 75 imported solids match the 75 installed native solids by volume, bounds and centroid. No extra coupon, bench prototype or routing solids. Match tolerances: 0.001 mm coordinates and max(0.001 mm3, 0.01%) volume. The curved blower differs by approximately 0.08765 mm3, within that tolerance. |
| Parametric persistence | Independent saved copy: WifiSeatZ 4 to 4.5, WifiLength 30 to 32, shared riser height 6 to 7. Card minimum Y becomes 83.5, seat 4.5, anchor top -2.5. Recompute/save/reopen retains edits; revert/save/reopen restores nine affected final shapes with bidirectional differences below 0.00001 mm3. Canonical file never saved. |

Mesh comparison deliberately does not require identical triangle ordering after native retessellation. Small STL/3MF float precision differences are not geometry defects.

## GUI evidence assessment

Reviewed archived actual-private-GUI logs: three tests, zero failures/errors, including recompute and GUI save/reopen with actual view-provider appearance/visibility assertions. The private Xvfb log and test source are consistent. Inspected genuine `freecad-wifi-detail.png` and `freecad-wifi-fit-coupon.png`: motherboard/card green, socket black, riser brass, fastener silver, integrated support grey, detached coupon blue. These agree with the reviewed geometry.

This is an assessment of existing actual GUI evidence, not an independently rerun GUI session. No real desktop or user preferences were touched. Native material metadata or Blender images alone were not treated as viewer-colour proof. The archived full headless log reports 58 passing tests in 313 seconds; this review executed focused independent probes rather than rerunning that full suite.

## Blockers and physical gates

**No CAD blocker found for the named detached dummy-coupon milestone.**

Actual socket height, insertion angle, antenna connectors/leads, tail-notch shape, omitted OEM bracket/carrier and purchased insert/riser/screw stock remain unverified. These block populated installation, not detached coupon preparation. Measure stock before choosing the insert-fit trial; do not force the screw, drill the PCB, stack this duplicate crop in the enclosure or place it beneath real hardware. Powered and unattended gates remain closed.

## Reproducible review artifacts

All reviewer-created files are under the authorized session `files/` directory:

- `v20-r1-cad-probe.py`: executable geometry, interchange and saved-copy persistence assertions.
- `v20-r1-cad-run.sh`: exact isolated headless invocation.
- `v20-r1-cad-probe.log`: completed successful run.
- `v20-r1-cad-results.json`: numeric results, manifest identity and independently verified historical baseline count.
- `v20-r1-cad-working.FCStd`: reverted saved review copy, never the canonical model.

Bounded read-only candidate review complete.
