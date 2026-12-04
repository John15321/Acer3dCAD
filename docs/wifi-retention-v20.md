# V20 Wi-Fi placement and case-supported retention

**Implementation status:** provisional geometry implemented. Candidate-specific digital review is recorded in `v20/specialist-review.json`. Physical fit, insert stock, antenna clearance and thermal testing remain unperformed. Next milestone: detached, unpowered fastener-coupon preparation with a nonconductive dummy, not populated installation.

The [editable assembly](../v20/acer-homelab.FCStd) preserves the measured motherboard, cooler, main SSD bay and all previous revisions. Wi-Fi still points toward the heat pipe. The [registered photo comparison](../v20/wifi-photo-registration.png) corrects its estimated absolute position, without tracing or rescaling the PCB.

| Editable feature | Nominal estimate, mm |
|---|---|
| Socket mouth centre | X160.5, Y114 |
| Card envelope | 22 x 30 x 1, seat Z4 |
| Insertion into original socket | 1.5 |
| Open tail notch / retaining screw | X160.5, Y85.5 |
| Case-floor anchor top | Z-2 |
| Purchased M2 male/female riser | 6 body, 3 male stud, at least 4 female depth, 4 across flats |
| M2 retaining screw | 4 under head, 3 nominal engagement, 1 blind-tip clearance |
| Provisional heat-set insert | 3.2 OD x 3, 3 pilot bore, 5 screw relief |

Photo observations use the existing three measured mounting-hole landmarks. Their nominal mouth/tail residuals are about 0.35/0.08 mm, but perspective and manual pixel selection prevent a manufacturing-tolerance claim. Card length, insertion, socket details and height remain estimates. The original socket is retained, not an SSD-compatible replacement.

## Load path and fit coupon

V19's floating, unverified OEM standoff is removed. A new low boss grows from the existing right-base floor and carries one purchased riser. No post crosses the measured PCB. Nominal boss-to-PCB clearance is 2.69 mm; riser-to-PCB clearance exceeds 3 mm. The 5 mm blind relief leaves 4 mm above the case underside. Thread geometry is schematic, not printable metal.

Print [coupon 21](../v20/print/21-wifi-retention-fit-coupon.3mf) flat in black ABS after checking insert stock. This is a connected 16 x 16 mm exact crop of the right base, not an installed part. Fit one measured M2 insert, the specified purchased riser, a loose 1 mm nonconductive dummy with an open tail notch, and an M2x4 screw. Check flush seating and tip clearance without forcing the screw. Do not stack this duplicate crop in the enclosure or put it beneath the real board. Coupon 21 is unrelated to the removed secondary SSD fixture; no second SSD bay has returned.

The coupon validates only the local fastener stack. Before populated installation, measure the real socket/seat, tail notch and any omitted OEM support, shield or carrier; verify insertion angle, antenna connector/lead clearance and lid-off driver access. Do not drill the PCB or remove OEM structure to accommodate an estimate. Adjust the editable pose and height if cold fit disagrees.

## Decision log

| Decision | Reason |
|---|---|
| Correct the estimated socket datum | V19's orientation was right but its mouth was over the card label in the registered photo. |
| Model insertion and an open tail notch | Represent the observed connector-to-retaining relationship without a solid housing intersecting the card. |
| Use a floor anchor and purchased riser | Establish a modelled load path without asserting an unseen OEM attachment. |
| Preserve main SSD and RJ45 geometry | This iteration addresses Wi-Fi only. The damaged RJ45 still needs measured OEM contact-carrier evidence. |

Only detached dummy-coupon preparation is eligible for digital approval. Full-case printing, powered operation and unattended service require unpowered cold fit followed by supervised thermal comparison with the original cooler preload and seals retained.
