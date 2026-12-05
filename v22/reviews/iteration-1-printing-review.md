# V22 iteration 1, independent FDM printing review

**Verdict: no-blocking-findings**

**Milestone:** DETACHED UNPOWERED NONCONDUCTIVE-DUMMY SKELETON PREPARATION.
This does not approve populated fit, full-case printing, fan operation, powered
testing or unattended service.

## Frozen identity and scope

- Candidate SHA256: `04961b6ec1806db8400f1ed2d6b52a79e4deb44603fbb33d097bee3bbd536d14`.
- Native SHA256: `d5f4e8845ca4ad66825711b7fb9a80416869d2e4d1f72dda25dc8e86f78d5db3`.
- Generator SHA256: `5b82b5e8fcb8d4a48ed1fd564dfaf926dcd53f2e284fb0d7a94255350b1fd072`.
- Independently rehashed all 96 constituent files, reconstructed the canonical
  sorted-JSON aggregate digest and checked all 943 historical fingerprints.
  No mismatches. Of 24 old STL files, only 02 differs from v21; 23 are identical.
- Read the handoff, v22 contract, manifest, verification, support audit and
  relevant generator/parameter source. Measured motherboard/cooler authority
  remains v4. Other hardware envelopes and hole patterns remain provisional.
- Independently inspected actual oriented STL and 3MF 23-25 and 02. Native probes
  cover the three fixture solids, bores, bed-to-seat continuity and three bounded
  changed-base seat regions. No full assembly requalification is claimed.

## Reproducible manufacturing measurements

| Print | Actual STL XYZ, mm | XYZ with 5 mm brim | Bed contact, mm2 | Solid ABS, g |
|---|---|---|---|---|
| 23 fan | 79.200 x 78.153 x 11 | 89.200 x 88.153 x 11 | 1479.241 | 5.205 |
| 24 USB | 26.200 x 68.200 x 11 | 36.200 x 78.200 x 11 | 763.192 | 3.656 |
| 25 audio | 24.200 x 42.200 x 11 | 34.200 x 52.200 x 11 | 535.192 | 2.546 |

Mass uses 1.04 g/cm3 solid material, not a slice prediction. All actual STL/3MF
minima are exactly XYZ0. All fit P2S 256 mm XYZ including brim. This does not
substitute for the machine's actual exclusion-area/slice check.

Each of these six fixture meshes has one edge-connected component, consistent
winding, positive volume, zero non-two-manifold edges and zero degenerate facets.
All three native fixture shapes are valid single solids. Each 3MF is millimeter
units, one model object, one identity-transform build item. STL itself has no unit
metadata; its dimensions agree with millimeter native/3MF geometry.

STL/3MF oriented facets correspond one-to-one after matching vertices within
0.000069 mm for the skeletons. Initial exact rounded-coordinate comparison was
false because 3MF uses decimal coordinate serialization. Tolerance-based matching
resolves this without modifying meshes. Both formats were independently checked.
Native-versus-mesh volumes differ by less than 0.057 percent.

Each native fixture has only one downward horizontal face, at bed Z-11 before
export translation. Actual exported skeletons have no above-bed triangle with a
downward normal exceeding the 45-degree overhang threshold. Small negative-Z
normal components on nearly vertical tessellated walls are below 0.000534 of
unit normal, not horizontal bridges. Open frame and crossbars are bed-supported
3 mm high; frame rails are 3 mm wide. No suspended post starts, avoidable bridges,
trapped support or support requirement were found.

All six bores are vertical, 2.4 mm through, with 1.9 mm nominal radial plastic
wall. Independent full-height cylinder intersections return zero plastic volume.
There is no blind bore roof to bridge. These are loose dummy-test clearances,
not guaranteed as-printed M2 fits or heat-set insert pockets. Do not force a pin,
insert, drill or tighten guessed patterns.

