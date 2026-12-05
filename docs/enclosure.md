# Acer homelab enclosure

**Current revision: v23.** The [USB-wall and fixture contract](usb-clearance-v23.md)
adds 0.6 mm nominal clearance by relieving the wall, not moving hardware.
USB skeleton 24 reproduces the finished clipped rail. The
[v22 support and skeleton contract](supports-and-fixtures-v22.md)
adds a stationary fan-casing rest, far-edge daughterboard rails and separate
fan/USB/audio skeletons 23-25. They check estimated patterns with clearance
bores, not forced pins. The [SSD-side corner support](corner-support-v21.md)
retains the half-hole standoff and detached coupon 22. Its seat matches
the five existing board mounts; the measured PCB and all hardware remain unchanged.
The [v20 Wi-Fi placement and support](wifi-retention-v20.md) remain applicable.
Coupon 21 is a Wi-Fi tail test, not a second SSD bay. Real socket/seat, antenna
routing, component-free washer land and omitted OEM structures still need
measurement. Only the main OEM SSD socket supports 2230/2242/2260/2280 mounting.

The [serviceable off-board RJ45 prototype](rj45-serviceable-v17.md), [photo-corrected SSD datum](ssd-placement-v16.md), and [internal charging cradle](three-rounds-v14.md) remain applicable. V15's assumed 80 mm photo card, v13's external charging pod and v18's secondary SSD bay are superseded. The detailed v12 geometry and hardware quantities below are historical baseline guidance where not superseded; use v20's Wi-Fi stack and v19's main SSD mounting. Black ABS and purchased metal inserts/risers are intended; estimates are not exact replicas.

## What is modelled

The original 210.1 x 135 mm motherboard geometry, its three sketches/pads, and the original swept heat pipe are retained in v12. Five circular through-holes are read directly from the measured PCB shape to position mounting bosses. The PCB is not rescaled or retraced. V4-v11 deliverables remain frozen; the alignment skeleton's registration geometry is unchanged.

The exposed CPU face is at source Z = -1 mm, on the side opposite the PCB's positive-Z extrusion. The heat pipe originally spans Z = -2 to +2 mm. Translating its body by -3 mm puts its contacting face against the CPU at Z = -1 mm instead of through the PCB. The hardware reference container is then rotated 180 degrees about X and translated by the board height, presenting the CPU side upward. These are native placements, not altered source sketches.

The blower, fin stack, SO-DIMM, Wi-Fi module, short M.2 SSD, daughterboards, connectors, and wired DC jack are deliberately labelled **ESTIMATED**. V16 places the provisional 22 x 42 mm SSD beside the RAM in its motherboard-mounted socket, inset 3 mm from the board edge, without an extension cable. The longer silver OEM carrier is not extra card length and is not modelled. Exact component positions, socket height and screw patterns remain unmeasured.

V11 replaces the black fan drum with a hollow D-shaped casing, a thin silver cover, a real intake opening, curved representative impeller blades and a black hub. Two asymmetric ear references replace the arbitrary three-ear pattern. Their editable estimated centres are (255, 35) and (190, 87) mm; matching base-right supports and insert references move with them. A provisional 2 mm blower-to-radiator gap avoids the preserved pipe and requires the actual OEM seal. It is not a validated air connection. The fan is never printed. See [photo evidence and v11 review status](photo-informed-fan.md).

V12 adds a continuous swept fan-lead bundle, an ivory mating plug/header and a hidden 1 mm radial free-route allowance. Mainboard ports now extend below and above PCB Z=-1..0 mm, with at least 4 mm nominal floor clearance. Estimated connector bodies, not the measured PCB, receive a passage relief. Their panel openings follow the same editable offsets. The I/O sill moves down 1 mm; estimated port XY positions also change to avoid two trusted board mounts. These are preparation envelopes, not measured connector internals, cable length or electrical instructions. See [the v12 contract and physical gates](cable-and-midmount-ports.md).

## Enclosure

The rectangular shell is **292 x 242 x 32 mm**, or **40 mm high with feet**. The replaceable I/O panel adds 2 mm on the left, locally 5 mm at its external insert bosses. The depth reserves space for the SSD without assuming a storage-extension adapter and leaves an expansion/cable bay.

