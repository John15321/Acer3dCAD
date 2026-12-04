# Photo-informed OEM blower, v11

**Implementation status: digital prototype implemented, tested and independently
reviewed with no digital blockers for the limited preparation milestone below.
Fan dimensions and mounting ears remain estimates. Actual fit is blocked on
physical measurements; no powered approval or exact replica is claimed.**

Open [the editable assembly](../v11/acer-homelab.FCStd). The four visible fan
objects under **Hardware** are `BlowerFan`, `FanCover`, `FanImpeller` and `FanHub`.
They are original-hardware references, not replacement fan parts to print.

## What the photographs establish

The detached fan in [measurments.jpg](../IMGS_OG/measurments.jpg) clearly shows
the silver cover, its flat outlet-side edge, rounded opposite perimeter, open
intake, curved impeller blades and dark central hub. The
[installed view](../IMGS_OG/open.jpg) and
[annotated view](../IMGS_Meas/open.jpg) establish its orientation beside the
radiator and show two asymmetric fixing positions. The previous cylinder,
shallow circular recess and solid rectangular outlet did not represent this.

The new cover is a native D-shaped plate with a through-cut intake. Its black
casing contains an open scroll cavity and a flat, open outlet aimed toward the
radiator. Forty-eight curved blades and three hub dimples are representative
visual details, not a measured blade count, internal geometry, handedness or
rotation-direction specification. The electrical lead, cover stamping and small
perimeter crimps are not reconstructed.

The native top view places the outlet at the top, like the photographs. It uses
a proper camera rotation, not mirrored board or heat-pipe geometry.

![Actual FreeCAD top view, outlet uppermost](../v11/freecad-fan-top.png)

## Dimensional contract

| Item | v11 treatment |
|---|---|
| Motherboard, five holes, original pipe shape and XY route | Preserved from the measured source |
| Fan centre, rounded radius, overall height and intake radius | Retained provisional 221/59, 36, 12 and 25 mm |
| Silver cover and black lower casing wall | Provisional 0.6 mm each |
| Fixing-ear centres | Provisional (255, 35) and (190, 87) mm, Z = 0 seats |
| Ear thickness and holes | Provisional 2 mm and 2.2 mm diameter |
| Blower mouth to estimated radiator rear face | Provisional 2 mm, requires actual OEM seal |
| Printed change | Right base's old/new fan-support volumes only |
| Lid, joints, measured supports, skeleton and all coupons | Unchanged native geometry |

`FanMount0OffsetX/Y` and `FanMount1OffsetX/Y` drive both ear and insert-support
positions. `FanCoverThickness`, `FanWallThickness`, `FanEarRadius` and
`FanOutletGap` are editable in the spreadsheet and generator parameters. Native
CSG operands remain available under **Construction**; no mesh-only fan or custom
recompute plugin is required.

The inferred lower ear was moved away from an initial PCB/support conflict.
The outlet allowance avoids a small initial casing/pipe conflict without
changing the measured pipe. These are clearly labelled packaging assumptions,
not dimensions extracted accurately from a perspective photo. The photograph's
caliper is not measuring the fan and was not used as a scale.

## Checks and physical gates

The 35-test headless suite checks the open intake/outlet, curved native blade
surfaces, valid separate hardware solids, rotor/casing clearance, matching
ear/support centres, unobstructed nominal screw-head paths and a fan-position
edit/save/reopen/revert. It retains the existing source, seam, mesh and skeleton
regressions. Only old/new fan-support volumes may differ on the right base.
Two genuine GUI tests check saved silver/dark fan materials through recompute,
save/reopen and metadata rewrite.

The represented rotor clears its housing by 0.30 mm and cover by 1.20 mm.
These are model-internal clearances, not OEM manufacturing tolerances. The
inlet ring, grille and radiator/duct positions stay unchanged; the nominal 1 mm
ring-to-cover gap is not a seal. A plausible rotor does not establish cooling
performance or the real intake area.

All fourteen STL/3MF pairs contain plastic only and fit the 256 mm XYZ limits.
The new base-right export contains two estimated fan posts instead of three.
It is **not a recommendation to print a full base before measuring the fan**.
Keep using the unchanged ABS seam/insert coupons and board skeleton for their
limited purposes.

Measure the actual fan's ears, screw seating thickness, casing height, intake
and outlet position before relying on these supports. With power and battery
disconnected, preserve the complete OEM cooler mounting/preload and seal.
Check that the natural cooler position agrees with the posts, the PCB remains
flat, screws do not bottom, the lid/ring apply no pressure and cables cannot
enter the rotor. Never drill or bend the board/cooler to fit a guessed model.
Only after cold-fit passes should supervised baseline/comparison testing follow
the [assembly thermal gates](enclosure.md#cold-fit-and-thermal-gates).

## Specialist review

All three independent specialists returned **no-blocking-findings** for digital
photo-fidelity and preparation for an **unpowered OEM-fan cold-fit after
measurement**. Actual support fit remains **blocked-on-physical-evidence**, not
approved. No geometry correction was requested at this gate. Previous v10
approvals remain historical.

| Specialist | Independent evidence |
|---|---|
| 3D printing | Floor-connected open-bore posts; no new unsupported starts; all fourteen print pairs plastic-only |
| CAD | Photo/native consistency; saved multi-parameter edit/revert; source preservation; each fan solid once in STEP |
| Mechanical/thermal | Ear/post contact, nominal screw/driver access, positive board/pipe clearance, explicit seal and preload gates |

The [51-file frozen candidate](../v11/review-candidate.json) has aggregate SHA-256
`0b9ee438cdf793747e8dc210683a5cfefa0dbbffd8e4b103bf210f2a4590cf14`.
The native CAD SHA-256 is
`623758fb157e1fb3f0425691831218cfc6afdf246d00a393d2780f27d668b919`.
All candidate files and all 214 frozen v4-v10 artifact fingerprints remain
unchanged. This verdict section and the
[review record](../v11/specialist-review.json) were added afterward, without
changing the reviewed CAD, generator, tests, exports or previews.

Independent checks also found that the other thirteen STLs are byte-identical
to v10. Only the right-base print changes. Nominal casing/board clearance is
1.060 mm, casing/pipe 1.031 mm and lower-post/board 1.960 mm. These small model
margins require real measurement and cold-fit, not forced installation.
The estimated mouth and radiator have different width/height extents, so their
2 mm plane spacing alone does not establish perimeter sealing.

## Decision log

| Decision | Reason |
|---|---|
| Preserve v4-v10 and deliver v11 | Keep older fit prints and feedback reproducible |
| Follow the actual detached and installed fan photos | Replace a recognisably wrong generic envelope |
| Separate silver cover, dark rotor, hub and casing | Make both appearance and hardware scope clear in native CAD |
| Use two asymmetric, editable provisional ears | Reflect the photographs without pretending their centres are measured |
| Modify only dependent fan supports | Keep measured board and unrelated printable geometry stable |
| Model an open outlet with explicit seal allowance | Avoid the pipe without inventing a solid airflow-blocking block |
