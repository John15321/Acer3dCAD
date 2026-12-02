# Acer homelab enclosure

**Implementation status: v7 implemented first-fit prototype, black ABS with metal heat-set inserts. Insert sizes are provisional until matched to the actual stock and coupon. Physical fit and thermal performance are unverified.** This is not an exact replica of unmeasured components.

## What is modelled

The original 210.1 x 135 mm motherboard geometry, its three sketches/pads, and the original swept heat pipe are retained in the v7 FreeCAD document. Five circular through-holes are read directly from the measured PCB shape to position mounting bosses. The PCB model is not rescaled or retraced. V5 and v6 remain frozen; the alignment skeleton's registration geometry is unchanged.

The exposed CPU face is at source Z = -1 mm, on the side opposite the PCB's positive-Z extrusion. The heat pipe originally spans Z = -2 to +2 mm. Translating its body by -3 mm puts its contacting face against the CPU at Z = -1 mm instead of through the PCB. The hardware reference container is then rotated 180 degrees about X and translated by the board height, presenting the CPU side upward. These are native placements, not altered source sketches.

The blower, fin stack, SO-DIMM, Wi-Fi module, M.2 2280 SSD, daughterboards, connectors, and wired DC jack are deliberately labelled **ESTIMATED**. The SSD uses a conservative straight extension beyond the board edge; the daughterboards occupy separate mounting bays. Neither their exact positions nor their screw patterns are measured.

## Enclosure

The rectangular shell is **292 x 242 x 32 mm**, or **40 mm high with v7 feet**. The replaceable I/O panel adds 2 mm on the left, locally 5 mm at its external insert bosses. The depth reserves space for the SSD without assuming a storage-extension adapter and leaves an expansion/cable bay.

The base and lid each split into two parts. Full-thickness planar tongues locate the seam with 0.3 mm clearance, and four identical bolt-on joiners hold the two assemblies together. The forward joiners have moved 45 mm away from their initial positions. Their footprints now clear the heat pipe by at least 22 mm in XY, so neither the upper nor lower couplings sit over its route. Detachable feet let the base halves print flat and keep the underside joiners off the desk. A 0.35 mm-clearance locating lip aligns the lid.

The original cooling arrangement is retained in plan. The lid has a circular blower intake grille and a short inlet ring, with a nominal 1 mm gap above the estimated fan housing. An exhaust duct leads from the radiator to the front slots; its roof is attached to the lid. Its lower surface now grows continuously from the case floor, avoiding an unsupported elevated ledge without reducing the airflow throat. Shortened radiator supports stay away from the measured pipe; every printed part is checked for at least 2 mm nominal pipe clearance. Additional grilles ventilate the motherboard area.

The main I/O openings are in a removable panel, so correcting their positions does not require reprinting the shell. The base has an open-top notch, not an unsupported 112 mm header; the panel reaches the lid underside when assembled. Separate right-wall openings serve the relocated USB and audio boards. The front has a DC-jack opening with a cradle and retaining strap. A 12.2 mm power-button opening and two 6.6 mm antenna-bulkhead openings are reserved on the rear.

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

The target printer is the **Bambu Lab P2S, 256 x 256 x 256 mm**. Every part is exported as **3MF and STL**, checked against all three limits, and placed at Z = 0 in its intended print orientation. Prefer the 3MF files in Bambu Studio. They contain millimetre geometry and orientation, not printer/filament presets or pre-sliced toolpaths; select your P2S and filament profile in the slicer. The case halves are at most **150 x 242 x 29 mm**, so the assembled 292 mm case length does not require an oversized print. Check brim and slicer exclusion settings along the 242 mm edge. The lid prints exterior-face down, with its lip, intake ring, and duct roof pointing upward.

The table lists STL filenames for reference; every entry also has a matching `.3mf` file with the same basename.

