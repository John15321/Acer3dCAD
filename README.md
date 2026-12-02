# Acer laptop homelab enclosure

**Implementation status: v7 first-fit prototype for black ABS and purchased metal heat-set inserts. Insert dimensions are provisional. Physical fit and thermal performance are unverified.** The measured v4 motherboard is preserved; unmeasured hardware and ports remain estimates.

Open **[v7/acer-homelab.FCStd](v7/acer-homelab.FCStd)** in FreeCAD. It opens with the lid and lid joiners hidden so the copper heat pipe is visible. Motherboards are green, the CPU/contact face and radiator are silver, inserts are brass/gold, and the shell is medium grey for visibility. Grey case surfaces and blue joiners/strap are CAD identification colours; all printed case parts still use black ABS. To close the view, select the two lid halves and two lid joiners under **PrintedParts**, then press Space to show them.

**If the document is already open, close and reopen it to load the corrected colours. Save any in-memory edits separately first.** The grey-display bug was in saved GUI metadata, not your viewer settings. Colours and visibility are now tested in the actual FreeCAD GUI, including save/reopen, without using your desktop windows.

**Before printing the case, match the insert dimensions and print [the ABS insert-fit coupon](v7/print/07-fastener-test.3mf).** The design currently assumes M2 inserts of 3.2 mm OD x 3 mm length and M3 inserts of 4.6 mm OD x 4 mm length. These are not universal specifications. See [assembly and coupon instructions](docs/enclosure.md).

The [lightweight alignment skeleton](v7/print/11-motherboard-alignment-skeleton.3mf) remains geometrically identical to v5, so the existing print still checks the same outline and five mounting centres. All v5 and v6 files are preserved. All print exports fit the P2S's 256 x 256 x 256 mm build volume.

| Deliverable | Location |
|---|---|
| Editable FreeCAD assembly | `v7/acer-homelab.FCStd` |
| Exchange assembly, including non-printable metal insert references | `v7/acer-homelab-assembly.step` |
| Blender inspection scene (lid hidden) | `v7/acer-homelab.blend` |
| Print-oriented 3MF parts and fit tests, with STL alternatives | `v7/print/` |
| Standalone alignment skeleton CAD | `v7/motherboard-alignment-skeleton.FCStd` |
| Alignment skeleton preview | `v7/alignment-skeleton.png` |
| Open-case plan | `v7/open-case-plan.svg` |
| Rendered CAD views | `v7/open-case.png`, `v7/closed-case.png` |
| Verified native FreeCAD viewport | `v7/freecad-colours.png` |
| Geometry and mesh validation results | `v7/validation.json` |
| Dimensions used for this revision | `v7/parameters.json` |
| Rebuild macro | `cad/BuildHomelab.FCMacro` |
| Default dimensions for rebuilding | `cad/parameters.json` |

The original `v4/` and photo directories are unchanged.

The 3MF files contain only the individual printable plastic part, not screws or metal inserts, and are not preconfigured Bambu Studio projects. Select your P2S and actual ABS profile. The [specialist review](docs/specialist-review.md) records v6 only, not approval of the new v7 insert design.

![Open-case preview](v7/open-case.png)
