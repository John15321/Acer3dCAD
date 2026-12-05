# V23 iteration 1: independent mechanical/thermal review

**Verdict: no-blocking-findings**, only for **detached unpowered fan, USB and
audio skeleton preparation using nonconductive dummies**.
No populated installation/clamping, fan operation, powered/thermal testing or
unattended approval. Findings below do not establish hardware strength.

## Candidate and evidence

- Candidate SHA256: `05426aaee144d81095c717a060a54089a2fa3fea037ffaa3fccb2817256a3239`.
- Native SHA256: `6c70f53808ec7ab2741fbd6f562f9d7c7583d2667aae745ef805ba97484b1fc8`.
- Generator SHA256: `848aedd0eb47cf13aea46eff1145f39bf018229bb1e56da3ba4e873a70a5ef35`.
- Independently verified all 97 manifest file hashes and its digest, calculated
  from sorted compact JSON of `files`. All eight archived source members match.
  Exactly STLs 02 and 24 differ from v22; the other 25 are byte-identical.
- Read the shared handoff, v23 contract, specialist brief, verification,
  validation, support audit, generator and parameters.
- Independently opened native v23 and v22 without recompute/save. Thirteen
  compared hardware objects have identical global BREP serialization, including
  measured board, original pipe, fan assembly, radiator, daughterboards and
  OEM main SSD/Wi-Fi socket references.
- Probe artifacts: `.local/v23-r1-mechanical-probe.py`,
  `.local/v23-r1-mechanical-probe.json`,
  `.local/v23-r1-mechanical-probe.log`,
  `.local/v23-r1-mechanical-hashes.json`.
  Native execution used the required `flock .local/v23-native-review.lock`
  serialization and FreeCAD Flatpak Python, with two OMP/OpenBLAS threads.
- Existing 64 headless / four private-GUI passes and 1038 historical fingerprints
  are recorded project evidence, not rerun or independently rehashed here.
  No full suite, GUI, Git operation or canonical write was performed.

## Blocking defects for this milestone

None found. The fixture is a detached gravity-fit preparation tool, not a
clamp, connector-force fixture or working fan support.

## Reproduced mechanical checks

1. **Wall relief and residual wall.** Native v22-minus-v23 `BaseRight` removes
   554.952 mm3, bounded X285..285.6 / Y59.4..121.6 / Z-0.6..18;
   no added volume. Restricting the finished case to the board-edge wall band
   gives 0.600 mm positive clearance. A section at Y70/Z0.8 has
   X285.6..288, leaving 2.400 mm wall. The missing section at Y100 is the
   intentional USB window, not a continuous-wall claim. Hardware has not moved.

2. **Load paths and thin rail.** For each seat, intersect with finished
   `BaseRight`, translate upward 0.01 mm, then intersect its hardware and divide
   volume by 0.01 mm. Reproduced case bearing:

   | Hardware | Two posts, each mm2 | Third support mm2 | Total mm2 |
   |---|---:|---:|---:|
   | Fan stationary casing | 23.122 | 19.635 | 65.879 |
   | USB board | 23.122 | 92.500 | 138.744 |
   | Audio board | 23.122 | 54.000 | 100.244 |

   Each has zero nominal penetration. Posts/rests lead into the floor, not the
   rotor or CPU-preload stack. Board far-edge rails assume bare underside land.
   USB sections in both case and fixture are X282.5..284.5 at Y70 and
   X282.5..284 at Y100: 2 mm and 1.5 mm widths. The clipped length is
   Y97..116, 19 mm. Its cut occupies only Z-1..0, with supporting material below,
   not a free-standing 19 mm bridge. Skeleton 24 loses exactly 9.5 mm3 and
   reproduces 92.5 mm2 rail bearing, not the 102 mm2 primitive.

3. **Detached fixtures.** All three native skeletons are valid single solids,
   Z-11..0, with finite bed slices and zero nominal target penetration.
   Measured circular bore radius is 1.2 mm. Their 2.4 mm through bores are
   intentionally not case insert coupons; fixture post bearing therefore differs
   from installed post bearing. Use flat, supported, nonconductive dummies.

4. **Future installed screw stacks, not fixture instructions.** Native sampled
   fan/USB/audio bosses have radius 3.1 mm, nominal knurl radius 1.6 mm,
   1.5 mm remaining radial material, insert Z-3..0 and screw relief ending Z-5.
   This leaves 6 mm to floor underside Z-11. The source's nominal M2x5 gives
   3 mm penetration through a 2 mm fan ear, or 3.4 mm through a 1.6 mm board:
   3 mm insert engagement and 2/1.6 mm blind-tip reserve. This excludes unmeasured
   washers, real screw-head lands, stock variation and heat-set distortion.
   It does not justify installing or tightening real hardware.

5. **Cooler and airflow.** Native fan-rest distances are 5.240 mm to the original
   pipe, 5.590 mm to radiator and 8.994 mm to impeller reference. Pipe-to-right-base
   distance is 4.271 mm. No v23 addition moves or preloads the cooler.
   The unchanged nominal fan/radiator gap is 2 mm and needs the actual OEM seal.
   Source/native opening arithmetic gives 888.3 mm2 fan grille area versus
   1963.5 mm2 inlet circle, about 45%, and 660 mm2 exhaust slots versus
   912 mm2 radiator frontal envelope, about 72%. These indicate restriction,
   not flow, pressure, temperature or thermal adequacy. Detached fixtures must
   never be left in the installed airflow path.

## Physical gates, not blockers to detached dummy preparation

- **Populated USB assembly path is not vertically clear.** With lid removed,
  translating the bare `UsbDaughterboard` upward by 0/1/3/6/12/20 mm gives zero
  overlap at those samples. Repeating on its attached `DaughterUsbSocket` gives
  23.04 mm3 overlap at +3 mm, 138.24 at +6 and 168.96 at +12, against the closed
  port-window roof. The top-open relief clears the nominal board, not a straight
  drop of the populated assembly. Before populated installation, measure the
  real connector and demonstrate a gentle offset/tilt path with a representative
  nonconductive assembly dummy. Do not force entry or enlarge trusted PCB holes.
  No geometry correction is required for the expressly detached milestone.
- Measure provisional holes, 2 mm underside bare-land strips, 0.5 mm edge inset,
  solder joints and fan stationary-casing flatness. A 1.5 mm rail top is not
  approval to bear on components. Actual masses, stiffness, connector insertion
  moments and cable/ribbon reach remain unknown. Geometric volume-weighted
  centroids and contact area establish neither strength nor plug-load stability.
- Verify ABS slice, usable plate/brim, warp, deburring and bore sizes. No inserts
  in skeleton bores, forced pins, powered fan or stacking fixtures inside case.
- Before populated clamping, measure purchased inserts/screws/washers, insulating
  head lands, driver access, insertion sequence, cable strain relief and board
  flex. Retain the OEM main SSD socket and original cooler spring screws,
  backplate, preload and radiator seals. No second SSD or Wi-Fi capability is
  inferred; the OEM RJ45 contact block must remain undisturbed.
- Unpowered cold fit precedes any separately authorized supervised powered
  baseline/comparison. Verify actual ABS temperature/creep limits and measure
  hot-part/plastic temperatures, intake/exhaust leakage, fan behavior and desk
  intake clearance under load. Stop for contact, abnormal heat, odor or
  deformation. This review grants no powered or unattended milestone.

## Optional

Preserve the populated-USB insertion sweep as a future regression once an actual
assembly route is measured. No additional change is needed for detached dummy
preparation of this frozen candidate.