| STL | Quantity | Purpose |
|---|---:|---|
| `01-base-left.stl`, `02-base-right.stl` | 1 each | Base halves |
| `03-lid-left.stl`, `04-lid-right.stl` | 1 each | Lid halves |
| `05-io-panel-ESTIMATED.stl` | 1 | Replaceable main I/O panel |
| `06-joiner-print-four.stl` | 4 | Two base and two lid seam joiners |
| `07-fastener-test.stl` | 1 test | Five M2 and five M3 ABS heat-set fit trials |
| `08-foot-print-four.stl` | 4 | Screw-on feet |
| `09-measured-board-fit-template.stl` | 1 test | Original PCB outline and five holes, 1 mm thick |
| `10-dc-jack-strap-ESTIMATED.stl` | 1 | Captures the original wired DC jack |
| `11-motherboard-alignment-skeleton.stl` | 1 test | Low-filament perimeter frame with five locating pins |

The intended case material is the user's **black ABS**. Use the actual filament's P2S profile, an appropriate enclosed-printing setup, and ventilation according to the filament/printer guidance. ABS shrinkage and warping make the coupon and fit checks important; do not silently rescale the trusted motherboard geometry. Compare measured support, duct, seal, and loaded-boss temperatures with the filament's conservative loaded-service limits. Start with 0.2 mm layers and four perimeters, then inspect the slicer preview. The 242 mm edge leaves 7 mm per side on a centred bed; a 5 mm outward brim leaves only 2 mm nominally. Check actual exclusions and skirt/purge settings.

### Metal heat-set inserts

These are brass threaded inserts installed into softened plastic, not printed screws. V7 replaces self-tapping pilots and captive hex-nut pockets with insert bores and screw-tip relief. Gold objects under **Hardware > MetalInserts** are purchased-metal references, with simplified threads/knurls, and are excluded from every print export. Their nominal knurled OD intentionally overlaps the smaller cold plastic bore; validation permits only that designed melt band, not unrelated interference.

**Match your actual inserts before printing case parts.** Thread size alone does not determine the outside diameter, length, taper or supplier-recommended hole. Current illustrative defaults are:

| Insert | Assumed maximum OD | Body length | Nominal printed bore | Blind bore depth |
|---|---:|---:|---:|---:|
| M2 | 3.2 mm | 3 mm | 3.0 mm | 3.5 mm |
| M3 | 4.6 mm | 4 mm | 4.2 mm | 4.5 mm |

Edit the `InsertM2*`, `InsertM3*` and related wall/thickness values in `cad/parameters.json`, then rebuild. M2 is retained at the motherboard because some measured holes are only 2.5 mm. Do not drill the board or substitute M3 screws there.

Print `07-fastener-test.3mf` in the same ABS/profile as the case. Place its corner notch at front-left with bosses upward. The nearer row is M2, the farther row M3. From left to right, the five bores are nominal minus 0.2, minus 0.1, nominal, plus 0.1 and plus 0.2 mm: M2 defaults 2.8/2.9/3.0/3.1/3.2 mm; M3 defaults 4.0/4.1/4.2/4.3/4.4 mm. Choose the supplier-compatible bore that installs straight and retains the insert without splitting, sinking or loosening. This tests hole fit, not final joint load strength. Trial a joiner as well.

Use the insert/tool supplier's method and an appropriate temperature-controlled tip on the empty plastic parts. No electronics, battery or powered assembly should be present. Let inserts cool before loading them. Case-top inserts enter from above; foot inserts from the base underside; joiner inserts from the face away from the case plate. I/O inserts enter the panel's external bosses, with screws fitted from inside the case. The I/O panel still prints flat, inside face down.

| Hardware | Starting quantity | Notes |
|---|---:|---|
| M3 heat-set inserts | 16 | Eight joiner, four lid-boss, four underside foot connections |
| M2 heat-set inserts | 19 | Five PCB, eight estimated fan/storage/daughterboard, four I/O panel, two DC strap connections |
| Metal M3 x 10 screws | 12 | Eight joiner and four foot screws, v7 geometry only |
| Metal M3 x 8 screws | 4 | Lid into top inserts |
| Metal M2 x 5 screws | 15 | Five PCB (nominal 0.5 mm top washers), eight estimated mounts, two DC strap |
| Metal M2 x 8 screws | 4 | I/O panel, fitted from inside the case |
| Insulating washers | As needed | Verify both PCB faces, insert rims and component clearances |