The base and lid each split into two parts. Integrated bosses use four horizontal M3 x 12 screws, two per assembly. A 45-degree scarf overlaps the floor/lid thickness. Half-thickness wall laps grow at 45 degrees to 6 mm overlap; lid-lip laps grow to 2.25 mm over their depth and buried start. V9 adds 0.40 mm X relief to the mating recesses for two independent 0.20 mm layer steps. The smooth-CAD sloped X gap becomes 0.65 mm (about 0.460 mm normal), retaining 0.25 mm fitting allowance after the modelled steps. The clamp stops and mounting positions do not move. This blocks a straight-through slit, not a visible exterior parting line or all air leakage. Boss footprints clear the pipe by at least 10.12 mm in XY. Feet remain detachable; lid peripheral clearance remains 0.35 mm. See [layer-aware seam and coupon](layer-aware-seam.md).

The original cooling arrangement is retained in plan. The lid has a circular blower intake grille and a short inlet ring, with a nominal 1 mm gap above the estimated fan housing. An exhaust duct leads from the radiator to the front slots; its roof is attached to the lid. Its lower surface now grows continuously from the case floor, avoiding an unsupported elevated ledge without reducing the airflow throat. Shortened radiator supports stay away from the measured pipe; every printed part is checked for at least 2 mm nominal pipe clearance. Additional grilles ventilate the motherboard area.

The main I/O openings are in a removable panel. Position corrections within the frame opening need only a new panel; v12's lower opening requires a revised left base too. The base has an open-top notch, not an unsupported 112 mm header; the panel reaches the lid underside when assembled. Separate right-wall openings serve the relocated USB and audio boards. V14's charging jack is beside Ethernet with an internal removable cradle; the old front opening and exterior pod are removed. A 12.2 mm power-button opening and two 6.6 mm antenna-bulkhead openings are reserved on the rear.

```mermaid
flowchart LR
    A["Lid intake grille"] --> B["Original blower"]
    B --> C["Original radiator"]
    C --> D["Exhaust duct"]
    D --> E["Front exhaust slots"]
    F["CPU"] --> G["Corrected heat pipe"]
    G --> C
    classDef air fill:#dcecff,stroke:#37608a,color:#10253b;
    classDef thermal fill:#ffe4c7,stroke:#9b5b20,color:#402100;
    class A,B,C,D,E air;
    class F,G thermal;
```

## Printing and fasteners

The target printer is the **Bambu Lab P2S, 256 x 256 x 256 mm**. Every part is exported as **3MF and STL**, checked against all three limits, and placed at Z = 0 in its intended print orientation. Prefer 3MF in Bambu Studio. These are millimetre geometry/orientation files, not printer profiles or toolpaths. The case halves are at most **152 x 242 x 29 mm**. Check brim and slicer exclusion settings along the 242 mm edge. The lid prints exterior-face down, with lip, intake ring, duct roof and bosses upward. The scarf is 45 degrees in both print orientations. Inspect the horizontal bore roofs in the coupon/slicer before printing full halves.

The table lists STL filenames for reference; every entry also has a matching `.3mf` file with the same basename.

| STL | Quantity | Purpose |
|---|---:|---|
| `01-base-left.stl`, `02-base-right.stl` | 1 each | Base halves |
| `03-lid-left.stl`, `04-lid-right.stl` | 1 each | Lid halves |
| `05-io-panel-ESTIMATED.stl` | 1 | Replaceable main I/O panel |
| `06-seam-coupon-left.stl`, `06-seam-coupon-right.stl` | 1 each, test | Actual front seam and horizontal clamp geometry |
| `07-fastener-test.stl` | 1 test | Five M2 and five M3 ABS heat-set fit trials |
| `08-foot-print-four.stl` | 4 | Screw-on feet |
| `09-measured-board-fit-template.stl` | 1 test | Original PCB outline and five holes, 1 mm thick |
| `10-dc-jack-strap-ESTIMATED.stl` | 1 | Captures the original wired DC jack |
| `11-motherboard-alignment-skeleton.stl` | 1 test | Low-filament perimeter frame with five locating pins |
| `12-lid-seam-coupon-left.stl`, `12-lid-seam-coupon-right.stl` | 1 each, test | Exact lid-front joint, thin lip and horizontal clamp |

Test both base and lid pairs. The new lid samples contain about 3.31 cm3 of solid
plastic, with 17/15.75 x 24 x 11 mm bounds. Their exported exterior-down
orientation matches the real lid. They check its thinner lip and local root,
which the base coupon cannot represent. See [coupon instructions](fit-coupons.md).

