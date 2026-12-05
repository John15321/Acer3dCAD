# V23 independent CAD and interchange review, iteration 1

**Verdict: no-blocking-findings.**

**Exact milestone:** Detached unpowered fan, USB and audio skeleton preparation
with nonconductive dummies. This is not populated installation, fan operation,
thermal validation or unattended-use approval.

## Frozen identity

- Candidate SHA256: `05426aaee144d81095c717a060a54089a2fa3fea037ffaa3fccb2817256a3239`
- Native SHA256: `6c70f53808ec7ab2741fbd6f562f9d7c7583d2667aae745ef805ba97484b1fc8`
- Generator SHA256: `848aedd0eb47cf13aea46eff1145f39bf018229bb1e56da3ba4e873a70a5ef35`
- All 97 manifest files rehashed without mismatch. Compact sorted-key JSON of
  the file/hash map reproduces the candidate digest. All eight archived build
  sources match the active source files. Candidate hashes were checked again
  after native and mesh probes.

Read the handoff, v23 contract, candidate, verification, validation, specialist
brief, relevant generator/parameter definitions and new regression tests.
The following numerical evidence was independently executed, not inferred from
the reported 64-test pass.

## Independent results

| Check | Evidence |
|---|---|
| Native validity | 95 distinct final plastic, fixture, insert and hardware objects valid, positive-volume, one-solid; no invalid native object states. |
| Preservation | 93 objects geometrically identical to v22 in global placement, bidirectional cut volume below `1e-5 mm3`. Only BaseRight and UsbAlignmentSkeleton differ; removals lie inside UsbBoardWallRelief and DaughterUsbWindow respectively, with no added material. |
| Measured frame | V4 motherboard solid unchanged; measured sketch geometry/constraint counts retained. SourceHardware is Rx180 with Y135 translation. CPU/pipe contact distance `2.64e-12 mm`, board/pipe penetration `0 mm3`; cooler unchanged from v22. |
| Positive wall clearance | Independently measured `0.599999999999966 mm`, remaining outer wall `2.400000000000034 mm`. Vertical nominal gap to above WallTop contains no base material. Hardware does not move. |
| Finished USB bearing | Case and skeleton rail intersections geometrically equal. A `0.01 mm` raised contact probe gives `92.5 mm2`, not raw `102 mm2`. |
| Final-contact stability | Recomputed from post-Boolean case seats and volume-weighted solid centroids. USB board/socket projected margins `8.6360/2.2624 mm`; minimum audio margin `0.5 mm`; all checked target margins exceed `0.1 mm`. This is geometric stability, not measured load capacity. |
| Saved parameter edit | Reviewer-owned assembly copy: `0.6 -> 0.8 mm`, save, close, reopen and recompute. Real gap remains `0.8 mm`; 29 hardware objects unchanged. Base removes `197.752 mm3`. |
| Saved reversal | Revert, save, close, reopen and recompute restores gap `0.6 mm`; restored BaseRight bidirectional difference exactly `0/0 mm3`. |
| Actual print interchange | All 27 STL/3MF pairs watertight, one connected component, positive signed volume, millimetre 3MF units, one identity-placement build item, XYZ minima zero and all dimensions within 256 mm. Matched triangle vertices differ by at most `0.000696117 mm`, below `0.001 mm`. |
| Native/export scope | BaseRight and skeletons 23/24/25 reproduce native print orientation, identical freshly tessellated vertex sets and facet counts, and double-precision tessellated volume differences at most `2.91e-11 mm3`. All three standalone skeleton files recompute to the matching assembly fixture geometry. |
| STEP | Read actual STEP: valid, 76 solids matching installed plastic/hardware/inserts scope, bounds agree within `1e-5 mm`, total volume difference `0.083794 mm3`. Detached fixtures are not part of this installed scope. |
| Existing print freeze | Only STL 02 and 24 differ from v22. Other 25 STLs byte-identical. |

Skeleton native/export dimensions, flat base down and open side up:

- Fan: `79.200 x 78.153 x 11 mm`.
- USB: `26.200 x 68.200 x 11 mm`.
- Audio: `24.200 x 42.200 x 11 mm`.

The generator deliberately cuts the USB fixture with DaughterUsbWindow and
uses the `2.4 mm` M2-clearance cylinders through the skeleton. Case insert
pockets are different construction. This is consistent with the detached-dummy
scope and is not an interchange defect.

## Reproduction and evidence

Reviewer-owned files:

- `.local/v23-r1-cad-probe.py`, `-probe.log`, `-results.json`: native preservation,
  final contacts and saved-copy parameter round trip. Final status `passed`.
- `.local/v23-r1-cad-mesh-probe.py`, `-mesh-probe.log`,
  `-mesh-results.json`: actual mesh pairs, native print scope, standalone
  fixtures and STEP. Final status `passed`.
- `.local/v23-r1-cad-hashes.json`: candidate, source-archive and STL-byte checks.
- `.local/v23-r1-cad-roundtrip.FCStd`: reviewer-owned edited/reverted copy.

Both native probes ran under the prescribed
`flock .local/v23-native-review.lock` Flatpak shell invocation, with FreeCAD
imported before Mesh, bytecode disabled and OMP/OpenBLAS limited to two threads.
Replace only the probe filename in that invocation to reproduce each check.
No canonical document was saved.

Initial overstrict mesh comparisons were corrected in the reviewer probes:
decimal 3MF coordinates differ slightly from binary STL, and valid planar
retriangulation can change diagonals. FreeCAD Mesh.Volume accumulation also
differs with facet ordering, so native/export tessellation comparison uses a
double-precision determinant sum. These were probe assumptions, not candidate
defects. Final probes complete successfully.

No full suite or GUI process was rerun. The reported 64 headless tests, four
private-GUI tests and view macro remain supplied evidence. The 1038 historical
artifact freeze claim was not independently rehashed in this bounded review.
No Git operations, user GUI/preferences, delegation or canonical edits.

## Separate physical gates

1. Inspect actual P2S slicing, exclusions and brim; verify ABS dimensional
   behaviour and gentle fit with detached nonconductive dummies.
2. Measure real board edges, connectors, underside bare lands, provisional
   hole centres, fastener stock and cable reach before populated cold fit.
   Do not insert heat-set inserts into skeleton clearance bores.
3. Do not treat the USB skeleton as a full port/case-insertion fixture, stack
   it in the case, force alignment, clamp populated hardware or operate a fan
   on these fixtures.
4. Preserve OEM cooler mounting, preload and seals. Populated unpowered cold
   fit precedes supervised baseline/comparison thermal tests. Powered and
   unattended use remain unapproved.

No CAD correction is required for the exact detached-dummy preparation
milestone reviewed here.
