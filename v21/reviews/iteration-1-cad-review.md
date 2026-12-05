# V21 independent parametric CAD/interchange review

**Verdict: no-blocking-findings**

**Milestone:** strictly detached, unpowered corner-fastener coupon preparation,
using a loose 1 mm nonconductive edge-notch dummy. This is not populated-board,
washer-land, powered, thermal or unattended-operation approval.

## Frozen identity

- Candidate SHA256: `2c903498eb991c96a6f36b3eb85d7949883df4b089ca5f786292387164ea34bf`
- Native `v21/acer-homelab.FCStd` SHA256: `a943348566bc9365062fc0336813281ef00d4744de731718f41e196d228d24ac`
- Generator `cad/build_homelab.py` SHA256: `896ba40e1ef3c202600d376ae8b55dec314e19a501c5c56c0d229d1eb67d7756`

Independently recomputed the candidate digest and all 81 constituent fingerprints.
All eight archived build sources match their active counterparts. All 863
historical fingerprints match, both before and after this review. Only existing
STL 01 differs from v20; the other 22 are byte-identical. Coupon 22 is new.

## Independent native findings

Headless FreeCAD 1.1.4, two-thread limits, no GUI or preference manipulation:

- Extracted the unique 180-degree semicircle from the original v4 Pad outer wire:
  source `(3.14,0,0)`, radius 1.6 mm. Applying the actual Pad global placement gives
  `(3.14,135,0)`, coincident with the support XY. The measured aliases agree.
- V4 Body, Pad, Pad001, Pad002 and cooler have zero bidirectional solid differences
  after appropriate placement handling. Original sketch geometry, lengths,
  construction flags and constraint fields match. Original cooler global routing
  is preserved with the intended approximately -3 mm source-Z translation;
  board/cooler overlap is zero.
- All 63 intended printed, fit-test and insert shapes checked are valid,
  positive-volume single solids. No native recompute errors.
- Independently compared 89 existing v20 installed/fixture/source shapes:
  zero bidirectional solid differences. Five closed-hole supports and five skeleton
  pins remain. Left-base addition is 179.809056 mm3, removal zero, with all change
  confined to the new support.
- Boss radius 3.1 mm; boss spans Z-8.1..-1, including 0.1 mm floor overlap.
  Existing floor is Z-11..-8. A 0.01 mm upward probe gives 11.074114 mm2 bearing.
  Support/base and insert have zero board penetration. Pilot pocket contains no
  plastic; blind relief leaves 5 mm below it. There is no through-board pin.
- Positive global support clearances include main audio jack 0.971263 mm,
  SSD socket 4.057209 mm, SSD envelope 5.513402 mm and cooler 78.797015 mm.
  All 28 modeled non-board hardware checks exceed 0.1 mm.
- Independently constructed the 8 x 10 x 10 mm crop at
  X-0.86..7.14/Y130..140/Z-11..-1. Coupon 22 matches it exactly in both Boolean
  directions, volume 419.809056 mm3, and is absent from installed parts.

## Parametric persistence and interchange

Edited `CornerSupportRadius` from 3.1 to 3.35 mm in memory. Base volume changed
149234.854590 to 149268.999369 mm3; coupon volume changed 419.809056 to
453.953835 mm3. Saved only a review copy, reopened and verified changed geometry,
reverted, saved a second copy, and reopened again. All three affected shapes
(base, support, coupon) returned to zero bidirectional difference.

All actual 24 STL/3MF pairs are watertight, connected single-component meshes with
positive signed volumes, zero XYZ minima and dimensions within 256 mm. Every 3MF
declares millimeters and one build item. Vertex-mapped triangle connectivity
matches in all pairs within 0.001 mm; maximum measured coordinate difference is
0.000696117 mm. Coupon 22 is 8 x 10 x 10 mm, 768 triangles, and matches a fresh
native tessellation. Base 01 has identical vertices and volume to fresh native
tessellation; 20 differing triangle entries cover exactly equivalent surfaces,
with zero bidirectional changed-face area.

STEP is valid and contains exactly the expected 76 installed solids, matched
one-to-one. No extra coupon, bench or routing solid is present. Maximum bounds
error is below 9e-12 mm. Blower-fan mass integration differs by 0.087647 mm3 and
its centroid by 0.000355 mm; direct bidirectional Boolean differences are zero.
This is not evidence of an added or missing part.

Initial exact-rounding/triangle and overly strict STEP mass checks produced
false flags. The tolerance-aware vertex mapping, changed-face subtraction and
fan Boolean comparison above explicitly resolve them, rather than accepting
those initial flags as geometry defects.

## Existing appearance and test evidence

Read archived full-suite results: 60 tests, zero failures/errors, 453.643 seconds.
Read actual private-GUI logs and individual test output: three successful
recompute/save/reopen appearance tests. Visually inspected the actual native
corner, SSD-layout and detached-coupon PNGs: the support is below the green
notched board, the gold insert is identifiable, the main socket remains beside
the corner, and the detached crop is visibly floor-rooted. These are native
viewport images, not merely metadata or Blender evidence. No new GUI was run.

## Digital blockers versus physical gates

**Digital blockers:** none for the named detached milestone.

**Unresolved physical gates:** actual insert OD/length and pilot suitability,
ABS fit/shrinkage, measured screw and insulating washer dimensions, washer land,
dummy seating, real underside components and omitted OEM structures. Optional
M2x5 stack values remain nominal, not permission to clamp the real board.
An open notch is not positive lateral capture. Populated unpowered cold fit and
subsequent supervised baseline/comparison thermal testing remain separate gates.
OEM SSD/Wi-Fi/RJ45 and cooler constraints are unchanged.

Evidence: `.local/v21-r1-cad-probe.py`, `-probe.log`, `-results.json`,
`-interchange.py`, `-interchange.log`, `-interchange.json`, `-hashes.json`,
`-exit-hashes.json`, and the two review-only FCStd copies. Initial strict-check
flags in `-results.json` are superseded only by the explicit resolutions above
and in `-interchange.json`. Canonical files were not saved or changed.
