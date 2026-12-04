# Fan lead and PCB-straddling ports, v12

**Implementation status: implemented, digitally tested and reviewed by all three specialists with no digital blockers for preparation toward measured, unpowered cold-fit.**
The next milestone is model preparation for an unpowered cold-fit, after measuring
the actual interfaces. This is not authorization for a full-case print or powered
operation. The original measured PCB, five mounting centres and corrected original
heat pipe are unchanged. V4-v11 artifacts remain frozen.

Open [the editable assembly](../v12/acer-homelab.FCStd). The real FreeCAD
[fan-lead view](../v12/freecad-fan-cable.png) and
[side-on port view](../v12/freecad-ports-side.png) show the changes without the case
obscuring them. Black ABS remains intended; grey is only an inspection colour.

## Dimensional contract

The measured PCB substrate occupies world Z=-1..0 mm. The user identified the
ports as projecting on both sides, rather than being top-mounted. Photographs
support this arrangement but do not establish exact connector sizes or offsets.
The references now wrap around the board edge with a 0.15 mm passage allowance
cut into the estimated connector, never into the measured PCB. Shallow face
recesses are visual references, not reconstructed connector internals.

| Estimated reference | Y start / width, mm | Bottom / top Z, mm |
|---|---|---|
| Ethernet | 45 / 16 | -4 / 10 |
| First USB-A | 67 / 14 | -3.5 / 3.5 |
| HDMI | 87 / 16 | -2.5 / 3.5 |
| Second USB-A | 107 / 14 | -3.5 / 3.5 |
| Main audio | centre 128 / diameter 6 | -3.5 / 2.5 |

These are editable estimates, not dimensions inferred accurately from perspective
photos. Extending the old guessed Ethernet body below the PCB exposed a
131.50 mm3 collision with the base at the two measured supports at Y=39.8 mm.
Their locations are trusted. Only the estimated port layout was revised, retaining
the connector order and separating panel openings. Measure the actual board edge
before relying on this layout.

The floor top is Z=-8 mm, leaving at least 4 mm nominal clearance below the
represented main ports. `IoBottom` is now -5 mm rather than -4 mm. Panel apertures
use the same port aliases with 0.75 mm padding; the two lower panel fastener axes
move from Z=-3 to -4 mm. The panel bottom meets the floor boundary at Z=-8 mm.
Approach volumes prove only that the reference housing outline plus padding can
pass through the wall/panel. They do not model real plug boots, Ethernet latches,
insertion travel, release fingers or tolerances.

## Fan cable

`FanCable` is a continuous native sweep following three straight runs and two
5 mm centreline-radius bends. Its provisional bundle radius is 0.65 mm at Z=3 mm.
It exits near (203, 90), forms a slack loop and ends at (181, 103), mating with an
ivory plug and board-header envelope. The casing has a corresponding clearance
hole. This is a reference for the existing OEM exit, not an instruction to drill
or modify the real fan casing. This models one bundled lead, not individual conductors, measured length,
a connector standard or a pinout.

`Hardware > RoutingKeepouts > FanCableKeepout` is a hidden, nonphysical reference:
an additional 1 mm radial allowance around the free run. It excludes the first
4 mm of the casing connection and the mating plug. The entire physical cable,
including that root, is checked separately against nonmating hardware and plastic.
The allowance remains at least 1.35 mm from the measured board and 4.78 mm from
the right base. It is excluded from print exports, STEP and Blender; the physical
lead, plug and header are included in assembly exchanges and previews.

The route/header position and 5 mm bend are unmeasured assumptions. Retain the
OEM lead and routing provisions. No printed clip or electrical modification is
specified. Real retention and slack must prevent migration into the impeller,
hot pipe, sharp metal, inserts, screws or lid seam without tension at the plug.

```mermaid
flowchart LR
    A["OEM fan exit"] --> B["Provisional smooth slack loop"]
    B --> C["OEM plug and header"]
    B -.-> D["Hidden radial allowance"]
    E["Port Z and Y aliases"] --> F["Mid-mount reference bodies"]
    E --> G["Panel apertures"]
    H["Unchanged measured PCB and mounts"] --> F
    classDef physical fill:#dcecff,stroke:#37608a,color:#10253b;
    classDef reference fill:#fff0cd,stroke:#876418,color:#392900;
    class A,B,C,E,F,G,H physical;
    class D reference;
```

