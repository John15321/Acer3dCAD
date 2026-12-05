# V22 support stability and component skeletons

**Implementation status:** native seats and three skeletons implemented.
Candidate-specific checks and independent verdicts are recorded in
[`v22/verification.json`](../v22/verification.json) and
[`v22/specialist-review.json`](../v22/specialist-review.json). The next milestone
is detached, unpowered nonconductive-dummy skeleton preparation. Estimated OEM
undersides, hole positions and actual fit need measurement. No powered or
unattended approval is implied.

The measured motherboard and original cooler remain unchanged. V21 supplies its
missing SSD-side corner support. V22 addresses loose-resting stability of the fan
and two daughterboards, without adding holes to any OEM part.

## Support contract

| Assembly | Load path and intended change |
|---|---|
| Motherboard | Five measured closed-hole bosses and the measured corner-notch seat carry the board into the floor. Keep the two narrow 2 mm edge notches untouched, they are not established screw holes. |
| Fan | Keep both ear fasteners. Add a third screwless foot under stationary casing at nominal XY195,30, Z0. Nothing bears on the rotor, hub, fins or pipe. |
| USB daughterboard | Keep both same-side fasteners. Add a 2 mm wide far-edge underside rail, nominal X282.5..284.5, Y65..116, Z0. |
| Audio daughterboard | Keep both same-side fasteners. Add a 2 mm wide far-edge underside rail, nominal X281.5..283.5, Y154..181, Z0. |
| Main SSD and Wi-Fi | Retain their existing rails, socket connections and purchased risers. No second SSD bay. |
| Radiator and charging | Retain existing radiator ledges and charging cradle/strap. Printed parts do not set cooler preload or press on fins. |
| Ports, RAM and fan internals | These belong to OEM assemblies, not loose parts requiring arbitrary plastic posts. |

Two collinear mounts leave a narrow resting footprint. Using the modeled
assemblies' uniform-volume centroids, the old fan margin is only 0.31 mm,
while USB and audio are outside their support hulls by 5.16 and 3.36 mm.
The proposed off-axis seats increase these nominal margins to 5.89, 6.24 and
6.04 mm. These are geometric indicators, not measured mass distributions or
plug-load ratings. Existing screws still provide retention against handling
and connector forces.

The fan foot probe found 19.63 mm2 of stationary bottom-shell bearing, 5.24 mm
pipe clearance and 8.99 mm rotor clearance at the proposed default. Daughterboard
rail probes found 102 and 54 mm2 of nominal underside bearing. These are digital
envelope results. Bare land, solder joints, housing stiffness and actual
underside protrusions remain unmeasured. Remove or adjust an added seat if it
touches a component or rocks the real part, never force a board down.

## Detached skeleton contract

Provide three separate open prints: fan, USB daughterboard and audio
daughterboard. They reproduce the candidate's mounting centres and third support
at the same floor-to-seat height. Use open perimeter rails and short crossbars,
not solid plates. Mount positions use clearance bores, not forced pins in
photo-estimated holes. No inserts or metal references belong in these exports.

| Detached print | Native model | Export XYZ, mm | Solid ABS estimate |
|---|---|---|---|
| [23 fan](../v22/print/23-fan-alignment-skeleton.3mf) | [Editable CAD](../v22/fan-alignment-skeleton.FCStd) | 79.2 x 78.16 x 11 | 5.2 g |
| [24 USB board](../v22/print/24-usb-daughterboard-alignment-skeleton.3mf) | [Editable CAD](../v22/usb-daughterboard-alignment-skeleton.FCStd) | 26.2 x 68.2 x 11 | 3.7 g |
| [25 audio board](../v22/print/25-audio-daughterboard-alignment-skeleton.3mf) | [Editable CAD](../v22/audio-daughterboard-alignment-skeleton.FCStd) | 24.2 x 42.2 x 11 | 2.5 g |

Prefer the matching geometry-only 3MF, not a printer-profile project. STL is
also supplied. All three print flat, open side up, without supports. Posts and
the full far-edge rails grow from bed-contact material, not suspended bridges.
Use black ABS, at most 0.20 mm layers, and inspect the actual P2S slice with
5 mm brim and machine exclusions. Each envelope with that brim is under
90 x 89 x 11 mm. Mass assumes solid ABS at 1.04 g/cm3, before brim and slicer
overhead, not a slicer prediction.

The seat is 11 mm above the bed, matching the case underside-to-seat height.
New skeleton bores are 2.4 mm through clearances at the two existing fastener
centres, not the case's blind heat-set pockets. No inserts or screws are needed
for the initial loose dummy test. Do not heat-set an insert into these bores.
Edit `FanRestOffsetX/Y`, `FanRestRadius`, `DaughterSeatWidth/Inset` and
`ComponentSkeleton*` in the native Parameters sheet, or rebuild a new revision
from `cad/parameters.json`. Daughterboard envelopes are provisional 19 x 61
and 17 x 35 mm. Verify both diagonal fan ears and both daughterboard holes
without forcing, drilling or tightening guessed patterns.

The prints are separate test tools, not parts to stack inside the case. Initially
check flat seating with nonconductive dummies. Measure real hole centres and
undersides before a gentle unpowered OEM fit. Do not run the fan on a skeleton.
The existing measured motherboard skeleton is unchanged.

```mermaid
flowchart LR
    A["OEM stationary bearing land"] --> B["Case seats"] --> C["Case floor"]
    B --> D["Same seats in detached skeleton"] --> E["Dummy test, then measured cold fit"]
    classDef support fill:#dcecff,stroke:#37608a,color:#10253b;
    class A,B,C,D,E support;
```

Case fit, actual port-wall clearance, cable/ribbon reach, cooler mounting and
seals remain separate cold-fit gates. Preserve the existing provisional USB
board placement: its nominal outer edge is tangent to the right wall, not a
validated insertion clearance. Resolve that measurement before populated case
fit rather than silently relocating hardware to manufacture a digital clearance.

## Decision log

| Decision | Reason |
|---|---|
| Add bearing, not more guessed screw holes | Improve gravity support without altering OEM hardware. |
| Keep underside seats provisional and editable | Photographs cannot establish component-free bearing land. |
| Reuse case mounting expressions in fixtures | Avoid drifting hole spacing or floor-to-seat height. |
| Use clearance bores on estimated patterns | Allow measurement and gentle inspection without forced registration. |
| Freeze v4-v21 before regeneration | Preserve identifiable earlier test and review candidates. |