Lengths are provisional selections for the represented, washer-free stacks except the PCB's nominal 0.5 mm top washer. V7 joiners are 6 mm thick to retain material behind the 4 mm inserts, and feet are 8 mm tall. With these parts, the M3 x 10 base-joiner tips remain 1 mm above the foot plane. The 3.5 mm foot counterbores leave nominal 0.5 mm clearance for 3 mm-high screw heads. **Do not mix v7 screw lengths with the thinner v6 joiners/feet.** Check actual screw-head size, washer stack, full thread engagement and blind-tip clearance on the coupon/joiner and a flat surface.

Brass is conductive. Verify that neither insert rims nor screw heads can short traces/components on either PCB face. Use appropriate insulation and adjust support height/screw length if needed. The 4 mm PCB hole particularly requires suitable head/washer coverage. Estimated fan ears, connectors and screw-head clearances still need real cold-fit checks.

Assemble each base/lid pair with two joiners, then attach the feet. Check the motherboard against the fit template and the actual bosses before installing electronics. Test the I/O panel and DC cradle separately. Install the original CPU mounting hardware and cooler without changing its clamping arrangement. Route the ribbons and antennas before fitting the lid.

## Low-filament motherboard alignment test

**Print `11-motherboard-alignment-skeleton.3mf` first for board registration.** It is a single **216.1 x 141 x 8.6 mm** part that fits the P2S without splitting. The matching STL remains available. The CAD is also available separately as `v7/motherboard-alignment-skeleton.FCStd`, and under the hidden **FitTests** group. The existing v5 skeleton has identical geometry and remains valid for v7 registration, but does not check the larger insert bosses or real metal hardware.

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

V7 opens with the two lid panels, their two joiners and associated inserts hidden. The original pipe is present as **MEASURED copper heat pipe above CPU** under **Hardware > SourceHardware**. It is copper-coloured at both body and sweep-tip level. Green identifies PCBs, silver the CPU contact face/radiator/connectors, gold the metal inserts, and medium grey the ABS shell for easier inspection; the original fan housing stays dark. Grey surfaces and blue joiners/strap are identification colours, not different filament requirements. The physical case remains black ABS. Select the lid parts in **PrintedParts** and press Space to show them; matching gold insert references are under **MetalInserts**.

Colours are saved in native FreeCAD `ShapeAppearance` materials, including per-face PCB/CPU colours, not just Blender previews or custom colour labels. Headless rebuilds use FreeCAD's own material serializer. The grey-display bug was failed GUI-state restoration: transient-property counts, separate material files, and their restoration order must be preserved. The heat-pipe geometry was present throughout. Close and reopen an already-open document to reload the corrected display state, saving any in-memory edits separately first.

In the FreeCAD document, edit the **Parameters** spreadsheet and recompute. Walls, case size, seam, screws, major envelope positions, and cooling clearances use native expressions. Construction is ordinary boxes, cylinders, prisms, fuses, cuts, and intersections, not a hidden mesh or a custom recompute plugin.

Estimated main-port positions, small mounting patterns, and some secondary details are editable native primitives under **Construction**. Expand the relevant cut/fuse, edit the tool primitive, then recompute. Do not show construction operands when inspecting the assembled model.

To rebuild, edit `cad/parameters.json` and run `cad/BuildHomelab.FCMacro` through FreeCAD's macro dialog. This overwrites v7 outputs from v4, never frozen v5/v6. `v7/parameters.json` records build values. Direct spreadsheet/shape edits are not copied back to the generator. Re-export changed printed parts after direct edits. `cad/PrepareViews.FCMacro` refreshes native colours and closed/open PNG views, leaving the saved CAD in the open inspection view.

`v7/acer-homelab.blend` contains a mesh-based inspection scene with the lid hidden, plus camera and lighting. FreeCAD remains the dimensional source of truth. Previews render in background Blender, without opening desktop windows.

