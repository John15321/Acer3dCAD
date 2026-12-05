# Acer laptop homelab enclosure

**New assistant session:** start with [the CAD/tooling handoff](docs/agent-handoff.md).
Repository instructions are in `CLAUDE.md` and `.github/copilot-instructions.md`.

**Current revision: v23 adds positive nominal USB-board wall clearance without
moving hardware.** Open [the editable model](v23/acer-homelab.FCStd).
The new prints are [fan 23](v23/print/23-fan-alignment-skeleton.3mf),
[USB board 24](v23/print/24-usb-daughterboard-alignment-skeleton.3mf) and
[audio board 25](v23/print/25-audio-daughterboard-alignment-skeleton.3mf).
The USB skeleton now reproduces the finished case rail, including its port relief.
See [the clearance/fixture contract](docs/usb-clearance-v23.md),
[verification](v23/verification.json) and [specialist verdicts](v23/specialist-review.json).
V22's fan/board seats and v21's measured corner support are retained. V4-v22 artifacts are frozen.
Start with detached, unpowered dummies, not populated or powered use.

The following v20 layout details remain applicable; v22 preserves its Wi-Fi,
main SSD and RJ45 geometry. The complete latest deliverables are in `v23/`.

Open **[v20/acer-homelab.FCStd](v20/acer-homelab.FCStd)**. The [registered Wi-Fi comparison](v20/wifi-photo-registration.png) shows the placement correction. A low right-base anchor and purchased M2 riser replace the floating OEM standoff assumption. Try [Wi-Fi coupon 21](v20/print/21-wifi-retention-fit-coupon.3mf) only detached, with a nonconductive dummy. Real socket height, antenna routing and omitted OEM structures still need measurement.

Only the main OEM SSD socket supports 2230/2242/2260/2280 mounting. The [v19 second-bay removal](docs/main-ssd-only-v19.md) remains in effect; no Wi-Fi-to-NVMe adapter or 22110 compatibility is claimed. Main fixture 19 remains a detached socket-free dummy test. All v4-v19 artifacts are preserved.

Open **[the standalone editable RJ45 model](v17/rj45-mechanical-prototype.FCStd)**. Print [guide 17](v17/print/17-rj45-OFF-BOARD-guide-PROTOTYPE.3mf), [lid 18](v17/print/18-rj45-OFF-BOARD-lid-PROTOTYPE.3mf) and [catch plate 20](v17/print/20-rj45-OFF-BOARD-catch-plate-PROTOTYPE.3mf) in black ABS after checking insert stock. See [assembly, tuning and physical gates](docs/rj45-serviceable-v17.md), the [photo detail](v17/rj45-photo-detail.jpg) and [exploded native view](v17/freecad-rj45-exploded.png). Never trial-fit this over exposed motherboard contacts.

The previous model mistook the longer silver OEM carrier for an 80 mm card. The [registered photo comparison](v16/ssd-photo-registration.jpg) shows the corrected, provisional 22 x 42 mm card. The measured motherboard and original heat pipe are unchanged. See [placement evidence and physical gates](docs/ssd-placement-v16.md).

Historical Wi-Fi results are recorded in [v20 verification](v20/verification.json) and [specialist verdicts](v20/specialist-review.json). Those approvals do not transfer to later geometry.

The [Wi-Fi detail](v20/freecad-wifi-detail.png), [support with card hidden](v20/freecad-wifi-support.png) and [small coupon](v20/freecad-wifi-fit-coupon.png) are genuine FreeCAD views. The new boss clears the measured PCB by 2.69 mm and supports the purchased riser from below, without PCB drilling. This nominal clearance does not account for unmeasured OEM brackets. The [main SSD detail](v20/freecad-ssd-detail.png) retains its 61 mm rails within an 80 mm allowance. The three RJ45 pieces remain hidden under **FitTests** and deliberately off-board.

V14 completed three printing/CAD/mechanical review rounds for disconnected bench preparation only. Its [final review record](v14/specialist-review.json) supersedes the pending-verdict status in the frozen [three-round contract and charging/RJ45 instructions](docs/three-rounds-v14.md). Historical [v13](docs/card-mounts-and-rj45.md), [fan/cable](docs/cable-and-midmount-ports.md) and [fan photo](docs/photo-informed-fan.md) records remain available.

