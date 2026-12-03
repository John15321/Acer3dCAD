# V9 layer-aware seam

**Implementation status: v9 built and verified by 29 headless tests, two actual
FreeCAD GUI tests and three independent specialist reviews. No blocking findings
for the first actual ABS joint coupon. Actual ABS fit remains unverified.**

The user's concern is the sloped overlap joining the printed halves, not a
cosmetic fillet. Its smooth CAD faces become stair steps when sliced. V9 retains
the supported 45-degree ramps but relieves their mating recesses for those
steps. It does not add interlocking teeth that depend on the halves sharing
exactly the same layer phase.

## Clearance model

`PrintLayerHeight` is the maximum intended layer thickness, provisionally
**0.20 mm**, including the first layer and any adaptive layers. At 45 degrees,
a one-layer Z error corresponds to one layer-height of X advance. Allowing
both halves to advance independently consumes up to `2 * PrintLayerHeight`.

| Quantity | Default |
|---|---:|
| Maximum layer thickness | 0.20 mm |
| Additional X relief for two independent layer steps | 0.40 mm |
| Existing fitting allowance retained after those steps | 0.25 mm |
| Smooth-CAD sloped-face X gap | 0.65 mm |
| Smooth-CAD normal gap on a 45-degree face | Approximately 0.460 mm |

Only the right-hand overlap recesses are enlarged. Their tools extend over the
whole recess, rather than moving a triangular tool and leaving a colliding
sliver behind. Upper wall rebates continue the relief without a new shelf.
The nominal seam position, outer envelope, left halves, hard-stop lands,
screw/insert stack and measured motherboard mounting pattern remain unchanged
from v8. The wider fitting line can be visible on the floor/lid faces; it is
not an invisible or airtight seam.
Minimum nominal floor/lid coverage through the overlap is 2.35 mm in total
across both parts, not a continuous structural web or a strength rating.
Relief slightly reduces plastic adjacent to the receiver roots; unchanged
boss dimensions do not imply unchanged joint strength.

The native CAD intentionally still looks smooth. The slicer creates the steps;
the additional space accommodates them. These exports are geometry-only
STL/3MF, not pre-sliced Bambu Studio projects.

Use the exported orientations at 100% scale, with layers no thicker than the
configured maximum. Disable adaptive layers unless their maximum also meets
that limit. For thicker layers, edit `PrintLayerHeight` and rebuild/re-export,
rather than relying on these files. XY contour compensation, bead bulging,
elephant foot, ABS shrinkage and warp are not proven by a layer-height model.
Inspect the slicer preview and validate the actual ABS coupon.

## Verification and review

The focused regression projects native seam slabs spanning one layer above
and below each sampled height. It compares the largest left X extent with the
smallest right X extent. This deliberately allows independent worst-case slice
phases instead of assuming perfectly matching stairs. It covers the base/lid
scarfs, front/rear wall/lip ramps and actual shared front coupon.
Existing occlusion, supported-growth, native/export, GUI and hardware checks
remain applicable.

The v8 negative-control probe gave -0.15 mm clearance under this conservative
layer envelope; v9 gave +0.25 mm. All 29 headless and two native GUI tests
passed. The twelve matching STL/3MF pairs are watertight single components,
in millimetres and within the P2S volume. All 137 frozen v4-v8 file fingerprints
remain unchanged.

| Independent review | Verdict for first actual ABS coupon | Focused evidence |
|---|---|---|
| 3D printing | No blocking findings | 41 native layer-envelope sections retain at least 0.25 mm; oriented STL/3MF ramps have no returned unsupported shelf |
| CAD | No blocking findings | Saved 0.20-to-0.28 mm layer-height edit/revert restores exact solids; source, datums and coupon equivalence preserved |
| Mechanical/thermal | No blocking findings within scope | Connected roots, unchanged stops/tool access and interference-free sampled empty assembly; strength and printed fit remain unproven |

Reviews cover the frozen 40-file candidate manifest with aggregate SHA-256
`61f5629ff5717acb517e56806385bc8170874e509d0d120c1a3926e95b86c3d6`
(SHA-256 of sorted JSON). The native assembly SHA-256 is
`c21e7ca3545a7f348ddf2d81847cec3e44b6aa62a3697f69b568bd4600e24be5`;
generator SHA-256 is
`5ad0e7e6098b04c77960ae33caa523cc0e2e9a29db0e550096218f8e68cb32af`.
Each reviewer checked fingerprints before and after their probe. Detailed
reports and reproduction probes are retained in the originating Copilot session.
This status/verdict update and the README link were added after review;
reviewed native geometry, sources and exports were not changed.

![Native exploded view of the revised seam coupon](../v9/seam-detail.png)

## Physical gate

Print both v9 `06-seam-coupon` pieces flat in black ABS, at 0.20 mm maximum
layer thickness, before full parts. Install a matching real M3 insert, cool it,
and try a washer-free M3 x 12 screw. The joint must slide to its hard stops
without sanding it into a different design or forcing it with the screw.
Check for rough step contact, bore sag, proud insert rims and cracking.

The local base coupon does not prove the thin lid lip or full-part ABS flatness.
Follow the [empty assembly and thermal gates](enclosure.md#cold-fit-and-thermal-gates)
after coupon success. V4-v8 artifacts and the alignment skeleton are preserved.

## Decision log

| Decision | Reason |
|---|---|
| Deliver as v9 | Keep the prior v8 candidate and coupon identifiable |
| Add two layer heights of X relief | Accommodate independently phased printed mating slopes |
| Preserve 0.25 mm fitting allowance and clamp datums | Avoid trading step clearance for forced assembly or shifted board mounts |
| Keep native ramps smooth and supported | Explicit matched teeth would depend on slicer layer phase and profile |
| Make maximum layer height editable | The fit allowance must track the actual intended slicing profile |
