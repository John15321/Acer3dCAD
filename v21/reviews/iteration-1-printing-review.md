# V21 independent FDM printing review, iteration 1

**Verdict: no-blocking-findings**

**Named milestone:** STRICTLY detached UNPOWERED corner-support FASTENER COUPON
PREPARATION with a loose 1 mm NONCONDUCTIVE edge-notch dummy.

This verdict does not approve populated-board installation, washer land,
electrical compatibility, powered/thermal operation, unattended use or a full-case
print. No candidate file, Git state, user GUI or preferences were changed.

## Frozen identity and evidence

- Candidate SHA256: `2c903498eb991c96a6f36b3eb85d7949883df4b089ca5f786292387164ea34bf`
- Native SHA256: `a943348566bc9365062fc0336813281ef00d4744de731718f41e196d228d24ac`
- Generator SHA256: `896ba40e1ef3c202600d376ae8b55dec314e19a501c5c56c0d229d1eb67d7756`

Independently recomputed the candidate digest from the sorted, compact JSON
`files` mapping and verified all 81 listed file hashes, with zero mismatches.
Read the handoff, v21 design contract, verification/validation, active parameters,
insert/support/export source and relevant regression tests. The handoff-linked
`v21/specialist-review.json` did not yet exist during this review; no prior v21
specialist approval was assumed.

The bounded independent probe is `.local/v21-r1-printing-probe.py`; numerical
results and execution log are `.local/v21-r1-printing-results.json` and
`.local/v21-r1-printing-probe.log`. It opens native documents read-only and imports
FreeCAD before Mesh, using the documented Flatpak Python with two OMP/OpenBLAS
threads. Actual exported triangles, not screenshots alone, were measured.

Archived checks independently inspected: 60 tests passed in 453.643 seconds and
three private-GUI tests passed. These were verified from the ZIP logs, not rerun
or claimed as newly executed tests.

## Independent measurements

| Actual oriented export | Coupon 22 | Changed base 01 |
|---|---:|---:|
| XYZ, mm | 8 x 10 x 10 | 152 x 242 x 29 |
| Minimum XYZ, mm | 0, 0, 0 | 0, 0, 0 |
| STL facets | 768 | 11,286 |
| Connected components | 1 | 1 |
| Watertight mesh | yes | yes |
| Material section at first 0.1 mm, mm² | 80.000 | 35,016.102 |
| XYZ including 5 mm external brim, mm | 18 x 20 x 10 | 162 x 252 x 29 |

Both 3MF files declare millimetres, one mesh object and one identity-transformed
build item. Neither contains material resources or a printer/slicer profile.
STL is unitless, with its millimetre interpretation verified against native CAD
and explicit 3MF units. Each STL/3MF pair has corresponding triangle geometry:
maximum matched vertex discrepancy is 0.00000675 mm for coupon and 0.0004901 mm
for base. Decimal serialization is not an FDM defect.

- Native coupon is a valid single solid, volume 419.809 mm³, and its symmetric
  difference from the exact base/region intersection is zero. Its STL volume is
  419.511 mm³, consistent with cylindrical tessellation.
- Native support radius is 3.1 mm, seat Z-1, floor Z-11..-8, and root Z-8.1
  overlaps the floor by 0.1 mm. The resulting coupon exposes 7 mm of upright boss.
- Actual native cylindrical voids are radius 1.5 mm from Z-4.5 to -1 and radius
  1.2 mm from Z-6 to -4.5. Thus the pilot is 3 mm diameter x 3.5 mm deep,
  including the 0.5 mm allowance; blind relief terminates 5 mm above the bottom.
  Radial plastic is 1.6 mm at the pilot and nominally 1.5 mm outside the purchased
  3.2 mm OD insert. Entry is straight, open upward and accessible to a heat-set tool.
- Fifty actual coupon mesh sections at 0.2 mm spacing have no unsupported growth
  above numerical noise: maximum excess over the previous section is
  0.000000331 mm². Section planes are offset slightly to avoid coplanar-triangle
  ambiguity. The only downward horizontal coupon surface is its bed face.
  The hole widens upward, so its shoulder requires no bridge or trapped support.
- Actual base corner crop areas, mm²: 80.000 below the floor top, 30.141 at
  print Z3.1, 25.624 at Z5.1 and 23.084 at Z6.6 and Z9.9. This reproduces the
  upright, floor-rooted, empty stepped bore in the changed base export.
- Every horizontal downward-facing base area, grouped by height, is unchanged
  from v20. Existing bridge/overhang features are inherited, not introduced by
  the corner. No full-base support strategy is approved by this limited review.
- Coupon STL exactly matches fresh plastic-only native tessellation. Base
  comparison matches 11,276 triangles exactly after reordering; ten use different
  diagonals on existing faces away from the corner. Their vertices/centroids
  remain within 0.004952 mm of native surfaces, below the 0.1 mm export
  deflection. Combined with the matching base/coupon empty bore sections and
  single-object exports, there is no evidence of exported metal hardware.
- Twenty-two other existing STLs are byte-identical to v20. Measured Pad versus
  v4 has zero native symmetric-difference volume. Pipe versus v20 also has zero
  difference and identical global placement. This is not a fresh byte audit of
  every artifact in v4-v20.

## Printing decision and remaining gates

**Digital blockers: none for the named coupon-preparation milestone.**

Print only detached coupon 22 floor-down in black ABS, at no more than 0.20 mm
layers, using a material-appropriate enclosed-printer/adhesion setup. Its
18 x 20 mm envelope with 5 mm brim fits easily on a 256 mm plate when placed
clear of actual machine exclusions. Slice-preview the bore and first layer;
do not place supports inside the blind pocket. Upright layer interfaces must
not be treated as evidence of tested insert pull-out or clamp strength.

The base's 252 mm brim depth would leave only 4 mm total nominal Y margin,
before exclusions. Actual plate exclusions, purge lines, brim and ABS warping
must be checked in the selected P2S slicer profile before any full-base print.
This is explicitly outside the approved milestone.

Before any insert/fastener assembly, measure actual insert OD/length and supplier
bore recommendation, screw length and insulating washer dimensions. Check
insertion, cracking, bottom bulging and gentle dummy seating on the detached
coupon. Straight bore entry may need process calibration; a chamfer is optional,
not a demonstrated digital blocker. Do not rescale trusted board geometry to
compensate for ABS shrinkage.

Actual washer bearing land, underside components, stock fit and populated cold
fit remain unknown. Do not clamp a real board, stack this coupon underneath
hardware, change cooler preload or infer electrical/thermal/unattended approval.
These physical gates do not block preparation of the detached dummy coupon.
