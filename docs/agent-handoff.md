# Agent handoff

**Status:** v23 adds 0.6 mm nominal USB-board wall clearance through a top-open
local relief, keeping all hardware positions unchanged. USB skeleton 24 now
matches the finished case's clipped far-edge rail. V22's fan/daughterboard
seats and three separate low-filament skeletons are retained. V21's measured
SSD-side corner support is retained. Read the exact candidate's verification
and specialist records. The physical milestone remains detached, unpowered
nonconductive-dummy preparation, not populated installation or powered/thermal
approval. V4-v22 artifacts are unchanged. V21/v22 were backed up on `main`
in commit `7cd5f79`. Publication is authorized for the current task.

V23 passed 64 headless tests in 549.724 seconds, four actual private-GUI tests
and the view macro on an isolated copy. Three independent specialists found
no blockers for detached, unpowered nonconductive-dummy skeleton preparation.
Exact candidate-bound verdicts are in its specialist records.
V22 passed 62 headless tests and four private-GUI tests.
All 1038 v4-v22 artifact fingerprints were frozen before v23 edits.

## Start here

Read `README.md`, [the v23 fit contract](usb-clearance-v23.md),
[`v23/verification.json`](../v23/verification.json) and
[`v23/specialist-review.json`](../v23/specialist-review.json).
Inspect the working tree before changing anything. Open
[`v23/acer-homelab.FCStd`](../v23/acer-homelab.FCStd) for the latest editable
assembly. `freecad-fan-seats.png` and `freecad-daughterboard-seats.png` show
the case supports with hardware hidden; `freecad-*-skeleton.png` shows the
three new fixtures. Each also has a small standalone parametric FCStd.

Prints 23/24/25 are the fan/USB/audio skeletons, about 5.2/3.7/2.5 g solid
ABS before brim. All are 11 mm high with 2.4 mm through bores, not insert
pockets or forced locating pins. They share native case-seat expressions.
Full-height feet under posts/rails ensure bed-supported growth. Both board
rails assume 2 mm of bare underside land, with 0.5 mm edge inset. The fan
rest is at nominal `(195,30)`, radius 2.5, below stationary casing only.
Measure those lands, guessed holes and actual hardware before populated fit.
`UsbBoardWallClearance` now controls top-open local inner-wall relief, not
board movement. Default clearance is 0.6 mm, leaving 2.4 mm outer wall.
Actual hardware edge/connector dimensions and populated insertion need measurement.
The attached USB socket hits the port-window roof during a straight vertical
insertion. Verify a measured offset/tilt route with a nonconductive assembly
dummy before populated installation; the wall relief clears only the bare board.
Use `support-audit.json` for net installed bearing. Raw construction-seat
probes include material later removed by insert bores and port cuts: the USB
rail has 102 mm2 nominal bearing, 92.5 mm2 after case cuts. V23's detached
USB skeleton now shares that cut rail, but its through bores intentionally
do not replicate insert pockets. It is not a full port or case-insertion test.

The corner's measured open semicircle is centred at `(3.14,135)`, radius 1.6 mm.
Its new blind-M2 support ends at the existing Z-1 board seat. `CornerSupportRadius`
is editable; the default is 3.1 mm. Coupon 22 is an exact 8 x 10 mm left-base crop.
It is not a sixth closed board hole or a change to the five-pin skeleton. Verify
insulating washer land and real underside components before populated fit.
Start v24 for future geometry changes; active `cad/` output paths target v23.

V21 passed 60 headless tests and three real GUI tests. Its three independent
specialists found no blockers for detached edge-notch dummy-coupon preparation.
All 943 v4-v21 deliverable fingerprints were frozen before v22 changes.

Historical v20 review: all three independent specialists found no blockers for
its limited milestone. V20 passed 58 geometry/export tests and three actual
private-GUI tests. It has
23 matching plastic STL/geometry-only 3MF pairs. Compared with v19, only existing
`02-base-right.stl` changed, coupon 21 was added and 21 other STLs are byte-identical.
782 earlier artifact fingerprints were preserved.

