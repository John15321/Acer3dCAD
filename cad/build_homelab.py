"""Build with FreeCAD Python, or run the adjacent FreeCAD macro."""

import json
import math
from pathlib import Path
import sys

import FreeCAD as App
import Mesh
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
from gui_state import read_gui_state, set_appearance, write_gui_state

OUTPUT = ROOT / "v23"
SSD_LENGTHS = (30, 42, 60, 80)
MAIN_PORTS = (("Ethernet", "Ethernet"), ("Usb1", "USB A"),
              ("Hdmi", "HDMI"), ("Usb2", "USB A second"))
GREEN = (0.12, 0.42, 0.27)
BLACK = (0.08, 0.09, 0.11)
CHARCOAL = (0.16, 0.17, 0.19)
CASE_GREY = (0.32, 0.34, 0.37)
CASE_LID_GREY = (0.40, 0.42, 0.45)
BLUE = (0.20, 0.39, 0.60)
COPPER = (0.78, 0.43, 0.20)
SILVER = (0.70, 0.73, 0.77)
BRASS = (0.83, 0.64, 0.22)
IVORY = (0.88, 0.86, 0.78)
AMBER = (0.95, 0.58, 0.12)


def heat_set_melt_band(metal):
    pocket = metal.HeatSetPocket
    placement = pocket.getGlobalPlacement()
    axis = placement.Rotation.multVec(App.Vector(0, 0, 1))
    entry = placement.Base + axis * 0.1
    length = metal.Base.Height.Value
    outer = Part.makeCylinder(metal.Base.Radius.Value, length, entry, axis)
    inner = Part.makeCylinder(pocket.Radius.Value, length, entry, axis)
    return outer.cut(inner)


def support_hull_margin(points, point):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    points = sorted(set(points))
    lower, upper = [], []
    for sequence, chain in ((points, lower), (reversed(points), upper)):
        for candidate in sequence:
            while len(chain) > 1 and cross(chain[-2], chain[-1], candidate) <= 0:
                chain.pop()
            chain.append(candidate)
    hull = lower[:-1] + upper[:-1]
    if len(hull) < 3:
        raise ValueError("Support contact must span an area")
    return min(cross(a, b, (point.x, point.y)) / math.hypot(b[0] - a[0], b[1] - a[1])
               for a, b in zip(hull, hull[1:] + hull[:1]))


