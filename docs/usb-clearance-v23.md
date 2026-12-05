# V23 USB clearance and finished-seat fixture

**Implementation status:** native clearance and fixture changes implemented.
Read [verification](../v23/verification.json) and
[specialist verdicts](../v23/specialist-review.json) for the exact candidate status.
The next milestone remains detached, unpowered nonconductive-dummy preparation.
Real board edges, solder joints, underside lands and port fit remain unmeasured.

V23 keeps every hardware reference, measured PCB feature and cooler placement
unchanged. A top-open local relief replaces the USB board's zero-clearance wall
tangency with 0.6 mm nominal space, leaving 2.4 mm of outer wall. It extends
0.6 mm past both board ends and below its underside. The open top avoids a new
printed roof and permits lowering the nominal board with the lid removed.
`UsbBoardWallClearance` controls the relief, not the board position.

The [USB skeleton](../v23/print/24-usb-daughterboard-alignment-skeleton.3mf)
now shares the actual USB-window cutting tool. Its far-edge seat reproduces
the finished case's 92.5 mm2 net bearing, rather than v22's 102 mm2 raw rail.
The clipped section has 1.5 mm width over 19 mm, without an unsupported start.
The remainder stays 2 mm wide. No new fastener, PCB hole or clamping system.
Its two 2.4 mm through bores intentionally differ from case insert pockets.
This is not a full port-alignment or case-insertion fixture.

All support stability calculations now use post-Boolean case contacts.
Separate nominal construction areas remain available for comparison. Finite
bearing and projected geometric centroids do not establish actual mass,
stiffness, plug-force resistance or thermal performance.

## Deliverables and physical gates

Open [the assembly](../v23/acer-homelab.FCStd) or
[standalone USB fixture](../v23/usb-daughterboard-alignment-skeleton.FCStd).
Fan 23, audio 25, the measured motherboard skeleton and previous fit coupons
retain their geometry. Only base-right 02 and USB skeleton 24 change.
V4-v22 artifacts and source archives remain frozen.

Print detached skeletons flat, open side up, in black ABS at no more than
0.20 mm layers. Inspect the P2S slice with its actual exclusions and 5 mm brim.
These are geometry-only 3MF/STL exports, not slicer profiles or G-code.
Use nonconductive dummies first. Do not fit inserts to skeleton bores, force
hole alignment, run the fan on a fixture or stack a fixture inside the case.
Measure hardware and verify gentle unpowered cold fit before populated
clamping. Preserve OEM cooler preload and seals. Powered comparison and
unattended use are not approved.

```mermaid
flowchart LR
    A["Unmoved OEM board estimate"] --> B["Top-open local wall relief"]
    C["Finished case cutting tools"] --> D["Matching far-edge fixture seat"]
    B --> E["Detached dummy preparation"]
    D --> E
    classDef fit fill:#dcecff,stroke:#37608a,color:#10253b;
    class A,B,C,D,E fit;
```

## Decision log

| Decision | Reason |
|---|---|
| Relieve the wall, do not move hardware | Preserve estimated port and mounting registration while removing nominal tangency. |
| Keep the recess open to the top | Avoid a new bridge and retain a vertical nominal insertion path. |
| Reuse the USB window in the skeleton | Match final rail contact rather than an uncut construction primitive. |
| Report net and raw bearing separately | Prevent a larger primitive area from overstating actual support. |
| Keep the milestone dummy-only | Digital clearance cannot establish unseen underside land or actual fit. |
