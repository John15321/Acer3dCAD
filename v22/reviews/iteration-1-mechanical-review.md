# V22 iteration 1 independent mechanical/thermal integration review

**Verdict: no-blocking-findings**

**Milestone: DETACHED UNPOWERED NONCONDUCTIVE-DUMMY SKELETON PREPARATION only.**

This verdict does not approve actual OEM fit, a full-case print, populated
clamping, fan operation, powered/thermal testing or unattended operation.

## Exact reviewed candidate

| Item | SHA256 |
|---|---|
| Candidate, canonical compact sorted manifest file map | `04961b6ec1806db8400f1ed2d6b52a79e4deb44603fbb33d097bee3bbd536d14` |
| Native assembly | `d5f4e8845ca4ad66825711b7fb9a80416869d2e4d1f72dda25dc8e86f78d5db3` |
| Generator | `5b82b5e8fcb8d4a48ed1fd564dfaf926dcd53f2e284fb0d7a94255350b1fd072` |

All 96 manifest files independently matched. All 943 current v4-v21 files were
fingerprinted before this review and remained unchanged afterward. That proves
review-time immutability, not an independently reconstructed pre-v22 baseline.
The archived source-preservation regression tests provide the earlier comparison.
No candidate, source, Git state, GUI or preferences were modified.

Read the handoff, v22 contract, manifest, verification, support audit,
builder, parameters and relevant tests. Inspected the frozen
`v22/reviews/iteration-1-checks.zip`: 62 tests passed in 535.118 seconds and
four actual private-GUI tests passed. Did not rerun those suites.
The handoff's final `review-evidence.zip` was not present at review time;
the existing iteration checks archive supplied the cited results.

## Independent native checks

Opened saved FreeCAD shapes without recompute or save. Used Flatpak Python,
FreeCAD imported before native geometry libraries, two OMP/OpenBLAS threads,
and serialized every native invocation with
`flock .local/v22-native-review.lock`.

Bearing is a bounded digital probe: translate the support upward 0.01 mm,
intersect hardware, divide volume by 0.01 mm. It establishes nominal finite
contact, not allowable stress, real flatness or measured stiffness.

| Feature | Independent result |
|---|---|
| Stationary fan rest | XY195,30, radius 2.5, Z-8.1..0; 19.63495 mm2 bearing at the modeled bottom casing, not cover, rotor, hub or fins |
| Fan-rest clearances | Original pipe 5.23956 mm; rotor 8.99383; hub 21.50828; radiator 5.59017; cable 58.01979 |
| USB rail | X282.5..284.5, Y65..116, top Z0; raw seat bearing 102 mm2 |
| Audio rail | X281.5..283.5, Y154..181, top Z0; bearing 54 mm2 |
| Connector clearance from rail | USB socket 1.6 mm; audio jack 0.8 mm |
| Floor foundation | Zero missing volume in each new support's full bounding footprint at Z-8.2..-8.1; new seats intersect the actual single base solid |
| Motherboard | Six finite contacts at Z-1, including retained measured corner-notch seat; no nominal substrate penetration |
| Skeletons | Each valid and one solid; Z-11..0, 11 mm high; zero material outside vertically extruded bed-contact footprint |
| Skeleton holes | Two unobstructed 2.4 mm through bores each, at existing case mounting centres; no inserts, forced pins or new OEM holes |

**Numerical qualification, not a blocker:** actual post-Boolean case bearing
differs from raw construction-seat bearing. Each installed ear/board boss bears
23.12212 mm2 rather than the uncut seat's 26.38938 mm2. The installed USB rail
bears **92.5 mm2**, not 102 mm2. Consequently actual total fan/USB/audio bearing
is 65.87920/138.74424/100.24424 mm2, agreeing with the assembly support audit.
The detached USB fixture retains the full nominal rail. The contract's
102 mm2 is a nominal construction-seat result, not installed net bearing.
No lost contact or stability failure follows.

Using the actual cut case contacts, minimum signed contact-hull margins for
the modeled individual components remain positive:

| Assembly | Uniform-volume centroid margins, mm |
|---|---|
| Fan | Casing 5.367; cover 9.627; impeller and hub 5.599 |
| USB | Board 8.636; socket 2.262 |
| Audio | Board 7.658; jack 0.500 |