The intended case material is the user's **black ABS**. Use the actual filament's P2S profile, an appropriate enclosed-printing setup, and ventilation according to the filament/printer guidance. ABS shrinkage and warping make the coupon and fit checks important; do not silently rescale the trusted motherboard geometry. Compare measured support, duct, seal, and loaded-boss temperatures with the filament's conservative loaded-service limits. Use **0.20 mm maximum layer thickness, including the first/adaptive layers**, and start with four perimeters, then inspect the slicer preview. For thicker layers, change `PrintLayerHeight` and rebuild/re-export first. The 242 mm edge leaves 7 mm per side on a centred bed; a 5 mm outward brim leaves only 2 mm nominally. Check actual exclusions and skirt/purge settings.

### Metal heat-set inserts

These are brass threaded inserts installed into softened plastic, not printed screws. V7 replaces self-tapping pilots and captive hex-nut pockets with insert bores and screw-tip relief. Gold objects under **Hardware > MetalInserts** are purchased-metal references, with simplified threads/knurls, and are excluded from every print export. Their nominal knurled OD intentionally overlaps the smaller cold plastic bore; validation permits only that designed melt band, not unrelated interference.

**Match your actual inserts before printing case parts.** Thread size alone does not determine the outside diameter, length, taper or supplier-recommended hole. Current illustrative defaults are:

| Insert | Assumed maximum OD | Body length | Nominal printed bore | Blind bore depth |
|---|---:|---:|---:|---:|
| M2 | 3.2 mm | 3 mm | 3.0 mm | 3.5 mm |
| M3 | 4.6 mm | 4 mm | 4.2 mm | 4.5 mm |

Edit the `InsertM2*`, `InsertM3*` and related wall/thickness values in `cad/parameters.json`, then rebuild. M2 is retained at the motherboard because some measured holes are only 2.5 mm. Do not drill the board or substitute M3 screws there.

Print `07-fastener-test.3mf` in the same ABS/profile as the case. Place its corner notch at front-left with bosses upward. The nearer row is M2, the farther row M3. From left to right, the five bores are nominal minus 0.2, minus 0.1, nominal, plus 0.1 and plus 0.2 mm: M2 defaults 2.8/2.9/3.0/3.1/3.2 mm; M3 defaults 4.0/4.1/4.2/4.3/4.4 mm. Choose the supplier-compatible bore that installs straight and retains the insert without splitting, sinking or loosening. This tests vertical-hole fit, not horizontal-bore behaviour or joint strength. Then trial the matched `06-seam-coupon` and `12-lid-seam-coupon` pairs, each with one actual M3 insert and M3 x 12 screw.

Use the insert/tool supplier's method and an appropriate temperature-controlled tip on empty plastic parts. No electronics, battery or powered assembly should be present. Let inserts cool before loading them. Case-top inserts enter from above; foot inserts from the base underside. Seam inserts enter the right-hand boss horizontally from its open seam face, before joining the halves. Their rims and cooled plastic must be flush, not proud of the hard-stop face. I/O inserts enter the panel's external bosses, with screws fitted from inside the case. The I/O panel prints flat, inside face down.

| Hardware | Starting quantity | Notes |
|---|---:|---|
| M3 heat-set inserts | 12 | Four seam-clamp, four lid-boss, four underside foot connections; plus two for simultaneous base/lid coupon tests |
| M2 heat-set inserts | 18 | Five PCB, seven estimated fan/storage/daughterboard, four I/O panel, two DC strap connections |
| Metal M3 x 12 screws | 4 | Horizontal seam clamps; plus two for simultaneous base/lid coupon tests |
| Metal M3 x 10 screws | 4 | Foot screws |
| Metal M3 x 8 screws | 4 | Lid into top inserts |
| Metal M2 x 5 screws | 14 | Five PCB (nominal 0.5 mm top washers), seven estimated mounts, two DC strap |
| Metal M2 x 8 screws | 4 | I/O panel, fitted from inside the case |
| Insulating washers | As needed | Verify both PCB faces, insert rims and component clearances |