## Verification and print scope

The generator and all 38 headless regressions pass. Two actual native FreeCAD GUI
tests pass after recompute, save/reopen and appearance serialization. Cable,
plug/header, keepout and all five ports are valid single solids. Tests exercise
fan-position changes and USB bottom-Z changes through save/reopen/revert, including
the linked panel opening. Export checks verify watertightness, orientation,
millimetres, STL/3MF agreement and the P2S's 256 mm XYZ limit.

Only `01-base-left` and `05-io-panel-ESTIMATED` print geometry change from v11.
The other 12 STL exports are byte-identical, including the right base, lids,
skeleton and coupons. All 259 earlier artifacts are unchanged. Fourteen
geometry-only 3MF/STL pairs are supplied, not pre-sliced Bambu Studio projects.
Keep the existing ABS insert and seam coupon gates, maximum 0.20 mm print layers,
and brim/exclusion checks. Do not replace a physical test already underway.

Native captures and the Blender scene have been refreshed. Blender's pre-existing
OCIO mismatch uses fallback colour management; independent native FreeCAD GUI
tests establish the saved colours. `v12/validation.json` contains dimensional
results; `v12/verification.json` records the release checks.
`v12/build-sources.zip` preserves this revision's generator, parameters and tests.

## Specialist review

All three independent specialists returned **no-blocking-findings** for candidate
`8024aea7b448eb6a549efeb7332ec1de1b3560f6779348fee396f7ab911b3795`,
the 53-file manifest in `v12/review-candidate.json`. The reviewed files remained
unchanged. [The verdict record](../v12/specialist-review.json) and
`v12/review-evidence.zip` retain their findings and focused native/mesh evidence.
These are new v12 reviews, not transferred v11 approvals.

Printing review independently confirmed floor-supported sill growth, panel webs,
inside-face-down export and the provisional lower fastener clearance. CAD review
confirmed zero-gap cable joins, 48.708 mm represented centreline length, exact
saved multi-parameter restoration, preserved measured geometry and correct
STEP/print scope. Mechanical review checked the physical cable root separately
from the larger free-route allowance, the panel's screw/head/driver stacks and
unchanged cooling interfaces. No correction was required for this narrow digital
milestone. The review monitor stopped because only physical evidence remains.

Actual dimensions, cable retention, stock and fit remain
**blocked-on-physical-evidence**. None of these reviews approves a full-case print,
powered use or unattended operation.

## Physical gates

Measure port X/Y/Z positions, widths/heights, board-edge relationship, underside
components and actual plug/latch/boot envelopes before printing the revised left
base or panel. Verify the lower panel screws, their heads and inserts cannot touch
either side of the PCB, port shells or real plugs. Match actual inserts using the
ABS coupon before case assembly.

With adapter and battery disconnected, cold-fit the OEM fan and cooler unchanged,
then verify header location, plug access, available lead length, bend tolerance,
slack and restraint with the lid fitted. The modelled slack is not proof the real
lead reaches. Never bend the heat pipe or change CPU preload to make the case fit;
restore the OEM blower/radiator seals. Confirm fan rotation is unobstructed without
power and no cable can move into it.

Only after cold-fit passes, perform supervised powered comparisons against the
OEM cooling baseline. Stop for abnormal heat, fan behaviour, odour or deformation.
No fit, electrical or thermal tests have been performed on the user's hardware;
the model is not certification for unattended service.

## Decision log

| Decision | Reason |
|---|---|
| Keep v4-v11 immutable; deliver v12 separately | Preserve the physical-test and historical references |
| Relieve connector envelopes, not the measured PCB | Show mid-mount placement without inventing trusted board cutouts |
| Revise estimated port XY, never measured supports | Resolve the newly exposed Ethernet/post collision at its uncertain source |
| Link panel cuts and lower fasteners to the same parameters | Keep below-board bodies and case openings consistent |
| Use a native continuous cable sweep | Avoid invalid or disconnected tangent-cylinder/torus Boolean unions |
| Keep free-route allowance hidden and nonphysical | Distinguish routing space from OEM hardware and printable plastic |
