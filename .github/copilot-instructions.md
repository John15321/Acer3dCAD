# Copilot repository instructions

Before editing, read [the shared agent handoff](../docs/agent-handoff.md), then
the current revision's design contract, verification and specialist review.
Do not depend on prior chat, session SQL or a previous agent's private files.
The handoff contains the tested FreeCAD/Blender commands and GUI recovery notes.

The current baseline is **v23**, adding local USB-wall clearance and matching
finished-rail fixture geometry. Read its verification/review status. This is a FreeCAD enclosure for Acer
laptop internals repurposed as a homelab PC. Measured PCB geometry is authoritative;
photo-informed component envelopes remain provisional.

## Working rules

- Preserve `v4/v4.FCStd`, measured PCB holes and original cooler shape/routing.
  Never retrace or rescale the motherboard from photographs.
- Freeze v4-v23 artifacts and source archives. Start a new revision for geometry
  changes; `cad/` currently targets v23 and must be retargeted before regeneration.
- Preserve the motherboard-mounted main SSD socket. Do not restore the retracted
  second SSD bay or infer NVMe compatibility from Wi-Fi. Wi-Fi points toward the
  heat pipe.
- The largest grey port is the damaged RJ45, with charging next to it. Preserve
  the surviving OEM contact block; detached RJ45 guides are not a working repair.
- Use the FreeCAD Flatpak Python environment, not host Python for FreeCAD imports.
  Limit background resource use. Never manipulate the user's GUI or preferences.
- Test native geometry, positive clearances, parameter save/reopen/revert,
  watertight oriented STL/3MF and real GUI appearance where affected.
- For substantive mechanics, obtain independent printing, CAD and
  mechanical/thermal reviews of the exact candidate. State the limited milestone
  and unresolved physical gates; do not imply powered or unattended approval.
- Underside seats need measured bare land. The USB board has 0.6 mm nominal
  wall relief, not measured OEM fit approval. Never force it into place.
- Do not change Git state unless authorized for this task. If authorized to
  commit, use `-s --no-gpg-sign` and the Copilot co-author trailer. Preserve LFS
  attributes for review archives.
- Keep docs and handoffs concise, without em dashes. Put user-run scripts in
  ignored root `local-scripts/`, never an OS temp directory.