Lengths are provisional selections for represented washer-free stacks except the PCB's nominal 0.5 mm top washer. Fan ear thickness remains an assumed 2 mm, not a screw-length measurement. The seam screw crosses a 6 mm head-side boss plus a 0.25 mm hard-stop land, engages the full 4 mm insert and leaves 1.25 mm before the screw relief ends. The hard stops preserve the measured mount spacing when tightened. The 9 mm receiver leaves 2 mm behind the 7 mm relief. Feet remain 8 mm tall; their 3.5 mm counterbores give nominal 0.5 mm desk clearance for 3 mm-high heads. Check actual head diameter (model allows 6 mm), head height, washer stack, engagement and blind-tip clearance on coupons. Do not mix v6/v7 splice hardware with v12.

Brass is conductive. Verify that neither insert rims nor screw heads can short traces/components on either PCB face. Use appropriate insulation and adjust support height/screw length if needed. The 4 mm PCB hole particularly requires suitable head/washer coverage. Estimated fan ears, connectors and screw-head clearances still need real cold-fit checks.

Fit inserts while parts are separate. Slide the empty base halves together horizontally, then install the two seam screws from the left-hand bosses, before electronics. A straight driver path is checked for empty halves only; the front driver has zero usable hardware clearance when populated. Assemble the lid upside down with its two horizontal screws before fitting it. Check full-size halves for mid-seam warp, rocking, growing separation, flush stops and lid fit; the local coupon cannot establish long-span rigidity. Attach feet and test the I/O panel/DC cradle separately. Check actual board bosses, retain OEM CPU mounting/preload, and route cables before fitting the lid. Remove electronics before accessing base seam screws.

## Low-filament motherboard alignment test

**Use `11-motherboard-alignment-skeleton.3mf` for board registration.** It is a single **216.1 x 141 x 8.6 mm** part that fits the P2S without splitting. Matching STL and `v12/motherboard-alignment-skeleton.FCStd` are available, plus the hidden **FitTests** group. The existing skeleton has identical geometry; small physical-fit corrections are deferred. It does not check larger insert bosses, fan ears, cable routing or metal hardware.

The frame follows the measured PCB outline with 0.6 mm edge clearance, 2.4 mm-wide rails, and a 1.6 mm-thick base. Short spokes connect five raised seats to the frame. The seats reproduce the case's hole centres, with tapered locating pins that enter the real motherboard holes instead of requiring screws. The 7 mm seating height leaves clearance below the PCB for the components represented in v4.

| Measured hole diameter | Locating pin diameter |
|---|---|
| 2.5 mm | 2.1 mm |
| 3.0 mm | 2.6 mm |
| 4.0 mm | 3.6 mm |

Pins are 0.4 mm smaller in diameter than the corresponding hole, with a 0.5 mm tapered lead-in and 1.6 mm total engagement height. This is a gentle clearance-fit check, not a press-fit fixture. The generator verifies that the seated v4 board does not intersect the frame, seats, or pins.

The solid geometry is about **3.37 cm3**, approximately **4.2 g of PLA**, excluding purge, brim, and other slicer overhead. That is about **82% less material** than the original solid 1 mm PCB template. The older `09-measured-board-fit-template.stl` remains available but is not the recommended first print.

The pin clearance, seating height, and engagement dimensions are in the **Parameters** spreadsheet. To change the derived perimeter rail's edge clearance, width, or thickness, edit the corresponding `Skeleton` values in `cad/parameters.json` and rebuild.

Print flat with pins upward, at 100% scale, 0.2 mm layers, and no supports. PLA is suitable for this unpowered fit test. Disconnect the adapter and battery, if fitted. With the CPU side up, lower the motherboard gently onto all five seats. All pins should enter together without force, bending the PCB, or sliding plastic against components. This checks outline and hole registration, not the unmeasured ports, cables, or cooler mounting.

## Editing

V12 opens with the two lid panels and associated inserts hidden. The original pipe is **MEASURED copper heat pipe above CPU** under **Hardware > SourceHardware**, copper-coloured at body and sweep-tip level. Green identifies PCBs, silver the CPU contact face/radiator/fan cover/connectors, gold the metal inserts, and grey the ABS shell. The fan housing, impeller, hub and cable remain dark; its plug/header are ivory. Identification colours do not change black ABS. Select lid parts in **PrintedParts** and press Space to show them; matching insert references are under **MetalInserts**. Base and lid coupons are hidden under **FitTests**. **Hardware > RoutingKeepouts** is a hidden clearance reference, not a physical part.

