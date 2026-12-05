# Independent v23 R1 3D-printing review

## Identity, milestone and verdict

- Candidate SHA256: `05426aaee144d81095c717a060a54089a2fa3fea037ffaa3fccb2817256a3239`.
- Independently recomputed the digest of the sorted compact JSON file map. All 97 listed files match their SHA256.
- Native SHA256: `6c70f53808ec7ab2741fbd6f562f9d7c7583d2667aae745ef805ba97484b1fc8`.
- Generator SHA256: `848aedd0eb47cf13aea46eff1145f39bf018229bb1e56da3ba4e873a70a5ef35`.
- **Exact milestone:** detached, unpowered fan/USB/audio skeleton preparation using nonconductive dummies only. Not populated clamping, fan operation, full enclosure production approval or powered approval.
- **Verdict: `no-blocking-findings` for that milestone only.**

## Independent evidence

Read the shared handoff, v23 contract, specialist brief, candidate manifest, verification, validation, support audit, relevant generator construction/export paths and parameters. Inspected existing native USB fixture/clearance captures without opening a GUI. Implementer test counts are context, not independently rerun evidence.

The bounded native probe opened v23 and v22 read-only under the specified Flatpak environment and serialization lock. No canonical document was saved, generator executed, GUI launched, full suite run or Git mutation performed.

### Actual oriented exports

All 27 actual STLs independently have one connected component, closed-solid status, positive signed volume, zero minimum XYZ and fit the nominal 256 mm XYZ envelope with 5 mm added on each XY side.

Critical STL and 3MF pairs 02, 11, 23, 24 and 25 each have one closed component, equal triangle counts and identical oriented triangle connectivity after nearest-vertex mapping. Maximum format-coordinate difference is below 0.0007 mm overall and 0.000071 mm for the three component fixtures. This is format precision, not an exact-coordinate/byte equality claim. All five 3MFs explicitly use millimetres and contain only model/relationship/content-type entries, with one build item. They do not contain a printer profile, exclusions or G-code.

| Print | Actual STL XYZ, mm | XY including 5 mm brim, mm | Actual flat-bed triangle area, mm2 |
|---|---:|---:|---:|
| 02 base right | 145.750 x 242.000 x 29.000 | 155.750 x 252.000 | 34421.04 |
| 11 retained motherboard fixture | 216.100 x 141.000 x 8.600 | 226.100 x 151.000 | 1718.40 |
| 23 fan skeleton | 79.200 x 78.153 x 11.000 | 89.200 x 88.153 | 1479.24 |
| 24 USB skeleton | 26.200 x 68.200 x 11.000 | 36.200 x 78.200 | 763.19 |
| 25 audio skeleton | 24.200 x 42.200 x 11.000 | 34.200 x 52.200 | 535.19 |

The tessellated fan extent is slightly smaller than its 78.2 mm native bound, as expected from curved-edge tessellation. It is not a scaling change.

### Starts, connectivity and the v23 delta

- Each native component fixture is valid and exactly one solid, with bottom Z=-11 and seats at Z=0. Extruding every actual native bed-contact face upward leaves **0 mm3** of fixture outside those columns for each fixture. There are no non-bed downward native faces with normal Z below -0.5. Actual fixture meshes have no non-bed downward facets with normal Z below -0.1. Tiny cylinder tessellation slopes are not unsupported starts. Flat, open-side-up printing needs no newly introduced bridge or trapped support.
- Native USB rail bearing independently measures **102.0 mm2 raw and 92.5 mm2 installed**, with **92.5 mm2** in the fixture. The case and fixture rail solids match in both Boolean directions. The clipped 19 mm segment has **1.5 mm remaining width**. It narrows at its upper portion, rather than starting in air. The 9.5 mm3 fixture removal matches the existing USB port tool, not a detached mesh fragment.
- Both clearance bores in each component fixture have radius **1.2 mm**, vertical and open through the bottom. They are clearance holes, not heat-set pockets. At 3.1 mm post radius their nominal radial plastic thickness is 1.9 mm. No insert installation or load-bearing fastener qualification is inferred.
- Base-right remains one valid solid. Its delta is removal only: **554.952 mm3**, all inside the local wall-relief tool. Removal bounds are X285.0..285.6, Y59.4..121.6, Z-0.6..18.0. The relief tool reaches Z18.1 above the Z18 wall top, so it leaves no new roof. Independently measured board-to-wall distance is **0.6 mm**, with **2.4 mm** outer wall remaining in the relieved band.
- Rehashed existing v22/v23 STLs: only 02 and 24 differ; **25 others are byte-identical**. Fan and audio native fixture differences are 0 mm3 in both directions. The reported complete 1038-file historical freeze was not independently repeated in this focused review.

Existing base-right underside features still include overhangs around inherited joints and holes. This review does not certify the full shell as support-free or authorize its production print.

## Blocking defects

**None found for the named detached dummy-preparation milestone.**

## Required slicer and physical gates, not geometry blockers

1. Use black ABS and layers no higher than **0.20 mm**. In the actual P2S profile inspect every layer, both 2.4 mm bores, continuous extrusion in the 1.5 mm clipped rail and full first-layer contact. Check actual nozzle/line widths rather than assuming a wall count. Do not generate automatic supports inside the bores or across open fixture spaces without reviewing their removal.
2. Verify actual plate exclusions, purge/prime structures and toolhead clearance with a **5 mm brim**. A centered 242 mm-deep base plus brim is 252 mm, only **2 mm nominal margin per edge**. Nominal XYZ fit is not proof of usable slicer placement. Component fixtures have ample nominal margin, but no actual P2S slice/profile was supplied or run.
3. ABS shrinkage, rail curl and bed lift remain unmeasured. Use the enclosure/material/plate settings appropriate to the actual printer and filament and suitable ventilation. Inspect flatness and hole spacing after cooling before even dummy fitting. Brim does not guarantee a straight rail. Calibrate process/coupons, never rescale the trusted measured PCB to conceal shrinkage.
4. The thin 11 mm-tall USB rail is suitable only as a gentle provisional seat here. Do not flex it to force alignment or use it to react plug insertion, cable loads or clamping torque. Real underside lands, provisional hole centres, board/connector edges and solder protrusions require measurements before populated cold fit.
5. Skeleton through bores do not qualify the case's blind insert pockets. Actual insert/screw stock, installation coupon, underside clearance and remaining pocket floor must be validated separately. Do not heat-set inserts into these skeletons.
6. No populated clamping, fan operation, powered/thermal testing or unattended use is approved. Do not stack duplicate fixtures inside the case. Preserve OEM cooler mounting/preload/seals; unpowered populated cold fit and supervised thermal comparison are later independent gates.

## Optional and evidence limitations

- Keep the successful P2S slice and cooled dummy-fixture measurements tied to this digest when available.
- `v23/review-evidence.zip` was not present at review time. It is outside this 97-file candidate manifest. This is an evidence-packaging observation, not a geometry blocker; I did not reconstruct or run private prior-session scripts.
- No empirical ABS print, actual slicer exclusion placement or hardware fit was claimed.

## Reproducible review artifacts

- `.local/v23-r1-printing-probe.py`
- `.local/v23-r1-printing-probe.log`
- `.local/v23-r1-printing-probe.json`
- `.local/v23-r1-printing-identity.json`

Native probe invocation:

```sh
flock .local/v23-native-review.lock flatpak run --command=sh org.freecad.FreeCAD -c 'PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/freecad/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python "$1/.local/v23-r1-printing-probe.py"' sh "$PWD"
```
