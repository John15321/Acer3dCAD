# V15: complete SSD support test

**Implementation status: prototype implemented, physical fit unverified.**
Digital verdicts are recorded separately in `v15/specialist-review.json`.
V14 is frozen.
This revision adds a separate SSD retention fixture, not a new installed part.
The measured motherboard, socket connection, cooling hardware and enclosure
geometry are unchanged. Physical fit and powered operation remain unverified.

## What improves

V14's 12 mm SSD sample checks the rail cross-section but omits the retaining
post and insert. Export **19** is an exact full-length crop of `BaseLeft`,
including both complete rails, guides, tail post and actual insert pocket.
It tests those features together without printing the whole base half.
It does not include or relocate the motherboard-mounted socket.
The fixture uses 13.82 cm3 of solid plastic, about 9.3% of the left base's
solid volume before slicer settings, brims and other overhead.

A hidden construction cylinder shows a provisional 6 mm diameter, 30 mm long
driver path above the retaining screw. This is a lid-off access check, not a
tool supplied for printing. Match it to the real driver.
Fit-test material annotations now reserve PLA permission for the bare outline
and registration skeleton; fastener and assembly-fit coupons specify black ABS.

## Bench procedure

Print `v15/print/19-ssd-retention-fit-coupon.3mf` flat as exported, at 100% scale,
in black ABS. It is geometry-only 3MF, not a configured slicer project.
The printer limit is 256 mm XYZ; inspect brims and exclusions and use at most
0.20 mm for every layer, including the first and adaptive layers.

Measure purchased inserts and try coupon 07 first. The provisional retention
stack is one M2 insert, 3.2 mm OD by 3 mm length, a 1.6 mm thick dummy and an
M2x5 screw. The modelled seat is Z2.5, with a 5 mm screw relief below it.
These are editable assumptions, not universal hardware specifications.

Use a loose nonconductive 22 x 80 x 1.6 mm card dummy with the modelled 2.2 mm
mounting hole, centred across its width and 3.5 mm from its tail. Check the
printed rails and post are coplanar and free of burrs before heat-setting.
Let the insert cool fully. The card should rest on the bare edge seats and
tail post without rocking or bowing. Start the retaining screw gently and
stop if it binds, bottoms, cracks plastic or bends the dummy. No torque or
pull-load rating has been established.

This fixture deliberately has **no socket**. Do not use it to test electrical
mating, insertion angle or connector engagement. Do not attach this duplicate
fixture to the motherboard or stack it inside the case. Its long floor may warp
differently from the case, so success does not validate full-base flatness.

Before using the actual supports, measure the real socket plane, drive type,
underside components, bare edge strips, retaining hole and insertion travel.
Retain the original motherboard-mounted connection. Local cold-fit does not
approve powered testing, thermal behaviour or unattended operation.

## Decision log

| Decision | Reason |
|---|---|
| Preserve installed geometry | No physical feedback justifies changing measured or previously reviewed fits |
| Add exact full-stack coupon | The short sample cannot test the tail post, insert, screw or support coplanarity |
| No dummy electrical socket | Unknown OEM dimensions must not become a fabricated mating interface |
| Driver shown only with lid removed | The lid blocks normal top-down service access |
| ABS for assembly-fit coupons | PLA shrinkage and insert behaviour do not validate the chosen case material |