## Validation and remaining checks

The generator checks solid validity, plastic/electronics clashes, pipe/PCB contact, pipe/plastic distances, seam clearance, nominal screw engagement/tip/desk clearances, intended heat-set melt bands, watertight STL/3MF round-trips and P2S size limits. `v7/validation.json` records results. Tests reopen saved models, verify native colours and lid-off visibility, recolour/resave without stale material data, check insert/coupon geometry and seam screw shanks, preserve measured source/skeleton geometry, and exercise reversible spreadsheet edits. No screw or insert is included in a print export.

All 21 headless v7 regression tests pass, including rejection of an off-axis insert reference. Two additional tests in `cad/test_gui_colours.py` verify actual FreeCAD view-provider colours and visibility for both documents after opening, recomputing, saving/reopening, and rewriting the GUI metadata. They pass in a separate native FreeCAD process on a private virtual display, without touching desktop windows. `v7/freecad-colours.png` is a genuine FreeCAD viewport capture, not a Blender render.

All 64 frozen v5/v6 files retain their pre-change SHA-256 fingerprints. The three Blender previews used fallback colour management because of the installed OCIO version mismatch. Native FreeCAD materials are independent of that preview-rendering limitation. This colour repair changes no native geometry, STEP, STL, or 3MF data.

These are geometric checks, not physical certification. Verify the SSD/socket orientation, daughterboard ribbon lengths, I/O plug clearances, DC jack dimensions, fan mounts, and screw/washer fit. Wire paths, connector insertion travel, motherboard flex, manufacturing tolerances, and detailed fan internals are not simulated.

The three-specialist approval in `docs/specialist-review.md` applies to v6 only. V7 changes the fastening system; matching the actual inserts and passing the ABS coupon and cold-fit gates are prerequisites, not completed physical tests.

The intended configuration uses the original external DC adapter, without the laptop display, keyboard, or main battery. Confirm that the real motherboard boots in that configuration. The reserved panel-switch hole is not an implemented electrical power-button circuit; verify the laptop's actual switch interface before connecting anything. Antenna bulkheads require compatible pigtails, not merely the holes.

### Cold-fit and thermal gates

Retain the original cooler, spring screws, brackets/backplate, tightening procedure, and blower/radiator seals. Printed supports and the lid must not establish CPU preload. Check the fully clamped assembly first, then adjust estimated fan tabs and radiator supports to measured mounting ears and suitable structural edges, never delicate fins or the heat pipe. Remove or modify a support that forces the cooler out of its natural position. The PCB must remain flat and the lid close without pressure. No real board should be drilled or ribbon pulled to match an estimated position. Check insulating washer/component keep-outs, screw engagement, connector insertion travel, DC-jack restraint in both directions, and cable strain relief while watching for PCB flex.

The intake ring's nominal 1 mm gap and exhaust joints' 0.35 mm fitting clearances are not seals. Add replaceable, temperature-rated compliant seals where appropriate, outside the impeller and without loading the cooler. Retain the OEM blower-to-radiator seal and verify airflow direction and leakage.

The intake slots provide about 888 mm2 of opening, about 45% of the estimated 50 mm-diameter inlet. Exhaust openings total 660 mm2 versus a gross 912 mm2 radiator/duct section. These are potential restrictions, not a pressure-drop prediction. After cold-fit checks, establish an OEM/open-air baseline, then compare lid-off, lid-on, and temporarily less-restricted grille conditions at comparable ambient temperature, load, and fan speed. Record CPU/package temperatures, throttling/fan behaviour, and temperatures of pipe-adjacent supports, duct, seals, and loaded bosses.

Start battery-free with the original external adapter, verified fan operation, unobstructed feet/intake/exhaust, and supervision. Progress from idle to load. Stop for throttling, abnormal temperature rise, fan problems, smell, deformation, or lost clamping. The estimated fan/radiator shapes and specialist CAD reviews do not establish real thermal performance. No unattended service is approved by this prototype.

## Decision log

| Decision | Reason |
|---|---|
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