Colours are saved in native FreeCAD `ShapeAppearance` materials, including per-face PCB/CPU colours, not just Blender previews or custom colour labels. Headless rebuilds use FreeCAD's own material serializer. The grey-display bug was failed GUI-state restoration: transient-property counts, separate material files, and their restoration order must be preserved. The heat-pipe geometry was present throughout. Close and reopen an already-open document to reload the corrected display state, saving any in-memory edits separately first.

In the FreeCAD document, edit the **Parameters** spreadsheet and recompute. Walls, case size, seam, screws, major envelope positions, cable paths and connector offsets use native expressions. Construction is ordinary boxes, cylinders, prisms, sweeps, fuses, cuts, and intersections, not a hidden mesh or a custom recompute plugin.

Estimated main-port positions, widths, heights and bottom Z offsets have named spreadsheet aliases, shared with the panel cuts. Small mounting patterns and secondary details remain editable native primitives under **Construction**. Expand the relevant cut/fuse, edit the tool primitive, then recompute. Do not show construction operands when inspecting the assembled model.

To rebuild, edit `cad/parameters.json` and run `cad/BuildHomelab.FCMacro` through FreeCAD's macro dialog. This overwrites v17 outputs from v4, never frozen v5-v16. `v17/parameters.json` records build values. Direct spreadsheet/shape edits are not copied back to the generator. Re-export changed printed parts after direct edits. `cad/PrepareViews.FCMacro` refreshes native colours and closed/open PNG views, leaving the saved CAD in the open inspection view.

`v12/acer-homelab.blend` contains a mesh-based inspection scene with the lid hidden, plus camera and lighting. FreeCAD remains the dimensional source of truth. Previews render in background Blender, without opening desktop windows.

## Validation and remaining checks

The generator checks solid validity, plastic/electronics clashes, pipe/PCB contact, pipe/plastic distances, seam clearance, nominal screw engagement/tip/desk clearances, intended heat-set melt bands, watertight STL/3MF round-trips and P2S size limits. `v12/validation.json` additionally records fan-lead clearance and main-port vertical/floor/approach checks. Tests verify native colours and visibility, insert/coupon geometry, seam shanks/heads/empty-assembly driver paths, occlusion across the seam, source/skeleton preservation and reversible spreadsheet edits. No fan, wire, screw or insert is included in a print export.

The v12 suite passes 38 headless regressions, including continuous cable/clearance geometry, PCB-straddling ports, linked openings and parameter edit/save/reopen/revert. Preservation checks limit left-base changes to the old/new I/O regions; other printed parts, apart from the I/O panel, retain v11 geometry. Two additional tests in `cad/test_gui_colours.py` pass actual FreeCAD colours and visibility checks after open, recompute, save/reopen and GUI metadata rewrite, including the cable/plug/header and hidden allowance. They run in a private native FreeCAD process without touching desktop windows. The `v12/freecad-*.png` files are genuine FreeCAD viewport captures, not Blender renders.

All 259 frozen v4-v11 artifacts retain their SHA-256 fingerprints. Blender uses fallback colour management because of an installed OCIO mismatch; native FreeCAD materials are independent of it. V12 changes cable/connector references, the left-base I/O sill and panel with its lower fastener positions. It does not change cooler routing, measured mounts, right base, joints, lid, coupons or alignment-skeleton geometry.

These are geometric checks, not physical certification. Verify the SSD/socket orientation, daughterboard ribbon lengths, I/O plug/boot/latch clearances, DC jack dimensions, fan mounts, and screw/washer fit. The fan wire is a provisional smooth envelope, not a flexible-cable simulation. Connector insertion travel, motherboard flex, manufacturing tolerances, and detailed fan internals are not simulated.

The historical approvals in `docs/specialist-review.md`, `docs/v8-specialist-review.md` and `docs/layer-aware-seam.md` apply only to their named revisions. See [current base and lid coupon status](fit-coupons.md) for v10. Matching inserts and passing the ABS seam/insert coupons and cold-fit gates remain prerequisites, not completed physical tests.

The intended configuration uses the original external DC adapter, without the laptop display, keyboard, or main battery. Confirm that the real motherboard boots in that configuration. The reserved panel-switch hole is not an implemented electrical power-button circuit; verify the laptop's actual switch interface before connecting anything. Antenna bulkheads require compatible pigtails, not merely the holes.

### Cold-fit and thermal gates