The v21/v22 backup is `7cd5f79`, following startup docs `2c9d0fd`,
design/evidence backup `a86aeba` and bulk backup `e5f2316`.
Check Git rather than assuming HEAD. Review archives
use Git LFS through `.gitattributes`; the public repository contains large files.
A pointer file is not the actual review ZIP. Do not publish device identifiers,
credentials or unredacted label close-ups in new evidence.

## Where things live

| Path | Purpose |
|---|---|
| `v4/v4.FCStd` | Trusted measured board and original cooler source |
| `IMGS_OG/` and other original image directories | Hardware photo evidence; inspect repository inventory |
| `cad/parameters.json` | Editable nominal dimensions, mm |
| `cad/build_homelab.py` | Native CSG, spreadsheet expressions, checks and exports |
| `cad/gui_state.py` | Tested native appearance/visibility serialization |
| `cad/test_homelab.py` | Headless geometry, persistence and export regression suite |
| `cad/test_gui_colours.py` | Four actual GUI tests, called through its `run()` function |
| `cad/render_previews.py` | FreeCAD preview-mesh export and Blender rendering |
| `cad/BuildHomelab.FCMacro`, `cad/PrepareViews.FCMacro` | GUI build/view macros; the latter saves the document |
| `v23/build-sources.zip`, `v23/review-candidate.json` | Frozen source snapshot and candidate fingerprints |
| `v23/reviews/` | Candidate/check archives and readable specialist reports |
| `v23/review-evidence.zip` | Probes, logs, GUI harness and historical fingerprints; archive rule uses LFS |
| `docs/` | Revision contracts and physical gates; older conclusions can be superseded |

Use the frozen source archive to reproduce an old revision. Do not overwrite
the active `cad/` files just to inspect historical code.

## Dimensional authority and corrected assumptions

The measured board footprint is 210.1 x 135 mm. Preserve its sketches, pads and
five mounting centres. In assembly XY the centres/diameters are approximately
`(3,39.8,3)`, `(10,39.8,2.5)`, `(92.46,3.31,3)`,
`(99.46,3.31,2.5)`, `(182.73,119.71835030889156,4)`.
The original pipe is translated about -3 mm in source Z to the CPU face, without
changing shape or XY routing. `SourceHardware` rotates 180 degrees about X and
translates Y by 135 mm, CPU-side up. PCB substrate and attached modeled features
have different Z bounds; do not treat the whole body's box as substrate thickness.

The OEM main SSD socket stays on the motherboard. Its photo-informed default is
2242 on a longer silver carrier, not an 80 mm card. Main mounting supports
2230/2242/2260/2280, with 12/18/20 mm successive anchor spacing and only one
installed movable M2 riser. No 22110, secondary SSD bay or Wi-Fi adapter capability
is claimed. The 61 mm rails have deliberate 10/9 mm end exclusions within an
80 mm allowance. See [v19 corrections](main-ssd-only-v19.md).

Wi-Fi points toward the heat pipe, negative Y. V20's estimated mouth is
`(160.5,114)`, card bounds X149.5..171.5/Y85.5..115.5/Z4..5, with 1.5 mm insertion
and an open tail notch at `(160.5,85.5)`. A right-base boss ending Z-2 supports
a purchased 6 mm M2 riser, replacing the floating OEM-post assumption.
The boss clears the measured board by 2.69 mm, not necessarily omitted OEM
brackets. Coupon 21 is a detached 16 x 16 mm tail-fastener crop, not the removed
secondary SSD fixture or an installed part. Seat height, antenna routing,
insertion angle and real stock still need measurement.

The largest of the four grey ports is the damaged RJ45. Charging is beside it;
do not reintroduce the rejected external charging pod. The pictured eight-contact
black block is the remaining OEM RJ45 bottom/contact carrier. The three-piece
[v17 guide/lid/catch](rj45-serviceable-v17.md) is a detached spare-plug bench
prototype, not a functional repair or permission to insert over exposed pins.

Photo registration uses three trusted board holes, with approximate manual pixel
observations. Read `v20/photo-placement.json` and `wifi-photo-placement.json`.
The 2.5 mm regression bound is not a manufacturing tolerance. Mask labels before
publishing crops; never alter measured geometry to match perspective.

## Tooling and tested invocations

