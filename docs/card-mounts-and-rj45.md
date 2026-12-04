# Card retention, side charging port and RJ45 repair

**Implementation status: v13 R2 reviewed for digital preparation and unpowered local fit coupons only.**
NVMe edge supports, card screw references and a side-facing charging-jack cradle
are implemented. The Wi-Fi mount represents retained OEM hardware, not a new
printed repair. A functional RJ45 housing is **blocked on physical evidence**.
No actual fit, electrical or powered thermal tests have been performed.

**User correction:** the requested reconstruction belongs to the largest of the
four grey motherboard ports, `MainPort0` (RJ45). Its current solid is still only
a placeholder, not a replacement plug guide or latch housing. The external
charging-jack pod was an added mounting bracket, not this repair, and is not an
accepted packaging solution. Do not treat v13's specialist checks as user
acceptance of that bracket. The next geometry revision must address this
distinction; the surviving RJ45 contact holder/frame still needs confirmation.

Open [v13 in FreeCAD](../v13/acer-homelab.FCStd). Native views:
[NVMe cradle](../v13/freecad-nvme-cradle.png),
[Wi-Fi mounting](../v13/freecad-wifi-mount.png) and
[side charging jack](../v13/freecad-side-charging.png).
V4-v12 artifacts remain unchanged.

## NVMe holder

The existing provisional M.2 2280 position, socket and M2 tail screw centre are
retained. Two floor-connected rails now support **only 1 mm edge strips** of the
22 x 80 mm card, over a 61 mm length. They leave the centre open for underside
components and air movement, rather than squeezing chips against a solid bed.
Outer guides have 0.35 mm side clearance, 3 mm walls and 2 mm height. Their tops
do not clamp the card. The existing tail boss takes a purchased M2 heat-set
insert and a provisional M2 x 5 metal screw, now shown in silver.

The two represented bearing strips each have 61 mm2 contact area. There is 8 mm
from the nominal card underside to the floor, excluding the edge seats and
local tail boss. The 1.6 mm board thickness, 22 x 80 outline, 3.5 mm screw inset
and component-free edges are estimates, not confirmation of the user's SSD.
Verify the real drive interface, length, socket seating height, underside
components and screw/head before printing. Do not bend the drive down to its
boss or insert it parallel if its real connector requires angled insertion.
The guides start 10 mm beyond the socket; actual insertion/removal travel still
needs a cold-fit check.

## Wi-Fi support

The current estimated Wi-Fi location lies **over the measured motherboard**.
A floor post there would penetrate it; a native probe reproduced approximately
27.35 mm3 overlap at the proposed screw centre. That is not an acceptable support.

V13 instead shows an original-style electrical socket, a **purchased/OEM metal
M2 standoff**, a mounting hole in the estimated Wi-Fi card and a metal screw.
No board cutout, new drilled hole, adhesive mount or case post is invented.
The card's XY estimate is unchanged; its seat height is explicitly provisional
at 4 mm. The assumed 22 x 30 x 1 mm card and screw centre follow named parameters.
This keeps socket support at one end and a screw seat at the other, without a
printed block pressing on the motherboard or RF/antenna area.

The illustrative M2 x 4 stack gives 3 mm nominal engagement and 0.5 mm blind-tip
clearance. **Reuse and measure the real OEM socket, mount and fastener.** The
represented blind metal post is not evidence that the actual board has that
post, thread, height or mounting-hole position. If the mount is missing, a real
photo and measurements are required before designing a chassis-anchored bracket.
Do not install a loose standoff on the board or drill it to match this estimate.
No riser, extension cable or electrical relocation is assumed.

## Charging jack beside Ethernet

The wired OEM charging jack now faces the same case side as Ethernet, with
estimated body Y27..37 mm preceding Ethernet Y45..61 mm. Its barrel axis is X.
The old front-wall hole and old front cradle are removed.

Because putting this jack and floor posts inside the board outline would conflict
with trusted geometry, it uses a deliberately **external side pod**, not a
flush-mount claim. A bottom seat, open-top front/rear stops and a removable
two-M2 strap capture the represented jack. The stops resist axial plug forces
through the case floor, rather than relying solely on strap friction or the
electrical lead. The front notch clears the estimated barrel; the rear notch and
strap relief reserve lead-exit space. The side panel hole is a wire passage.
No bare adapter contacts or custom power connector are printed.

The first printing review found 1 mm unsupported shelves under both stops.
The corrected seat and floor now extend beneath them. A small supported
rear-corner relief clears the neighbouring I/O-panel boss without changing the
jack's seating datums or the pod's overall footprint.

The pod plastic extends to X=-22 mm and the barrel to X=-24 mm, compared with
the nominal shell edge X=-4 mm. Including the barrel, the overall X envelope is
312 mm; the split parts still fit the 256 mm printer axes. The side pod is a
provisional packaging tradeoff, not a measured representation of the old laptop.
Check actual jack shoulders, dimensions, wire exit, cable reach, insulation,
edge protection, connector access and pull loads before use. The lead itself
is not routed or electrically simulated. Do not extend or rewire it based on CAD.

Panel service is not a straight outward pull past the pod. With panel screws,
electronics and the harness removed and the lid off, the nominal empty model
allows a vertical lift. Actual printed sliding clearance still needs checking.
Do not lever the PCB or pull on the jack lead. Populated-board service clearance
is not established.

## RJ45 housing, proposal only

The supplied scan shows eight contacts and part of a metal frame, but does not
establish what still survives on the current board or the plug's proper seat.
`MainPort0` remains an estimated clearance envelope and now carries a native
`RepairStatus` warning. It is not a printable replacement, a contact model or
evidence that a plug can safely be inserted.

