# Four-length SSD mounting, v18

**Implementation status:** editable mechanical candidate, with digital verification
and independent review recorded in `v18/`. Physical fit and electrical operation
are unverified. Prepare detached, unpowered nonconductive-dummy fixtures first.
The optional Wi-Fi-fed bay is not a working adapter assembly.

The measured motherboard, cooler and OEM SSD/Wi-Fi sockets are unchanged.
The main SSD keeps the photo-informed 2242 position from v16. Both bays now have
four recessed insert anchors, 61 mm bare-edge support rails and one movable
purchased M2 male/female standoff per used bay. Unused anchors remain low rather
than pressing tall posts against a longer drive's components.

## Dimensional contract

All coordinates are assembled millimetres. Card width is provisionally 22 mm.
Positions share the existing card-end datum, not a newly measured connector
drawing. Relative increments are correct for the named lengths; absolute socket
insertion, notch and seating geometry still need physical verification.

| Format | Card length | Main screw centre XY | Optional bay screw centre XY |
|---|---:|---|---|
| 2230 | 30 | 21.5, 160.5 | 121, 160.5 |
| 2242 | 42 | 21.5, 172.5 | 121, 172.5 |
| 2260 | 60 | 21.5, 190.5 | 121, 190.5 |
| 2280 | 80 | 21.5, 210.5 | 121, 210.5 |

Consecutive holes are **12, 18 and 20 mm apart**, all present simultaneously.
22110 is deliberately unsupported: its tail would exceed the unchanged case's
rear interior. Neither bay claims every M.2 key, width or interface.

The 80 mm bay has a **61 mm rail seating run**, from card-relative Y+10 to
Y+71, leaving 10 mm at the connector and 9 mm at the tail. These exclusions
preserve socket and tail access. There is no continuous 80 mm contact strip:
the requirement is mounting the four card lengths, not supporting every
millimetre of each edge.

The main card underside is Z=2.5, with anchor tops at -3.5. The optional card
allowance is Z=4, with anchor tops at -2. Main/optional relief bottoms leave
2.5/4 mm of material above floor underside Z=-11. The underside component
allowance is provisionally 1.5 mm, excluding the bare edge seats and tail.
Actual double-sided cards, components and OEM carrier need inspection.

The provisional purchased standoff has a 6 mm body, 4 mm across flats, 3 mm
male M2 stud and at least 4 mm female thread depth. With a 1.6 mm card and M2x5
retaining screw, nominal engagement is 3.4 mm and blind-tip clearance 0.6 mm.
The male stud engages the assumed 3 mm insert. Match actual stock, threads,
heads and insulation before use. Thread shapes are schematic, not printable.

Move the single standoff to the selected length, then install only the matching
retaining screw. Never leave tall spare standoffs, screws or proud insert rims
under a longer drive. Do not drill the motherboard.

## Optional Wi-Fi-fed bay

The photo label identifies QCNFA435A, consistent with PCIe/USB Wi-Fi rather
than Intel CNVio. That does **not** make its A/E-key host socket a direct
M-key NVMe socket. A verified purchased A/E-to-M PCIe adapter is required,
and replaces the Wi-Fi card. The ADT-Link R54SF is an example of this adapter
class, not an approved fit or purchase recommendation.

The spare mechanical bay occupies X110..132 and Y130.5..210.5 for an 80 mm card.
Its card and movable standoff are hidden **PLANNING ONLY** references under
Construction, excluded from installed hardware/STEP. No adapter PCB, flex route,
remote socket or electrical connection has been invented. Actual adapter
geometry, host PCIe routing, power, keying, firmware enumeration and NVMe boot
remain unverified. Do not assume a particular link generation or performance.

## Cheap fit sequence

Use [fixture 19](../v18/print/19-ssd-retention-fit-coupon.3mf) for the main bay and
[fixture 21](../v18/print/21-wifi-nvme-fit-coupon.3mf) for the optional bay.
Each is an exact full-length crop of the corresponding new base, containing
all four anchor holes and both rails. Neither contains a socket.
They are detached fixtures for nonconductive dummies, not parts to attach
over the real motherboard. Install inserts only into empty plastic away from
electronics and batteries.

Print in the intended black ABS at no more than 0.20 mm layer height using
the matched insert coupon first. Check brim and printer exclusions in the slicer.
The P2S nominal build volume is 256 x 256 x 256 mm. Check hole fit, flatness,
rail height, driver access, standoff threads and underside clearance at each
length before considering a full base print. CAD checks do not replace this.

The optional 2280 anchor clears the nominal 6 mm rear seam-driver envelope
by only **0.4 mm**. Measure the actual shaft/barrel and cold-check an empty
base joint after printing. Assemble the seam before fitting electronics.
The bay coupon omits the seam boss, so it cannot validate this access.

Only after adapter measurements and unpowered cold fit should supervised
electrical/thermal comparison testing be considered. Preserve OEM cooler
preload/seals. No unattended-operation approval is implied.

## Decision log

| Decision | Reason |
|---|---|
| Keep both OEM sockets fixed | Preserve the measured/photo-registered motherboard arrangement |
| Four low anchors, one movable riser per used bay | Avoid loading underside components at unused shorter positions |
| 61 mm seating rails within the 80 mm bay | Preserve 10/9 mm connector/tail exclusions, not continuous edge contact |
| Preserve 2242 default | The longer silver OEM carrier is not evidence of an 80 mm card |
| Separate optional adapter bay | A/E Wi-Fi and M-key NVMe do not mate directly |
| Omit 22110 | It does not fit the unchanged rear-wall envelope |
| Require detached dummy coupons | Socket, adapter and hardware stock are not measured |

## References and evidence

The [industry form-factor reference](https://things-embedded.com/us/faq/m2-form-factor-sizes/)
describes the 30/42/60/80 mm formats and interface/key distinction.
[ADT-Link R54SF](https://www.adtlink.com/product/R54SF.html) documents the
A/E-to-M adapter class. Neither establishes this laptop's electrical compatibility.
The original hardware photos remain the source for module identification.

See the [editable assembly](../v18/acer-homelab.FCStd),
[native bay view](../v18/freecad-ssd-bays.png),
[validation](../v18/validation.json), [verification](../v18/verification.json)
and [candidate-bound specialist verdicts](../v18/specialist-review.json).
The [v16 photo registration](ssd-placement-v16.md) still governs the main socket.
V4-v17 artifacts remain frozen.
