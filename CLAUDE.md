# Claude project instructions

Read [docs/agent-handoff.md](docs/agent-handoff.md) before changing this project.
It is the shared source of session state, tool invocations, CAD pitfalls and
validation requirements. Then read the current revision's design and review
records, not every historical document.

This is an editable FreeCAD enclosure for Acer laptop internals, not an exact
photo-derived electronics replica. The current baseline is **v22**, adding fan
and daughterboard seats and three detached skeletons. Read its recorded
verification/review status. The next geometry iteration belongs in **v23**.

## Non-negotiable constraints

- Preserve the measured `v4/v4.FCStd` PCB and original heat-pipe shape/routing.
  Photos guide estimated components, never rescaling the trusted PCB.
- Keep v4-v22 deliverables frozen, including their bytes and archived sources.
  Active `cad/` tools target v22: retarget them before building or rendering.
- Retain the motherboard-mounted main SSD socket. There is no second SSD bay
  at the Wi-Fi position. Wi-Fi points toward the heat pipe.
- The largest grey port is the damaged RJ45; charging is adjacent. The surviving
  contact block is OEM hardware. No functional printed electrical connector
  has been validated.
- Use headless FreeCAD and background Blender. Actual GUI checks require an
  owned private Xvfb process/profile, never the user's desktop or preferences.
- Validate native solids, positive clearance, saved parameter round trips and
  actual oriented STL/3MF exports. Real GUI evidence is required for appearance.
- Substantive mechanical changes need independent printing, CAD and
  mechanical/thermal reviews tied to one frozen candidate and named milestone.
  Prior approvals do not transfer to changed geometry.
- Current approval is only detached, unpowered dummy-coupon preparation.
  Actual stock, populated cold fit and supervised thermal tests remain gates.
- New underside seats assume bare land. Measure it before populated fit.
  USB board-to-wall clearance is not established by its tangent nominal envelope.
- Do not commit, push or otherwise change Git state without current-task
  authorization. Earlier backup permission is not continuing permission.
- Keep prose concise, avoid em dashes, and place user-run command scripts in
  ignored `local-scripts/`, not OS temporary directories.
