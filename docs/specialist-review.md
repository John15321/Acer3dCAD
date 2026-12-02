# Enclosure specialist review

**Implementation status: v6 built and geometry-validated. All three specialists approved first physical testing after two review rounds. V5 remains frozen. Physical fit and thermal performance are not yet validated.**

This record applies to **v6 only**. V7 adds native colours and a different, provisional metal heat-set fastening system; this approval does not transfer to that revision. See `docs/enclosure.md` for current insert/coupon and cold-fit requirements.

The review target is readiness for a first supervised fit and operating-temperature test, not certification for unattended service. The same three specialists reviewed the initial design and rechecked fixes. The 10-minute scheduled follow-up was stopped after all three approved this milestone; remaining gates require physical hardware and print feedback.

## Findings and disposition

| Specialist | Finding | Disposition |
|---|---|---|
| Printability | The 80 x 10 mm exhaust-duct floor starts above the base floor without underlying support | V6 pedestal grows from case floor; airflow throat unchanged |
| Printability | The I/O opening leaves a 112 mm unsupported wall header | V6 has an open-top notch, closed by the separate panel and lid |
| Printability | A 242 mm case-part dimension leaves 7 mm per side on a centred P2S bed | Keep brim/exclusion checks explicit |
| Printability | Alignment skeleton has no elevated unsupported horizontal faces | Current unpowered fit print may continue |
| CAD | Squared-unit serialization changes grille width after a reversible lid-thickness edit | Precompute squared constants; regression compares both restored lid solids |
| Mechanical/thermal | Radiator support touches the measured pipe despite zero intersecting volume | Shorten supports; v6 minimum pipe-to-plastic distance is 4.271 mm, checked against a 2 mm minimum |
| Mechanical/thermal | M3 x 10 base-joiner bolts can extend below the feet | Specify M3 x 8, check nominal full-stack engagement and 1 mm desk clearance |
| Mechanical/thermal | CPU preload, seals, estimated mounts, grilles and material temperatures need real checks | Explicit cold-fit and supervised comparative thermal gates in assembly notes |

## Approval record

| Specialist | Initial review | Revised-design recheck |
|---|---|---|
| Printability | Changes required for case; skeleton suitable for unpowered fit test | Round 2 approved for first physical test, subject to slicer/brim, fastener and cold-fit checks |
| CAD | Changes required | Round 2 approved; original defect resolved, seven parameter-edit round trips restore exact printed solids |
| Mechanical/thermal | Changes required | Round 2 approved for unpowered cold-fit, then supervised thermal tests after cold-fit gates pass |

These approvals are not physical certification or permission for unattended service. The mechanical/thermal recheck independently confirmed 4.2713 mm pipe clearance, the 1 mm nominal bolt/desk gap, unchanged Z1-13 airflow throat, no represented volume clashes, and consistent 32-solid STEP/mesh exports. Complete the documented unpowered cold-fit gates before powered testing.

## Verification

The v6 build and all 17 native geometry/export regression tests pass. Tests include source preservation, reversible lid edits, unsupported-feature fixes, pipe clearance, nominal bolt engagement/desk clearance, P2S dimensions, and all eleven STL/3MF pairs. The v6 skeleton has zero bidirectional solid difference from the frozen v5 fixture. All 32 v5 files match their pre-review SHA-256 fingerprints.

FreeCAD export and Blender previews ran headlessly, without opening desktop windows. Blender's installed OCIO configuration/library versions disagree, so it used fallback colour management; all three previews and the inspection scene were generated successfully. Preview colours are illustrative, not material specifications.

## Decision log

| Decision | Reason |
|---|---|
| Preserve every v5 output byte-for-byte | The user has started a v5 skeleton print |
| Revise into v6, not over the printed revision | Keep physical feedback tied to an identifiable design |
| Prefer geometry fixes over unverified support instructions | Remove avoidable support-removal and long-bridge uncertainty |
| Retain real-temperature and fit checks as physical gates | CAD checks cannot establish cooling performance or unmeasured hardware fit |
| Preserve original CPU clamping and blower/radiator sealing | Printed parts must not create cooler preload or bypass the intended airflow path |