Four 0.01 mm-thick section probes at Z-10.99, -8.05, -7.95 and -0.02 confirm
constant material beneath every seat: 25.6668 mm2 for each annular post,
19.6350 mm2 fan rest, 102 mm2 USB rail and 54 mm2 audio rail. Seat tops are all Z0,
11 mm above bed. Fixture dependency leaves are only native boxes/cylinders used
for plastic and subtractive tools, not purchased metal references.

## Changed base and nonblocking accuracy observation

The actual 02 export is one watertight, consistently oriented component,
145.75 x 242 x 29 mm, minimum XYZ0. With brim it is 155.75 x 252 x 29 mm,
only 4 mm total nominal Y margin. Its existing full-case bridges/features were
not approved by this dummy-only review. Do not infer full-case supportlessness
from the three skeleton results.

Local actual-base differences are additive only, with no removed old material.
Fan/USB/audio additions are respectively 157.0796/806.5/432.0 mm3.
Their primitives positively overlap the existing floor by
1.9635/10.2/5.4 mm3, respectively. Their only downward horizontal faces are at
Z-8.1, buried 0.1 mm into the existing floor. No new unsupported start is found.

**Nonblocking observation P1, USB nominal primitive is not the final case seat.**
`DaughterUsbWindow` clips 9.5 mm3 from `UsbFarEdgeSeat` in the finished BaseRight:
X284..284.5, Y97..116, Z-1..0. Thus the finished case's top bearing is **92.5 mm2**,
not the nominal primitive/skeleton's 102 mm2. Over that 19 mm length the top
rail is 1.5 mm wide rather than 2 mm. The cut retreats at the top and introduces
no underside overhang. Root support remains continuous. This is not a printing
blocker for detached loose nonconductive-dummy preparation, but the skeleton is
not an exact final-case contact-surface coupon. Before claiming identical case
bearing or populated fit, report the final Boolean-clipped seat and assess the
reduced real underside land. Smallest useful correction now is an evidence/
contract clarification; any future geometry change belongs in a new revision.
No frozen files were edited to address this observation.

## Physical gates and ABS limitations

- Slice the selected detached fixture with black ABS, at most 0.20 mm layers,
  5 mm brim and actual P2S exclusions. Inspect first-layer continuity, wall paths
  and bore perimeters. Ordinary 0.4 mm-class extrusion should resolve these
  walls, but nozzle/line width was not independently established.
- Use material-maker/printer-approved ABS settings and ventilation. Long narrow
  open rails can still curl or shrink. Inspect flatness and measure printed
  hole spacing/diameters before trusting registration. Do not rescale trusted
  measured PCB geometry to compensate for an uncalibrated print.
- Measure stationary fan casing land, both fan ears, daughterboard holes and
  bare underside land before any gentle unpowered OEM fit. These prints are
  separate dummy tools, never in-case spacers or running-fan stands.
- Actual fastener/insert stock, populated cold fit, ribbon/cable reach and
  OEM cooler mounting/seals remain gates. USB's estimated board remains tangent
  to the right wall, not positively clear. No functional or thermal approval
  follows from this digital print review.

## Evidence and execution

- `v22-r1-printing-mesh.py`, `-mesh.json`, `-mesh.log`: independent binary-STL,
  3MF XML, topology/winding, coordinate comparison and fingerprint evidence.
- `v22-r1-printing-native.py`, `-native.json`, `-native.log`: native read-only
  geometry, bore, seat-root, clipped-seat and bounded base probes.
- `v22-r1-printing-commands.txt`: shell commands executed and inspection scope.
- Inspected `v22/reviews/iteration-1-checks.zip`, including the full 62-test
  successful run in 535.118 seconds and real private-GUI four-test success.
  Also read `.local/gui-v22-views/results.json` and the private-copy macro log:
  passed, canonical native unchanged. No full suite or GUI was rerun.
- All native probes used the shared flock lock, imported FreeCAD before Mesh,
  and capped OMP/OpenBLAS at two. No CAD recompute/save, regeneration, candidate
  edits, Git mutation, GUI, user desktop or preferences changes were performed.
