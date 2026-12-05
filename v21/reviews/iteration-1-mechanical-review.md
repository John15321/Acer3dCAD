# V21 iteration 1, independent mechanical/thermal integration review

**Verdict: no-blocking-findings**

**Milestone:** strictly DETACHED, UNPOWERED corner-support coupon PREPARATION,
using a loose 1 mm NONCONDUCTIVE dummy with a semicircular edge notch.
This is not populated installation, full-case, electrical, thermal or unattended
approval. No physical testing was performed.

## Frozen identity and scope

- Candidate SHA256: `2c903498eb991c96a6f36b3eb85d7949883df4b089ca5f786292387164ea34bf`
- Native SHA256: `a943348566bc9365062fc0336813281ef00d4744de731718f41e196d228d24ac`
- Generator SHA256: `896ba40e1ef3c202600d376ae8b55dec314e19a501c5c56c0d229d1eb67d7756`

Independently recomputed the candidate digest from sorted compact manifest
`files` JSON and verified all 81 listed file hashes. Read the shared handoff,
v21 contract, parameters, validation, verification, relevant generator/tests and
archived check summaries. `v21/specialist-review.json` was not present during
this review; no prior specialist approval is assumed.

Read-only headless FreeCAD measurement used global placements and the actual
saved solids, without rebuilding or saving canonical documents. Evidence:
`.local/v21-r1-mechanical-probe.py`,
`.local/v21-r1-mechanical-results.json` and
`.local/v21-r1-mechanical-probe.log`.

## Independently reproduced findings

| Check | Result |
|---|---|
| Authoritative v4 outer-wire notch | Source centre (3.14, 0), radius 1.6 mm, 180 degrees; assembly centre (3.14, 135) |
| Closed measured holes | Five, not six |
| Native measured Pad versus v4 | Zero symmetric-difference volume |
| Actual base bearing on measured board | 11.074114 mm², independently stable at 0.001, 0.01 and 0.1 mm probes |
| Base/board penetration | 0 mm³; intended seat contact has zero distance |
| Boss | Radius 3.1 mm, Z-8.1..-1; overlaps the existing floor by 0.1 mm |
| Actual upper annular section | 23.122122 mm² |
| Insert pocket / relief | Diameter 3 x 3.5 mm below seat; diameter 2.4 relief ends Z-6 |
| Stock radial wall / blind floor | 1.5 mm outside nominal 3.2 mm insert OD; 5 mm below relief |
| Base and coupon | Each valid, one solid |
| Coupon | Exact base crop, zero symmetric difference; 8 x 10 x 10 mm, 419.809056 mm³ |
| Change relative to v20 base | 179.809056 mm³ added, none removed, all additions inside corner boss |

This proves a continuous geometric load path from board land through the boss
to the floor, not merely noninterference. No pin projects above the Z-1 seat.
The nominal metal insert intentionally interferes with its heat-set pilot:
2.921681 mm³ of overlap is expected melt-fit allowance, not a clearance defect.

Minimum boss clearances reproduced in mm: audio jack **0.971263**, SSD socket
**4.057209**, SSD envelope **5.513402**, original pipe **78.797015**, fan
**185.829256**, fan cable **176.286516**, right base **136.41**, left lid **17**.
The corner is remote from the central seam and cooling path. Positive clearance
to the board itself is neither expected nor desirable at its bearing seat.

All five old mount solids, board/cooler, modeled SSD/socket, Wi-Fi/socket,
fan/cover/cable, RJ45 and charging objects checked against v20 had zero
symmetric-difference volume. Twenty-two previous STLs are byte-identical;
only existing base-left changed. The frozen source ZIP matches active sources.
Archived evidence records 60 successful tests in 453.643 seconds and three
successful private-GUI tests. These suites were inspected, not independently
rerun; this review executed the separate native probe.

## Retention, access and remaining physical gates

- Nominal M2x5 minus 1 mm dummy and 0.5 mm washer gives 3.5 mm penetration,
  3 mm insert engagement and 1.5 mm relief-tip reserve. Actual insert thread
  runout, screw length and washer dimensions remain unmeasured.
- The open notch cannot locate or positively capture the board laterally.
  Existing mounts must provide registration. A loose dummy may escape sideways.
  Do not treat friction or a small screw head as positive edge retention.
- Optional retention needs an insulating washer spanning the 3.2 mm notch,
  adequate real land and component clearance. No new washer/screw is modeled.
  A hypothetical diameter-6 driver above the nominal washer plane clears the
  modeled jack by 1.123106 mm and socket by 4.032041 mm. This establishes
  modeled lid-off approach feasibility only, not stock fit or assembly approval.
- Measure insert OD/length and supplier pilot requirement before inserting
  stock. Use black ABS and at most 0.20 mm layers. Observe shrinkage, splitting,
  insert tilt/pullout, flat seating and gentle retention on the detached dummy.
- Before populated cold fit, inspect underside components and conductive
  surfaces, real washer OD/ID/thickness/land, driver access, all board supports
  and OEM structure. Avoid clamp-induced bending and any cooler-preload change.
- Preserve OEM cooler mounting, preload and seals. Unpowered populated cold fit
  precedes supervised baseline/comparison thermal testing. No powered or
  unattended inference follows from these clearances.

**Blocking fixes:** none for the named preparation milestone. Physical unknowns
remain gates to insertion/retention testing and later installation, not reasons
to reject detached dummy-coupon preparation.
