# V14: three improvement rounds

**Implementation status: round 3 under validation, not released for full-case printing.**
V4-v13 deliverables are frozen. The measured motherboard, five mounting centres
and original heat pipe remain the dimensional authority. Black ABS, purchased
heat-set inserts and the P2S's 256 mm XYZ limits remain unchanged.

## Correcting the hardware interpretation

The largest of the four grey mainboard ports is the RJ45. Its missing plug
guide/latch construction is distinct from the charging jack beside it. V13's
external charging pod was an added bracket, not an original laptop part or an
Ethernet repair. V14 removes that external pod.

The user confirmed that the NVMe socket is attached to the motherboard. In
`IMGS_OG/open.jpg`, the SSD assembly lies beside the motherboard edge. This does
not justify a freely positioned socket or an extension cable. V13's socket was
already touching that edge, but was only an unslotted block and did not represent
the card entering it. V14 links its mouth to the measured board edge, gives it
an open card slot, and seats the card 1.5 mm into that mouth. A native `MountedOn`
link identifies the motherboard. The 2.5 mm card seat and socket details are
editable estimates, not measured mounting geometry. No riser is assumed.

The SSD rails, tail insert and screw now follow that raised seat and insertion
depth together. The original socket must be retained. Verify the actual drive,
socket plane, underside components, component-free edge strips and angled
insertion travel before using the supports.

## Charging mount

The provisional wired jack is now inside the nominal case, above the PCB.
A separate flat-print cradle attaches through the panel and case frame using a
purchased M2 screw. A cradle-seat-level key registers it against rotation. Two M2
strap screws are on the side away from the measured board mounts. The external
floor extension and tall exterior posts are gone; only the jack's face appears
at the panel. This is a packaging proposal, not proof of actual jack dimensions
or original harness reach.

The mounting cradle must not obstruct either measured board screw near Y39.8.
Its blind pockets, panel fastener, key and strap need physical insert/fastener
checks. Do not drill the motherboard, extend wiring or force the jack into it.
The cradle's position above the board requires an unpowered clearance check.

## Three-round record

| Round | Intended improvement | Review status |
|---|---|---|
| 1 | Board-mounted SSD engagement and internal charging cradle | 45 headless + 2 native GUI passed; reviewers identified missing frame coupon |
| 2 | Complete keyed DC fixture and separate RJ45 mechanical bench prototype | 47 headless + 2 native GUI passed; all three specialists found no digital blockers for local bench preparation |
| 3 | Flared body entry and explicit clip release/service checks | Validation in progress |

Any RJ45 prototype is for a disconnected spare plug on the bench, away from
the motherboard. Actual remaining contact-holder/frame condition and the plug
seating datum are unknown. No printed electrical carrier, trial insertion over
exposed pins or functional locking/electrical claim is authorized by the model.

## Complete charging fixture

The first printing and mechanical reviews independently found that panel-only
coupon 13 omitted the 3 mm frame needed by the M2x8 screw and locating key.
That omission was reproduced: mounting the cradle directly against the panel
causes 8 mm3 key interference and drives the screw 1 mm past its relief.

Use **all four** local parts: panel coupon **13**, exact frame coupon **16**,
cradle **15** and strap **10**. The frame retains the actual wall, bolt hole and
key recess. The panel crop now reaches the real panel top, preserving the
5.4 mm ligament over the jack aperture instead of a fragile 0.4 mm test edge.
Print the panel face-down as exported; print frame, cradle and strap flat in
their own supplied orientations. Do not remove the frame, close its gap or use
the long screw in a panel/cradle-only stack.

Match the actual inserts first. The provisional assembly uses three M2 inserts,
one M2x8 horizontal panel/frame screw and two M2x5 strap screws. Insert the
cooled, disconnected jack into the cradle, fit the strap, then move the
subassembly horizontally into the panel/frame, engaging the key and barrel.
Reverse that motion for removal; do not lever the jack vertically through
the closed panel hole. Check the original harness remains slack and insulated.
The small frame does not establish full-case stiffness, pull strength or creep.
The frame has a **2.4 mm bridge span** over its key recess. Inspect its actual
sliced paths and printed underside for sag before engaging the key. Do not force
the fit or automatically trap support inside the small recess.

## RJ45 guide/latch bench concept

The amber `Rj45BenchGuide` and blue removable lid are hidden under **FitTests**,
not installed over the motherboard, not part of the assembly STEP and not the
grey Ethernet reference. Their CAD position is deliberately off-board.
Exports **17** and **18** contain only the plastic guide and lid.

The open entry, side guides, rear stop and removable lid constrain a spare
plug body. A supported, adjustable catch projects into a lower clip channel;
an underside opening gives access to release the real plug's clip. Remove the
lid if a plug sticks, rather than pulling hard. No electrical contacts or
printed contact carrier are modelled.

The initial body allowance is **12.2 x 8.5 mm**, with 0.25 mm side clearance,
0.3 mm roof clearance and a 16 mm insertion-depth estimate. The clip-channel
width, catch position/height and seat are independent named parameters.
These are **trial dimensions, not measured 8P8C compliance or proof that the
user's plug will lock**. Measure a spare disconnected plug before printing and
adjust the catch to that plug away from any board. The two lid screws are
provisional M2x5 into matched M2 inserts; the lid prints separately, avoiding a
closed unsupported roof. Do not glue the lid or trap an untested plug inside.

Round 3 adds a **1.2 mm-long, 0.8 mm-wide entry flare on each side** of the
body channel. It stops before the catch and leaves the seated channel, rear
stop and catch position unchanged. It eases body entry, **not automatic clip
engagement**. The square catch remains deliberate: manually depress the
measured spare plug's clip during entry, then check whether it can return and
release freely. Do not force an unknown clip over the catch.

The [underside release view](../v14/freecad-rj45-release.png) shows an ivory
**clearance probe, not a supplied part**: a 2 mm tool path from below immediately
before the catch. Its native centre follows the catch at X minus 1.1 mm.
This proves only access to the channel; the real clip is not modelled. Start
with the lid off, confirm easy withdrawal, then fit the lid loosely and check
release before applying retention force. If it sticks, stop and remove the lid.

The real port still requires photos/measurements of the surviving electrical
carrier and correct plug seat before this concept can become a case-mounted
repair. A successful bench clip test would not establish safe electrical mating.

## Decision log

| Decision | Reason |
|---|---|
| Preserve earlier artifact hashes | Keep existing physical tests reproducible |
| Anchor the SSD mouth to the measured board edge | The socket is soldered to the motherboard, not relocated |
| Move the charging bracket inside the case | Remove the confusing, unrequested exterior pod |
| Keep the charging cradle separate from the panel | Print each in its natural supported orientation |
| Separate RJ45 bench work from electrical integration | Missing physical evidence must not become guessed contact alignment |

Only small, measured unpowered fit trials are an intended milestone. Actual
assembly, strength, ABS creep and thermal performance are unverified. Preserve
OEM cooler preload and seals. No powered or unattended-use approval is implied.
