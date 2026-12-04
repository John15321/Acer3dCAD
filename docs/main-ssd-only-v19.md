# Main SSD slot only, v19

**Implementation status:** the speculative second SSD bay is removed and the
Wi-Fi card is turned toward the heat pipe following the user's corrections.
V18 remains frozen as historical evidence, not the current layout.
V19 retains the main socket's four-length mounting.
Physical fit, purchased hardware and powered/thermal operation are unverified.

The removed items are the second bay's four anchors and insert references, two
seats/guides, card/riser planning objects, parameters and fixture 21. Its former
position is plain case floor again. No second SSD socket or Wi-Fi-to-NVMe
adapter compatibility is claimed. Estimated Wi-Fi hardware is not evidence of
an available SSD expansion slot.

The main motherboard-mounted SSD socket, measured PCB, cooler, RJ45 prototype
and unrelated installed hardware are unchanged. Only the main bay supports
2230/2242/2260/2280, with one movable purchased M2 standoff and four low anchors.

## Wi-Fi orientation

The Wi-Fi card now extends toward the heat pipe, in negative Y: Y72..102
instead of Y102..132. Its X146..168 and mating-edge datum Y102 stay fixed.
The estimated socket housing is reversed to Y102..106, and the OEM metal
standoff, hole and retaining screw move together to (157, 75.5).
This is a 180-degree in-plane reversal about (157, 102), not a newly invented
socket or a printed post through the motherboard. `WifiY` denotes the
mating-edge datum; the card minimum is `WifiY - WifiLength`.

The direction follows the user and original photo. Socket height, card outline,
absolute pose, screw inset, antenna routing and actual OEM mount remain
unmeasured estimates. Check the real card and leads against the hot pipe
before populated fit. No CPU/heat-pipe geometry is moved to accommodate it.

| Format | Main screw centre XY, mm |
|---|---|
| 2230 | 21.5, 160.5 |
| 2242 | 21.5, 172.5 |
| 2260 | 21.5, 190.5 |
| 2280 | 21.5, 210.5 |

These are relative increments of 12/18/20 mm from the existing photo-informed
2242 datum, not a newly measured connector specification. The 42 mm default
and fixed OEM socket remain. 22110 still does not fit the unchanged rear wall.
The 80 mm bay has 61 mm bare-edge support rails, leaving 10/9 mm connector/tail
exclusions, not continuous 80 mm contact.

Keep the provisional 6 mm-body, 4 mm-AF M2 standoff at only the selected tail
position. Its assumed male stud is 3 mm and female depth at least 4 mm. With
the assumed 1.6 mm card and M2x5 screw, nominal engagement is 3.4 mm and
blind-tip clearance 0.6 mm. Unused anchors end 6 mm below the card seat.
Match actual stock; leave no spare tall posts, screws or proud insert rims
under a longer card.

## Physical gate

Use [fixture 19](../v19/print/19-ssd-retention-fit-coupon.3mf), which retains the
main bay's exact geometry and has no socket. It is a detached, unpowered
nonconductive-dummy test, never a fixture to stack over the motherboard.
Print the matched insert coupon first, in intended black ABS at no more than
0.20 mm layers. Inspect actual P2S plate limits, brims and slicer paths;
nominal printer volume is 256 x 256 x 256 mm.

Measure actual inserts, riser threads, screw/head/driver, card notch and
underside components, component-free edge strips, OEM carrier and socket
seating before populated fit. Preserve OEM cooler mounting/preload/seals.
Supervised baseline/comparison thermal testing is still required before
powered acceptance. No unattended-operation approval is implied.

## Decision log

| Decision | Reason |
|---|---|
| Remove the second bay instead of merely hiding its card | The user corrected the assumption of a second SSD-capable slot |
| Remove its parameters, brass references and fixture 21 | Prevent stale exports or controls suggesting supported hardware |
| Preserve the main four-length system and OEM hardware | The correction does not change the main socket or measured board |
| Reverse the Wi-Fi card and its retention references toward the pipe | Correct the direction without moving its mating-edge datum or inventing an SSD socket |
| Freeze v18, deliver v19 | Keep earlier files and review evidence identifiable |

See the [editable assembly](../v19/acer-homelab.FCStd),
[native corrected view](../v19/freecad-main-ssd-only.png),
[native Wi-Fi detail](../v19/freecad-wifi-detail.png),
[validation](../v19/validation.json), [verification](../v19/verification.json)
and [specialist verdicts](../v19/specialist-review.json).