The DC trial needs **all four** pieces: [panel 13](v14/print/13-dc-jack-fit-coupon.3mf), [frame 16](v14/print/16-dc-frame-fit-coupon.3mf), [cradle 15](v14/print/15-dc-internal-cradle-ESTIMATED.3mf) and [strap 10](v14/print/10-dc-jack-strap-ESTIMATED.3mf). Do not omit the frame from the M2x8 mounting stack. Measure actual parts before using the [SSD guide coupon](v16/print/14-ssd-guide-fit-coupon.3mf).

V17 supersedes the older two-piece RJ45 bench prototypes. Do not mix the old integral-catch guide with the new catch plate. Current contact-carrier photos and plug-seat measurements are still required for a functional repair.

Motherboards are green, the pipe copper, metal covers silver and inserts gold. The grey shell is an inspection colour for black ABS. Actual FreeCAD colours are tested after recompute and save/reopen in a private GUI. Save any in-memory edits separately before reopening a changed file.

**Print small tests first:** the lid **[left](v12/print/12-lid-seam-coupon-left.3mf)** and **[right](v12/print/12-lid-seam-coupon-right.3mf)** pieces and base **[left](v12/print/06-seam-coupon-left.3mf)** and **[right](v12/print/06-seam-coupon-right.3mf)** pieces preserve v10 geometry. The lid pair uses about 3.31 cm3 of solid plastic. See [coupon settings and historical v10 review](docs/fit-coupons.md).

**Layer-aware seam:** joints and clamp datums are unchanged. At **0.20 mm maximum layer height**, the sloped X gap is 0.65 mm, leaving 0.25 mm fitting allowance after two independent modelled layer steps. CAD faces stay smooth; the slicer creates the steps. A visible join line remains. See the [layer-clearance model](docs/layer-aware-seam.md).

Match your inserts using [the ABS insert-fit coupon](v12/print/07-fastener-test.3mf). Defaults remain M2 3.2 mm OD x 3 mm and M3 4.6 mm OD x 4 mm, not universal specifications. The [alignment skeleton](v12/print/11-motherboard-alignment-skeleton.3mf) is unchanged; its small physical-fit corrections are deferred. V4-v13 deliverables are preserved. All exports fit the P2S's 256 x 256 x 256 mm volume, before brims/exclusions.

| Deliverable | Location |
|---|---|
| Editable FreeCAD assembly | `v23/acer-homelab.FCStd` |
| Standalone parametric RJ45 prototype | `v23/rj45-mechanical-prototype.FCStd` |
| Exchange assembly, excluding bench/clearance references | `v23/acer-homelab-assembly.step` |
| Fresh Blender inspection scene | `v23/acer-homelab.blend` |
| Twenty-seven plastic 3MF/STL pairs | `v23/print/` |
| Unchanged motherboard skeleton CAD | `v23/motherboard-alignment-skeleton.FCStd` |
| Parametric fan and small-board skeleton CAD | `v23/fan-alignment-skeleton.FCStd`, `v23/usb-daughterboard-alignment-skeleton.FCStd`, `v23/audio-daughterboard-alignment-skeleton.FCStd` |
| Skeleton native previews | `v23/freecad-fan-skeleton.png`, `v23/freecad-usb-skeleton.png`, `v23/freecad-audio-skeleton.png` |
| Native USB wall-clearance view | `v23/freecad-usb-wall-clearance.png` |
| Open-case plan | `v23/open-case-plan.svg` |
| Fresh installed-case renders | `v23/open-case.png`, `v23/closed-case.png`, `v23/fan-detail.png` |
| Native support views, hardware hidden | `v23/freecad-fan-seats.png`, `v23/freecad-daughterboard-seats.png`, `v23/freecad-corner-support.png` |
| Unchanged joint-detail views | `v10/seam-detail.png`, `v10/lid-seam-detail.png` |
| Geometry and mesh validation results | `v23/validation.json` |
| Dimensions used for this revision | `v23/parameters.json` |
| Rebuild macro | `cad/BuildHomelab.FCMacro` |
| Default dimensions for rebuilding | `cad/parameters.json` |

The original `v4/` and photo directories are unchanged.

The 3MF files contain plastic only and are not preconfigured Bambu Studio projects.
Relative to v22, only base-right and USB skeleton 24 change. Verify
real underside bearing land, socket/card geometry, cable reach and fastener
stock before full-case printing. See [assembly instructions](docs/enclosure.md).

![Fan skeleton, actual FreeCAD viewport](v23/freecad-fan-skeleton.png)
