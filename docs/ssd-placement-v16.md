# Photo-corrected SSD placement, v16

**Implementation status:** editable geometry and print exports are implemented. Placement is photo-derived, not measured fit. The final specialist verdicts are recorded separately in `v16/specialist-review.json`. No hardware installation, electrical operation or thermal validation has been performed.

The original photograph shows a short card beside the RAM on a longer silver OEM carrier. V15 incorrectly treated that longer assembly as an 80 mm card. V16 supersedes its SSD placement, supports and retention fixture. Frozen older files remain available for identification, not as the recommended SSD fit.

## Dimensional contract

The measured 210.1 x 135 mm motherboard, its five mounting centres and original heat-pipe geometry remain authoritative and unchanged. Three measured holes register the board outline onto [the original photograph overlay](../v16/ssd-photo-registration.jpg). The registration, manually selected landmarks and source-image hash are in [photo-placement.json](../v16/photo-placement.json).

| Feature | V16 editable estimate |
|---|---|
| SSD card | 22 x 42 x 1.6 mm, X=10.5, Y=130.5, underside Z=2.5 mm |
| Motherboard-mounted socket mouth centre | X=21.5, Y=132 mm |
| Socket inset from measured board edge | 3 mm |
| Card insertion | 1.5 mm into the existing socket reference |
| Open tail notch and retaining screw centre | X=21.5, Y=172.5 mm |
| RAM envelope origin | X=32, Y=94 mm |

Coordinates use the installed CPU-up motherboard frame. The photo observations place the socket and tail at approximately (20.49,132.14) and (20.21,174.12) mm. The selected nominal centres differ by about 1.02 and 2.07 mm. Manual landmarks, perspective and covers prevent exact metrology; the 2.5 mm regression tolerance is not a manufacturing tolerance or clearance allowance.

The 42 mm card length, open tail notch, thickness, socket height and insertion are provisional. The separate long OEM carrier is not modelled. No extension cable or freely relocated socket is assumed. The RAM estimate moves alongside the corrected card; its shape and dimensions are otherwise unchanged.

```mermaid
flowchart LR
    P["Original photograph"] --> R["Registration on measured PCB holes"]
    R --> S["Short card and inboard OEM socket estimate"]
    S --> B["Coupled base rails and tail post"]
    B --> F["Exact detached retention fixture"]
    F --> M["Measure stock and cold-fit a nonconductive dummy"]
    classDef step fill:#e0edf5,stroke:#365f7d,color:#102a3c;
    class P,R,S,B,F,M step;
```

## Deliverables and physical gate

Open [the editable assembly](../v16/acer-homelab.FCStd), with the lid hidden. [Native assembly](../v16/freecad-colours.png), [placement](../v16/freecad-ssd-placement.png) and [detail](../v16/freecad-ssd-detail.png) views show the implemented geometry. The left base, SSD card/socket/insert/screw, RAM estimate and both SSD fixtures are the affected physical objects. Cooling, measured source geometry, Wi-Fi, charging and RJ45 parts remain unchanged from v15.

[Fixture 19](../v16/print/19-ssd-retention-fit-coupon.3mf) is an exact crop of the revised base, including both complete rails and the entire tail post. It contains about 6.74 cm3 of solid plastic, 4.65% of the left base. Use black ABS and measured insert stock. It is a detached fixture for a loose nonconductive dummy only, has no socket, and must not be fitted onto the motherboard or stacked inside the case. The short guide coupon does not test the tail fastener.

The provisional M2 insert is 3.2 mm OD x 3 mm. The M2x5 screw has 3 mm nominal insert engagement and 1.6 mm relief below its tip; the 6 mm diameter x 30 mm driver envelope is checked with the lid removed. Verify actual card notch/head bearing, component-free edge strips, underside clearance, insertion angle, OEM carrier requirements, insert bore and screw dimensions before using real hardware. Do not bend the board or force a socket to follow printed geometry.

All 21 STL/3MF pairs are geometry-only millimetre exports, not Bambu profiles or sliced jobs. They fit the P2S nominal 256 x 256 x 256 mm volume before brims/exclusions. Retain the existing maximum 0.20 mm layer-height limit and ABS coupon/slicer checks. Full-case fit, socket operation and unattended service are not approved by digital review. Existing charging/RJ45 physical gates in the [v14 contract](three-rounds-v14.md) still apply; never insert a plug over exposed Ethernet contacts.

## Decision log

| Decision | Reason |
|---|---|
| Keep measured PCB and pipe unchanged | Photographs locate estimated components, not resize trusted source geometry |
| Replace the 80 mm card assumption | The photo distinguishes the shorter card from its long metal carrier |
| Couple socket, card, rails, post and fixtures | Correct the actual assembly, not merely its illustration |
| Keep dimensions explicitly provisional | Photo registration does not establish exact connector or fastener geometry |