These are geometric indicators only. In particular, the audio jack's small
positive margin is not a plug-force or overturning rating. Neither real mass
distribution nor cable pull, connector insertion, shock or thermal creep was
measured. Case ear screws remain necessary retention against such loads.
The extra rest/rails provide gravity bearing, not positive lateral capture.

## Retention and preserved load paths

The fan's two original ear locations remain XY255,35 and190,87. Daughterboard
screws remain on their original same-side lines, USB X270 at Y65/116 and audio
X271 at Y154/181. The added fan rest has no screw or insert, so introduces no
new nominal tightening stack. The existing nominal 5 mm screws give 3 mm
penetration through 2 mm fan ears and 3.4 mm through 1.6 mm daughterboards.
With the specified 3 mm inserts and 5 mm relief these retain full nominal insert
engagement and 2/1.6 mm blind-tip clearance. Actual stock, washers and real ear
thickness remain unverified. A third seat must not force a warped casing or PCB
against the screw seats.

Independent bounded regression bearing probes reproduced: radiator ledges
36 mm2; DC cradle 100; main SSD rails 64 plus purchased riser 5.028; Wi-Fi riser
5.028; OEM RAM-to-board reference 420; preserved pipe-to-CPU reference 136.155.
Measured board actual seat bearings are approximately
23.018/23.122/23.122/23.122/17.624 mm2, plus corner 11.074 mm2.
These support the existing load-path account, not physical component certification.
No arbitrary supports under attached ports/RAM or printed cooler-preload points
are required. The main SSD remains motherboard-socket mounted. OEM cooler
mounting, backplate, preload and seals remain OEM responsibilities.

## Physical gates and handling limits

1. Initial prints are separate loose nonconductive-dummy tools. Do not stack
   them inside the case, fit inserts, force holes, tighten populated electronics
   down or operate a fan on them. Lift fixtures by their perimeter, not by a
   loose dummy or connector.
2. Measure stationary casing bare land, housing stiffness/flatness, both fan
   ears, real daughterboard holes and component-free underside lands before
   any OEM cold fit. A thin modeled casing is not proof that the real foot can
   carry load without distortion or impeller rubbing. Remove/adjust contact in
   a future candidate if physical inspection disagrees, never force seating.
3. Measure stock, inspect the ABS slice/brim, and verify screws cannot bottom
   or damage electronics. Skeleton bores are clearance checks, not a proposed
   clamp system. Dummy preparation cannot validate metal fasteners or retention.
4. USB board-to-right-wall nominal gap independently measures **0 mm**.
   Populated case insertion is explicitly unvalidated, not cleared by the
   detached fixture. Port access, connectors, ribbon/cable reach and omitted
   underside components require separate cold-fit evidence.
5. Preserve OEM cooler mounting and airflow seals. Before power, establish
   unpowered cold fit and unobstructed fan/duct paths. Supervised comparison
   against a suitable OEM thermal baseline is required before thermal claims.
   No powered or unattended approval is provided.

No reproducible digital blocker was found for the named dummy-only milestone.
Physical evidence blocks subsequent populated/powered milestones, not this one.
Optional record clarification: distinguish raw 102 mm2 USB seat bearing from
92.5 mm2 net installed bearing in future summaries. No geometry change requested.

## Persistent evidence

- `.local/v22-r1-mechanical-digests.json`: exact digest reconstruction, all
  candidate hashes, 943 review-start historical fingerprints, post-review
  unchanged checks and archived test summaries.
- `.local/v22-r1-mechanical-probe.py`: reproducible read-only native probe.
- `.local/v22-r1-mechanical-probe.log`: final native invocation output.
- `.local/v22-r1-mechanical-native.json`: bounded numeric contacts, clearances,
  actual contact hulls, foundation, bore and fixture evidence.

**Final exact-digest verdict: no-blocking-findings**, only for candidate
`04961b6ec1806db8400f1ed2d6b52a79e4deb44603fbb33d097bee3bbd536d14`
and **DETACHED UNPOWERED NONCONDUCTIVE-DUMMY SKELETON PREPARATION**.
