# V10 base and lid joint tests

**Implementation status: built, with 32 headless and two actual FreeCAD GUI tests
passing. Three independent specialists found no blockers for the first actual
black ABS base-and-lid coupon tests. No actual ABS coupon or full-case test is
claimed.**

V9's base coupon does not represent the thinner lid lip. V10 closes that test
gap with two small lid pieces cut directly from the final native lid halves.
They include the actual plate scarf, growing lip lap, horizontal bosses, bores
and receiver roots. They stay linked to the lid and its editable parameters.
The enclosure, metal hardware, layer clearance and alignment skeleton are
unchanged from v9; v4-v9 outputs are frozen.

## What to print

Use the matching pairs below, not one piece from each pair. The files are in
`v10/print/`, with matching STL alternatives. The two lid pieces together contain
about **3.31 cm3 of solid plastic** before slicer settings, brim or purge.

| Test | 3MF pair | Left / right bounds, mm | Checks |
|---|---|---|---|
| Base joint | `06-seam-coupon-left/right.3mf` | 20 / 15.75 x 24 x 19 | Floor scarf, taller wall lap, clamp and insert |
| Lid joint | `12-lid-seam-coupon-left/right.3mf` | 17 / 15.75 x 24 x 11 | Plate scarf, thinner 2 mm locating lip, clamp and insert |

Print in the intended black ABS at 100% scale, keeping the delivered
orientations. The lid pieces are already exterior-face down, like the full lid,
with their lip and bosses growing upward. Every layer, including first/adaptive
layers, must be **0.20 mm or thinner** for the supplied clearance budget.
These 3MFs contain geometry, not an enforced Bambu Studio slicing profile.

Each pair needs one matching purchased M3 insert and one washer-free M3 x 12
screw for simultaneous tests. Insert dimensions remain provisional. Install
inserts into separated empty receiver halves using the supplier's method,
then allow them to cool. Check the horizontal bore roof and that the insert
rim and displaced ABS are flush with the datum stop.

Slide each joint fully onto its stops without forcing it or drawing it shut
with the screw. Check lip continuity, step rubbing, rocking, cracks, insert
retention, thread engagement and screw bottoming. The thin lid lip must survive
gentle fitting without chipping or curling. Do not mix test halves or sand away
a failure before recording its position and actual slicer settings.
Inspect thin-wall paths, short boss-root/rebate ledges and round bore roofs in
the slicer. Small local overhangs remain diagnostic print observations; this
is not a guarantee of flawless support-free surfaces. Avoid trapped supports
inside blind bores.

```mermaid
flowchart LR
    A["Match inserts and ABS profile"] --> B["Print base and lid coupon pairs"]
    B --> C["Cool inserts and check sliding fit"]
    C --> D["Inspect thin lip and gentle clamp retention"]
    D --> E["Full empty-case print and cold-fit"]
    classDef gate fill:#dcecff,stroke:#37608a,color:#10253b;
    class A,B,C,D,E gate;
```

## Digital verification

Native crop comparisons check exact coupon fidelity, not merely similar
dimensions. Layer-envelope checks now include both lid coupon slopes.
Parameter edits cover layer height, lip depth, plate thickness and clamp grip;
reverting must restore the coupon solids. The oriented mesh test compares the
delivered lid 3MF vertices with the exterior-down native tessellation to 0.001 mm.
Assembly-preservation checks compare v10 against v9.

The new test does not alter the [v9 layer-clearance model](layer-aware-seam.md).
Actual extrusion bulging, XY compensation, elephant foot and ABS distortion
remain physical unknowns. Small coupons cannot prove long-span flatness,
full-shell strength or thermal behaviour. Pass both local tests before the
[full empty assembly and thermal gates](enclosure.md#cold-fit-and-thermal-gates).
The populated base-front driver restriction and OEM cooler preload remain
unchanged.

## Specialist review

| Independent specialist | Verdict for first actual ABS base-and-lid coupons | Evidence |
|---|---|---|
| 3D printing | No blocking findings | Exact native crops and exterior-down mesh surfaces/connectivity, first-layer contact, growing lip and open bores verified; local ledges require slicer/physical inspection |
| CAD | No blocking findings | Seven-parameter saved edit/reopen/revert restores exact solids; source/case preserved; metal-free meshes match within 0.000049 mm |
| Mechanical/thermal | No blocking findings within scope | Actual clamp roots, stop/tool access and sampled closing motion preserved; cropped boundary conditions do not establish full-case strength |

The frozen 44-file review candidate has aggregate SHA-256
`6086866b44bdc3b1cec726564073bb4dd4b0afeb68e12a14219ccc733edf8150`
(SHA-256 of sorted JSON). Native assembly SHA-256:
`b7c2e43ac7e21b44b5dd53b9f313ff049c218b0df957743587284b58b581887c`.
Generator SHA-256:
`25580e85ec185fcec77afff4e00621b08f136604ce3d3ed377d89755128a6038`.
All reviewers verified fingerprints before and after their probes. All 173
frozen v4-v9 artifact fingerprints remain unchanged. Detailed reports and
reproduction probes are retained in the originating Copilot session.
This verdict record and README link were updated after review; reviewed CAD
sources, native geometry, parameters and print exports were not changed.

![Exact lid coupon pair, exploded in its printing orientation](../v10/lid-seam-detail.png)

## Decision log

| Decision | Reason |
|---|---|
| Add a lid coupon instead of guessing new case clearances | Directly test the previously unrepresented thin lip with little filament |
| Crop final native lid halves | Keep the sample, clamp root and printable case geometrically identical |
| Export exterior-down | Match the real lid's layer growth and horizontal bore roof |
| Preserve v9 case geometry and dimensions | No physical feedback yet justifies changing measured registration or fastening |