Retain the original cooler, spring screws, brackets/backplate, tightening procedure, and blower/radiator seals. Printed supports and the lid must not establish CPU preload. Check the fully clamped assembly first, then adjust estimated fan tabs and radiator supports to measured mounting ears and suitable structural edges, never delicate fins or the heat pipe. Remove or modify a support that forces the cooler out of its natural position. The PCB must remain flat and the lid close without pressure. No real board should be drilled or ribbon pulled to match an estimated position. Check insulating washer/component keep-outs, screw engagement, connector insertion travel, DC-jack restraint in both directions, and cable strain relief while watching for PCB flex.

The intake ring's nominal 1 mm gap and exhaust joints' 0.35 mm fitting clearances are not seals. Add replaceable, temperature-rated compliant seals where appropriate, outside the impeller and without loading the cooler. Retain the OEM blower-to-radiator seal and verify airflow direction and leakage.

The intake slots provide about 888 mm2 of opening, about 45% of the estimated 50 mm-diameter inlet. Exhaust openings total 660 mm2 versus a gross 912 mm2 radiator/duct section. These are potential restrictions, not a pressure-drop prediction. After cold-fit checks, establish an OEM/open-air baseline, then compare lid-off, lid-on, and temporarily less-restricted grille conditions at comparable ambient temperature, load, and fan speed. Record CPU/package temperatures, throttling/fan behaviour, and temperatures of pipe-adjacent supports, duct, seals, and loaded bosses.

Start battery-free with the original external adapter, verified fan operation, unobstructed feet/intake/exhaust, and supervision. Progress from idle to load. Stop for throttling, abnormal temperature rise, fan problems, smell, deformation, or lost clamping. The estimated fan/radiator shapes and specialist CAD reviews do not establish real thermal performance. No unattended service is approved by this prototype.

## Decision log

| Decision | Reason |
|---|---|
| Replace the generic drum with a photo-informed OEM blower in v11 | Match the visible D-shaped silver cover, curved impeller and two asymmetric ears |
| Keep fan dimensions and mount centres provisional | Photos establish appearance, not an exact measured fan or screw pattern |
| Revise only the dependent fan supports; retain the board/pipe | Guessed mounting geometry must adapt to the measured source, never the reverse |
| Add exact v10 lid coupons without changing the case | Test the thinner lip and its clamp before spending filament on full halves |
| Add v9 layer-step relief only to mating overlap recesses | Retain mounting datums while allowing independently sliced 0.20 mm steps |
| Preserve v4 board dimensions and features | User identified these measurements as accurate |
| Correct the pipe using the CPU contact face | User identified the existing board penetration |
| Preserve cooler shape and XY route | Avoid bending or redesigning the heat pipe |
| Label unmeasured components as estimates | Enable useful progress without claiming exact replicas |
| Split the shell; use replaceable I/O panel and removable feet | Fit a common print bed, localise fit corrections, and print bases flat |
| Validate every export against 256 mm in X, Y, and Z | User confirmed the Bambu Lab P2S build volume |
| Move the forward couplings away from the heat-pipe footprint | Avoid a printed coupling directly above the hot tube |
| Add a perimeter skeleton with five clearance-fit pins | Verify the measured mounting pattern using minimal filament |
| Leave v4 and photos untouched | Keep a clear source reference for comparison and rebuilding |
| Preserve v5 and deliver review changes in v6 | Keep the current physical fit print reproducible |
| Support the duct floor and open the I/O notch to the top | Remove avoidable unsupported case features |
| Separate radiator supports from the pipe and check minimum distance | Zero overlapping volume does not prove thermal clearance |
| Use M3 x 8 joiner bolts in v6 | Prevent projection with the original 5 mm joiners/6 mm feet |
| Precompute squared grille constants before assigning unit expressions | Preserve lid geometry after save/recompute and reversible edits |
| Save native colours and open the model with the lid hidden | Make the motherboard, components and copper pipe immediately distinguishable |
| Use black ABS and purchased metal heat-set inserts in v7 | Match the user's actual printing/fastening method |
| Keep insert dimensions provisional and provide a stepped-bore coupon | Thread size alone cannot identify the user's stock or ABS fit |
| Thicken v7 joiners to 6 mm and feet to 8 mm | Retain material behind inserts and clearance below metal fasteners |
| Put I/O inserts in external panel bosses | Avoid expanding the thin wall into the motherboard/connector keep-out |
| Separate skeleton-seat radius from insert-boss radius | Preserve the already printed fixture while enlarging case bosses |
