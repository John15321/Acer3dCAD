# Acer laptop homelab enclosure

**Implementation status: v10 adds low-filament lid-joint tests to the layer-aware enclosure prototype. Black ABS and purchased metal heat-set inserts are intended. Insert dimensions are provisional. Physical fit and thermal performance are unverified.** The measured v4 motherboard is preserved; unmeasured hardware and ports remain estimates.

Open **[v10/acer-homelab.FCStd](v10/acer-homelab.FCStd)** in FreeCAD. It opens with the lid hidden so the copper heat pipe is visible. Motherboards are green, the CPU/contact face and radiator are silver, inserts are brass/gold, and the shell is grey for visibility. These are inspection colours; all case parts still use black ABS. Show the two lid halves under **PrintedParts** to close the view.

**If the document is already open, close and reopen it to load the corrected colours. Save any in-memory edits separately first.** The grey-display bug was in saved GUI metadata, not your viewer settings. Colours and visibility are now tested in the actual FreeCAD GUI, including save/reopen, without using your desktop windows.

**New lid test:** the base coupon did not represent the thinner lid lip. Print the new lid **[left](v10/print/12-lid-seam-coupon-left.3mf)** and **[right](v10/print/12-lid-seam-coupon-right.3mf)** pieces, plus the base **[left](v10/print/06-seam-coupon-left.3mf)** and **[right](v10/print/06-seam-coupon-right.3mf)** pieces, before the full enclosure. The lid pair uses about 3.31 cm3 of solid plastic and is cropped directly from the actual lid. See [test settings, assembly and review status](docs/fit-coupons.md).

**Layer-aware seam:** the v9 case geometry is unchanged. At **0.20 mm maximum layer height**, the sloped X gap is 0.65 mm, leaving 0.25 mm fitting allowance after two independent modelled layer steps. CAD faces stay smooth; the slicer creates the steps. A visible join line remains. See the [layer-clearance model](docs/layer-aware-seam.md).

Match your inserts using [the ABS insert-fit coupon](v10/print/07-fastener-test.3mf). Defaults remain M2 3.2 mm OD x 3 mm and M3 4.6 mm OD x 4 mm, not universal specifications. The [alignment skeleton](v10/print/11-motherboard-alignment-skeleton.3mf) keeps the existing geometry; its small physical-fit corrections are deferred. V4-v9 deliverables are preserved. All print exports fit the P2S's 256 x 256 x 256 mm build volume.

| Deliverable | Location |
|---|---|
| Editable FreeCAD assembly | `v10/acer-homelab.FCStd` |
| Exchange assembly, including non-printable metal insert references | `v10/acer-homelab-assembly.step` |
| Blender inspection scene (lid hidden) | `v10/acer-homelab.blend` |
| Print-oriented 3MF parts and fit tests, with STL alternatives | `v10/print/` |
| Standalone alignment skeleton CAD | `v10/motherboard-alignment-skeleton.FCStd` |
| Alignment skeleton preview | `v10/alignment-skeleton.png` |
| Open-case plan | `v10/open-case-plan.svg` |
| Rendered CAD views | `v10/open-case.png`, `v10/closed-case.png` |
| Verified native FreeCAD viewport | `v10/freecad-colours.png` |
| Exploded base and lid joint details | `v10/seam-detail.png`, `v10/lid-seam-detail.png` |
| Geometry and mesh validation results | `v10/validation.json` |
| Dimensions used for this revision | `v10/parameters.json` |
| Rebuild macro | `cad/BuildHomelab.FCMacro` |
| Default dimensions for rebuilding | `cad/parameters.json` |

The original `v4/` and photo directories are unchanged.

The 3MF files contain only the individual printable plastic part, not screws or metal inserts, and are not preconfigured Bambu Studio projects. Select your P2S and actual ABS profile. All three [v10 specialist reviews](docs/fit-coupons.md#specialist-review) clear the first actual base-and-lid coupon tests only. See [assembly instructions](docs/enclosure.md). Reviews recorded for v6-v9 remain historical and milestone-specific.

![Lid joint test, exploded in its printing orientation](v10/lid-seam-detail.png)
