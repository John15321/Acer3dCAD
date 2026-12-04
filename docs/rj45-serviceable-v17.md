# Serviceable RJ45 mechanical prototype, v17

**Implementation status:** the editable three-piece guide/latch prototype and print files are implemented. It is an **off-board, disconnected spare-plug test**, not an installed connector or electrical repair. Final specialist verdicts are recorded separately in `v17/specialist-review.json`. No physical plug, pull-force or electrical test has been performed.

The [photo detail](../v17/rj45-photo-detail.jpg) shows an open connector/contact region beside the wired charging jack. The photos and the user's report establish missing housing/latching parts, but not the current insulating carrier condition or a reliable plug-seat datum. The grey `MainPort0` remains an estimated clearance envelope. Its link leads to the separate prototype, not a fictional repaired connector.

## What changed

The old square catch was integral to the guide. V17 moves it onto an underside plate, adds a ramped entry and keeps a vertical retaining face. Catch changes now require reprinting the small plate instead of the whole guide. A window in the removable lid exposes the rear seating region. Release-tool access grows from the old tight 2 mm probe to an editable 4 mm path, with approximately 0.8 mm forward clearance to the catch and 1 mm clearance per side of the channel.

| Part | Purpose |
|---|---|
| [Guide 17](../v17/print/17-rj45-OFF-BOARD-guide-PROTOTYPE.3mf) | Flared body entry, side guides, rear stop and four blind insert pockets |
| [Inspection lid 18](../v17/print/18-rj45-OFF-BOARD-lid-PROTOTYPE.3mf) | Separate flat-print roof with rear inspection window and two screws |
| [Catch plate 20](../v17/print/20-rj45-OFF-BOARD-catch-plate-PROTOTYPE.3mf) | Replaceable ramped latch catch and two underside screws |

Open [rj45-mechanical-prototype.FCStd](../v17/rj45-mechanical-prototype.FCStd) for the standalone parametric assembly. It contains native CSG and the editable Parameters spreadsheet, not a fused mesh. The same three parts are hidden under **FitTests** in [the complete assembly](../v17/acer-homelab.FCStd). They are excluded from the installed assembly STEP and plastic case parts. [Open](../v17/freecad-rj45-open.png) and [exploded](../v17/freecad-rj45-exploded.png) views are genuine FreeCAD captures.

```mermaid
flowchart LR
    P["Disconnected spare plug"] --> G["Printed guide and rear stop"]
    G --> C["Replaceable catch plate"]
    G --> L["Removable inspection lid"]
    C --> T["Gentle bench fit and release checks"]
    T --> M["Measure surviving OEM carrier and seat before integration"]
    classDef step fill:#e0edf5,stroke:#365f7d,color:#102a3c;
    class P,G,C,L,T,M step;
```

## Editable trial dimensions

All values are millimetres. They are plug-specific trial estimates, not an 8P8C compliance drawing. The nominal body allowance is 12.2 wide x 8.5 high x 16 deep, with 0.25 side and 0.3 roof clearance. The 6 mm latch channel starts at Z2; the plug body rests at Z4.5. The catch begins 8 mm behind the mouth, rises 1.2 mm over a 1.2 mm run (45 degrees), and has a 0.8 mm top landing. Its stem passes through the guide with 0.3 mm clearance per side.

The plate is 2 mm thick. Four provisional purchased M2 inserts (3.2 mm OD x 3 mm long, 3 mm trial bore) and four M2x5 screws attach lid and plate. Each screw has 2 mm grip, 3 mm nominal insert engagement and 2 mm blind-tip relief. Upper and lower reliefs leave 3.3 mm nominal solid separation; do not extend screws or pockets until the complete stack is checked. The model tests a nominal 3.8 mm diameter x 1.5 mm screw head, not a universal M2 head specification.

The ramp is supported continuously from the plate. The guide's upward-facing lid pockets print open, but the **downward-facing plate-insert bores and reliefs have blind ceilings** with up to 3 mm short bridges. Inspect those paths and printed sag in the actual slicer/profile. Do not trap automatic support in blind pockets. If ceilings cannot print cleanly, revise orientation/geometry and retest, rather than forcing stock into obstructed holes.

Print the three exported parts flat in black ABS, maximum 0.20 mm layer height, with the actual P2S material profile and ventilation guidance. All are comfortably inside the nominal 256 mm XYZ envelope before brims/exclusions. These are geometry-only 3MF/STL files, not Bambu Studio profiles or sliced jobs. Validate insert stock on the existing ABS coupon before heat-setting this prototype. Keep hot insertion tools away from electronics.

## Bench assembly and release

Install two inserts from the guide's top and two from its underside, preserving the blind separation. Let everything cool. Fit the catch plate from below and attach its two screws. Check the release opening is clear, then begin with the lid off and a **disconnected spare plug**, not the laptop.

Check that the plug body slides freely, the real clip can move below the catch, and the rear stop is reached without forcing the clip. Ramp geometry alone does not prove automatic snap-in or locking. Observe clip return and shoulder engagement, then test only gentle retention. Fit the lid loosely only after withdrawal works. If it jams, stop and remove the lid or catch plate. Do not pull against an unseen contact carrier. Do not use a metal tool on live contacts.

Tune `Rj45BenchCatchX`, `Rj45BenchCatchHeight`, `Rj45BenchCatchRamp`, plug allowance and channel dimensions against measured spare-plug geometry. `Rj45BenchCatchClearance` controls the removable stem fit. `Rj45BenchReleaseDiameter` changes the clearance probe, **not the fixed 6 mm opening**; enlarge the opening separately if a real tool requires it. Recheck all parts after edits. A changed catch position also changes its guide socket and mounting-hole positions, so reprint/check the matching guide and lid rather than mixing revisions. Height/ramp-only changes can reuse the matching guide when the stem envelope still clears.

## Integration gate and preservation

Before any motherboard integration, obtain front/side close-ups with a ruler, actual surviving carrier/frame dimensions, board-relative seat/contact positions and plug mating depth. Confirm the original contact carrier and magnetics/connector assembly are usable. A printed guide cannot replace contacts, insulation ratings, shielding or Ethernet magnetics. If the electrical carrier is damaged or missing, use the correct replacement OEM connector and qualified repair, not exposed pins guided by guessed plastic.

All installed v16 geometry is preserved, including the corrected SSD, measured motherboard and original cooler. Nineteen existing STL files are byte-identical; only guide 17 and lid 18 change, and plate 20 is new. V4-v16 artifacts remain frozen. No case mounting, full-case pull-load path, PCB loading, powered operation or unattended reliability is approved.

## Decision log

| Decision | Reason |
|---|---|
| Separate catch plate instead of integral square catch | Tune the small latch without repeatedly printing the full guide |
| Ramped entry, vertical retaining face | Provide a testable clip approach while retaining a defined catch surface |
| Removable lid and underside plate | Recover a stuck disconnected plug without levering the PCB |
| Preserve off-board separation | Unknown contact-carrier and seating geometry must not become guessed electrical alignment |