The proposed repair, **only if the original contact carrier and spring contacts
are intact**, is a removable case-mounted guide/latch cassette. A guided plug
would approach the surviving electrical connector in its original alignment.
Its latch catch and insertion stop would transmit cable forces into the case
and panel anchors, not into the contacts or solder joints. Start with a separate
low-filament cassette and a spare disconnected plug, away from the board.
After that mechanical test, establish alignment with the unpowered board
without forcing a plug over exposed pins.

If the insulating contact carrier, spring alignment or electrical body is gone,
a printed latch cannot restore contact geometry, insulation or the correct
pressure. Use the correct replacement OEM jack/contact assembly, with appropriate
electronics repair, before designing a surrounding mechanical holder. No generic
RJ45 pin spacing, guessed latch depth or printed carrier is being substituted.

```mermaid
flowchart LR
    P["Spare plug, separate bench test"] --> G["Proposed guide and latch cassette"]
    G --> C["Case and panel anchors carry cable load"]
    E["Existing electrical contact carrier"] -.-> G
    U["Close-up photos and measured seating datum required"] --> E
    classDef proposed fill:#fff0cd,stroke:#876418,color:#392900;
    classDef retained fill:#dcecff,stroke:#37608a,color:#10253b;
    class P,G,C,U proposed;
    class E retained;
```

Required evidence: straight-on and side close-ups with a ruler, surviving
plastic/metal dimensions, pin/carrier condition, board-edge relationship, correct
plug seating depth and clip orientation. The user was unavailable when asked;
functional repair geometry is deferred rather than guessed. No trial insertion,
pin bending, powered test or cable-locking claim is recommended.

## Verification and release scope

The generator and 44 headless tests pass, including card seating/clearance,
captured-jack translation, closed old front opening, unobstructed nominal Ethernet
approach, fully supported fence roots, exact local fit coupons and saved card/DC
parameter edit/reopen/revert. The SSD mounting-hole depth now follows its thickness:
a 2.1 mm test card no longer leaves material across the screw hole. Two actual native GUI
tests pass after recompute and save/reopen. Native captures and Blender scene
are refreshed. `v13/validation.json` records the dimensional results.

Only left-base, I/O-panel and DC-strap **native print geometry** change from v12.
Ten STL exports are byte-identical. The right-base STL is retessellated but its
native solid is unchanged; it does not require reprinting. All 307 frozen earlier
artifact fingerprints match. Sixteen geometry-only STL/3MF pairs are supplied,
with OEM cards, sockets, screws and metal inserts excluded. The skeleton, lids
and earlier coupons retain their geometry. Black ABS and the P2S's 256 mm XYZ limit remain
the intended process. Keep the existing 0.20 mm maximum-layer, insert-coupon,
seam-coupon and brim/exclusion checks.

Use the unchanged small fit coupons as before. Two new exact base crops avoid a
full-case trial: [DC capture coupon](../v13/print/13-dc-jack-fit-coupon.3mf)
(21 x 25.2 x 21 mm, used with the separate
[DC strap](../v13/print/10-dc-jack-strap-ESTIMATED.3mf)) and
[SSD guide coupon](../v13/print/14-ssd-guide-fit-coupon.3mf)
(28.7 x 12 x 13 mm). Print flat in the supplied orientation in the same ABS/profile.
Match dimensions first; test nonconductive dummy card edges and a disconnected
jack, never the exposed RJ45 pins. The short guide sample does not establish
full drive insertion travel, long-rail warp or component clearance.

Do not print the new full left
base or rely on its real card/jack fit until actual stock, sockets, card edges,
connector access and retention have been checked. Wi-Fi still requires its
verified original mount. The RJ45 repair is not ready to print. Unpowered
cold-fit is a prerequisite to any separate supervised powered comparison, not
certification for unattended use.

## Decision log

| Decision | Reason |
|---|---|
| Preserve v4-v12 and deliver v13 separately | Keep physical tests and previous reviews reproducible |
| Use edge-only SSD seats and retain the M2 tail mount | Support the PCB without a solid bed against underside chips |
| Represent the original Wi-Fi socket/metal standoff | Avoid a floor post through the measured motherboard or an assumed riser |
| Use an external charging pod beside Ethernet | Keep guessed jack/support geometry clear of trusted motherboard geometry |
| Add positive jack stops and a separate strap | Carry plug pull/push into the case rather than the electrical cable |
| Defer the functional RJ45 housing | Missing contact-carrier and seating information cannot be safely invented |

## Specialist review

All three independent specialists returned **no blocking findings** for corrected
candidate `46ee6ce6c8e65f0b6c71683b52c77b4d95a90e47ebd6e3b63bc0b961cee29b9c`,
limited to digital preparation and unpowered local fit coupons. The printing
reviewer closed R1 finding MFG13-01 using actual native and exported-mesh checks.
CAD independently verified the saved parameter edit/reopen/revert, exact crops
and preserved source geometry. Mechanical review verified retained jack capture
and the empty-panel vertical lift, not real pull strength or populated service.

The [review record](../v13/specialist-review.json) and
[evidence archive](../v13/review-evidence.zip) preserve the exact scope and reports.
The 57 reviewed files remain unchanged; narrative release status and post-review
records are outside that manifest. The monitor stopped after all three rechecks.
Physical fit, OEM Wi-Fi mount availability and functional RJ45 repair remain
unresolved. No full-case-print, powered or unattended-use approval is implied.
