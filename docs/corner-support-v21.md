# V21 SSD-side corner-notch support

**Implementation status:** support and detached coupon implemented. Candidate-specific
checks and specialist verdicts are in `v21/verification.json` and
`v21/specialist-review.json`. Physical stock and populated fit remain unverified.
The next milestone is detached, unpowered nonconductive-dummy coupon preparation.

The [editable assembly](../v21/acer-homelab.FCStd) adds the missing support under
the half-hole at the motherboard corner beside the main SSD socket. The measured
PCB, original cooler, five closed-hole supports, SSD and Wi-Fi geometry are unchanged.
The new support uses the same underside seating plane and blind M2 insert
construction as the existing board mounts.

| Feature | Value, mm |
|---|---|
| Measured open-notch centre, assembly XY | 3.14, 135 |
| Measured notch radius / sweep | 1.6 / 180 degrees |
| Editable support radius | `CornerSupportRadius`, 3.1 default |
| Support top / existing floor | Z-1 / Z-11..-8 |
| Provisional M2 insert | 3.2 OD x 3, 3 pilot bore |
| Blind screw relief / material below | 5 / 5 |
| Detached coupon | 8 x 10 x 10, flat floor down |

## What changed

The original builder extracted only complete circular inner wires. The requested
half-hole belongs to the PCB's outer wire, so it was omitted. V21 identifies the
single measured 180-degree notch at the SSD-side source edge and transforms its
centre into the assembly frame. It does not infer a hole from a photo or add a
sixth closed hole to the board or the five-pin alignment skeleton.

The floor-rooted support stops at the substrate underside. Its annular top bears
on the existing PCB land around the notch, without a pin crossing the opening.
A 0.01 mm bearing probe verifies finite contact, not merely zero overlap.
The pocket carries a purchased insert, not a printed thread.

## Detached test and physical gates

Print [coupon 22](../v21/print/22-corner-support-fit-coupon.3mf) in black ABS,
floor down, after measuring insert stock. This is an exact crop of the left
base, not another part to install inside the case. Use a loose 1 mm nonconductive
dummy with a 1.6 mm radius semicircular edge notch to check seating.

For optional retention, match an M2 screw and an insulating washer that spans
the notch while staying on the real component-free land. The existing nominal
board stack is M2x5 through 1 mm PCB and 0.5 mm washer: 3.5 mm penetration,
3 mm insert engagement, 1.5 mm blind-tip reserve. Those dimensions are not an
instruction to clamp unmeasured hardware. Measure washer OD/ID/thickness,
underside components and usable land first; tighten gently and check flat seating.
The open notch does not provide positive lateral capture. Other measured
mounts locate the board. No PCB drilling or cooler-preload change is intended.

Do not stack the coupon below real hardware. Coupon success does not validate
socket alignment, complete board seating, full-case printability or powered use.
Require unpowered populated cold fit before supervised thermal comparison,
preserving all OEM cooler mounts, preload and seals. V20's Wi-Fi and RJ45 gates
remain in effect.

## Decision log

| Decision | Reason |
|---|---|
| Derive the centre from the measured outer-wire semicircle | Avoid photo placement guesses and fragile edge-number references. |
| Reuse the board seat and insert helper | Match the existing supports without changing trusted board geometry. |
| Separate corner support from the five measured closed holes | Keep existing mounting/skeleton registration unchanged. |
| Supply a small exact crop | Check stock and bearing cheaply before committing to a full base. |
