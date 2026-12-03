# V8 overlapping seam

**Implementation status: v8 built and digitally verified. All three specialists
found no blocking findings for the first ABS joint coupon. Physical fit and
thermal performance are unverified. V4-v7
deliverables and the existing motherboard skeleton are frozen.**

Replace the separate seam joiner bars and vertical splice bolts with integrated
internal bosses. Two horizontal M3 screws pull each pair of halves together.
Screws enter from the left boss into a purchased heat-set insert in the right
boss; fit inserts while the parts are separate. Assemble the base before fitting
electronics, and assemble the lid upside down before placing it on the case.

The floor and lid use a 45-degree scarf overlap through their thickness. The
front/rear walls and lid locating lip use offset half-thickness laps. Wall laps
grow at 45 degrees over 6 mm before becoming vertical. Lip laps grow over their
2 mm depth plus a 0.25 mm buried start, reaching 2.25 mm overlap. The buried starts
close the tiny scarf-to-wall/lip corner without a new horizontal shelf.
This blocks a straight-through opening. A fine exterior parting line and
intentional assembly clearance remain.
This is not a waterproof, airtight or invisible seam.

![Exploded native CAD view of the actual seam coupon, showing overlap and horizontal insert boss](../v8/seam-detail.png)

The nominal clamp centres are X142, Y0/Y217 mm; screw axes run along +X.
Base axes are Z-4 mm, lid axes Z14 mm. The integrated bosses are 10 mm wide
and 8 mm tall. Each screw crosses a 6 mm left-hand boss plus a 0.25 mm datum
land, then a 4 mm M3 insert in a 9 mm receiver. The boss faces meet at the
designed position, so tightening does not consume the lap clearance and move
the measured motherboard mounts. A nominal M3 x 12 screw fully engages
the insert, with 1.25 mm spare before the screw relief ends and 2 mm material
behind that relief. Head/straight-driver envelopes allow 6 mm diameter.

Boss footprints clear the pipe by at least 10.12 mm in XY; all final printed
parts retain at least 4.271 mm 3D pipe clearance. These are geometric values,
not thermal certification. The enclosure envelope, motherboard mounting pattern,
grey CAD inspection colours, black ABS and P2S orientations are unchanged.
Insert dimensions remain provisional, matching v7 until actual stock is measured.

```mermaid
flowchart LR
    A["Separate printed halves"] --> B["Install insert in right boss"]
    B --> C["Slide overlapping halves together"]
    C --> D["Horizontal screw through left boss"]
    D --> E["Cold-fit empty enclosure"]
    E --> F["Install electronics only after checks"]
    classDef step fill:#dcecff,stroke:#37608a,color:#10253b;
    class A,B,C,D,E,F step;
```

Print a small paired seam coupon in the actual ABS before the full halves. It
must reproduce the floor scarf, wall lap, horizontal bosses and insert/screw
stack. Physical insertion, shrinkage, screw access and seam closure remain
unverified until that print is assembled.

The delivered coupon halves are `v8/print/06-seam-coupon-left.3mf`
(20 x 24 x 19 mm) and `06-seam-coupon-right.3mf` (15.75 x 24 x 19 mm).
Print both flat in their exported orientations at 100% scale. The right coupon
receives one actual M3 insert from the exposed seam face. Test the horizontal
bore's printed roof as well as insert fit; the vertical insert coupon alone
cannot establish this. Let the insert cool, slide the joint together and fit
one M3 x 12 screw, without an unmodelled washer. Check that the cooled insert rim
and displaced plastic are flush with the datum face, not proud of it. Do not
force warped laps or compensate by rescaling the trusted board dimensions.
This base-front coupon does not test the thinner lid lip or long-part ABS warp.

Assemble the base before electronics: the front driver envelope has zero usable
clearance to the populated hardware. Assemble the lid upside down before placing it on the
base. The screw heads/shanks, unlike the temporary driver, are clear of the
represented electronics in the assembled CAD. Remove electronics before servicing
the obstructed base seam. The two base halves remain 152/145.75 x 242 x 29 mm;
the lid halves are 149/145.75 x 242 x 11 mm. Check ABS brim and exclusion margins.
After coupon success, check full empty halves for mid-seam warp, rocking,
separation during gentle supported handling, stop contact and lid closure.

## Verification and specialist review

The candidate has 27 headless geometry/export tests. Two actual GUI
save/reopen tests also cover the delivered documents. Added checks cover floor/lid/wall seam occlusion, horizontal
fastener and empty-assembly tool paths, exact coupon-to-case crop equivalence,
reversible joint-parameter edits, the clamp's positive datum stops and regression
checks for the unsupported wall/lip shelf starts. All twelve STL/3MF pairs are watertight
single components and fit the printer volume. No screws or metal inserts are
included in them.

Round 1 found unsupported wall/lip starts and required changes. Round 2 verified
the corrected growing 45-degree transitions, with no blocking findings from any
of the three specialists for the first ABS joint coupon. The
[v8 review record](v8-specialist-review.md) identifies the exact reviewed
candidate and remaining physical gates. This is not full-case or powered-use
approval.

## Decision log

| Decision | Reason |
|---|---|
| Publish the change as v8 | Preserve existing prints and editable v7 |
| Use internal horizontal screws and integral bosses | Clamp the joint without separate exposed underside splice bars |
| Use a 45-degree floor scarf and growing wall/lip laps | Hide the through-gap without a six-millimetre unsupported shelf |
| Bury ramp starts by the joint clearance | Close the tiny corner left where scarf and wall/lip transitions meet |
| Retain a visible join line and fitting clearance | Printed ABS halves cannot promise an invisible or sealed joint |
| Keep motherboard skeleton unchanged | Its small physical-fit corrections are explicitly deferred |
