# V20 iteration 1: independent FDM printing review

**Candidate SHA256:** `036e60c2bf7ca545a7b64a5f774dcaebe7f5065bb73d350de43f071cb36350e0`

**Named milestone:** DETACHED UNPOWERED FASTENER-COUPON PREPARATION, using a loose 1 mm NONCONDUCTIVE notched dummy.

**Verdict:** `no-blocking-findings` for this digital preparation milestone only. Actual stock measurement, slicer checks and physical trials remain gates, not completed evidence. This does not approve full-case printing, motherboard installation, insertion angle, electrical operation, thermal performance or unattended service.

## Frozen scope and reproducible evidence

Read-only review covered the new Wi-Fi floor anchor, purchased riser, corrected card/socket estimate and exact detached tail coupon, with surrounding regression checks. Reviewed the requested design note, parameters, validation and verification JSON, relevant generator/tests, photo registration/evidence, three native Wi-Fi captures and archived test summaries.

Independently recomputed all **82 manifest file hashes**, with no mismatch. Recomputed the candidate digest from compact, sorted JSON of the manifest's `files` mapping, obtaining the candidate hash above.

- Native `v20/acer-homelab.FCStd`: `766a28150fd169e7de1da6b2265f4467c3c649a04daf6d55d42198d2cf25b3ab`.
- Generator `cad/build_homelab.py`: `91c52685a7461647c31f97fb9380de06bc8e0ba2ffb201efe8c1cc5e6a6e34d7`.
- Independent probe: `v20-r1-printing-probe.py`, beside this report.
- Machine-readable evidence: `v20-r1-printing-probe-results.json`, beside this report.

The probe runs in installed `org.freecad.FreeCAD` through its headless shell and `/app/freecad/lib` Python environment, importing FreeCAD before Mesh, with bytecode disabled and OMP/OpenBLAS thread counts of 2. It opens native documents without saving and reads actual exported meshes, rather than rebuilding the candidate. No real GUI or user preferences were used.

Archived logs confirm 58 headless tests passed in 313 seconds and three actual-GUI tests passed. These are existing results, not tests independently rerun here.

## Actual oriented export checks

Both STL and geometry-only 3MF were independently loaded.

| Export | XYZ extent, mm | XYZ minimum, mm | Triangles | Connected closed solids | Actual bed-plane area |
|---|---|---|---|---|---|
| 21 Wi-Fi coupon | 16 × 16 × 9 | 0, 0, 0 | 768 | 1 | 256 mm² |
| 02 right base | 145.75 × 242 × 29 | 0, 0, 0 | 10,972 | 1 | approximately 34,421 mm² |

Both fit the nominal P2S 256 × 256 × 256 mm envelope on all axes. Neither floats above or penetrates the bed. Both formats are watertight and single-component. After bijective nearest-vertex remapping, every triangle matches between formats. Maximum vertex differences are 0.0000413 mm for the coupon and 0.000653 mm for the base, consistent with text-coordinate precision, not a substantive geometry mismatch.

The 3MF archives declare millimeters and contain model geometry/relationships/content types only. They are not printer-profile projects or pre-sliced files.

### Bearing, growth, bridges and plate space

Coupon 21 has a full 16 × 16 mm first-layer bearing surface. Its 3 mm floor precedes the 6 mm vertical boss. Actual mesh inspection found **zero elevated downward-facing triangles**: no unsupported starts, bridges or support-trapping cavities. The vertical, upward-open insert bore needs no support. The exact crop contains plastic only, not the metal insert, riser or retaining screw.

The right-base change adds only 149.61835 mm³ inside the new anchor envelope and removes zero volume. Thus it introduces no new bridge or floating island elsewhere. Its inherited underside features still exist, including 5 mm exhaust-slot spans and a 20 mm side-wall opening span. These are not new Wi-Fi defects and are not endorsed as support-free by this limited review.

A 5 mm external brim gives the coupon a 26 × 26 mm footprint. On the right base it gives 155.75 × 252 mm, leaving only 2 mm nominal clearance per Y edge if centered. A 7 mm brim consumes the entire nominal Y dimension before any margin. Actual plate exclusions, purge/wipe geometry and skirt clearance have not been supplied. Coupon preparation has ample nominal room; the base has no blanket usable-plate approval.

## Insert walls, entry and nominal stack

Native coupon geometry is exactly the 16 × 16 mm right-base intersection: symmetric difference **0 mm³**, valid and one solid.

- Boss radius 3.1 mm, top Z-2; case underside Z-11 and original floor top Z-8.
- Open 3 mm pilot extends 3.5 mm below the boss top, including the 0.5 mm insert-depth allowance.
- Smaller 2.4 mm screw relief ends at Z-7, leaving **4 mm solid material above the underside**.
- Radial wall is **1.6 mm around the pilot**, and **1.5 mm around the provisional 3.2 mm insert OD**. Nominal radial melt interference is 0.1 mm.
- Entry is sharp, without a lead-in, but directly accessible from above and not obstructed by a roof. No digital defect requires changing it for this detached coupon trial. Actual heat insertion must establish clean entry and flush seating without splitting or boss distortion.
- Purchased 6 mm riser seats at Z-2 and supports the dummy at Z4. Its 3 mm male stud ends at Z-5. A 1 mm dummy plus M2×4 retaining screw gives nominal 3 mm female engagement and 1 mm blind-tip clearance in a 4 mm female hole. Threads are schematic.

The upright boss places bending/tightening stress across printed layers. This coupon trial must verify integrity and retention; the geometry and provisional stock do not establish allowable torque or service load.

## Pertinent regressions and estimate boundary

Only existing `02-base-right.stl` changed relative to v19; **21 other existing STLs are byte-identical**. The new coupon is added. Native Boolean comparisons show zero symmetric-difference volume for the measured-board and cooler body objects, main SSD card/socket/standoff and left base. The right-base difference is confined to the anchor.

Independent anchor-to-measured-PCB distance is **2.6925824 mm**, not an omitted-structure clearance guarantee. The native card bounds are X149.5..171.5, Y85.5..115.5, Z4..5; its original-socket estimate begins at Y114, with 1.5 mm insertion and the open tail notch centered at X160.5, Y85.5. Photo registration remains approximate. No second SSD bay or PCB drilling is approved.

## Blocking defects versus remaining physical gates

**Blocking digital defects for the named milestone: none found.**

Before printing/testing the coupon:

1. Measure the actual insert OD, length and supplier bore requirement, riser body/stud/female depth and screw under-head length. If incompatible, the provisional coupon must not be forced to fit.
2. Slice black ABS at no more than 0.2 mm layers. Inspect the actual first layer, bore, annular walls, small boss perimeter resolution, material profile and plate exclusions. No G-code/profile validation was performed here.
3. Print detached, allow cooling, then inspect flatness, shrinkage, bore and boss-layer integrity. Heat-set the measured insert and test flush seating, riser seating and screw-tip clearance with the loose nonconductive dummy only.

Before any later populated installation, measure the real socket/seat, notch, omitted OEM supports/shields/carriers, insertion angle and antenna path. Preserve the authoritative v4 PCB and original heat pipe. Do not install this duplicate floor crop in the enclosure or beneath the motherboard. Actual full-case fit and powered/thermal gates remain entirely outside this verdict.
