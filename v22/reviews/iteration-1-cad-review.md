# V22 iteration 1: independent parametric CAD/interchange review

**Verdict: `no-blocking-findings`.**

**Milestone: DETACHED UNPOWERED NONCONDUCTIVE-DUMMY SKELETON PREPARATION only.**
This is not approval for real populated installation, fan operation, powered
testing or unattended service.

## Exact candidate

- Candidate SHA256: `04961b6ec1806db8400f1ed2d6b52a79e4deb44603fbb33d097bee3bbd536d14`
- Native assembly SHA256: `d5f4e8845ca4ad66825711b7fb9a80416869d2e4d1f72dda25dc8e86f78d5db3`
- Generator SHA256: `5b82b5e8fcb8d4a48ed1fd564dfaf926dcd53f2e284fb0d7a94255350b1fd072`

Independent read-only review of the handoff, v22 contract, manifest,
verification, support audit and relevant generator/test/export source.
Probe scripts wrote only prefixed ignored review evidence and named review
copies. Every native invocation used the requested shared `flock`, Flatpak
Python, FreeCAD-before-Mesh imports and two-thread OMP/OpenBLAS limits.
No canonical save, regeneration, full-suite rerun, GUI interaction, preferences
change or Git state change was performed.

## Independent results

- All **96 candidate fingerprints**, the aggregate digest, all **eight archived
  source members** and all **943 v4-v21 historical fingerprints** match.
  Only existing STL02 changed; the other 23 old STLs are byte-identical.
  `cad/gui_state.py` is also byte-identical to its v21 archived source.
- Measured v4 board shape is unchanged by bidirectional native difference.
  Original pipe differs only by its declared source-Z translation. Source
  rotation/translation is correct: 180 degrees about X, Y translated 135 mm.
  Source sketch geometry/constraint counts match. The probe records all five
  measured mount centres. **91 prior native objects**, including hardware,
  mounts, corner support and earlier fixtures, have zero bidirectional
  volumetric difference in global coordinates. BaseRight has no removed
  material and no added material outside the three declared seats.
- Actual native bearing areas reproduce **19.634954, 102 and 54 mm2** for
  fan/USB/audio. All three top faces are Z0. The fan rest is centred
  (195,30), radius 2.5 mm. Rails match the documented XY extents.
  Minimum nonbearing hardware distances are respectively **5.239560 mm**
  (pipe), **1.6 mm** (USB socket) and **0.8 mm** (audio jack). All sampled
  hardware neighbors have positive clearance and no penetration.
- Each new skeleton is one valid solid, spans Z-11..0 and has no material
  outside columns grown from its actual bed faces. Two 2.4 mm through bores
  coincide with the corresponding case fastener centres, without insert
  references or forced pins. The source reuses native case seats and explicit
  expression-linked bed feet.
- Main assembly review-copy edits, radius 2.5 to 2.7 mm and inset 0.5 to
  0.8 mm, changed all seven affected solids. All remained valid single solids.
  Save/reopen retained edits; revert/save/reopen restored all seven with
  zero bidirectional volumetric difference.
- All three standalone FCStd files match their assembly fixtures and have
  editable native dependencies, without motherboard/metal-insert objects.
  Separate saved round trips exercised fan offset -26 to -25.5 mm and each
  daughterboard inset 0.5 to 0.8 mm. Edited geometry persisted; every restored
  fixture has zero bidirectional volumetric difference.
- All **27 actual STL/3MF pairs** are connected watertight positive-volume
  meshes, have millimetre 3MF units, identity build transforms, bed Z0 and
  fit the nominal 256 mm XYZ envelope. Independent spatial triangle mapping
  confirms matching surfaces and winding without assuming triangle or vertex
  order. Maximum mapped vertex difference is **0.000701 mm**, below the
  0.002 mm comparison tolerance. STL02 and the three new STLs additionally
  match independently tessellated, bed-oriented native geometry.
- Bounded STEP audit maps **76 installed solids to 76 expected native solids**,
  with no detached fixtures or routing keepouts. STEP is valid. Maximum mapped
  bounds error is 8.50e-12 mm and sampled bidirectional surface distance
  9.24e-12 mm. This is a bounded surface sample, not exhaustive equivalence.
  The maximum relative mass-integration difference, 2.14e-5, is not treated as
  a geometric failure.

Archived `iteration-1-checks.zip` confirms 62 tests passed in 535.118 seconds
and four actual private-GUI persistence tests passed. The separate view-macro
log and result record confirm its private-copy pass. These are inspected
implementer evidence, not newly executed GUI tests or reviewer screenshot
inspection. The final review-evidence ZIP was not yet present; it is not one
of the 96 frozen candidate files.

## Reproducible defects

None found within this CAD/interchange review and the named limited milestone.

## Physical gates, not CAD defects

Measure actual stationary fan underside land, daughterboard bare land/flatness
and all photo-estimated hole patterns before populated contact. Confirm actual
stock, OEM brackets, cooler mounting/preload/seals, cable reach and insulating
interfaces. Existing USB board-to-wall tangency remains unvalidated insertion
clearance, not permission to force a board or move authoritative geometry.
Actual slice/brim/exclusion checks precede printing. Real unpowered cold fit
must precede any separately reviewed supervised thermal testing.

## Reproducible evidence

All paths are relative to the repository:

- `.local/v22-r1-cad-hashes.py`, `-hashes.json`, `-hashes.log`
- `.local/v22-r1-cad-probe.py`, `-numeric.json`, `-probe.log`
- `.local/v22-r1-cad-mesh-faces.py`, `-mesh-faces.json`, `-mesh-faces.log`

The native probe is reproducible with:

```sh
flock .local/v22-native-review.lock flatpak run --command=sh org.freecad.FreeCAD -c \
  'PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/freecad/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python "$1/.local/v22-r1-cad-probe.py"' \
  sh "$PWD"
```

Named edit copies and their backups were removed after successful verification;
the bounded numeric records and probe sources retain the evidence.