The working environment is a shared Fedora GNOME laptop, not a disposable
sandbox. Tested applications are FreeCAD Flatpak `org.freecad.FreeCAD` 1.1.4,
Blender Flatpak `org.blender.Blender` 5.1 and Bambu Studio
`com.bambulab.BambuStudio`. Git, Git LFS, `gh`, host Python and `uv` are available.
Recheck installed versions when necessary; do not update shared tools casually.
Use `uv` for new Python dependency management. Host Python is useful for JSON,
ZIP, hashing and Pillow photo work, not FreeCAD imports.

Use the FreeCAD Flatpak's own Python/native libraries. Import `FreeCAD` before
`Mesh`. Keep OMP/OpenBLAS and Blender at two threads. From the repository root,
the existing read-only regression suite runs as follows:

```sh
ROOT="$PWD"
flatpak run --command=sh org.freecad.FreeCAD -c \
  'PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/freecad/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python "$1/cad/test_homelab.py"' \
  sh "$ROOT"
```

For focused checks, append unittest selectors to the Python invocation, such as
`HomelabGeometryTests.test_wifi_has_a_floor_supported_riser_not_a_floating_oem_post`.
No pytest environment or host FreeCAD package is needed.

**Do not run a build or render against frozen v23.** First retarget the output
paths in `build_homelab.py`, `test_homelab.py`, `test_gui_colours.py`,
`render_previews.py` and `PrepareViews.FCMacro` to the new revision. Update labels,
evidence paths and the GUI capture macro consistently. Then these are the
established build/render commands, not automatic startup steps:

```sh
ROOT="$PWD"
mkdir -p .local/cad-session
flatpak run --command=sh org.freecad.FreeCAD -c \
  'PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/freecad/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python "$1/cad/build_homelab.py"' \
  sh "$ROOT"
flatpak run --command=sh org.freecad.FreeCAD -c \
  'PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/freecad/lib OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python "$1/cad/render_previews.py" --export-meshes "$1/.local/cad-session/preview-meshes.json"' \
  sh "$ROOT"
flatpak run org.blender.Blender --background --threads 2 \
  --python "$ROOT/cad/render_previews.py" -- \
  --render-meshes "$ROOT/.local/cad-session/preview-meshes.json"
```

The current checkout also has ignored `local-scripts/cad-handoff-check.sh` with
read-only startup checks and an explicit test mode. Ignored helpers are not
available in a fresh clone: recreate user-run scripts from these examples under
`local-scripts/`. Never put them in OS temporary directories.

### Actual GUI checks without touching the desktop

The successful path was a separate native FreeCAD process on an owned private
Xvfb display, with isolated HOME/XDG directories, user/system configuration,
Xauthority and software rendering. Host `Xvfb`/`xvfb-run` were not on PATH at this
handoff; the prior session used a privately extracted Xvfb executable. `xauth`
was installed. Neither that binary runtime nor the old session directory is a
portable repository dependency.

Recover the tested harness from `v23/review-evidence.zip` members
`session/run-private-freecad-gui.py` and `session/CaptureV23.FCMacro`, after
checking the ZIP is materialized. Adapt their hardcoded repository, private
workspace, Xvfb binary and revision paths into a new ignored workspace. Supply
a working Xvfb runtime and xauth. The runner's non-native branch refers to an
unarchived `freecad-gui-entry.py`; use/adapt its native `.FCMacro` branch instead.
Do not run the archived scripts unchanged against old absolute paths or a frozen revision.

The native macro calls `cad/test_gui_colours.py`'s `run(private_result_directory)`
and captures actual viewports without saving canonical documents. Inspect
`results.json` for four tests/zero failures/errors and any exception file.
Exit code zero alone is insufficient. Verify the owned display is ready before
launch and clean up its process. Qt offscreen alone did not provide the required
OpenGL viewport. Do not invoke GUI macros on the user's display.

## Iteration and verification discipline

Freeze historical revision bytes before editing. Start a new revision and keep
measured geometry separate from editable estimates. Use native helpers and
spreadsheet expressions, not repaired meshes or invented OEM attachments.
Small fit coupons precede full shells. The printer is a Bambu P2S,
256 x 256 x 256 mm; intended filament is black ABS, while grey CAD is inspection
colour. Use at most 0.20 mm layers for the existing layer-aware joints.
Account for actual brims/exclusions: a 5 mm brim makes the 242 mm base depth
252 mm, leaving little usable-plate margin.