def build():
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "print").mkdir(exist_ok=True)
    config = json.loads((ROOT / "cad/parameters.json").read_text())
    if not (0 < config["UsbBoardWallClearance"]
            and config["CaseX"] + config["CaseLength"]
            - max(config["CaseX"] + config["CaseLength"] - config["Wall"],
                  config["UsbBoardX"] + config["UsbBoardWidth"] + config["UsbBoardWallClearance"]) >= 1.5):
        raise ValueError("USB wall clearance must be positive and leave at least 1.5 mm outer wall")
    if not (0 < config["FanRestRadius"] <= config["BoardBossRadius"]
            and config["DaughterSeatWidth"] >= 1.5
            and config["DaughterSeatInset"] > 0
            and config["DaughterSeatWidth"] + config["DaughterSeatInset"] < 6
            and config["ComponentSkeletonRailWidth"] >= 2.4
            and config["ComponentSkeletonThickness"] >= 1.6
            and config["ComponentSkeletonClearance"] > 0):
        raise ValueError("Component seats and skeletons need positive clearance and printable bearing walls")
    if not (0 < config["FanCableRadius"] + config["FanCableClearance"] < config["FanCableBendRadius"]
            and config["FanCableZ"] > config["FanCableRadius"] + config["FanCableClearance"]):
        raise ValueError("Fan lead needs positive routing clearance and a larger bend radius")
    if not (0 < config["FanCoverThickness"] < config["FanHeight"] - 2
            and 0 < config["FanWallThickness"] < config["FanRadius"] - config["FanInletRadius"] - 3):
        raise ValueError("Fan cover and wall must leave an open, positive-clearance rotor cavity")
    if not 0 < config["PrintLayerHeight"] <= 0.3:
        raise ValueError("PrintLayerHeight must be positive and no greater than 0.30 mm")
    if min(config["SsdDriverDiameter"], config["SsdDriverLength"]) <= 0:
        raise ValueError("SSD driver diameter and access length must be positive")
    if not (0 <= config["SsdSocketInset"] and 0 <= config["SsdMountEndInset"] < 1.1
            and config["SsdLength"] in SSD_LENGTHS
            and config["SsdBayLength"] == max(SSD_LENGTHS)
            and 0 < config["SsdInsertionDepth"] < config["SsdSocketDepth"]):
        raise ValueError("SSD needs an inboard socket, open tail notch and a supported 2230/2242/2260/2280 length")
    anchor_z = config["SsdSeatZ"] - config["SsdStandoffHeight"]
    wifi_anchor_z = config["WifiSeatZ"] - config["SsdStandoffHeight"]
    if not (0 < config["WifiInsertionDepth"] < 4
            and 0 <= config["WifiMountEndInset"] < 1.1
            and 2 <= config["WifiScrewLength"] - config["WifiThickness"]
            <= config["SsdStandoffThreadDepth"] - 0.5
            and wifi_anchor_z - config["InsertM2ReliefDepth"] - config["FloorZ"]
            >= config["InsertMinimumWall"]):
        raise ValueError("Wi-Fi needs an open tail notch, blind floor anchor and compatible purchased riser/screw")
    if not (0 < config["SsdUnderComponentDepth"] < config["SsdStandoffHeight"]
            and config["InsertM2Length"] <= config["SsdStandoffStudLength"]
            <= config["InsertM2ReliefDepth"] - 0.5
            and config["TabScrewLength"] - config["SsdThickness"] >= 3
            and config["TabScrewLength"] - config["SsdThickness"] + 0.5 <= config["SsdStandoffThreadDepth"]
            and config["SsdStandoffThreadDepth"] + 1 <= config["SsdStandoffHeight"]
            and anchor_z - config["InsertM2ReliefDepth"] - config["FloorZ"] >= config["InsertMinimumWall"]):
        raise ValueError("SSD movable standoff needs measured thread depths, underside clearance and a blind anchor floor")
    if not (0 < config["Rj45BenchCatchX"] < config["Rj45BenchPlugDepth"] - 2
            and 0 < config["Rj45BenchLatchFloor"] + config["Rj45BenchCatchHeight"] < config["Rj45BenchSeatZ"]
            and 0 < config["Rj45BenchLatchWidth"] < config["Rj45BenchPlugWidth"]
            and config["Rj45BenchFlange"] >= config["InsertM2OuterDiameter"] + 2 * config["InsertMinimumWall"]):
        raise ValueError("RJ45 bench concept needs an open plug/latch channel and adequate insert walls")
    if not (0 < config["Rj45BenchEntryLength"] < config["Rj45BenchCatchX"]
            and 0 < config["Rj45BenchEntryFlare"] < 2):
        raise ValueError("RJ45 entry flare must retain side walls and stop before the catch")
    if not (config["Rj45BenchCatchHeight"] <= config["Rj45BenchCatchRamp"] < 2
            and 0 < config["Rj45BenchCatchClearance"] < 0.5
            and config["Rj45BenchCatchX"] >= 4
            and config["Rj45BenchCatchPlateThickness"] >= config["InsertMinimumWall"]
            and config["Rj45BenchCatchX"] + 5 < config["Rj45BenchPlugDepth"]
            and 0 < config["Rj45BenchReleaseDiameter"] <= config["Rj45BenchLatchWidth"] - 1
            and config["Rj45BenchSeatZ"] + config["Rj45BenchPlugHeight"] + config["Rj45BenchRoofGap"]
                >= 2 * config["InsertM2ReliefDepth"] + config["InsertMinimumWall"]):
        raise ValueError("RJ45 removable catch needs a printable ramp, release room and separated blind pockets")
    if config["JointClearance"] + 2 * config["PrintLayerHeight"] >= min(
            config["FloorThickness"], config["LidThickness"]):
        raise ValueError("Layer-step relief must leave an overlapping floor and lid")
    for size, radius in ((2, config["BoardBossRadius"]), (3, config["LidBossRadius"])):
        outer = config[f"InsertM{size}OuterDiameter"]
        bore = config[f"InsertM{size}BoreDiameter"]
        if not size < bore < outer:
            raise ValueError(f"M{size} insert needs thread diameter < bore < outside diameter")
        if radius * 2 < outer + 2 * config["InsertMinimumWall"] - 1e-5:
            raise ValueError(f"M{size} insert boss has insufficient radial wall")
    if config["CornerSupportRadius"] * 2 < config["InsertM2OuterDiameter"] + 2 * config["InsertMinimumWall"] - 1e-5:
        raise ValueError("Corner support must retain the M2 insert's minimum radial wall")
    for thickness, size in (("SeamReceiverLength", 3), ("IoPanelBossDepth", 2)):
        if config[thickness] < (config[f"InsertM{size}Length"] + config["InsertDepthAllowance"]
                                + config["InsertMinimumWall"] - 1e-5):
            raise ValueError(f"{thickness} needs more material behind the insert pocket")
    previous = OUTPUT / "acer-homelab.FCStd"
    gui_reference = previous if previous.exists() else ROOT / "v22/acer-homelab.FCStd"
    gui_state = read_gui_state(gui_reference if gui_reference.exists() else ROOT / "v4/v4.FCStd")
    doc = App.openDocument(str(ROOT / "v4/v4.FCStd"))
    doc.Label = "Acer homelab v23 - USB wall clearance and finished-seat fixture"
    original_roots = list(doc.RootObjects)
    board = doc.getObject("Body")
    pipe = doc.getObject("Body001")
    original_overlap = board.Shape.common(pipe.Shape).Volume
    cpu_face_z = doc.getObject("Pad002").Shape.BoundBox.ZMin
    pipe_offset = cpu_face_z - pipe.Shape.BoundBox.ZMax
    board_height = doc.getObject("Pad").Shape.BoundBox.YMax
    config.update(HeatPipeSourceOffset=pipe_offset, SourceBoardHeight=board_height)
    config["SsdSocketMouthY"] = board_height - config["SsdSocketInset"]
    config["SsdY"] = config["SsdSocketMouthY"] - config["SsdInsertionDepth"]
    config["SsdAnchorZ"] = anchor_z
    config["WifiAnchorZ"] = wifi_anchor_z
    config["WifiCardY"] = config["WifiY"] + config["WifiInsertionDepth"] - config["WifiLength"]
    config["WifiMountY"] = config["WifiCardY"] + config["WifiMountEndInset"]
    source_face = max((f for f in doc.Pad.Shape.Faces if f.BoundBox.ZLength < 1e-5), key=lambda f: f.Area)
    corner_notches = [
        edge.Curve for edge in source_face.OuterWire.Edges
        if isinstance(edge.Curve, Part.Circle)
        and abs(edge.LastParameter - edge.FirstParameter - math.pi) < 1e-6
        and abs(edge.Curve.Center.y) < 1e-6
        and edge.Curve.Center.x < config["SsdX"]
    ]
    if len(corner_notches) != 1:
        raise RuntimeError("Expected one measured SSD-side corner semicircle, not an inferred photo hole")
    corner_notch = corner_notches[0]
    config.update(CornerNotchX=corner_notch.Center.x, CornerNotchY=board_height - corner_notch.Center.y,
                  CornerNotchRadius=corner_notch.Radius)
    if (config["SsdY"] + config["SsdBayLength"] - config["SsdMountEndInset"]
            + config["BoardBossRadius"] >= config["CaseY"] + config["CaseWidth"] - config["Wall"]):
        raise ValueError("The longest SSD anchor must fit inside the unchanged rear wall")

    params = doc.addObject("Spreadsheet::Sheet", "Parameters")
    params.Label = "EDIT dimensions here (mm); recompute"
    params.set("A1", "Parameter")
    params.set("B1", "Value (mm)")
    for row, (name, value) in enumerate(config.items(), 2):
        params.set(f"A{row}", name)
        params.set(f"B{row}", f"={value} mm")
        params.setAlias(f"B{row}", name)
    params.set(params.getCellFromAlias("SsdSocketMouthY"), "=SourceBoardHeight - SsdSocketInset")
    params.set(params.getCellFromAlias("SsdY"), "=SsdSocketMouthY - SsdInsertionDepth")
    params.set(params.getCellFromAlias("SsdAnchorZ"), "=SsdSeatZ - SsdStandoffHeight")
    params.set(params.getCellFromAlias("WifiAnchorZ"), "=WifiSeatZ - SsdStandoffHeight")
    params.set(params.getCellFromAlias("WifiCardY"), "=WifiY + WifiInsertionDepth - WifiLength")
    params.set(params.getCellFromAlias("WifiMountY"), "=WifiCardY + WifiMountEndInset")
    params.setColumnWidth("A", 235)
    params.setColumnWidth("B", 115)
    doc.recompute()

    construction = doc.addObject("App::DocumentObjectGroup", "Construction")
    construction.Label = "Construction (hidden native CSG)"
    hardware = doc.addObject("App::DocumentObjectGroup", "Hardware")
    hardware.Label = "Hardware references (NOT for printing)"
    inserts = doc.addObject("App::DocumentObjectGroup", "MetalInserts")
    inserts.Label = "PURCHASED brass heat-set inserts (sizes provisional, NOT printable)"
    hardware.addObject(inserts)
    routing = doc.addObject("App::DocumentObjectGroup", "RoutingKeepouts")
    routing.Label = "CLEARANCE ONLY (hidden, NOT physical hardware or printable)"
    hardware.addObject(routing)
    source = doc.addObject("App::Part", "SourceHardware")
    source.Label = "Original measured v4 geometry, CPU side up"
    for obj in original_roots:
        source.addObject(obj)
        obj.Visibility = False
    hardware.addObject(source)
    source.Placement = App.Placement(App.Vector(0, board_height, 0), App.Rotation(App.Vector(1, 0, 0), 180))
    pipe.setExpression("Placement.Base.z", "Parameters.HeatPipeSourceOffset")
    printed = doc.addObject("App::DocumentObjectGroup", "PrintedParts")
    printed.Label = "PRINT these parts (assembled positions)"
    coupons = doc.addObject("App::DocumentObjectGroup", "FitTests")
    coupons.Label = "Fit coupons (hidden, exported separately)"

    def expression(value):
        if isinstance(value, str):
            return value
        return f"{value:.9f} mm"

    def set_value(obj, prop, value):
        if isinstance(value, str):
            obj.setExpression(prop, value)
        else:
            target = obj
            keys = prop.split(".")
            for key in keys[:-1]:
                target = getattr(target, key)
            setattr(target, keys[-1], value)

    def make(kind, name, label=None):
        obj = doc.addObject(kind, name)
        obj.Label = label or name
        construction.addObject(obj)
        return obj

    def box(name, x, y, z, length, width, height):
        obj = make("Part::Box", name)
        for prop, value in (("Length", length), ("Width", width), ("Height", height),
                            ("Placement.Base.x", x), ("Placement.Base.y", y),
                            ("Placement.Base.z", z)):
            set_value(obj, prop, value)
        return obj

    def cylinder(name, x, y, z, radius, height, axis=None):
        obj = make("Part::Cylinder", name)
        for prop, value in (("Radius", radius), ("Height", height),
                            ("Placement.Base.x", x), ("Placement.Base.y", y),
                            ("Placement.Base.z", z)):
            set_value(obj, prop, value)
        if axis:
            obj.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), App.Vector(*axis))
        return obj

    def fuse(name, objects):
        obj = make("Part::MultiFuse", name)
        obj.Shapes = objects
        obj.Refine = True
        for child in objects:
            child.Visibility = False
        return obj

    def boolean(kind, name, base, tool):
        obj = make(f"Part::{kind}", name)
        obj.Base = base
        obj.Tool = tool
        if "Refine" in obj.PropertiesList:
            obj.Refine = True
        base.Visibility = False
        tool.Visibility = False
        return obj

    def cut(name, base, tools):
        tool = tools[0] if len(tools) == 1 else fuse(name + "Tools", tools)
        return boolean("Cut", name, base, tool)

    def finish(obj, group, label, color, estimated=False, lid_component=False):
        construction.removeObject(obj)
        group.addObject(obj)
        obj.Label = label
        set_appearance(obj, color)
        obj.addProperty("App::PropertyBool", "LidComponent", "Documentation")
        obj.LidComponent = lid_component
        obj.addProperty("App::PropertyString", "ModelStatus", "Documentation")
        obj.ModelStatus = "ESTIMATED from photos; verify fit" if estimated else "Generated enclosure geometry"
        obj.Visibility = True
        if group == printed or group == coupons:
            obj.addProperty("App::PropertyString", "MaterialNote", "Documentation")
            obj.MaterialNote = ("Unpowered outline/registration test; PLA permitted"
                                if group == coupons and obj.Name in ("MeasuredBoardTemplate", "AlignmentSkeleton") else
                                "Black ABS; display accents identify parts, not filament changes")
        return obj

    for obj, color in ((board, GREEN), (pipe, COPPER)):
        set_appearance(obj, color)
        obj.Visibility = True
    board.Label = "MEASURED motherboard PCB (green), CPU side up"
    pipe.Label = "MEASURED copper heat pipe above CPU (NOT printable)"
    for obj in (board, doc.Pad002):
        colors = []
        for face in obj.Shape.Faces:
            bounds = face.BoundBox
            cpu_face = (bounds.ZLength < 1e-5 and abs(bounds.XLength - 18) < 1e-5
                        and abs(bounds.YLength - 18) < 1e-5)
            colors.append(SILVER if cpu_face else
                          CHARCOAL if bounds.ZMin < -1e-5 else
                          BLACK if bounds.ZMax > 1 + 1e-5 else GREEN)
        set_appearance(obj, GREEN, colors)
    set_appearance(doc.AdditivePipe, COPPER)
    doc.getObject("Pad002").Visibility = True
    doc.getObject("AdditivePipe").Visibility = True
    pipe.addProperty("App::PropertyString", "ContactNote", "Documentation")
    pipe.ContactNote = "Translated to CPU exposed face; source offset = CPU ZMin - original pipe ZMax"

    p = lambda name: f"Parameters.{name}"
    insert_records = []

    def shifted(point, axis, distance):
        return tuple(f"({expression(value)}) + {direction} * ({expression(distance)})"
                     for value, direction in zip(point, axis))

    def insert_pocket(name, point, size, tools, axis=(0, 0, -1), bore=None, reference=True,
                      lid_component=False):
        prefix = f"InsertM{size}"
        diameter = p(prefix + "BoreDiameter") if bore is None else bore
        start = shifted(point, axis, -0.1)
        pocket = cylinder(name + "InsertPocket", *start, f"({expression(diameter)}) / 2",
                          p(prefix + "Length") + " + " + p("InsertDepthAllowance") + " + 0.1 mm", axis)
        relief = cylinder(name + "ScrewRelief", *start, p(f"M{size}Clearance") + " / 2",
                          p(prefix + "ReliefDepth") + " + 0.1 mm", axis)
        tools.extend([pocket, relief])
        if not reference:
            return
        outer = cylinder(name + "InsertEnvelope", *point, p(prefix + "OuterDiameter") + " / 2",
                         p(prefix + "Length"), axis)
        thread = cylinder(name + "ThreadEnvelope", *start, size / 2,
                          p(prefix + "Length") + " + 0.2 mm", axis)
        metal = finish(cut(name + "MetalInsert", outer, [thread]), inserts,
                       f"METAL M{size} brass insert: {name}", BRASS, lid_component=lid_component)
        metal.ModelStatus = "PURCHASED METAL reference; no modelled thread/knurl; verify supplier dimensions"
        metal.addProperty("App::PropertyLink", "HeatSetPocket", "Documentation")
        metal.HeatSetPocket = pocket
        metal.addProperty("App::PropertyInteger", "ThreadSize", "Documentation")
        metal.ThreadSize = size
        insert_records.append((metal, pocket))

    floor_top = p("FloorZ") + " + " + p("FloorThickness")
    inner_x = p("CaseX") + " + " + p("Wall")
    inner_y = p("CaseY") + " + " + p("Wall")
    inner_length = p("CaseLength") + " - 2 * " + p("Wall")
    inner_width = p("CaseWidth") + " - 2 * " + p("Wall")
    corner_x = (p("CaseX") + " + 7 mm", p("CaseX") + " + " + p("CaseLength") + " - 7 mm")
    corner_y = (p("CaseY") + " + 7 mm", p("CaseY") + " + " + p("CaseWidth") + " - 7 mm")
    corners = [(x, y) for x in corner_x for y in corner_y]

    outer = box("CaseOuter", p("CaseX"), p("CaseY"), p("FloorZ"),
                p("CaseLength"), p("CaseWidth"), p("WallTop") + " - " + p("FloorZ"))
    cavity = box("CaseCavity", inner_x, inner_y, floor_top,
                 inner_length, inner_width, p("WallTop") + " - (" + floor_top + ") + 1 mm")
    shell = cut("BaseShell", outer, [cavity])
    additions, base_holes = [shell], []
    for index, (x, y) in enumerate(corners):
        additions.append(cylinder(f"LidBoss{index}", x, y, floor_top + " - 0.1 mm",
                                  p("LidBossRadius"), p("WallTop") + " - (" + floor_top + ") + 0.1 mm"))
        insert_pocket(f"CaseTop{index}", (x, y, p("WallTop")), 3, base_holes)
        insert_pocket(f"CaseFoot{index}", (x, y, p("FloorZ")), 3, base_holes, axis=(0, 0, 1))

    doc.recompute()
    face = max((f for f in doc.Pad.Shape.Faces if f.BoundBox.ZLength < 1e-5), key=lambda f: f.Area)
    board_mounts = []
    for wire in face.Wires:
        if not wire.isSame(face.OuterWire) and len(wire.Edges) == 1:
            curve = wire.Edges[0].Curve
            if isinstance(curve, Part.Circle):
                board_mounts.append((curve.Center.x, board_height - curve.Center.y, curve.Radius * 2))
    board_mounts.sort()

    def support(name, x, y, top, radius):
        additions.append(cylinder(name, x, y, floor_top + " - 0.1 mm", radius,
                                  f"({expression(top)}) - ({floor_top}) + 0.1 mm"))
        insert_pocket(name, (x, y, top), 2, base_holes)

    for i, (x, y, diameter) in enumerate(board_mounts):
        support(f"MeasuredBoardMount{i}", x, y, p("BoardSupportZ"), p("BoardBossRadius"))
    support("CornerNotchSupport", p("CornerNotchX"), p("CornerNotchY"),
            p("BoardSupportZ"), p("CornerSupportRadius"))
    doc.CornerNotchSupport.addProperty("App::PropertyLink", "MeasuredSource", "Documentation")
    doc.CornerNotchSupport.MeasuredSource = doc.Pad
    doc.CornerNotchSupport.addProperty("App::PropertyString", "MountingNote", "Documentation")
    doc.CornerNotchSupport.MountingNote = (
        "Support below the measured open semicircle, not a new PCB hole. Same seat height as the five "
        "closed-hole supports. Use only a measured insulating washer spanning the notch and compatible M2 screw "
        "after detached dummy testing; no PCB drilling, no lateral pin or claimed positive lateral capture.")

    fan_tabs = [(p("FanX") + f" + {p(f'FanMount{i}OffsetX')}",
                 p("FanY") + f" + {p(f'FanMount{i}OffsetY')}") for i in range(2)]
    for i, (x, y) in enumerate(fan_tabs):
        support(f"EstimatedFanMount{i}", x, y, 0, p("BoardBossRadius"))
    fan_rest_x = p("FanX") + " + " + p("FanRestOffsetX")
    fan_rest_y = p("FanY") + " + " + p("FanRestOffsetY")
    fan_rest = cylinder("FanCasingRest", fan_rest_x, fan_rest_y, floor_top + " - 0.1 mm",
                        p("FanRestRadius"), "-(" + floor_top + ") + 0.1 mm")
    additions.append(fan_rest)
    def ssd_mounting_bay(prefix):
        x, y, seat, anchor = (p(prefix + suffix) for suffix in ("X", "Y", "SeatZ", "AnchorZ"))
        for length in SSD_LENGTHS:
            support(f"{prefix}Mount22{length}", x + " + " + p("SsdWidth") + " / 2",
                    y + f" + {length} mm - " + p("SsdMountEndInset"),
                    anchor, p("BoardBossRadius"))
        rails = []
        for i, rail_x in enumerate((
                x + " - " + p("CardGuideClearance") + " - " + p("CardGuideWall"),
                x + " + " + p("SsdWidth") + " - " + p("SsdRailEdgeSeat"))):
            rail = box(f"{prefix}EdgeSeat{i}", rail_x, y + " + 10 mm", floor_top + " - 0.1 mm",
                       p("CardGuideWall") + " + " + p("CardGuideClearance") + " + " + p("SsdRailEdgeSeat"),
                       p("SsdBayLength") + " - 19 mm", seat + " - (" + floor_top + ") + 0.1 mm")
            rails.append(rail)
            additions.append(rail)
            guard_x = rail_x if i == 0 else x + " + " + p("SsdWidth") + " + " + p("CardGuideClearance")
            additions.append(box(f"{prefix}EdgeGuide{i}", guard_x, y + " + 10 mm", seat + " - 0.1 mm",
                                 p("CardGuideWall"), p("SsdBayLength") + " - 19 mm",
                                 p("CardGuideHeight") + " + 0.1 mm"))
        return rails

    ssd_rails = ssd_mounting_bay("Ssd")
    wifi_mount_x = p("WifiX") + " + " + p("WifiWidth") + " / 2"
    wifi_mount_y = p("WifiMountY")
    support("WifiMount", wifi_mount_x, wifi_mount_y, p("WifiAnchorZ"), p("BoardBossRadius"))
    for i, dy in enumerate((5, 56)):
        support(f"EstimatedUsbMount{i}", p("UsbBoardX") + " + 4 mm",
                p("UsbBoardY") + f" + {dy} mm", 0, p("BoardBossRadius"))
    for i, dy in enumerate((4, 31)):
        support(f"EstimatedAudioMount{i}", p("AudioBoardX") + " + 4 mm",
                p("AudioBoardY") + f" + {dy} mm", 0, p("BoardBossRadius"))
    daughter_seats = {}
    for prefix, width, length, inset in (("Usb", 19, 61, 5), ("Audio", 17, 35, 4)):
        rail = box(prefix + "FarEdgeSeat",
                   p(prefix + "BoardX") + f" + {width} mm - " + p("DaughterSeatInset")
                   + " - " + p("DaughterSeatWidth"),
                   p(prefix + "BoardY") + f" + {inset} mm", floor_top + " - 0.1 mm",
                   p("DaughterSeatWidth"), length - 2 * inset,
                   "-(" + floor_top + ") + 0.1 mm")
        additions.append(rail)
        daughter_seats[prefix] = rail
    for i, x in enumerate((p("RadiatorX") + " + 1 mm",
                            p("RadiatorX") + " + " + p("RadiatorLength") + " - 4 mm")):
        additions.append(box(f"RadiatorSupport{i}", x,
                             p("RadiatorY") + " + " + p("RadiatorSupportInset"),
                             floor_top + " - 0.1 mm", 3, p("RadiatorSupportDepth"),
                             p("RadiatorZ") + " - (" + floor_top + ") + 0.1 mm"))
    dc_xs = (p("DcBodyX") + " + 3 mm", p("DcBodyX") + " + 9 mm")
    dc_y = p("DcBodyY") + " - 5 mm"
    dc_min_y = dc_y + " - " + p("BoardBossRadius")
    dc_width = p("DcBodyWidth") + " + 5.35 mm + " + p("BoardBossRadius")
    dc_top = p("DcBodyZ") + " + " + p("DcBodyHeight")
    dc_pieces, dc_holes = [], []
    dc_seat = box("DcJackSeat", inner_x, dc_min_y, p("DcBodyZ") + " - 2 mm",
                  p("DcBodyX") + " + " + p("DcBodyLength") + " + 2.2 mm - (" + inner_x + ")",
                  dc_width, 2)
    dc_pieces.append(dc_seat)
    for i, x in enumerate(dc_xs):
        dc_pieces.append(cylinder(f"DcJackCradle{i}", x, dc_y, p("DcBodyZ") + " - 0.1 mm",
                                  p("BoardBossRadius"), p("DcBodyHeight") + " + 0.1 mm"))
        insert_pocket(f"DcJackCradle{i}", (x, dc_y, dc_top), 2, dc_holes)
    dc_pieces.append(box("DcPanelLug0", inner_x, dc_min_y, p("DcBodyZ") + " - 2 mm",
                         "8 mm - (" + inner_x + ")", "2 * " + p("BoardBossRadius"), 7.2))
    insert_pocket("DcPanelLug0", (inner_x, dc_y, p("DcBodyZ") + " + 2 mm"),
                  2, dc_holes, axis=(1, 0, 0))
    base_holes.append(cylinder("DcFrameMountClearance0", p("CaseX") + " - 1 mm",
                               dc_y, p("DcBodyZ") + " + 2 mm",
                               p("M2Clearance") + " / 2", p("Wall") + " + 2 mm", axis=(1, 0, 0)))
    dc_pieces.append(box("DcAntiRotationKey", p("CaseX"), dc_y + " - 2 mm",
                         p("DcBodyZ") + " - 2 mm", p("Wall") + " + 0.1 mm", 2, 2))
    base_holes.append(box("DcAntiRotationKeyRelief", p("CaseX") + " - 0.1 mm",
                          dc_y + " - 2.2 mm", p("DcBodyZ") + " - 2.2 mm",
                          p("Wall") + " + 0.2 mm", 2.4, 2.4))
    for suffix, x, gap, low, y in (
            ("Front", p("DcBodyX") + " - 2 mm", "8.8 mm", "0.6 mm", p("DcBodyY") + " - 1 mm"),
            ("Rear", p("DcBodyX") + " + " + p("DcBodyLength"), "6 mm", "2 mm", p("DcBodyY") + " - 1 mm")):
        fence = box("Dc" + suffix + "FenceBlank", x, y,
                    p("DcBodyZ") + " - 0.1 mm", 2,
                    p("DcBodyY") + " + " + p("DcBodyWidth") + " + 0.35 mm - (" + y + ")",
                    p("DcBodyHeight") + " + 0.1 mm")
        relief = box("Dc" + suffix + "FenceRelief", x + " - 0.1 mm",
                     p("DcBodyY") + " + " + p("DcBodyWidth") + " / 2 - (" + gap + ") / 2",
                     p("DcBodyZ") + " + " + low, 2.2, gap,
                     p("DcBodyHeight") + " + 0.1 mm")
        dc_pieces.append(cut("Dc" + suffix + "Fence", fence, [relief]))

    duct_depth = p("RadiatorY") + " - (" + inner_y + ")"
    additions.extend([
        box("ExhaustDuctFloor", p("RadiatorX") + " - 2 mm", inner_y,
            floor_top + " - 0.1 mm", p("RadiatorLength") + " + 4 mm", duct_depth,
            p("RadiatorZ") + " - (" + floor_top + ") + 0.1 mm"),
    ])
    for i, x in enumerate((p("RadiatorX") + " - 2 mm", p("RadiatorX") + " + " + p("RadiatorLength"))):
        additions.append(box(f"ExhaustDuctSide{i}", x, inner_y, p("RadiatorZ") + " - 1 mm",
                             2, duct_depth, p("RadiatorHeight") + " + 2 mm"))

    base_holes.append(box("MainIoWindow", p("CaseX") + " - 1 mm", p("IoY"), p("IoBottom"),
                          p("Wall") + " + 2 mm", p("IoLength"),
                          p("WallTop") + " - " + p("IoBottom") + " + 1 mm"))
    panel_fasteners = [(y, z)
                      for y in (p("IoY") + " - 4 mm", p("IoY") + " + " + p("IoLength") + " + 4 mm")
                      for z in (p("IoBottom") + " + 1 mm", p("WallTop") + " - 5 mm")]
    for i, (y, z) in enumerate(panel_fasteners):
        base_holes.append(cylinder(f"IoFrameClearance{i}", p("CaseX") + " - 1 mm", y, z,
                                   p("M2Clearance") + " / 2", p("Wall") + " + 2 mm", axis=(1, 0, 0)))
    right_x = p("CaseX") + " + " + p("CaseLength") + " - " + p("Wall") + " - 1 mm"
    base_holes.append(box("DaughterUsbWindow", right_x, p("UsbBoardY") + " + 37 mm", -1,
                          p("Wall") + " + 2 mm", 20, 12))
    usb_board_edge = p("UsbBoardX") + " + " + p("UsbBoardWidth")
    usb_clearance = p("UsbBoardWallClearance")
    usb_wall_relief = box("UsbBoardWallRelief", usb_board_edge + " - 0.1 mm",
                          p("UsbBoardY") + " - " + usb_clearance, "-" + usb_clearance,
                          usb_clearance + " + 0.1 mm",
                          p("UsbBoardLength") + " + 2 * " + usb_clearance,
                          p("WallTop") + " + " + usb_clearance + " + 0.1 mm")
    base_holes.append(usb_wall_relief)
    base_holes.append(cylinder("DaughterAudioWindow", right_x, p("AudioBoardY") + " + 18 mm", 4,
                               4.2, p("Wall") + " + 2 mm", axis=(1, 0, 0)))
    base_holes.append(cylinder("PowerButtonOpening", 245, p("CaseY") + " + " + p("CaseWidth") + " + 1 mm",
                               6, 6.1, p("Wall") + " + 2 mm", axis=(0, -1, 0)))
    base_holes.append(cylinder("DcPowerOpening", p("CaseX") + " - 1 mm",
                               p("DcBodyY") + " + " + p("DcBodyWidth") + " / 2",
                               p("DcBodyZ") + " + " + p("DcBodyHeight") + " / 2",
                               4.6, p("Wall") + " + 2 mm", axis=(1, 0, 0)))
    for i, x in enumerate((260, 275)):
        base_holes.append(cylinder(f"AntennaOpening{i}", x,
                                   p("CaseY") + " + " + p("CaseWidth") + " + 1 mm",
                                   7, 3.3, p("Wall") + " + 2 mm", axis=(0, -1, 0)))
    for i in range(11):
        base_holes.append(box(f"ExhaustSlot{i}", p("RadiatorX") + f" + {1.5 + 6.7*i} mm",
                              p("CaseY") + " - 1 mm", p("RadiatorZ"), 5,
                              p("Wall") + " + 2 mm", p("RadiatorHeight")))
    for i in range(5):
        base_holes.append(box(f"FloorIntake{i}", 32, 103 + i * 6, p("FloorZ") + " - 1 mm",
                              66, 3, p("FloorThickness") + " + 2 mm"))

    base = cut("BaseComplete", fuse("BaseWithSupports", additions), base_holes)

    lid_plate = box("LidPlate", p("CaseX"), p("CaseY"), p("WallTop"),
                    p("CaseLength"), p("CaseWidth"), p("LidThickness"))
    lip_x = inner_x + " + " + p("FitClearance")
    lip_y = inner_y + " + " + p("FitClearance")
    lip_l = inner_length + " - 2 * " + p("FitClearance")
    lip_w = inner_width + " - 2 * " + p("FitClearance")
    lip_outer = box("LipOuter", lip_x, lip_y, p("WallTop") + " - " + p("LipDepth"),
                    lip_l, lip_w, p("LipDepth") + " + 0.1 mm")
    lip_inner = box("LipInner", lip_x + " + " + p("LipThickness"), lip_y + " + " + p("LipThickness"),
                    p("WallTop") + " - " + p("LipDepth") + " - 1 mm",
                    lip_l + " - 2 * " + p("LipThickness"), lip_w + " - 2 * " + p("LipThickness"),
                    p("LipDepth") + " + 2 mm")
    lip_tools = [lip_inner]
    for i, (x, y) in enumerate(corners):
        lip_tools.append(cylinder(f"LipBossRelief{i}", x, y, p("WallTop") + " - " + p("LipDepth") + " - 1 mm",
                                   p("LidBossRadius") + " + " + p("FitClearance"), p("LipDepth") + " + 2 mm"))
    lip = cut("LocatingLip", lip_outer, lip_tools)
    inlet_outer = cylinder("InletRingOuter", p("FanX"), p("FanY"), p("FanHeight") + " + 1 mm",
                            p("FanInletRadius") + " + 3 mm", p("WallTop") + " - " + p("FanHeight"))
    inlet_inner = cylinder("InletRingInner", p("FanX"), p("FanY"), p("FanHeight"),
                            p("FanInletRadius") + " + 1 mm", p("WallTop") + " - " + p("FanHeight") + " + 2 mm")
    inlet_ring = cut("FanInletRing", inlet_outer, [inlet_inner])
    duct_roof = box("LidExhaustDuctRoof",
                    p("RadiatorX") + " + " + p("FitClearance"),
                    inner_y + " + " + p("FitClearance"),
                    p("RadiatorZ") + " + " + p("RadiatorHeight"),
                    p("RadiatorLength") + " - 2 * " + p("FitClearance"),
                    duct_depth + " - " + p("FitClearance"),
                    p("WallTop") + " - " + p("RadiatorZ") + " - " + p("RadiatorHeight") + " + 0.1 mm")
    lid_holes = []
    for i, (x, y) in enumerate(corners):
        lid_holes.append(cylinder(f"LidScrew{i}", x, y, p("WallTop") + " - 1 mm",
                                  p("M3Clearance") + " / 2", p("LidThickness") + " + 2 mm"))
    for i, dy in enumerate(range(-21, 22, 6)):
        half_chord = f"sqrt(({p('FanInletRadius')} - 0.5 mm)^2 - {(abs(dy) + 1.5)**2} mm^2)"
        lid_holes.append(box(f"FanGrille{i}", p("FanX") + " - " + half_chord,
                             p("FanY") + f" + {dy-1.5} mm", p("WallTop") + " - 1 mm",
                             "2 * " + half_chord, 3, p("LidThickness") + " + 2 mm"))
    for i in range(6):
        lid_holes.append(box(f"BoardGrille{i}", 30, 93 + i*6, p("WallTop") + " - 1 mm",
                             67, 3, p("LidThickness") + " + 2 mm"))
    lid = cut("LidComplete", fuse("LidWithLip", [lid_plate, lip, inlet_ring, duct_roof]), lid_holes)

    def scarf(name, x, z, thickness, inverted, relief=0):
        wedge = make("Part::Wedge", name)
        for prop, value in (("Xmin", 0), ("Xmax", f"({expression(thickness)}) + ({expression(relief)})"),
                            ("X2min", 0), ("X2max", relief),
                            ("Ymin", 0), ("Ymax", thickness),
                            ("Zmin", 0), ("Zmax", p("CaseWidth")),
                            ("Z2min", 0), ("Z2max", p("CaseWidth")),
                            ("Placement.Base.x", x),
                            ("Placement.Base.y", p("CaseY") if inverted else
                             p("CaseY") + " + " + p("CaseWidth")),
                            ("Placement.Base.z", z)):
            set_value(wedge, prop, value)
        wedge.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90 if inverted else 90)
        return wedge

    def growing_lap(name, x, y, z, width, run, inverted, relief=0):
        wedge = make("Part::Wedge", name)
        for prop, value in (("Xmin", 0), ("Xmax", f"({expression(run)}) + ({expression(relief)})"),
                            ("X2min", 0), ("X2max", relief),
                            ("Ymin", 0), ("Ymax", run), ("Zmin", 0), ("Zmax", width),
                            ("Z2min", 0), ("Z2max", width), ("Placement.Base.x", x),
                            ("Placement.Base.y", f"({expression(y)}) + ({expression(width)})"
                             if inverted else y),
                            ("Placement.Base.z", f"({expression(z)}) {'-' if inverted else '+'} ({expression(run)})")):
            set_value(wedge, prop, value)
        wedge.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90 if inverted else -90)
        return wedge

    def split(part, name, bottom, top, skin_z, thickness, inverted=False):
        lower = box(name + "LeftRegion", p("CaseX") + " - 20 mm", p("CaseY") + " - 20 mm",
                    bottom, p("SeamX") + " - " + p("CaseX") + " + 20 mm",
                    p("CaseWidth") + " + 40 mm", top - bottom)
        upper = box(name + "RightRegion", p("SeamX") + " + " + p("JointClearance"),
                    p("CaseY") + " - 20 mm",
                    bottom, p("CaseX") + " + " + p("CaseLength") + " - " + p("SeamX") + " + 20 mm",
                    p("CaseWidth") + " + 40 mm", top - bottom)
        lap = scarf(name + "Scarf", p("SeamX"), skin_z, thickness, inverted)
        # Two independently sliced mating slopes can each advance by one layer.
        relief = "2 * " + p("PrintLayerHeight")
        recess = scarf(name + "ScarfClearance", p("SeamX") + " + " + p("JointClearance"),
                       skin_z, thickness, inverted, relief)
        masks, tools = [lower, lap], [recess]
        for index in range(2):
            if inverted:
                # The lid lip is inside the base walls.
                y = (lip_y + " + " + p("LipThickness") + " / 2" if index == 0 else
                     lip_y + " + " + lip_w + " - " + p("LipThickness"))
                width = p("LipThickness") + " / 2"
                z = p("WallTop") + " + " + p("JointClearance")
                run = p("LipDepth") + " + " + p("JointClearance")
            else:
                y = (p("CaseY") + " + " + p("Wall") + " / 2" if index == 0 else
                     p("CaseY") + " + " + p("CaseWidth") + " - " + p("Wall"))
                width = p("Wall") + " / 2"
                z, run = floor_top + " - " + p("JointClearance"), p("LapWidth")
            masks.append(growing_lap(name + f"WallLap{index}", p("SeamX"), y, z, width, run, inverted))
            tools.append(growing_lap(
                name + f"WallRebate{index}", p("SeamX") + " + " + p("JointClearance"),
                y + " - " + p("JointClearance"), z,
                width + " + 2 * " + p("JointClearance"), run, inverted, relief))
            if not inverted:
                # Grow the wall overlap at 45 degrees before its vertical portion.
                ramp_top = f"({z}) + ({run})"
                height = p("WallTop") + f" - ({ramp_top})"
                masks.append(box(name + f"WallLapUpper{index}", p("SeamX") + " - 0.1 mm", y, ramp_top,
                                 run + " + 0.1 mm", width, height))
                tools.append(box(name + f"WallRebateUpper{index}", p("SeamX") + " - 0.1 mm",
                                 y + " - " + p("JointClearance"), ramp_top,
                                 run + " + " + p("JointClearance") + " + " + relief + " + 0.1 mm",
                                 width + " + 2 * " + p("JointClearance"), height))
        left = boolean("Common", name + "LeftOverlap", part, fuse(name + "LeftMask", masks))
        right = cut(name + "RightOverlap", boolean("Common", name + "RightCut", part, upper), tools)
        return left, right

    clamp_bosses = []

    def clamp_pair(left, right, name, ys, z, bottom, lid_component=False, reference=True):
        left_pieces, right_pieces, left_tools, right_tools = [left], [right], [], []
        for i, y in enumerate(ys):
            label = name + f"Clamp{i}"
            width = p("SeamBossWidth")
            for pieces, suffix, x, length in (
                # The extra land is a hard stop, preserving hole spacing when tightened.
                (left_pieces, "HeadBoss", p("SeamX") + " - " + p("SeamHeadGrip"),
                 p("SeamHeadGrip") + " + " + p("JointClearance")),
                (right_pieces, "InsertBoss", p("SeamX") + " + " + p("JointClearance"),
                 p("SeamReceiverLength")),
            ):
                boss = box(label + suffix, x, f"({expression(y)}) - {width} / 2", bottom,
                           length, width, p("SeamBossHeight") + " + 0.1 mm")
                pieces.append(boss)
                if reference:
                    clamp_bosses.append(boss)
            left_tools.append(cylinder(label + "Clearance", p("SeamX") + " - " + p("SeamHeadGrip") + " - 0.1 mm",
                                       y, z, p("M3Clearance") + " / 2",
                                       p("SeamHeadGrip") + " + " + p("JointClearance") + " + 0.2 mm",
                                       axis=(1, 0, 0)))
            insert_pocket(label, (p("SeamX") + " + " + p("JointClearance"), y, z), 3,
                          right_tools, axis=(1, 0, 0), reference=reference, lid_component=lid_component)
            if reference:
                cylinder(label + "ScrewEnvelope", p("SeamX") + " - " + p("SeamHeadGrip"), y, z,
                         1.5, p("SeamScrewLength"), axis=(1, 0, 0))
                cylinder(label + "HeadEnvelope", p("SeamX") + " - " + p("SeamHeadGrip"), y, z,
                         p("SeamHeadDiameter") + " / 2", p("ScrewHeadHeight"), axis=(-1, 0, 0))
                cylinder(label + "DriverAccess", p("SeamX") + " - " + p("SeamHeadGrip")
                         + " - " + p("ScrewHeadHeight"), y, z, p("SeamDriverDiameter") + " / 2",
                         p("SeamDriverLength"), axis=(-1, 0, 0))
        return (cut(name + "Left", fuse(name + "LeftWithBosses", left_pieces), left_tools),
                cut(name + "Right", fuse(name + "RightWithBosses", right_pieces), right_tools))

    clamp_ys = (p("SeamFrontY"), p("SeamRearY"))
    base_left, base_right = split(base, "Base", -30, 40, p("FloorZ"), p("FloorThickness"))
    base_left, base_right = clamp_pair(
        base_left, base_right, "Base", clamp_ys,
        floor_top + " + " + p("SeamBossHeight") + " / 2", floor_top + " - 0.1 mm")
    lid_left, lid_right = split(lid, "Lid", -30, 40, p("WallTop") + " + " + p("LidThickness"),
                                p("LidThickness"), inverted=True)
    lid_left, lid_right = clamp_pair(
        lid_left, lid_right, "Lid", clamp_ys,
        p("WallTop") + " - " + p("SeamBossHeight") + " / 2",
        p("WallTop") + " - " + p("SeamBossHeight"), lid_component=True)
    for obj, label, color in ((base_left, "01 Base left", CASE_GREY), (base_right, "02 Base right", CASE_GREY),
                              (lid_left, "03 Lid left (hidden to show interior)", CASE_LID_GREY),
                              (lid_right, "04 Lid right (hidden to show interior)", CASE_LID_GREY)):
        finish(obj, printed, label, color, lid_component=obj.Name.startswith("Lid"))

    panel = box("IoPanelBlank", p("CaseX") + " - " + p("IoPanelThickness"),
                p("IoY") + " - " + p("IoPanelMargin"), p("IoBottom") + " - 3 mm",
                p("IoPanelThickness"), p("IoLength") + " + 2 * " + p("IoPanelMargin"),
                p("WallTop") + " - " + p("IoBottom") + " + 3 mm")
    panel_bosses = [panel]
    for i, (y, z) in enumerate(panel_fasteners):
        panel_bosses.append(cylinder(f"IoPanelInsertBoss{i}",
                                     p("CaseX") + " - " + p("IoPanelBossDepth"), y, z,
                                     p("BoardBossRadius"),
                                     p("IoPanelBossDepth") + " - " + p("IoPanelThickness") + " + 0.1 mm",
                                     axis=(1, 0, 0)))
    panel = fuse("IoPanelWithInsertBosses", panel_bosses)
    panel_tools = []
    for i, y in enumerate((dc_y,)):
        panel_tools.append(cylinder(f"DcPanelMountClearance{i}",
                                     p("CaseX") + " - " + p("IoPanelThickness") + " - 0.1 mm",
                                     y, p("DcBodyZ") + " + 2 mm", p("M2Clearance") + " / 2",
                                     p("IoPanelThickness") + " + 0.2 mm", axis=(1, 0, 0)))
    for i, (prefix, _) in enumerate(MAIN_PORTS):
        padding = p("PortPanelClearance")
        panel_tools.append(box(f"EstimatedPortCut{i}", p("CaseX") + " - " + p("IoPanelThickness") + " - 1 mm",
                               p(prefix + "Y") + " - " + padding,
                               p(prefix + "BottomZ") + " - " + padding,
                               p("IoPanelThickness") + " + 2 mm",
                               p(prefix + "Width") + " + 2 * " + padding,
                               p(prefix + "Height") + " + 2 * " + padding))
    panel_tools.append(cylinder("EstimatedAudioCut", p("CaseX") + " - " + p("IoPanelThickness") + " - 1 mm",
                                128, p("MainAudioCentreZ"), "3 mm + " + p("PortPanelClearance"),
                                p("IoPanelThickness") + " + 2 mm", axis=(1, 0, 0)))
    panel_tools.append(cylinder("DcPanelJackOpening", p("CaseX") + " - " + p("IoPanelThickness") + " - 1 mm",
                                p("DcBodyY") + " + " + p("DcBodyWidth") + " / 2",
                                p("DcBodyZ") + " + " + p("DcBodyHeight") + " / 2",
                                4.6, p("IoPanelThickness") + " + 2 mm", axis=(1, 0, 0)))
    for i, (y, z) in enumerate(panel_fasteners):
        insert_pocket(f"IoPanelMount{i}", (p("CaseX") + " - " + p("IoPanelBossDepth"), y, z),
                      2, panel_tools, axis=(1, 0, 0))
    panel = finish(cut("IoPanel", panel, panel_tools), printed,
                   "05 Replaceable I-O panel - ESTIMATED openings", CASE_LID_GREY, True)
    dc_cradle = finish(cut("DcInternalCradle", fuse("DcInternalCradleBlank", dc_pieces), dc_holes),
                       printed, "15 INTERNAL charging cradle, panel screw + locating key; NOT RJ45", CASE_GREY, True)

    feet = []
    for i, (x, y) in enumerate(corners):
        foot_z = p("FloorZ") + " - " + p("FootHeight")
        blank = cylinder(f"FootBlank{i}", x, y, foot_z, p("FootRadius"), p("FootHeight"))
        tools = [
            cylinder(f"FootClearance{i}", x, y, foot_z + " - 0.1 mm",
                     p("M3Clearance") + " / 2", p("FootHeight") + " + 0.2 mm"),
            cylinder(f"FootCounterbore{i}", x, y, foot_z + " - 0.1 mm", 3.2,
                     p("FootHeadRecess") + " + 0.1 mm"),
        ]
        feet.append(finish(cut(f"DetachableFoot{i}", blank, tools), printed,
                           f"Foot {i+1} (print four identical)", CASE_GREY))
    strap = box("DcStrapBlank", p("DcBodyX"), dc_min_y, dc_top,
                12, dc_width, 2)
    strap_holes = [cylinder(f"DcStrapHole{i}", x, dc_y, dc_top + " - 0.1 mm",
                            p("M2Clearance") + " / 2", 2.2) for i, x in enumerate(dc_xs)]
    strap_holes.append(box("DcStrapCableRelief", p("DcBodyX") + " + 9 mm",
                            p("DcBodyY") + " - " + p("DcCableAllowance"), dc_top + " - 0.1 mm",
                            4, p("DcBodyWidth") + " + 2 * " + p("DcCableAllowance"), 2.2))
    strap = finish(cut("DcJackStrap", strap, strap_holes), printed,
                   "DC jack retaining strap - ESTIMATED", BLUE, True)

    # All following hardware envelopes are estimates, not modifications to the measured board.
    def estimated(obj, label, color=GREEN):
        return finish(obj, hardware, "ESTIMATED " + label, color, True)

    fan_front = p("RadiatorY") + " + " + p("RadiatorDepth") + " + " + p("FanOutletGap")
    cover_z = p("FanHeight") + " - " + p("FanCoverThickness")

    def fan_outline(name, z, height, inset=0, open_outlet=False, front_offset=0):
        radius = p("FanRadius") + f" - ({expression(inset)})"
        front = fan_front + f" - ({expression(front_offset)})" + (" - 0.1 mm" if open_outlet else "")
        rounded_back = cylinder(name + "Round", p("FanX"), p("FanY"), z, radius, height)
        rounded_back.Angle = 180
        return fuse(name, [
            rounded_back,
            box(name + "Throat", p("FanX") + " - (" + radius + ")", front, z,
                "2 * (" + radius + ")", p("FanY") + " - (" + front + ")", height),
        ])

    fan_outer = fan_outline("FanHousing", 0, cover_z)
    fan_cavity = fan_outline("FanScrollCavity", p("FanWallThickness"), p("FanHeight"),
                             p("FanWallThickness"), open_outlet=True)
    fan_shell = cut("FanScrollShell", fan_outer, [fan_cavity])
    fan_pieces = [fan_shell]
    fan_holes = []
    for i, (x, y) in enumerate(fan_tabs):
        fan_pieces.append(cylinder(f"FanTab{i}", x, y, 0, p("FanEarRadius"), 2))
        fan_holes.append(cylinder(f"FanTabHole{i}", x, y, -0.1, 1.1, 2.2))
    fan_pieces.append(box("FanLowerEarRoot", fan_tabs[1][0], fan_tabs[1][1] + " - 8 mm",
                          0, 8, 8, 2))
    ear_clearance = cylinder("FanUpperEarRecess", *fan_tabs[0], 2,
                              p("FanEarRadius") + " + 0.5 mm", p("FanHeight"))
    cable_x = p("FanX") + " + " + p("FanCableExitOffsetX")
    cable_y = p("FanY") + " + " + p("FanCableExitOffsetY")
    cable_exit = cylinder("FanCableExitHole", cable_x, cable_y + " - 2 mm", p("FanCableZ"),
                           p("FanCableRadius") + " + 0.2 mm", 6, axis=(0, 1, 0))
    fan = estimated(cut("BlowerFan", fuse("FanWithTabs", fan_pieces),
                        [*fan_holes, ear_clearance, cable_exit]),
                    "OEM blower: black scroll housing + two ears + lead exit", BLACK)
    cover_blank = fan_outline("FanCoverBlank", cover_z, p("FanCoverThickness"))
    fan_inlet = cylinder("FanInlet", p("FanX"), p("FanY"), cover_z + " - 0.1 mm",
                          p("FanInletRadius"), p("FanCoverThickness") + " + 0.2 mm")
    fan_cover = estimated(cut("FanCover", cover_blank, [fan_inlet, ear_clearance]),
                          "OEM blower: thin silver cover, open circular intake", SILVER)

    rotor_base = cylinder("FanRotorBase", p("FanX"), p("FanY"), p("FanWallThickness") + " + 0.3 mm",
                           p("FanInletRadius") + " + 2.5 mm", 0.7)
    blades = []
    for i in range(48):
        angle = i * 7.5
        x = p("FanX") + f" + 0.56 * {p('FanInletRadius')} * cos({angle} deg)"
        y = p("FanY") + f" + 0.56 * {p('FanInletRadius')} * sin({angle} deg)"
        outer = cylinder(f"FanBladeOuter{i}", x, y, p("FanWallThickness") + " + 0.9 mm",
                          "0.52 * " + p("FanInletRadius"),
                          p("FanHeight") + " - " + p("FanWallThickness") + " - 2.7 mm")
        inner = cylinder(f"FanBladeInner{i}", x, y, p("FanWallThickness") + " + 0.8 mm",
                          "0.52 * " + p("FanInletRadius") + " - 0.45 mm", p("FanHeight"))
        outer.Angle = 100
        for obj in (outer, inner):
            obj.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), angle)
        blades.append(cut(f"FanBlade{i}", outer, [inner]))
    impeller = estimated(fuse("FanImpeller", [rotor_base, *blades]),
                         "OEM blower: curved impeller blades (48 representative, NOT measured)", CHARCOAL)
    hub_blank = cylinder("FanHubBlank", p("FanX"), p("FanY"),
                          p("FanWallThickness") + " + 1 mm",
                          "0.60 * " + p("FanInletRadius"),
                          p("FanHeight") + " - " + p("FanWallThickness") + " - 2.4 mm")
    hub_dimples = [
        cylinder(f"FanHubDimple{i}", p("FanX") + f" + {7 * math.cos(i*2*math.pi/3)} mm",
                 p("FanY") + f" + {7 * math.sin(i*2*math.pi/3)} mm",
                 p("FanHeight") + " - 1.7 mm", 0.6, 0.4) for i in range(3)
    ]
    hub = estimated(cut("FanHub", hub_blank, hub_dimples), "OEM blower: black motor hub", BLACK)
    fan_objects = [fan, fan_cover, impeller, hub]
    for obj in fan_objects:
        obj.addProperty("App::PropertyString", "PhotoSources", "Documentation")
        obj.PhotoSources = "IMGS_OG/measurments.jpg; IMGS_OG/open.jpg; IMGS_Meas/open.jpg"
        obj.addProperty("App::PropertyString", "GeometryNote", "Documentation")
        obj.GeometryNote = ("OEM hardware reference, NOT printable. Photo-informed silhouette/materials; "
                            "dimensions, two ear centres, thicknesses and rotor geometry are PROVISIONAL. "
                            "Preserve the real fan, cooler preload and OEM radiator seal.")

    def fan_lead_path(name, radius, start_y):
        bend = p("FanCableBendRadius")
        turn_y = p("FanY") + " + " + p("FanCableTurnOffsetY")
        first_x = cable_x + " - " + bend
        last_x = p("FanCableEndX") + " + " + bend
        points = ((cable_x, start_y), (cable_x, turn_y),
                  (first_x, turn_y + " + " + bend), (last_x, turn_y + " + " + bend),
                  (p("FanCableEndX"), turn_y), (p("FanCableEndX"), p("FanCableEndY")))
        runs = []
        for i, suffix in enumerate(("ExitRun", "SlackRun", "PlugRun")):
            line = make("Part::Line", name + suffix)
            for end, (x, y) in enumerate(points[2 * i:2 * i + 2], 1):
                for prop, value in ((f"X{end}", x), (f"Y{end}", y), (f"Z{end}", p("FanCableZ"))):
                    set_value(line, prop, value)
            runs.append(line)
        bends = []
        for i, x in enumerate((first_x, last_x)):
            arc = make("Part::Circle", name + f"Bend{i}")
            for prop, value in (("Radius", bend),
                                ("Placement.Base.x", x), ("Placement.Base.y", turn_y),
                                ("Placement.Base.z", p("FanCableZ"))):
                set_value(arc, prop, value)
            arc.Angle1, arc.Angle2 = i * 90, (i + 1) * 90
            bends.append(arc)
        path = make("Part::Compound", name + "Path")
        path.Links = [runs[0], bends[0], runs[1], bends[1], runs[2]]
        profile = make("Part::Circle", name + "Profile")
        for prop, value in (("Radius", radius), ("Placement.Base.x", cable_x),
                            ("Placement.Base.y", start_y), ("Placement.Base.z", p("FanCableZ"))):
            set_value(profile, prop, value)
        profile.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), App.Vector(0, 1, 0))
        sweep = make("Part::Sweep", name)
        sweep.Sections = [profile]
        sweep.Spine = (path, [f"Edge{i}" for i in range(1, 6)])
        sweep.Solid = True
        sweep.Frenet = False
        return sweep

    cable = estimated(fan_lead_path("FanCable", p("FanCableRadius"), cable_y),
                      "OEM fan lead: provisional bundled route with slack (NOT printable)", BLACK)
    plug = estimated(box("FanCablePlug", p("FanCableEndX") + " - 2 mm",
                          p("FanCableEndY") + " - 4 mm", p("FanCableZ") + " - 1 mm", 4, 4, 2),
                     "OEM fan lead plug (connector type/pinout unverified)", IVORY)
    header = estimated(box("FanBoardHeader", p("FanCableEndX") + " - 3 mm",
                            p("FanCableEndY") + " - 8 mm", 0, 6, 4,
                            p("FanCableZ") + " + 1 mm"),
                       "fan motherboard header keep-out (position unmeasured)", IVORY)
    cable_keepout = finish(
        fan_lead_path("FanCableKeepout", p("FanCableRadius") + " + " + p("FanCableClearance"),
                      cable_y + " + 4 mm"),
        routing, "CLEARANCE ONLY: fan lead free run, excludes first 4 mm at casing exit", AMBER, True)
    cable_keepout.Visibility = False
    routing.Visibility = False
    for obj in (cable, plug, header, cable_keepout):
        obj.addProperty("App::PropertyString", "RouteNote", "Documentation")
        obj.RouteNote = ("PROVISIONAL route/header, not measured cable length or electrical pinout. "
                         "Retain OEM lead; verify slack, connector access and clearance from impeller, "
                         "hot pipe and lid. No printed restraint or electrical modification specified.")
    radiator_pieces = [box("FinBase", p("RadiatorX"), p("RadiatorY"), p("RadiatorZ"),
                           p("RadiatorLength"), p("RadiatorDepth"), 1)]
    for i in range(38):
        radiator_pieces.append(box(f"RadiatorFin{i}", p("RadiatorX") + f" + {i*2} mm",
                                   p("RadiatorY"), p("RadiatorZ") + " + 0.9 mm",
                                   0.6, p("RadiatorDepth"), p("RadiatorHeight") + " - 0.9 mm"))
    radiator = estimated(fuse("Radiator", radiator_pieces), "radiator fins", SILVER)
    ram = estimated(box("RamEnvelope", p("RamX"), p("RamY"), 1, 70, 28, 5),
                    "SO-DIMM clearance beside SSD, photo-informed position")
    wifi_blank = box("WifiBoardBlank", p("WifiX"), p("WifiCardY"), p("WifiSeatZ"),
                     p("WifiWidth"), p("WifiLength"), p("WifiThickness"))
    wifi = estimated(cut("WifiEnvelope", wifi_blank, [
        cylinder("WifiMountHole", wifi_mount_x, wifi_mount_y, p("WifiSeatZ") + " - 0.1 mm",
                 1.1, p("WifiThickness") + " + 0.2 mm")
    ]), "Wi-Fi card TOWARD HEAT PIPE, photo-registered estimate with open tail notch")
    wifi_socket = estimated(cut("WifiSocket", box(
        "WifiSocketBlank", p("WifiX"), p("WifiY"), 0,
        p("WifiWidth"), 4, p("WifiSeatZ") + " + " + p("WifiThickness") + " + 1 mm"), [
            box("WifiSocketCardSlot", p("WifiX") + " - " + p("PortPcbClearance"),
                p("WifiY") + " - " + p("PortPcbClearance"),
                p("WifiSeatZ") + " - " + p("PortPcbClearance"),
                p("WifiWidth") + " + 2 * " + p("PortPcbClearance"),
                p("WifiInsertionDepth") + " + 2 * " + p("PortPcbClearance"),
                p("WifiThickness") + " + 2 * " + p("PortPcbClearance"))
        ]), "Wi-Fi OEM motherboard socket, photo-informed, NOT an SSD socket", BLACK)
    wifi_socket.addProperty("App::PropertyLink", "MountedOn", "Documentation")
    wifi_socket.MountedOn = board

    ssd_blank = box("SsdBlank", p("SsdX"), p("SsdY"), p("SsdSeatZ"),
                    p("SsdWidth"), p("SsdLength"), p("SsdThickness"))
    ssd = estimated(cut("SsdEnvelope", ssd_blank, [
        cylinder("SsdMountHole", p("SsdX") + " + " + p("SsdWidth") + " / 2",
                 p("SsdY") + " + " + p("SsdLength") + " - " + p("SsdMountEndInset"),
                 p("SsdSeatZ") + " - 0.1 mm", 1.1,
                 p("SsdThickness") + " + 0.2 mm")
    ]), "M.2 SSD: select 30/42/60/80 mm in SsdLength; 42 mm photo-informed default")
    def purchased_card_standoff(prefix, x, y, seat, anchor):
        blank = make("Part::Prism", prefix + "StandoffHex")
        blank.Polygon = 6
        for prop, value in (("Circumradius", 4 / math.sqrt(3)), ("Height", p("SsdStandoffHeight")),
                            ("Placement.Base.x", x), ("Placement.Base.y", y),
                            ("Placement.Base.z", anchor)):
            set_value(blank, prop, value)
        body = cut(prefix + "StandoffBody", blank, [
            cylinder(prefix + "StandoffFemaleThread", x, y,
                     seat + " - " + p("SsdStandoffThreadDepth"), 1.1,
                     p("SsdStandoffThreadDepth") + " + 0.1 mm")])
        obj = finish(fuse(prefix + "Standoff", [
            body, cylinder(prefix + "StandoffMaleStud", x, y,
                           anchor + " - " + p("SsdStandoffStudLength"), 1,
                           p("SsdStandoffStudLength") + " + 0.1 mm")]),
            hardware, "PURCHASED M2 " + prefix + " standoff; actual stock PROVISIONAL", BRASS, True)
        obj.addProperty("App::PropertyString", "MountingNote", "Documentation")
        obj.MountingNote = (
            "Match actual 6 mm body, 3 mm male stud and >=4 mm female depth; threads are schematic. "
            "Case-floor anchor carries the load. Do not drill the PCB; check actual OEM underside structures.")
        return obj

    ssd_standoff = purchased_card_standoff(
        "Ssd", p("SsdX") + " + " + p("SsdWidth") + " / 2",
        p("SsdY") + " + " + p("SsdLength") + " - " + p("SsdMountEndInset"),
        p("SsdSeatZ"), p("SsdAnchorZ"))
    ssd_standoff.MountingNote += " Install only one movable M2 standoff: 2230/2242/2260/2280; no unused tall posts."
    wifi_post = purchased_card_standoff("Wifi", wifi_mount_x, wifi_mount_y, p("WifiSeatZ"), p("WifiAnchorZ"))
    wifi_post.MountingNote += (
        " PROVISIONAL replacement support, not an asserted OEM standoff. Retain the original socket. "
        "Card points toward the heat pipe. Verify tail notch, antenna leads, insertion angle and stock before installation.")
    underbody = box("SsdUnderbodyKeepout", p("SsdX") + " + " + p("SsdRailEdgeSeat") + " + 0.25 mm",
                    p("SsdY") + " + 6 mm", p("SsdSeatZ") + " - " + p("SsdUnderComponentDepth"),
                    p("SsdWidth") + " - 2 * (" + p("SsdRailEdgeSeat") + " + 0.25 mm)",
                    p("SsdLength") + " - 9.5 mm", p("SsdUnderComponentDepth"))
    underbody.Label = "CLEARANCE ONLY: provisional SSD underside components, excludes bare edges/tail"
    ssd_socket = estimated(cut("SsdSocket", box(
        "SsdSocketBlank", p("SsdX") + " - 1 mm",
        p("SsdSocketMouthY") + " - " + p("SsdSocketDepth"), 0,
        p("SsdWidth") + " + 2 mm", p("SsdSocketDepth"),
        p("SsdSeatZ") + " + " + p("SsdThickness") + " + 1 mm"), [
            box("SsdSocketCardSlot", p("SsdX") + " - " + p("PortPcbClearance"),
                p("SsdY") + " - " + p("PortPcbClearance"),
                p("SsdSeatZ") + " - " + p("PortPcbClearance"),
                p("SsdWidth") + " + 2 * " + p("PortPcbClearance"),
                p("SsdInsertionDepth") + " + 2 * " + p("PortPcbClearance"),
                p("SsdThickness") + " + 2 * " + p("PortPcbClearance"))
        ]), "MOTHERBOARD-MOUNTED M.2 socket, mouth INBOARD beside RAM, photo-informed", BLACK)
    ssd_socket.addProperty("App::PropertyLink", "MountedOn", "Documentation")
    ssd_socket.MountedOn = board
    ssd_socket.addProperty("App::PropertyString", "InterfaceNote", "Documentation")
    ssd_socket.InterfaceNote = ("Photo-informed OEM motherboard socket, not a relocated connector. "
                                "Mouth inset, card size, insertion and seat height are editable estimates; "
                                "retain original socket. Long silver carrier is not an 80 mm card.")
    daughters = []
    for name, prefix, offsets in (("UsbDaughterboard", "UsbBoard", (5, 56)),
                                  ("AudioDaughterboard", "AudioBoard", (4, 31))):
        blank = box(name + "Blank", p(prefix + "X"), p(prefix + "Y"), 0,
                    p(prefix + "Width"), p(prefix + "Length"), 1.6)
        tools = [cylinder(name + f"MountHole{i}", p(prefix + "X") + " + 4 mm",
                          p(prefix + "Y") + f" + {offset} mm", -0.1, 1.1, 2)
                 for i, offset in enumerate(offsets)]
        daughters.append(estimated(cut(name, blank, tools), name + " (relocated; check ribbon reach)"))
    daughter_usb = estimated(box("DaughterUsbSocket", 276, p("UsbBoardY") + " + 38 mm", 1.6,
                                 12, 16, 7), "daughterboard USB socket", SILVER)
    daughter_audio = estimated(cylinder("DaughterAudioJack", 278, p("AudioBoardY") + " + 18 mm", 4,
                                        3.2, 10, axis=(1, 0, 0)), "daughterboard audio jack", BLACK)
    ports, port_access = [], []
    pcb_bottom = "0 mm - Pad.Length"
    access_x = p("CaseX") + " - " + p("IoPanelThickness") + " - 12 mm"
    access_depth = "-3 mm - (" + access_x + ")"

    def port_pcb_slot(name, y, width, depth):
        return box(name, "0 mm - " + p("PortPcbClearance"), y + " - 1 mm",
                   pcb_bottom + " - " + p("PortPcbClearance"), depth + " + 1 mm",
                   width + " + 2 mm", "Pad.Length + 2 * " + p("PortPcbClearance"))

    for i, (prefix, label) in enumerate(MAIN_PORTS):
        y, width, bottom, height, depth = (p(prefix + suffix)
                                           for suffix in ("Y", "Width", "BottomZ", "Height", "Depth"))
        blank = box(f"MainPort{i}Envelope", -3, y, bottom, depth, width, height)
        slot = port_pcb_slot(f"MainPort{i}PcbSlot", y, width, depth)
        recess = box(f"MainPort{i}FaceRecess", -3.1, y + " + 0.8 mm", bottom + " + 0.6 mm",
                     2, width + " - 1.6 mm", height + " - 1.2 mm")
        ports.append(estimated(cut(f"MainPort{i}", blank, [slot, recess]),
                               label + " MID-MOUNT socket, above AND below PCB", SILVER))
        port_access.append(box(
            f"MainPort{i}Access", access_x,
            y + " - " + p("PortPanelClearance"), bottom + " - " + p("PortPanelClearance"),
            access_depth,
            width + " + 2 * " + p("PortPanelClearance"),
            height + " + 2 * " + p("PortPanelClearance")))
    audio_blank = cylinder("MainAudioEnvelope", -3, 128, p("MainAudioCentreZ"), 3, 12, axis=(1, 0, 0))
    audio_slot = port_pcb_slot("MainAudioPcbSlot", "125 mm", "6 mm", "12 mm")
    audio_recess = cylinder("MainAudioFaceRecess", -3.1, 128, p("MainAudioCentreZ"), 1.8, 2, axis=(1, 0, 0))
    ports.append(estimated(cut("MainAudioJack", audio_blank, [audio_slot, audio_recess]),
                           "main audio jack, straddles PCB", BLACK))
    port_access.append(cylinder("MainAudioAccess", access_x,
                                128, p("MainAudioCentreZ"), "3 mm + " + p("PortPanelClearance"),
                                access_depth, axis=(1, 0, 0)))
    for obj in ports:
        obj.addProperty("App::PropertyString", "MountingNote", "Documentation")
        obj.MountingNote = ("MID-MOUNT reference: body extends above and below measured PCB Z=-1..0. "
                            "PCB passage is relieved in the estimated connector, never cut into the measured board. "
                            "Vertical offsets, face recess and internal construction are PROVISIONAL.")
    ports[0].addProperty("App::PropertyString", "RepairStatus", "Documentation")
    ports[0].RepairStatus = ("DAMAGED OEM RJ45: housing/latch missing per user. This solid is ONLY a clearance "
                            "envelope, NOT the surviving contacts or a working repair. Need front/side close-ups "
                            "and contact-carrier dimensions before a functional latch/guide can be designed.")
    dc_jack = estimated(fuse("DcJack", [
        box("DcJackBody", p("DcBodyX"), p("DcBodyY"), p("DcBodyZ"),
            p("DcBodyLength"), p("DcBodyWidth"), p("DcBodyHeight")),
        cylinder("DcJackBarrel", p("CaseX") + " - " + p("IoPanelThickness"),
                 p("DcBodyY") + " + " + p("DcBodyWidth") + " / 2",
                 p("DcBodyZ") + " + " + p("DcBodyHeight") + " / 2", 4,
                 p("DcBodyX") + " + 1 mm - " + p("CaseX") + " + " + p("IoPanelThickness"), axis=(1, 0, 0)),
    ]), "wired DC jack beside Ethernet, internal panel cradle; original lead reach UNVERIFIED", BLACK)
    card_screws = []
    for prefix, x, y, seat, length in (
            ("Ssd", p("SsdX") + " + " + p("SsdWidth") + " / 2",
             p("SsdY") + " + " + p("SsdLength") + " - " + p("SsdMountEndInset"),
             p("SsdSeatZ") + " + " + p("SsdThickness"), p("TabScrewLength")),
            ("Wifi", wifi_mount_x, wifi_mount_y, p("WifiSeatZ") + " + " + p("WifiThickness"),
             p("WifiScrewLength"))):
        card_screws.append(estimated(fuse(prefix + "RetainingScrew", [
            cylinder(prefix + "ScrewShank", x, y, seat + " - " + length, 1, length),
            cylinder(prefix + "ScrewHead", x, y, seat, 2.2, 1.5),
        ]), "METAL M2 " + prefix + " retaining screw, stock/engagement PROVISIONAL", SILVER))
    hardware_objects = [board, pipe, *fan_objects, cable, plug, header, radiator, ram, wifi, wifi_socket, wifi_post, ssd, ssd_socket, ssd_standoff,
                        *daughters, daughter_usb, daughter_audio, *ports, dc_jack, *card_screws]

    coupon_pieces = [box("BossCouponBlank", 0, 0, 0, 66, 36, 3)]
    coupon_tools = [cylinder("CouponOrientationNotch", 0, 0, -0.1, 3, 3.2)]
    for size, y, radius in ((2, 9, p("BoardBossRadius")), (3, 27, p("LidBossRadius"))):
        for i, offset in enumerate((-0.2, -0.1, 0, 0.1, 0.2)):
            x = 9 + i * 12
            name = f"CouponM{size}Sample{i}"
            coupon_pieces.append(cylinder(name + "Boss", x, y, 2.9, radius, 7.1))
            insert_pocket(name, (x, y, 10), size, coupon_tools,
                          bore=p(f"InsertM{size}BoreDiameter") + f" + {offset} mm", reference=False)
    coupon = cut("FastenerCoupon", fuse("FastenerCouponSolid", coupon_pieces), coupon_tools)
    finish(coupon, coupons, "ABS heat-set fit coupon: M2 front, M3 rear; -0.2 to +0.2 mm", BLUE)
    coupon.Visibility = False
    seam_sample = fuse("SeamCouponBlank", [
        box("SeamCouponFloor", p("SeamX") + " - 14 mm", p("CaseY"), p("FloorZ"),
            30, 24, p("FloorThickness")),
        box("SeamCouponWall", p("SeamX") + " - 14 mm", p("CaseY"), floor_top + " - 0.1 mm",
            30, p("Wall"), 16.1),
    ])
    sample_left, sample_right = split(seam_sample, "Sample", -30, 40, p("FloorZ"), p("FloorThickness"))
    sample_left, sample_right = clamp_pair(
        sample_left, sample_right, "Sample", (p("SeamFrontY"),),
        floor_top + " + " + p("SeamBossHeight") + " / 2", floor_top + " - 0.1 mm", reference=False)
    for obj, label in ((sample_left, "SEAM COUPON left: head side"),
                       (sample_right, "SEAM COUPON right: insert side")):
        finish(obj, coupons, label, BLUE)
        obj.MaterialNote = "Black ABS seam/fastener fit coupon; print before the full halves"
        obj.Visibility = False
    lid_sample_depth = f"max({p('SeamBossHeight')}, {p('LipDepth')})"
    lid_crop = box("LidCouponRegion", p("SeamX") + " - 14 mm", p("CaseY"),
                   p("WallTop") + " - " + lid_sample_depth, 30, 24,
                   lid_sample_depth + " + " + p("LidThickness"))
    lid_samples = []
    for side, part in (("Left", lid_left), ("Right", lid_right)):
        obj = boolean("Common", "LidSample" + side, part, lid_crop)
        finish(obj, coupons, f"LID SEAM COUPON {side.lower()}: print exterior face down",
               BLUE, lid_component=True)
        obj.MaterialNote = "Black ABS lid-lip/clamp fit coupon; print exterior face down before full halves"
        obj.Visibility = False
        lid_samples.append(obj)
    extra_fit_samples = []
    for name, region, label in (
            ("DcPodFitCoupon",
             box("DcPodCouponRegion", p("CaseX") + " - " + p("IoPanelBossDepth"),
                 dc_min_y, p("FloorZ"),
                 p("DcBodyX") + " + " + p("DcBodyLength") + " + 2 mm - (" + p("CaseX") + " - " + p("IoPanelBossDepth") + ")",
                 dc_width,
                 p("WallTop") + " - " + p("FloorZ")),
             "DC PANEL gauge: use FRAME coupon 16, cradle 15 and strap 10 for full mounting test"),
            ("SsdGuideFitCoupon",
             box("SsdGuideCouponRegion", p("SsdX") + " - " + p("CardGuideClearance") + " - " + p("CardGuideWall"),
                 p("SsdY") + " + 12 mm", p("FloorZ"),
                 p("SsdWidth") + " + 2 * (" + p("CardGuideClearance") + " + " + p("CardGuideWall") + ")",
                 12, p("SsdSeatZ") + " + " + p("CardGuideHeight") + " - " + p("FloorZ")),
             "SSD edge-guide FIT COUPON: exact 12 mm crop, verify bare edge clearance")):
        parent = panel if name == "DcPodFitCoupon" else base_left
        sample = finish(boolean("Common", name, parent, region), coupons, label, BLUE)
        sample.MaterialNote = "Black ABS local fit test; use measured unpowered hardware or a nonconductive dummy"
        sample.Visibility = False
        extra_fit_samples.append(sample)
    dc_frame_sample = finish(boolean("Common", "DcFrameFitCoupon", base_left, doc.DcPodCouponRegion),
                             coupons, "16 DC FRAME fit coupon: actual wall, mount hole and locating-key recess", BLUE)
    dc_frame_sample.MaterialNote = "Black ABS; pair with panel coupon 13, cradle 15 and strap 10, never omit the 3 mm wall"
    dc_frame_sample.Visibility = False
    ssd_retention_region = box(
        "SsdRetentionCouponRegion",
        p("SsdX") + " - " + p("CardGuideClearance") + " - " + p("CardGuideWall"),
        p("SsdY") + " - 2 mm", p("FloorZ"),
        p("SsdWidth") + " + 2 * (" + p("CardGuideClearance") + " + " + p("CardGuideWall") + ")",
        p("SsdBayLength") + " + 2 mm + max(2 mm, " + p("BoardBossRadius")
        + " + 0.5 mm - " + p("SsdMountEndInset") + ")",
        p("SsdSeatZ") + " + " + p("CardGuideHeight") + " - " + p("FloorZ"))
    ssd_retention_sample = finish(
        boolean("Common", "SsdRetentionFitCoupon", base_left, ssd_retention_region),
        coupons, "19 SSD MULTI-LENGTH fixture: exact rails and four recessed anchors, NO socket", BLUE)
    ssd_retention_sample.MaterialNote = "Black ABS full-length support/fastener test; detached nonconductive card dummy only"
    ssd_retention_sample.addProperty("App::PropertyLink", "InstalledParent", "Documentation")
    ssd_retention_sample.InstalledParent = base_left
    ssd_retention_sample.addProperty("App::PropertyString", "TestScope", "Documentation")
    ssd_retention_sample.TestScope = (
        "Exact case crop, not an installed part. Four measured M2 inserts, ONE movable purchased standoff "
        "and a compatible retaining screw. "
        "Loose nonconductive card dummy only; no socket, electrical mating or insertion-angle validation. "
        "Do not attach this duplicate fixture to the motherboard or stack it inside the case.")
    ssd_retention_sample.Visibility = False
    wifi_retention_region = box("WifiRetentionCouponRegion",
                                wifi_mount_x + " - 8 mm", wifi_mount_y + " - 8 mm",
                                p("FloorZ"), 16, 16, p("WifiAnchorZ") + " - " + p("FloorZ"))
    wifi_retention_sample = finish(
        boolean("Common", "WifiRetentionFitCoupon", base_right, wifi_retention_region),
        coupons, "21 Wi-Fi tail FASTENER coupon: exact floor anchor, NO socket", BLUE)
    wifi_retention_sample.addProperty("App::PropertyLink", "InstalledParent", "Documentation")
    wifi_retention_sample.InstalledParent = base_right
    wifi_retention_sample.addProperty("App::PropertyString", "TestScope", "Documentation")
    wifi_retention_sample.TestScope = (
        "DETACHED tail fastener coupon only: one measured M2 insert, purchased 6 mm riser and M2x4 screw. "
        "Use a loose 1 mm nonconductive notched dummy. No motherboard, socket registration or insertion-angle test. "
        "Do not stack the duplicate coupon inside the case or insert it beneath real hardware.")
    wifi_retention_sample.Visibility = False
    corner_region = box("CornerSupportCouponRegion", p("CornerNotchX") + " - 4 mm",
                        p("CornerNotchY") + " - 5 mm", p("FloorZ"),
                        8, 10, p("BoardSupportZ") + " - " + p("FloorZ"))
    corner_sample = finish(boolean("Common", "CornerSupportFitCoupon", base_left, corner_region),
                           coupons, "22 SSD-side CORNER support coupon: detached dummy only", BLUE)
    corner_sample.addProperty("App::PropertyLink", "InstalledParent", "Documentation")
    corner_sample.InstalledParent = base_left
    corner_sample.addProperty("App::PropertyString", "TestScope", "Documentation")
    corner_sample.TestScope = (
        "Exact 8 x 10 mm crop of the left-base support. DETACHED, unpowered 1 mm nonconductive edge-notch dummy "
        "only; notch radius 1.6 mm at its edge. Measure insert, insulating washer and M2 screw before assembly. "
        "Not an installed part, socket test or full motherboard fit approval. Do not stack under real hardware.")
    corner_sample.Visibility = False
    component_skeletons = []
    component_rail = p("ComponentSkeletonRailWidth")
    component_gap = p("ComponentSkeletonClearance")
    component_height = p("ComponentSkeletonThickness")
    component_offset = component_gap + " + " + component_rail

    def component_skeleton(name, label, frame, seats, crossbars, centres, seat_reliefs=()):
        bed_seats = []
        for i, seat in enumerate(seats):
            x, y = seat.Name + ".Placement.Base.x", seat.Name + ".Placement.Base.y"
            if seat.TypeId == "Part::Cylinder":
                foot = cylinder(f"{name}BedSeat{i}", x, y, p("FloorZ"),
                                seat.Name + ".Radius", p("FloorThickness"))
            else:
                foot = box(f"{name}BedSeat{i}", x, y, p("FloorZ"),
                           seat.Name + ".Length", seat.Name + ".Width", p("FloorThickness"))
            bed_seats.append(foot)
        holes = [cylinder(f"{name}Clearance{i}", x, y, p("FloorZ") + " - 0.1 mm",
                          p("M2Clearance") + " / 2", "1 mm - " + p("FloorZ"))
                 for i, (x, y) in enumerate(centres)]
        fixture = finish(cut(name, fuse(name + "Blank", [frame, *seats, *bed_seats, *crossbars]),
                             [*holes, *seat_reliefs]),
                         coupons, label, GREEN)
        fixture.ModelStatus = "PROVISIONAL estimated component pattern; detached unpowered dummy test only"
        fixture.addProperty("App::PropertyString", "TestScope", "Documentation")
        fixture.TestScope = (
            "DETACHED open skeleton, floor down. Shared case seats and mounting centres, "
            "through clearance bores instead of inserts or forced locating pins. "
            "Nonconductive dummy preparation only until real holes and component-free underside land "
            "are measured. No fan operation, populated clamp approval or stacking inside the case.")
        fixture.Visibility = False
        component_skeletons.append(fixture)
        return fixture

    fan_frame = cut("FanSkeletonPerimeter",
                    fan_outline("FanSkeletonOuter", p("FloorZ"), component_height,
                                "-(" + component_offset + ")", front_offset=component_offset),
                    [fan_outline("FanSkeletonInner", p("FloorZ") + " - 0.1 mm",
                                 component_height + " + 0.2 mm",
                                 "-(" + component_gap + ")", front_offset=component_gap)])
    fan_seats = [doc.EstimatedFanMount0, doc.EstimatedFanMount1, fan_rest]
    fan_crossbars = [
        box(f"FanSkeletonCrossbar{i}", p("FanX") + " - " + p("FanRadius") + " - (" + component_offset + ")",
            y + " - " + component_rail + " / 2", p("FloorZ"),
            "2 * (" + p("FanRadius") + " + " + component_offset + ")", component_rail, component_height)
        for i, y in enumerate([fan_tabs[0][1], fan_tabs[1][1], fan_rest_y])
    ]
    component_skeleton("FanAlignmentSkeleton", "23 FAN alignment skeleton: two ears and stationary casing rest",
                       fan_frame, fan_seats, fan_crossbars, fan_tabs)
    for number, prefix, width, length, inset in ((24, "Usb", 19, 61, 5), (25, "Audio", 17, 35, 4)):
        x, y = p(prefix + "BoardX"), p(prefix + "BoardY")
        frame = cut(prefix + "SkeletonPerimeter",
                    box(prefix + "SkeletonOuter", x + " - (" + component_offset + ")",
                        y + " - (" + component_offset + ")", p("FloorZ"),
                        f"{width} mm + 2 * ({component_offset})",
                        f"{length} mm + 2 * ({component_offset})", component_height),
                    [box(prefix + "SkeletonInner", x + " - " + component_gap, y + " - " + component_gap,
                         p("FloorZ") + " - 0.1 mm", f"{width} mm + 2 * {component_gap}",
                         f"{length} mm + 2 * {component_gap}", component_height + " + 0.2 mm")])
        centres = [(x + " + 4 mm", y + f" + {dy} mm") for dy in (inset, length - inset)]
        crossbars = [
            box(f"{prefix}SkeletonCrossbar{i}", x + " - (" + component_offset + ")",
                cy + " - " + component_rail + " / 2", p("FloorZ"),
                f"{width} mm + 2 * ({component_offset})", component_rail, component_height)
            for i, (_, cy) in enumerate(centres)
        ]
        component_skeleton(prefix + "AlignmentSkeleton", f"{number} {prefix.upper()} daughterboard alignment skeleton",
                           frame, [doc.getObject(f"Estimated{prefix}Mount{i}") for i in range(2)]
                           + [daughter_seats[prefix]], crossbars, centres,
                           [doc.DaughterUsbWindow] if prefix == "Usb" else [])
    for seat in (fan_rest, *daughter_seats.values()):
        seat.addProperty("App::PropertyString", "BearingNote", "Documentation")
        seat.BearingNote = (
            "PROVISIONAL screwless underside seat. Verify stationary, component-free land and flat seating "
            "before OEM cold fit; never set cooler preload or force electronics onto this support.")
    ssd_driver = cylinder(
        "SsdDriverAccess",
        p("SsdX") + " + " + p("SsdWidth") + " / 2",
        p("SsdY") + " + " + p("SsdLength") + " - " + p("SsdMountEndInset"),
        p("SsdSeatZ") + " + " + p("SsdThickness") + " + 1.5 mm",
        p("SsdDriverDiameter") + " / 2", p("SsdDriverLength"))
    ssd_driver.Label = "CLEARANCE ONLY: SSD driver with lid removed; match real tool, NOT printable"
    set_appearance(ssd_driver, IVORY)

    bench_width = f"({p('Rj45BenchPlugWidth')} + 2 * {p('Rj45BenchSideGap')} + 4 mm)"
    bench_height = f"({p('Rj45BenchSeatZ')} + {p('Rj45BenchPlugHeight')} + {p('Rj45BenchRoofGap')})"
    bench_length = p("Rj45BenchPlugDepth") + " + 2 mm"
    bench_latch_y = f"45 mm + {bench_width} / 2 - {p('Rj45BenchLatchWidth')} / 2"
    bench_blank = box("Rj45BenchBlank", -40, "45 mm - " + p("Rj45BenchFlange"), 0,
                      bench_length, bench_width + " + 2 * " + p("Rj45BenchFlange"), bench_height)
    bench_tools = [
        box("Rj45BenchBodyChannel", -40.1, 47, p("Rj45BenchSeatZ"),
            p("Rj45BenchPlugDepth") + " + 0.1 mm", bench_width + " - 4 mm",
            bench_height + " - " + p("Rj45BenchSeatZ") + " + 0.1 mm"),
        box("Rj45BenchLatchChannel", -40.1, bench_latch_y, p("Rj45BenchLatchFloor"),
            p("Rj45BenchPlugDepth") + " + 0.1 mm", p("Rj45BenchLatchWidth"),
            p("Rj45BenchSeatZ") + " - " + p("Rj45BenchLatchFloor") + " + 0.1 mm"),
        box("Rj45BenchReleaseOpening", -40.1, bench_latch_y, -0.1,
            p("Rj45BenchCatchX") + " + 0.1 mm", p("Rj45BenchLatchWidth"),
            p("Rj45BenchSeatZ") + " + 0.2 mm"),
    ]
    for i, y in enumerate(("47 mm", f"45 mm + {bench_width} - 2 mm + {p('Rj45BenchEntryFlare')}")):
        lead = make("Part::Wedge", f"Rj45BenchEntryFlare{i}")
        tip = "0 mm" if i == 0 else p("Rj45BenchEntryFlare")
        for prop, value in (("Xmin", 0), ("Xmax", p("Rj45BenchEntryFlare")),
                            ("X2min", tip), ("X2max", tip), ("Ymin", 0),
                            ("Ymax", p("Rj45BenchEntryLength") + " + 0.05 mm"),
                            ("Zmin", 0), ("Zmax", bench_height + " - " + p("Rj45BenchSeatZ") + " + 0.1 mm"),
                            ("Z2min", 0), ("Z2max", bench_height + " - " + p("Rj45BenchSeatZ") + " + 0.1 mm"),
                            ("Placement.Base.x", -40.05), ("Placement.Base.y", y),
                            ("Placement.Base.z", p("Rj45BenchSeatZ"))):
            set_value(lead, prop, value)
        lead.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), -90)
        bench_tools.append(lead)
    catch_x = "-40 mm + " + p("Rj45BenchCatchX")
    bench_tools.append(box(
        "Rj45BenchCatchSocket", catch_x + " - " + p("Rj45BenchCatchClearance"),
        bench_latch_y + " - " + p("Rj45BenchCatchClearance"), -0.1,
        "2 mm + 2 * " + p("Rj45BenchCatchClearance"),
        p("Rj45BenchLatchWidth") + " + 2 * " + p("Rj45BenchCatchClearance"),
        p("Rj45BenchLatchFloor") + " + " + p("Rj45BenchCatchHeight") + " + 0.2 mm"))
    bench_floor = cut("Rj45BenchOpenFrame", bench_blank, bench_tools)
    catch_stem = box("Rj45BenchCatchStem", catch_x, bench_latch_y, -0.1,
                     2, p("Rj45BenchLatchWidth"), p("Rj45BenchLatchFloor") + " + 0.2 mm")
    catch_ramp = make("Part::Wedge", "Rj45BenchCatchRamp")
    for prop, value in (("Xmin", 0), ("Xmax", 2), ("X2min", p("Rj45BenchCatchRamp")), ("X2max", 2),
                        ("Ymin", 0), ("Ymax", p("Rj45BenchCatchHeight")),
                        ("Zmin", 0), ("Zmax", p("Rj45BenchLatchWidth")),
                        ("Z2min", 0), ("Z2max", p("Rj45BenchLatchWidth")),
                        ("Placement.Base.x", catch_x),
                        ("Placement.Base.y", bench_latch_y + " + " + p("Rj45BenchLatchWidth")),
                        ("Placement.Base.z", p("Rj45BenchLatchFloor"))):
        set_value(catch_ramp, prop, value)
    catch_ramp.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
    bench_catch = fuse("Rj45BenchCatch", [catch_stem, catch_ramp])
    plate_blank = box("Rj45BenchCatchPlateBlank", catch_x + " - 3 mm",
                       "45 mm - " + p("Rj45BenchFlange"), "-" + p("Rj45BenchCatchPlateThickness"),
                       8, bench_width + " + 2 * " + p("Rj45BenchFlange"),
                       p("Rj45BenchCatchPlateThickness"))
    bench_pockets, bench_lid_holes, bench_plate_holes = [], [], []
    for i, y in enumerate(("45 mm - " + p("Rj45BenchFlange") + " / 2",
                            "45 mm + " + bench_width + " + " + p("Rj45BenchFlange") + " / 2")):
        x = f"-40 mm + ({bench_length}) / 2"
        insert_pocket(f"Rj45BenchMount{i}", (x, y, bench_height), 2, bench_pockets, reference=False)
        bench_lid_holes.append(cylinder(f"Rj45BenchLidHole{i}", x, y, bench_height + " - 0.1 mm",
                                        p("M2Clearance") + " / 2", p("Rj45BenchLidThickness") + " + 0.2 mm"))
        insert_pocket(f"Rj45BenchCatchMount{i}", (catch_x + " + 1 mm", y, 0),
                      2, bench_pockets, axis=(0, 0, 1), reference=False)
        bench_plate_holes.append(cylinder(
            f"Rj45BenchCatchPlateHole{i}", catch_x + " + 1 mm", y,
            "-" + p("Rj45BenchCatchPlateThickness") + " - 0.1 mm",
            p("M2Clearance") + " / 2", p("Rj45BenchCatchPlateThickness") + " + 0.2 mm"))
    bench_guide = finish(cut("Rj45BenchGuide", bench_floor, bench_pockets),
                         coupons, "17 RJ45 OFF-BOARD guide, removable underside catch", AMBER, True)
    bench_lid_holes.append(box(
        "Rj45BenchInspectionWindow", catch_x + " + 3 mm",
        bench_latch_y + " - 1 mm", bench_height + " - 0.1 mm",
        p("Rj45BenchPlugDepth") + " - " + p("Rj45BenchCatchX") + " - 4 mm",
        p("Rj45BenchLatchWidth") + " + 2 mm", p("Rj45BenchLidThickness") + " + 0.2 mm"))
    bench_lid = finish(cut("Rj45BenchLid",
                           box("Rj45BenchLidBlank", -40, "45 mm - " + p("Rj45BenchFlange"), bench_height,
                               bench_length, bench_width + " + 2 * " + p("Rj45BenchFlange"),
                               p("Rj45BenchLidThickness")), bench_lid_holes),
                       coupons, "18 RJ45 OFF-BOARD inspection lid, two purchased M2 screws", BLUE, True)
    bench_plate_holes.append(box(
        "Rj45BenchPlateReleaseNotch", -40.1, bench_latch_y,
        "-" + p("Rj45BenchCatchPlateThickness") + " - 0.1 mm",
        p("Rj45BenchCatchX") + " + 0.1 mm", p("Rj45BenchLatchWidth"),
        p("Rj45BenchCatchPlateThickness") + " + 0.2 mm"))
    bench_plate = finish(cut(
        "Rj45BenchCatchPlate", fuse("Rj45BenchCatchPlateWithRamp", [plate_blank, bench_catch]),
        bench_plate_holes), coupons, "20 RJ45 OFF-BOARD replaceable ramped catch plate", GREEN, True)
    for obj in (bench_guide, bench_lid, bench_plate):
        obj.MaterialNote = "Black ABS OFF-BOARD spare-plug test only; NEVER place over exposed mainboard pins"
        obj.ModelStatus = "PROVISIONAL mechanical concept only; no measured electrical carrier, latch or plug-seat alignment"
        obj.Visibility = False
    ports[0].addProperty("App::PropertyLink", "OffBoardBenchGuide", "Documentation")
    ports[0].OffBoardBenchGuide = bench_guide
    bench_body = box("Rj45BenchPlugBodyGauge", -40,
                     "47 mm + " + p("Rj45BenchSideGap"), p("Rj45BenchSeatZ"),
                     p("Rj45BenchPlugDepth") + " - 0.2 mm", p("Rj45BenchPlugWidth"), p("Rj45BenchPlugHeight"))
    bench_body.Label = "Spare plug BODY allowance only, no contacts or exact clip model"
    release_probe = cylinder("Rj45BenchReleaseProbe",
                              "-40 mm + " + p("Rj45BenchCatchX") + " - 2.8 mm",
                              f"45 mm + {bench_width} / 2", -8, p("Rj45BenchReleaseDiameter") + " / 2",
                              p("Rj45BenchSeatZ") + " + 8 mm")
    set_appearance(release_probe, IVORY)
    release_probe.Label = "CLEARANCE ONLY: editable release-tool path from below, NOT printable hardware"
    release_probe.addProperty("App::PropertyString", "UsageNote", "Documentation")
    release_probe.UsageNote = ("Disconnected spare-plug bench only. Verify the actual clip can depress below the "
                               "ramped replaceable catch. Remove lid or catch plate if release is uncertain.")
    doc.recompute()
    template = make("Part::Feature", "MeasuredBoardTemplate")
    template.Shape = doc.Pad.Shape.copy()
    template.Placement = doc.Pad.getGlobalPlacement()
    template.Placement.Base.z += 1
    template.addProperty("App::PropertyLink", "MeasuredSource", "Documentation")
    template.MeasuredSource = doc.Pad
    finish(template, coupons, "Measured PCB outline and five-hole fit template", GREEN)
    template.Visibility = False
    footprint = doc.Pad.Shape.copy()
    footprint.Placement = doc.Pad.getGlobalPlacement()
    bottom = min((f for f in footprint.Faces if f.BoundBox.ZLength < 1e-5),
                 key=lambda f: f.BoundBox.ZMin)
    outline = Part.Face(bottom.OuterWire)
    outline.translate(App.Vector(0, 0, -outline.BoundBox.ZMin))
    inner_outline = outline.makeOffset2D(config["SkeletonEdgeClearance"], join=0)
    outer_outline = outline.makeOffset2D(config["SkeletonEdgeClearance"] + config["SkeletonRailWidth"], join=0)
    frame = make("Part::Feature", "SkeletonPerimeter")
    frame.Shape = outer_outline.cut(inner_outline).extrude(App.Vector(0, 0, config["SkeletonThickness"]))
    frame.addProperty("App::PropertyLink", "MeasuredSource", "Documentation")
    frame.MeasuredSource = doc.Pad
    frame.addProperty("App::PropertyString", "ConstructionNote", "Documentation")
    frame.ConstructionNote = "Outline offsets are derived from v4. Change skeleton rail dimensions in parameters.json and rebuild."
    skeleton_parts = [frame]
    pin_records = []
    for i, (x, y, diameter) in enumerate(board_mounts):
        centre = App.Vector(x, y, 0)
        edge_point = outline.OuterWire.distToShape(Part.Vertex(centre))[1][0][0]
        direction = edge_point - centre
        distance = direction.Length
        direction.normalize()
        bridge = box(f"SkeletonSpoke{i}", x + direction.y * config["SkeletonRailWidth"] / 2,
                     y - direction.x * config["SkeletonRailWidth"] / 2, 0,
                     distance + config["SkeletonEdgeClearance"] + config["SkeletonRailWidth"] / 2 + 0.1,
                     p("SkeletonRailWidth"), p("SkeletonThickness"))
        bridge.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1),
                                                 math.degrees(math.atan2(direction.y, direction.x)))
        shoulder = cylinder(f"SkeletonSeat{i}", x, y, 0, p("SkeletonSeatRadius"), p("SkeletonSeatZ"))
        radius = (diameter - config["SkeletonPinClearance"]) / 2
        if radius <= 0.25 or config["SkeletonPinHeight"] <= config["SkeletonTipHeight"]:
            raise ValueError(f"Invalid skeleton pin dimensions at hole {i}")
        stem = cylinder(f"SkeletonPin{i}", x, y, p("SkeletonSeatZ") + " - 0.1 mm",
                        f"({diameter} mm - {p('SkeletonPinClearance')}) / 2",
                        p("SkeletonPinHeight") + " - " + p("SkeletonTipHeight") + " + 0.1 mm")
        tip = make("Part::Cone", f"SkeletonPinTip{i}")
        for prop, value in (("Radius1", f"({diameter} mm - {p('SkeletonPinClearance')}) / 2"),
                            ("Radius2", f"({diameter} mm - {p('SkeletonPinClearance')}) / 2 - 0.25 mm"),
                            ("Height", p("SkeletonTipHeight") + " + 0.01 mm"),
                            ("Placement.Base.x", x), ("Placement.Base.y", y),
                            ("Placement.Base.z", p("SkeletonSeatZ") + " + " + p("SkeletonPinHeight")
                             + " - " + p("SkeletonTipHeight") + " - 0.01 mm")):
            set_value(tip, prop, value)
        skeleton_parts.extend([bridge, shoulder, stem, tip])
        pin_records.append({"x": x, "y": y, "hole_diameter": diameter, "pin_diameter": radius * 2})
    skeleton = finish(fuse("AlignmentSkeleton", skeleton_parts), coupons,
                      "LOW-FILAMENT motherboard alignment skeleton with five locating pins", GREEN)
    skeleton.Visibility = False
    coupons.Visibility = False
    construction.Visibility = False
    doc.recompute()

    solids = [base_left, base_right, lid_left, lid_right, panel, dc_cradle, *feet, strap,
              coupon, sample_left, sample_right, *lid_samples, *extra_fit_samples,
              dc_frame_sample, ssd_retention_sample, corner_sample, *component_skeletons,
              bench_guide, bench_lid, template, skeleton, *inserts.Group]
    errors = [(obj.Name, obj.getStatusString()) for obj in doc.Objects if "Invalid" in obj.State]
    if errors:
        raise RuntimeError(f"Recompute errors: {errors}")
    for obj in solids:
        if obj.Shape.isNull() or not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError(f"Invalid printable solid: {obj.Name}, state {obj.State}")

    def global_shape(obj):
        shape = obj.Shape.copy()
        shape.Placement = obj.getGlobalPlacement()
        return shape

    measured_board = global_shape(board)
    corrected_pipe = global_shape(pipe)
    corner_probe = doc.CornerNotchSupport.Shape.copy()
    corner_probe.translate(App.Vector(0, 0, 0.01))
    corner_bearing = corner_probe.common(measured_board).Volume / 0.01
    if corner_bearing <= 1:
        raise RuntimeError("Corner support needs finite bearing below the measured board, not only notch clearance")
    corner_clearances = {}
    for obj in hardware_objects:
        if obj is board:
            continue
        distance = doc.CornerNotchSupport.Shape.distToShape(global_shape(obj))[0]
        if distance <= 0.1:
            raise RuntimeError(f"Corner support lacks hardware clearance: {obj.Name}")
        corner_clearances[obj.Name] = distance
    corrected_overlap = measured_board.common(corrected_pipe).Volume
    if corrected_overlap > 1e-5:
        raise RuntimeError(f"Heat pipe still penetrates board: {corrected_overlap} mm^3")
    support_stability = {}
    for key, seats, targets in (
            ("fan", fan_seats, [fan, fan_cover, impeller, hub]),
            ("usb", [doc.EstimatedUsbMount0, doc.EstimatedUsbMount1, daughter_seats["Usb"]],
             [doc.UsbDaughterboard, doc.DaughterUsbSocket]),
            ("audio", [doc.EstimatedAudioMount0, doc.EstimatedAudioMount1, daughter_seats["Audio"]],
             [doc.AudioDaughterboard, doc.DaughterAudioJack])):
        contact_points, bearings, nominal_bearings = [], {}, {}
        for seat in seats:
            probe = seat.Shape.copy()
            probe.translate(App.Vector(0, 0, 0.01))
            nominal_bearings[seat.Name] = probe.common(targets[0].Shape).Volume / 0.01
            probe = seat.Shape.common(base_right.Shape)
            probe.translate(App.Vector(0, 0, 0.01))
            contact = probe.common(targets[0].Shape)
            bearings[seat.Name] = contact.Volume / 0.01
            if bearings[seat.Name] < 5:
                raise RuntimeError(f"Insufficient component bearing: {seat.Name}")
            contact_points.extend((v.x, v.y) for v in contact.tessellate(0.01)[0])
        margins = {}
        for target in targets:
            centre = sum((s.CenterOfMass * s.Volume for s in target.Shape.Solids), App.Vector()) / target.Shape.Volume
            margins[target.Name] = support_hull_margin(contact_points, centre)
            if margins[target.Name] <= 0.1:
                raise RuntimeError(f"Component centroid outside useful bearing hull: {target.Name}")
        new_seat = seats[-1]
        clearances = {}
        for target in hardware_objects:
            target_shape = global_shape(target)
            if new_seat.Shape.common(target_shape).Volume > 1e-5:
                raise RuntimeError(f"New support penetrates hardware: {new_seat.Name}, {target.Name}")
            if target is targets[0]:
                continue
            distance = new_seat.Shape.distToShape(target_shape)[0]
            required = config["PipePlasticClearance"] if target is pipe else 0.1
            if distance <= required:
                raise RuntimeError(f"New support lacks clearance: {new_seat.Name}, {target.Name}: {distance}")
            clearances[target.Name] = distance
        support_stability[key] = {"bearing_mm2": bearings, "component_centroid_hull_margin_mm": margins,
                                  "nominal_construction_bearing_mm2": nominal_bearings,
                                  "new_seat_clearances_mm": clearances,
                                  "scope": "Final cut case bearing and geometric centroids, not measured mass or connector-load ratings"}
    usb_board = doc.UsbDaughterboard.Shape
    bounds = usb_board.BoundBox
    wall_region = Part.makeBox(config["Wall"] + 1, bounds.YLength + 4 * config["UsbBoardWallClearance"],
                               bounds.ZLength, App.Vector(bounds.XMax, bounds.YMin - 2 * config["UsbBoardWallClearance"],
                                                          bounds.ZMin))
    usb_wall = base_right.Shape.common(wall_region)
    usb_wall_distance = usb_wall.distToShape(usb_board)[0]
    if usb_wall_distance < config["UsbBoardWallClearance"] - 1e-5:
        raise RuntimeError(f"Finished USB wall lacks requested clearance: {usb_wall_distance}")
    fan_clearances = {
        "impeller_to_housing": impeller.Shape.distToShape(fan.Shape)[0],
        "impeller_to_cover": impeller.Shape.distToShape(fan_cover.Shape)[0],
        "hub_to_cover": hub.Shape.distToShape(fan_cover.Shape)[0],
    }
    if min(fan_clearances.values()) <= 0.1:
        raise RuntimeError(f"Fan rotor must clear the stationary casing: {fan_clearances}")
    for obj in fan_objects:
        if not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError(f"Invalid OEM fan reference solid: {obj.Name}")
        for original in (measured_board, corrected_pipe):
            if obj.Shape.common(original).Volume > 1e-5:
                raise RuntimeError(f"OEM fan reference intersects measured hardware: {obj.Name}")
    clamp_clearances = {}
    for obj in clamp_bosses:
        bounds = obj.Shape.BoundBox
        tower = Part.makeBox(bounds.XLength, bounds.YLength, corrected_pipe.BoundBox.ZLength + 2,
                             App.Vector(bounds.XMin, bounds.YMin, corrected_pipe.BoundBox.ZMin - 1))
        clearance = tower.distToShape(corrected_pipe)[0]
        if clearance < config["SeamHeatPipeClearance"]:
            raise RuntimeError(f"Clamp too close to heat pipe in plan: {obj.Label}, {clearance} mm")
        clamp_clearances[obj.Name] = clearance
    trial_board = measured_board.copy()
    trial_board.translate(App.Vector(0, 0, config["SkeletonSeatZ"] - global_shape(doc.Pad).BoundBox.ZMin))
    skeleton_interference = skeleton.Shape.common(trial_board).Volume
    if skeleton_interference > 1e-5:
        raise RuntimeError(f"Alignment skeleton penetrates motherboard: {skeleton_interference} mm^3")
    if skeleton.Shape.Volume > template.Shape.Volume * 0.25:
        raise RuntimeError("Alignment skeleton must use less than 25% of the solid template material")
    base_shape = base.Shape
    lid_shape = lid.Shape
    collisions = {}
    for obj in hardware_objects:
        shape = global_shape(obj)
        volume = shape.common(base_shape).Volume + shape.common(lid_shape).Volume
        if volume > 1e-4:
            collisions[obj.Name] = volume
    if collisions:
        raise RuntimeError(f"Hardware/plastic interference: {collisions}")
    for shape, name in ((base_shape, "base"), (lid_shape, "lid"), (ssd_standoff.Shape, ssd_standoff.Name)):
        if shape.distToShape(underbody.Shape)[0] <= 0.1:
            raise RuntimeError(f"SSD underside component allowance obstructed: {underbody.Name}, {name}")
    for obj in (ssd, ssd_socket, card_screws[0]):
        for neighbour in (ram, *ports):
            if obj.Shape.distToShape(neighbour.Shape)[0] < 0.1:
                raise RuntimeError(f"SSD or socket lacks clearance from adjacent hardware: {obj.Name}, {neighbour.Name}")
    parts = list(printed.Group)
    for obj in [*parts, *hardware_objects, *inserts.Group, ssd_retention_sample]:
        if "LidComponent" in obj.PropertiesList and obj.LidComponent:
            continue
        if ssd_driver.Shape.common(global_shape(obj)).Volume > 1e-5:
            raise RuntimeError(f"Lid-off SSD driver access obstructed: {obj.Name}")
    for obj in (cable, plug, header, cable_keepout, *ports):
        if not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError(f"Invalid cable or mid-mount port reference solid: {obj.Name}")
    for access in port_access:
        for obj in parts:
            if access.Shape.common(obj.Shape).Volume > 1e-5:
                raise RuntimeError(f"Mid-mount port approach obstructed: {access.Name}, {obj.Name}")
    for obj in ports:
        if obj.Shape.common(measured_board).Volume > 1e-5:
            raise RuntimeError(f"Mid-mount port intersects measured PCB: {obj.Name}")
        if obj.Shape.distToShape(measured_board)[0] < config["PortPcbClearance"] - 1e-5:
            raise RuntimeError(f"Mid-mount port lacks positive PCB clearance: {obj.Name}")
        if obj.Shape.BoundBox.ZMin >= -doc.Pad.Length.Value or obj.Shape.BoundBox.ZMax <= 0:
            raise RuntimeError(f"Mid-mount port must project on BOTH sides of the PCB: {obj.Name}")
    for obj in (wifi, wifi_socket, wifi_post, *card_screws):
        if not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError(f"Invalid Wi-Fi mounting reference: {obj.Name}")
        if obj.Shape.common(measured_board).Volume > 1e-5:
            raise RuntimeError(f"Wi-Fi mounting reference penetrates measured board: {obj.Name}")
    wifi_clearances = {}
    for obj in (doc.WifiMount, wifi_post, wifi, card_screws[1]):
        for neighbour in (board, pipe, *fan_objects, cable, plug, header, ram, ssd, ssd_socket):
            distance = obj.Shape.distToShape(global_shape(neighbour))[0]
            if distance <= 0.1:
                raise RuntimeError(f"Wi-Fi support lacks positive clearance: {obj.Name}, {neighbour.Name}")
            wifi_clearances[f"{obj.Name}/{neighbour.Name}"] = distance
    if wifi.Shape.common(wifi_socket.Shape).Volume > 1e-5:
        raise RuntimeError("Wi-Fi card penetrates its socket housing")
    route_clearances = {}
    for obj in hardware_objects + parts + list(inserts.Group):
        if obj in (cable, plug):
            continue
        shape = global_shape(obj)
        distance = cable_keepout.Shape.distToShape(shape)[0]
        if distance <= 1e-5:
            raise RuntimeError(f"Fan lead routing allowance obstructed: {obj.Name}")
        route_clearances[obj.Name] = distance
        if cable.Shape.distToShape(shape)[0] <= 0.1:
            raise RuntimeError(f"Physical fan lead obstructed, including its casing exit: {obj.Name}")
    for i, a in enumerate(parts):
        for b in parts[i+1:]:
            if a.Shape.common(b.Shape).Volume > 1e-5:
                raise RuntimeError(f"Printed parts overlap: {a.Name}, {b.Name}")
    for a in parts:
        for b in hardware_objects:
            if a.Shape.common(global_shape(b)).Volume > 1e-4:
                raise RuntimeError(f"Printed part/hardware overlap: {a.Name}, {b.Name}")
    insert_interferences = {}
    for metal, pocket in insert_records:
        allowed_knurl_band = heat_set_melt_band(metal)
        total_interference = 0
        for obj in parts:
            common = metal.Shape.common(obj.Shape)
            if common.cut(allowed_knurl_band).Volume > 1e-5:
                raise RuntimeError(f"Insert obstructed outside its intended heat-set band: {metal.Name}, {obj.Name}")
            total_interference += common.Volume
        for obj in hardware_objects:
            if metal.Shape.common(global_shape(obj)).Volume > 1e-5:
                raise RuntimeError(f"Metal insert/electronics overlap: {metal.Name}, {obj.Name}")
        insert_interferences[metal.Name] = total_interference
    pipe_plastic_clearances = {obj.Label: obj.Shape.distToShape(corrected_pipe)[0] for obj in parts}
    for name, clearance in pipe_plastic_clearances.items():
        if clearance < config["PipePlasticClearance"] - 1e-5:
            raise RuntimeError(f"Printed plastic too close to heat pipe: {name}, {clearance} mm")
    feet_bottom = config["FloorZ"] - config["FootHeight"]
    foot_head_clearance = config["FootHeadRecess"] - config["ScrewHeadHeight"]
    if foot_head_clearance < config["MinimumDeskClearance"] - 1e-5:
        raise ValueError("Foot screw heads project too close to the desk")
    screw_checks = {}

    def screw_check(name, length, grip, size, relief_depth=None):
        insert_length = config[f"InsertM{size}Length"]
        penetration = length - grip
        engagement = min(insert_length, max(0, penetration))
        if engagement < insert_length - 1e-5:
            raise ValueError(f"{name} screw does not engage the full nominal insert")
        record = {"screw_length_mm": length, "grip_before_insert_mm": grip,
                  "nominal_insert_engagement_mm": engagement}
        if relief_depth is not None:
            record["blind_tip_clearance_mm"] = relief_depth - penetration
            if relief_depth - penetration < 0.5 - 1e-5:
                raise ValueError(f"{name} screw risks bottoming out in plastic")
        screw_checks[name] = record

    screw_check("Horizontal seam clamps", config["SeamScrewLength"],
                config["SeamHeadGrip"] + config["JointClearance"], 3, config["InsertM3ReliefDepth"])
    if config["SeamReceiverLength"] < config["InsertM3ReliefDepth"] + config["InsertMinimumWall"]:
        raise ValueError("Seam receiver needs a solid floor behind the screw relief")
    if config["SeamBossHeight"] / 2 < config["InsertM3OuterDiameter"] / 2 + config["InsertMinimumWall"]:
        raise ValueError("Seam insert boss has insufficient vertical wall")
    seam_access_clearances = {}
    for name in ("Base", "Lid"):
        for i in range(2):
            prefix = name + f"Clamp{i}"
            for suffix in ("ScrewEnvelope", "HeadEnvelope", "DriverAccess"):
                tool = doc.getObject(prefix + suffix).Shape
                own_parts = (base_left, base_right) if name == "Base" else (lid_left, lid_right)
                for obj in own_parts:
                    if tool.common(obj.Shape).Volume > 1e-5:
                        raise RuntimeError(f"Seam fastener/driver obstructed: {prefix}{suffix}, {obj.Name}")
                # Driver access is required before installing electronics or placing the lid.
                if suffix != "DriverAccess":
                    for obj in hardware_objects:
                        if tool.common(global_shape(obj)).Volume > 1e-5:
                            raise RuntimeError(f"Seam fastener/electronics overlap: {prefix}{suffix}, {obj.Name}")
                seam_access_clearances[prefix + suffix] = min(
                    tool.distToShape(global_shape(obj))[0] for obj in hardware_objects)
    screw_check("LidScrewLength", config["LidScrewLength"], config["LidThickness"],
                3, config["InsertM3ReliefDepth"])
    screw_check("FootScrewLength", config["FootScrewLength"], config["FootHeight"] - config["FootHeadRecess"],
                3, config["InsertM3ReliefDepth"])
    screw_check("BoardScrewLength", config["BoardScrewLength"],
                doc.Pad.Length.Value + config["BoardWasherThickness"],
                2, config["InsertM2ReliefDepth"])
    for name, thickness in (("Fan", 2), ("SSD", config["SsdThickness"]), ("Daughterboard", 1.6)):
        screw_check(name, config["TabScrewLength"], thickness, 2, config["InsertM2ReliefDepth"])
    screw_check("DC strap", config["DcStrapScrewLength"], 2, 2, config["InsertM2ReliefDepth"])
    screw_check("DC panel mount", config["DcPanelScrewLength"],
                config["Wall"] + config["IoPanelThickness"], 2, config["InsertM2ReliefDepth"])
    screw_check("RJ45 OFF-BOARD lid", config["Rj45BenchScrewLength"],
                config["Rj45BenchLidThickness"], 2, config["InsertM2ReliefDepth"])
    screw_check("RJ45 OFF-BOARD catch plate", config["Rj45BenchScrewLength"],
                config["Rj45BenchCatchPlateThickness"], 2, config["InsertM2ReliefDepth"])
    wifi_engagement = config["WifiScrewLength"] - config["WifiThickness"]
    wifi_blind_depth = config["SsdStandoffThreadDepth"]
    if wifi_engagement < 2 or wifi_engagement > wifi_blind_depth - 0.5 + 1e-5:
        raise ValueError("Purchased Wi-Fi riser screw needs 2 mm engagement and 0.5 mm blind-tip clearance")
    screw_checks["Wi-Fi case-supported riser"] = {
        "screw_length_mm": config["WifiScrewLength"], "grip_before_insert_mm": config["WifiThickness"],
        "nominal_thread_engagement_mm": wifi_engagement,
        "blind_tip_clearance_mm": wifi_blind_depth - wifi_engagement,
        "status": "Purchased riser on case-floor anchor, stock and physical fit unverified"}
    screw_check("IO panel", config["IoPanelScrewLength"],
                config["Wall"] + config["IoPanelBossDepth"] - config["InsertM2Length"], 2)

    export_records = []

    def export_mesh(obj, filename, rotation=None):
        shape = obj.Shape.copy()
        if rotation:
            shape.rotate(App.Vector(0, 0, 0), App.Vector(*rotation[0]), rotation[1])
        bounds = shape.BoundBox
        shape.translate(App.Vector(-bounds.XMin, -bounds.YMin, -bounds.ZMin))
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.1,
                                      AngularDeflection=0.2, Relative=False)
        if not mesh.isSolid():
            raise RuntimeError(f"Non-watertight mesh: {filename}")
        bounds = mesh.BoundBox
        mesh.translate(-bounds.XMin, -bounds.YMin, -bounds.ZMin)
        mesh.write(str(OUTPUT / "print" / filename))
        filename_3mf = Path(filename).with_suffix(".3mf").name
        mesh.write(str(OUTPUT / "print" / filename_3mf))
        round_trip = Mesh.Mesh(str(OUTPUT / "print" / filename_3mf))
        if not round_trip.isSolid() or round_trip.CountFacets != mesh.CountFacets:
            raise RuntimeError(f"Invalid 3MF round-trip: {filename_3mf}")
        bounds = mesh.BoundBox
        record = {"file": filename, "3mf_file": filename_3mf, "triangles": mesh.CountFacets,
                  "size_mm": [bounds.XLength, bounds.YLength, bounds.ZLength],
                  "watertight": mesh.isSolid()}
        export_records.append(record)

    export_mesh(base_left, "01-base-left.stl")
    export_mesh(base_right, "02-base-right.stl")
    export_mesh(lid_left, "03-lid-left.stl", ((1, 0, 0), 180))
    export_mesh(lid_right, "04-lid-right.stl", ((1, 0, 0), 180))
    export_mesh(panel, "05-io-panel-ESTIMATED.stl", ((0, 1, 0), 90))
    export_mesh(sample_left, "06-seam-coupon-left.stl")
    export_mesh(sample_right, "06-seam-coupon-right.stl")
    export_mesh(coupon, "07-fastener-test.stl")
    export_mesh(feet[0], "08-foot-print-four.stl", ((1, 0, 0), 180))
    export_mesh(template, "09-measured-board-fit-template.stl")
    export_mesh(strap, "10-dc-jack-strap-ESTIMATED.stl")
    export_mesh(dc_cradle, "15-dc-internal-cradle-ESTIMATED.stl")
    export_mesh(dc_frame_sample, "16-dc-frame-fit-coupon.stl")
    export_mesh(bench_guide, "17-rj45-OFF-BOARD-guide-PROTOTYPE.stl")
    export_mesh(bench_lid, "18-rj45-OFF-BOARD-lid-PROTOTYPE.stl")
    export_mesh(bench_plate, "20-rj45-OFF-BOARD-catch-plate-PROTOTYPE.stl")
    export_mesh(ssd_retention_sample, "19-ssd-retention-fit-coupon.stl")
    export_mesh(wifi_retention_sample, "21-wifi-retention-fit-coupon.stl")
    export_mesh(corner_sample, "22-corner-support-fit-coupon.stl")
    for number, name, obj in zip((23, 24, 25), ("fan", "usb-daughterboard", "audio-daughterboard"),
                               component_skeletons):
        export_mesh(obj, f"{number}-{name}-alignment-skeleton.stl")
    export_mesh(skeleton, "11-motherboard-alignment-skeleton.stl")
    for side, obj in zip(("left", "right"), lid_samples):
        export_mesh(obj, f"12-lid-seam-coupon-{side}.stl", ((1, 0, 0), 180))
    for number, name, obj in zip((13, 14), ("dc-jack-fit-coupon", "ssd-guide-fit-coupon"), extra_fit_samples):
        export_mesh(obj, f"{number:02d}-{name}.stl", ((0, 1, 0), 90) if number == 13 else None)
    printer_limits = [config["PrinterSizeX"], config["PrinterSizeY"], config["PrinterSizeZ"]]
    for record in export_records:
        if any(size > limit + 1e-5 for size, limit in zip(record["size_mm"], printer_limits)):
            raise RuntimeError(f"Print exceeds Bambu Lab P2S {printer_limits} mm XYZ: {record}")

    step_shapes = ([obj.Shape.copy() for obj in printed.Group]
                   + [global_shape(obj) for obj in hardware_objects] + [obj.Shape.copy() for obj in inserts.Group])
    Part.makeCompound(step_shapes).exportStep(str(OUTPUT / "acer-homelab-assembly.step"))
    for obj in printed.Group:
        obj.Visibility = True
    for obj in construction.Group:
        obj.Visibility = False
    hardware.Visibility = True
    printed.Visibility = True
    source.Visibility = True
    for obj in (board, pipe, doc.Pad002, doc.AdditivePipe):
        obj.Visibility = True
    for obj in hardware_objects[2:]:
        obj.Visibility = True
    inserts.Visibility = True
    for obj in [*printed.Group, *inserts.Group]:
        if obj.LidComponent:
            obj.Visibility = False
    doc.recompute()
    doc.saveAs(str(OUTPUT / "acer-homelab.FCStd"))
    (OUTPUT / "parameters.json").write_text(json.dumps(config, indent=2) + "\n")
    if not App.GuiUp:
        write_gui_state(OUTPUT / "acer-homelab.FCStd", doc, gui_state)
    fixture_doc = App.newDocument("MotherboardAlignmentSkeleton")
    fixture = fixture_doc.addObject("Part::Feature", "AlignmentSkeleton")
    fixture.Label = "Print flat, pins up; seat motherboard gently on five shoulders"
    fixture.Shape = skeleton.Shape.copy()
    set_appearance(fixture, GREEN)
    fixture.Visibility = True
    fixture_doc.recompute()
    fixture_doc.saveAs(str(OUTPUT / "motherboard-alignment-skeleton.FCStd"))
    if not App.GuiUp:
        camera = ("OrthographicCamera { position 105 67 300 orientation 0 0 1 0 "
                  "nearDistance 1 farDistance 600 focalDistance 300 height 230 }")
        write_gui_state(OUTPUT / "motherboard-alignment-skeleton.FCStd", fixture_doc, gui_state, camera=camera)
    App.closeDocument(fixture_doc.Name)
    for name, obj in zip(("fan", "usb-daughterboard", "audio-daughterboard"), component_skeletons):
        fixture_doc = App.newDocument(name.replace("-", "_") + "_skeleton")
        fixture_doc.Label = obj.Label
        fixture = fixture_doc.copyObject(obj, True)
        fixture_doc.recompute()
        for child in fixture_doc.Objects:
            child.Visibility = child is fixture
        set_appearance(fixture, GREEN)
        path = OUTPUT / f"{name}-alignment-skeleton.FCStd"
        fixture_doc.saveAs(str(path))
        if not App.GuiUp:
            bounds = fixture.Shape.BoundBox
            camera = (f"OrthographicCamera {{ position {bounds.Center.x} {bounds.Center.y} 200 "
                      f"orientation 0 0 1 0 nearDistance 1 farDistance 600 focalDistance 200 "
                      f"height {max(bounds.XLength, bounds.YLength) * 1.3} }}")
            write_gui_state(path, fixture_doc, gui_state, camera=camera)
        App.closeDocument(fixture_doc.Name)
    prototype = App.newDocument("Rj45MechanicalPrototype")
    prototype.Label = "RJ45 OFF-BOARD mechanical prototype, NO electrical contacts"
    prototype_parts = prototype.copyObject([bench_guide, bench_lid, bench_plate], True)
    prototype.recompute()
    for obj in prototype.Objects:
        obj.Visibility = obj in prototype_parts
    prototype.saveAs(str(OUTPUT / "rj45-mechanical-prototype.FCStd"))
    if not App.GuiUp:
        position = App.Vector(-85, 10, 48)
        back = position - App.Vector(-31, 53, 7)
        right = App.Vector(0, 0, 1).cross(back)
        rotation = App.Rotation(right, back.cross(right), back, "ZXY")
        axis = rotation.Axis
        camera = (f"OrthographicCamera {{ position {position.x} {position.y} {position.z} "
                  f"orientation {axis.x} {axis.y} {axis.z} {rotation.Angle} "
                  f"nearDistance 0.1 farDistance 1000 focalDistance {back.Length} height 55 }}")
        write_gui_state(OUTPUT / "rj45-mechanical-prototype.FCStd", prototype, gui_state, camera=camera)
    App.closeDocument(prototype.Name)
    App.setActiveDocument(doc.Name)

    report = {
        "implementation_status": "First-fit prototype; measured source board, estimated remaining hardware",
        "freecad_version": ".".join(App.Version()[:3]),
        "source": "v4/v4.FCStd",
        "source_board_bounds_mm": [board.Shape.BoundBox.XLength, board.Shape.BoundBox.YLength,
                                    board.Shape.BoundBox.ZLength],
        "heat_pipe_source_z_offset_mm": pipe_offset,
        "original_pipe_board_overlap_mm3": original_overlap,
        "corrected_pipe_board_overlap_mm3": corrected_overlap,
        "pipe_cpu_contact_distance_mm": measured_board.distToShape(corrected_pipe)[0],
        "measured_board_mounts_mm": [{"x": x, "y": y, "hole_diameter": d} for x, y, d in board_mounts],
        "nominal_shell_mm_excluding_panel_and_feet": [config["CaseLength"], config["CaseWidth"],
                                                   config["WallTop"] + config["LidThickness"] - config["FloorZ"]],
        "height_with_feet_mm": config["WallTop"] + config["LidThickness"] - config["FloorZ"] + config["FootHeight"],
        "hardware_plastic_intersections_mm3": collisions,
        "card_retention": {
            "ssd": "Fixed OEM socket, 2230/2242/2260/2280 anchors, ONE movable purchased M2 standoff; photo-informed 2242 default",
            "supported_lengths_mm": list(SSD_LENGTHS),
            "mount_offsets_from_2242_mm": [length - 42 for length in SSD_LENGTHS],
            "anchor_z_mm": config["SsdAnchorZ"],
            "movable_standoff": {"body_height_mm": config["SsdStandoffHeight"],
                                "male_stud_mm": config["SsdStandoffStudLength"],
                                "female_depth_mm": config["SsdStandoffThreadDepth"],
                                "count_installed": 1, "status": "PURCHASED, verify actual stock"},
            "unsupported_22110": "110 mm card exceeds current rear wall, not provided or claimed compatible",
            "ssd_slot_scope": "MAIN OEM SSD SLOT ONLY. No second SSD slot or adapter bay. Fixture 21 now names a detached Wi-Fi tail fastener coupon, not the removed NVMe fixture.",
            "ssd_socket_mouth_y_mm": config["SsdSocketMouthY"],
            "ssd_socket_inset_mm": config["SsdSocketInset"],
            "ssd_mount_end_inset_mm": config["SsdMountEndInset"],
            "ssd_photo_evidence": "ssd-photo-registration.jpg and photo-placement.json; approximate component placement on unchanged measured PCB",
            "ssd_edge_seat_names": [obj.Name for obj in ssd_rails],
            "ssd_edge_seat_width_mm": config["SsdRailEdgeSeat"],
            "ssd_edge_guide_gap_mm": config["CardGuideClearance"],
            "ssd_retention_fixture": {
                "file": "19-ssd-retention-fit-coupon.3mf",
                "native": ssd_retention_sample.Name,
                "volume_mm3": ssd_retention_sample.Shape.Volume,
                "parent_base_volume_fraction": ssd_retention_sample.Shape.Volume / base_left.Shape.Volume,
                "scope": ssd_retention_sample.TestScope,
                "lid_off_driver_diameter_mm": config["SsdDriverDiameter"],
                "lid_off_driver_length_mm": config["SsdDriverLength"]
            },
            "wifi": "Retain OEM socket; photo-registered estimate, open tail notch and case-floor anchor with purchased riser",
            "wifi_orientation": "Toward heat pipe, negative Y; estimated absolute pose corrected against registered photo",
            "wifi_card_y_bounds_mm": [config["WifiCardY"], config["WifiY"] + config["WifiInsertionDepth"]],
            "wifi_retaining_centre_xy_mm": [config["WifiX"] + config["WifiWidth"] / 2,
                                          config["WifiMountY"]],
            "wifi_seat_z_mm": config["WifiSeatZ"],
            "wifi_mounting_note": wifi_post.MountingNote,
            "wifi_support_clearances_mm": wifi_clearances,
            "wifi_fit_fixture": {"file": "21-wifi-retention-fit-coupon.3mf", "scope": wifi_retention_sample.TestScope},
            "physical_gate": "Confirm actual cards, underside structures, socket height, antenna routing and riser stack before populated cold-fit"
        },
        "support_stability": support_stability,
        "usb_board_wall": {
            "clearance_mm": usb_wall_distance,
            "requested_mm": config["UsbBoardWallClearance"],
            "minimum_remaining_outer_wall_mm": config["CaseX"] + config["CaseLength"]
                - max(config["CaseX"] + config["CaseLength"] - config["Wall"],
                      config["UsbBoardX"] + config["UsbBoardWidth"] + config["UsbBoardWallClearance"]),
            "method": "Top-open local inner-wall relief; board, port and mounting centres unchanged",
            "physical_gate": "Nominal envelope only. Measure actual board edge, connectors and underside before populated fit"
        },
        "component_skeletons": [
            {"name": obj.Name, "volume_mm3": obj.Shape.Volume,
             "solid_abs_mass_g": obj.Shape.Volume * 0.00104, "scope": obj.TestScope}
            for obj in component_skeletons
        ],
        "corner_notch_support": {
            "source": "Measured semicircular edge in v4 Pad outer wire; not counted among the five closed holes",
            "centre_xy_mm": [config["CornerNotchX"], config["CornerNotchY"]],
            "notch_radius_mm": config["CornerNotchRadius"],
            "boss_radius_mm": config["CornerSupportRadius"],
            "seat_z_mm": config["BoardSupportZ"],
            "bearing_area_mm2_from_0p01_mm_probe": corner_bearing,
            "hardware_clearances_mm": corner_clearances,
            "load_path": "PCB edge annulus to low boss to existing case floor; blind M2 insert, no through-board pin",
            "retention": "Optional existing M2 board screw and measured insulating washer; stock and bare-land clearance unverified",
            "fixture": {"file": "22-corner-support-fit-coupon.3mf", "scope": corner_sample.TestScope}
        },
        "charging_port": {
            "status": "PROVISIONAL wired OEM jack beside Ethernet, internal panel-mounted cradle above measured PCB",
            "dc_y_bounds_mm": [config["DcBodyY"], config["DcBodyY"] + config["DcBodyWidth"]],
            "ethernet_y_bounds_mm": [config["EthernetY"], config["EthernetY"] + config["EthernetWidth"]],
            "plastic_minimum_x_mm": base_left.Shape.BoundBox.XMin,
            "hardware_minimum_x_mm": dc_jack.Shape.BoundBox.XMin,
            "old_front_hole": "removed",
            "retention": "U-notched front/rear stops, bottom seat and two-M2 top strap; stock and original lead reach unverified",
            "side_panel_hole": "Original insulated OEM jack barrel passage; not a printed electrical connector",
            "complete_dc_fixture": ["13-dc-jack-fit-coupon", "16-dc-frame-fit-coupon",
                                    "15-dc-internal-cradle-ESTIMATED", "10-dc-jack-strap-ESTIMATED"]
        },
        "rj45_repair": {
            "status": "BLOCKED on physical evidence of surviving contact carrier, pin alignment and housing",
            "existing_solid": "MainPort0 is a clearance envelope only, NOT a working replacement connector",
            "next_action": "Front/side close-ups with ruler; distinguish missing latch/jaw from missing electrical contact carrier",
            "off_board_prototype": ["17-rj45-OFF-BOARD-guide-PROTOTYPE", "18-rj45-OFF-BOARD-lid-PROTOTYPE",
                                    "20-rj45-OFF-BOARD-catch-plate-PROTOTYPE"],
            "prototype_scope": "Separate spare-plug mechanical guide/catch bench trial only, hidden in FitTests, absent from installed assembly and STEP; no electrical contacts or mainboard mounting alignment",
            "body_entry_flare_mm": [config["Rj45BenchEntryLength"], config["Rj45BenchEntryFlare"]],
            "clip_entry": "Replaceable 45-degree nominal ramp and vertical retaining face; actual plug clip fit/return still unmeasured, no automatic locking claim",
            "fasteners": "Four measured M2 inserts and four M2x5 screws: two lid, two underside catch plate. Blind pockets do not meet.",
            "release_probe": "Hidden construction clearance-only editable 4 mm tool path from below, not exported; removable lid and catch plate for recovery",
            "safety_boundary": "No printed contact carrier or test insertion over exposed pins has been designed; retain or replace the correct OEM electrical connector"
        },
        "fan_lead": {
            "status": "PROVISIONAL OEM bundled cable, plug and motherboard-header references; NOT printable",
            "route_tube_radius_mm": config["FanCableRadius"],
            "radial_routing_allowance_mm": config["FanCableClearance"],
            "centreline_bend_radius_mm": config["FanCableBendRadius"],
            "clearance_volume_status": "Hidden RoutingKeepouts, omitted from STEP/print; first 4 mm casing connection excluded",
            "free_route_keepout_distances_mm": route_clearances,
            "connection_exceptions": "Physical lead and mating plug excluded from free-route keep-out checks",
            "physical_gate": "Verify OEM lead length, actual header position/pinout, slack and strain relief before powered use",
        },
        "mainboard_ports": {
            "status": "MID-MOUNT references, above and below PCB; vertical offsets and internals provisional",
            "pcb_z_mm": [-doc.Pad.Length.Value, 0],
            "connector_pcb_relief_clearance_mm": config["PortPcbClearance"],
            "panel_padding_mm": config["PortPanelClearance"],
            "z_bounds_mm": {obj.Name: [obj.Shape.BoundBox.ZMin, obj.Shape.BoundBox.ZMax] for obj in ports},
            "minimum_floor_gap_mm": min(obj.Shape.BoundBox.ZMin for obj in ports)
                                    - config["FloorZ"] - config["FloorThickness"],
            "approach_clear_of_plastic": True,
            "scope": "Preserve measured board; only estimated connector bodies relieved for its passage",
        },
        "fan_reference": {
            "status": "Photo-informed OEM hardware reference, NOT printable or dimensionally verified",
            "photo_sources": fan.PhotoSources.split("; "),
            "objects": [obj.Name for obj in fan_objects],
            "representative_blade_count": len(blades),
            "mount_centres_mm": [[doc.getObject(f"FanTab{i}").Placement.Base.x,
                                 doc.getObject(f"FanTab{i}").Placement.Base.y] for i in range(2)],
            "rotor_stationary_clearances_mm": fan_clearances,
            "outlet_front_y_mm": config["RadiatorY"] + config["RadiatorDepth"] + config["FanOutletGap"],
            "radiator_gap_mm": config["FanOutletGap"],
            "seal_status": "OEM seal required across the provisional outlet gap; not modelled or verified",
            "physical_gate": "Measure two mounting ears, outlet/height and intake; unpowered cold-fit first",
        },
        "printed_material": "Black ABS; CAD accent colours are identification only",
        "insert_dimensions_status": "PROVISIONAL: match supplier thread size, knurled OD, length and recommended bore",
        "metal_heat_set_inserts": {
            "M2_count": sum(obj.ThreadSize == 2 for obj in inserts.Group),
            "M3_count": sum(obj.ThreadSize == 3 for obj in inserts.Group),
            "intended_knurl_interference_mm3": insert_interferences,
            "nominal_screw_checks": screw_checks,
        },
        "heat_pipe_to_printed_parts_clearances_mm": pipe_plastic_clearances,
        "minimum_heat_pipe_to_plastic_clearance_mm": min(pipe_plastic_clearances.values()),
        "foot_screw_head_to_desk_clearance_mm": foot_head_clearance,
        "printer": {"model": "Bambu Lab P2S", "build_volume_xyz_mm": printer_limits},
        "seam_clamp_to_heat_pipe_xy_clearances_mm": clamp_clearances,
        "seam_fastener_to_electronics_clearances_mm": seam_access_clearances,
        "seam": {"floor_lid": "45-degree scarf lap", "walls_lip": "half-thickness lap",
                 "horizontal_screws": 4, "coupon": ["06-seam-coupon-left.3mf", "06-seam-coupon-right.3mf"],
                 "lid_coupon": ["12-lid-seam-coupon-left.3mf", "12-lid-seam-coupon-right.3mf"],
                 "lid_coupon_solid_volume_mm3": sum(obj.Shape.Volume for obj in lid_samples),
                 "maximum_print_layer_height_mm": config["PrintLayerHeight"],
                 "independent_layer_step_relief_x_mm": 2 * config["PrintLayerHeight"],
                 "nominal_sloped_gap_x_mm": config["JointClearance"] + 2 * config["PrintLayerHeight"],
                 "remaining_gap_after_layer_envelopes_x_mm": config["JointClearance"],
                 "physical_fit_status": "UNVERIFIED: print and assemble ABS base and lid seam coupons first"},
        "alignment_skeleton": {
            "pins": pin_records,
            "pin_diametral_clearance_mm": config["SkeletonPinClearance"],
            "volume_mm3": skeleton.Shape.Volume,
            "estimated_solid_pla_mass_g": skeleton.Shape.Volume * 0.00124,
            "material_reduction_vs_solid_template_percent": 100 * (1 - skeleton.Shape.Volume / template.Shape.Volume),
            "motherboard_interference_mm3": skeleton_interference,
        },
        "printable_solids_valid": True,
        "exports": export_records,
    }
    (OUTPUT / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    write_preview(doc, measured_board, corrected_pipe, [*hardware_objects[2:], *inserts.Group], printed.Group)
    print(json.dumps(report, indent=2))
    return doc


def write_preview(doc, board_shape, pipe_shape, estimates, printed_parts):
    def colour(obj):
        return "#" + "".join(f"{round(channel * 255):02x}" for channel in obj.PreviewColor[:3])

    shapes = [(obj.Shape, colour(obj)) for obj in printed_parts if not obj.LidComponent]
    shapes += [(board_shape, "#218554"), (pipe_shape, "#ca7e31")]
    shapes += [(obj.Shape, colour(obj)) for obj in estimates if not obj.LidComponent]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1460" height="1320" viewBox="-25 -35 330 286">',
        '<rect x="-25" y="-35" width="330" height="286" fill="#ffffff"/>',
        '<text x="-15" y="-24" font-family="sans-serif" font-size="5" fill="#111111">Acer homelab v23: USB clearance and finished support</text>',
        '<text x="-15" y="-16" font-family="sans-serif" font-size="3.5" fill="#333333">Measured motherboard + corrected heat pipe. Other hardware and ports are estimated.</text>',
    ]
    for shape, color in shapes:
        for edge in shape.Edges:
            points = edge.discretize(Deflection=0.3)
            coords = " ".join(f"{p.x:.3f},{230-p.y:.3f}" for p in points)
            lines.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="0.35"/>')
    for x, y, text in ((30, 78, "CPU / heat pipe"), (199, 31, "BLOWER"),
                        (190, 5, "EXHAUST"), (12, 156, "SSD (short card)"),
                        (185, 185, "EXPANSION / CABLE BAY")):
        lines.append(f'<text x="{x}" y="{230-y}" font-family="sans-serif" font-size="3.5" fill="#111111">{text}</text>')
    lines.append("</svg>")
    (OUTPUT / "open-case-plan.svg").write_text("\n".join(lines))


if __name__ == "__main__":
    build()