Run the smallest relevant tests, then the existing full geometry/export suite
and actual GUI tests where required. Check valid intended solid counts,
positive minimum distances, bearing/load paths, complete screw/insert stacks,
saved edit/recompute/reopen/revert and restored shape equality. Check actual
oriented STL/3MF bounds including minimum Z, connectivity, watertightness and
matching geometry. STEP includes installed hardware/plastic, not bench fixtures
or routing keep-outs. Geometry-only 3MF is not a Bambu profile or G-code.

For substantive printable/mechanical changes, use three independent reviewers:
FDM printing, parametric CAD/interchange, mechanical/thermal integration.
Give them the exact candidate/file hashes, assumptions, tests and narrow next
milestone. Keep the candidate frozen during review; fix valid findings and
recheck with the same reviewers. Do not reuse v20 approvals for changed design
or impersonate missing reviewers. Schedule monitoring only when requested.
The personal `autonomous-cad-loop` skill is useful if available, but this
repository must remain understandable without it.

Persist source snapshots, candidate manifests, tests, reports and a final
evidence archive in the new revision. Freeze/package scripts are in the revision's
evidence ZIP as examples, with workspace paths that need adapting.
The original chat/session database is not required to resume work.

## Known CAD/tooling traps

For global comparisons, copy an object's shape and assign
`obj.getGlobalPlacement()` to the copy. Do not Boolean infinite datum planes.
An empty Boolean can be a non-null compound without vertices. Zero intersection
does not prove positive clearance or a useful bearing contact.

Native edits can reorder STL facets without changing geometry. Compare native
solids and mesh geometry rather than declaring every byte difference a defect.
3MF ZIP container bytes can also differ with identical model payloads. STEP
round trips need suitable geometric tolerances, not exact mass-property bytes.
Do not strip generated STEP trailing whitespace in frozen artifacts merely to
make a whitespace check pass.

Do not simplify `gui_state.py` casually. Native appearance needs correct property
counts, separate native/GUI payload IDs and native-payload/GUI-XML/GUI-payload
ordering. Metadata or Blender colour is not proof of actual FreeCAD appearance.
Show a visible Body's Tip, hide construction, and use an explicit camera/clipping
range for captures. Not all view providers support Flat Lines.

Blender rendered successfully despite a bundled OCIO profile/library mismatch.
Inspect logs for every saved image and scene; do not modify shared colour
configuration to silence it or claim calibrated colour.

## What remains, and Git boundaries

The next meaningful physical step is measured fastener stock plus a detached
nonconductive-dummy coupon. Populated installation requires socket height,
insertion/removal angle, tail notch, antenna connectors/leads and omitted OEM
structure measurements. RJ45 needs measured surviving-carrier/pin/plug alignment.
Keep OEM cooler mounting/preload/seals; unpowered cold fit precedes supervised
baseline/comparison thermal testing. Nominal CAD clearance is not service approval.

Do not mutate Git without authorization for the current task. The earlier backup
request did not authorize future commits or pushes. When Copilot is authorized
to commit, use `-s --no-gpg-sign` and
`Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`.
For commands the user will execute, default to `-s -S` and write a script under
ignored `local-scripts/`. Do not amend or force-push by default. Preserve the LFS
archive rule and do not silently omit large evidence files.

## Decision log and upkeep

| Decision | Consequence |
|---|---|
| Shared handoff, thin Claude/Copilot entry points | Update this file once, avoid divergent project histories. |
| Freeze reviewed revisions and iterate forward | Physical feedback always names an identifiable artifact. |
| Preserve user-corrected hardware facts | No second SSD bay, relocated OEM SSD socket or invented charging pod. |
| Keep approvals milestone-specific | Digital review never becomes a powered/unattended claim. |

After each delivered revision, update the current revision, relevant contract
links, tooling changes, test results and outstanding physical gates here. Keep
the detailed numerical authority in its revision evidence, not duplicated chat.
