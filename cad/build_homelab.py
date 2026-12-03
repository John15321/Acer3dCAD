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

OUTPUT = ROOT / "v10"
GREEN = (0.12, 0.42, 0.27)
BLACK = (0.08, 0.09, 0.11)
CHARCOAL = (0.16, 0.17, 0.19)
CASE_GREY = (0.32, 0.34, 0.37)
CASE_LID_GREY = (0.40, 0.42, 0.45)
BLUE = (0.20, 0.39, 0.60)
COPPER = (0.78, 0.43, 0.20)
SILVER = (0.70, 0.73, 0.77)
BRASS = (0.83, 0.64, 0.22)


def heat_set_melt_band(metal):
    pocket = metal.HeatSetPocket
    placement = pocket.getGlobalPlacement()
    axis = placement.Rotation.multVec(App.Vector(0, 0, 1))
    entry = placement.Base + axis * 0.1
    length = metal.Base.Height.Value
    outer = Part.makeCylinder(metal.Base.Radius.Value, length, entry, axis)
    inner = Part.makeCylinder(pocket.Radius.Value, length, entry, axis)
    return outer.cut(inner)


def build():
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "print").mkdir(exist_ok=True)
    config = json.loads((ROOT / "cad/parameters.json").read_text())
    if not 0 < config["PrintLayerHeight"] <= 0.3:
        raise ValueError("PrintLayerHeight must be positive and no greater than 0.30 mm")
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
    for thickness, size in (("SeamReceiverLength", 3), ("IoPanelBossDepth", 2)):
        if config[thickness] < (config[f"InsertM{size}Length"] + config["InsertDepthAllowance"]
                                + config["InsertMinimumWall"] - 1e-5):
            raise ValueError(f"{thickness} needs more material behind the insert pocket")
    previous = OUTPUT / "acer-homelab.FCStd"
    gui_reference = previous if previous.exists() else ROOT / "v9/acer-homelab.FCStd"
    gui_state = read_gui_state(gui_reference if gui_reference.exists() else ROOT / "v4/v4.FCStd")
    doc = App.openDocument(str(ROOT / "v4/v4.FCStd"))
    doc.Label = "Acer homelab v10 - base and lid joint fit tests"
    original_roots = list(doc.RootObjects)
    board = doc.getObject("Body")
    pipe = doc.getObject("Body001")
    original_overlap = board.Shape.common(pipe.Shape).Volume
    cpu_face_z = doc.getObject("Pad002").Shape.BoundBox.ZMin
    pipe_offset = cpu_face_z - pipe.Shape.BoundBox.ZMax
    board_height = doc.getObject("Pad").Shape.BoundBox.YMax
    config.update(HeatPipeSourceOffset=pipe_offset, SourceBoardHeight=board_height)

    params = doc.addObject("Spreadsheet::Sheet", "Parameters")
    params.Label = "EDIT dimensions here (mm); recompute"
    params.set("A1", "Parameter")
    params.set("B1", "Value (mm)")
    for row, (name, value) in enumerate(config.items(), 2):
        params.set(f"A{row}", name)
        params.set(f"B{row}", f"={value} mm")
        params.setAlias(f"B{row}", name)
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
            obj.MaterialNote = ("Unpowered fit test; PLA permitted"
                                if group == coupons and obj.Name != "FastenerCoupon" else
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

    fan_tabs = [(p("FanX") + " - " + p("FanRadius"), p("FanY")),
                (p("FanX") + " + " + p("FanRadius") + " + 1 mm", p("FanY")),
                (p("FanX"), p("FanY") + " + " + p("FanRadius") + " + 1 mm")]
    for i, (x, y) in enumerate(fan_tabs):
        support(f"EstimatedFanMount{i}", x, y, 0, p("BoardBossRadius"))
    support("EstimatedSsdMount", p("SsdX") + " + " + p("SsdWidth") + " / 2",
            p("SsdY") + " + " + p("SsdLength") + " - 3.5 mm", 0, p("BoardBossRadius"))
    for i, dy in enumerate((5, 56)):
        support(f"EstimatedUsbMount{i}", p("UsbBoardX") + " + 4 mm",
                p("UsbBoardY") + f" + {dy} mm", 0, p("BoardBossRadius"))
    for i, dy in enumerate((4, 31)):
        support(f"EstimatedAudioMount{i}", p("AudioBoardX") + " + 4 mm",
                p("AudioBoardY") + f" + {dy} mm", 0, p("BoardBossRadius"))
    for i, x in enumerate((p("RadiatorX") + " + 1 mm",
                            p("RadiatorX") + " + " + p("RadiatorLength") + " - 4 mm")):
        additions.append(box(f"RadiatorSupport{i}", x,
                             p("RadiatorY") + " + " + p("RadiatorSupportInset"),
                             floor_top + " - 0.1 mm", 3, p("RadiatorSupportDepth"),
                             p("RadiatorZ") + " - (" + floor_top + ") + 0.1 mm"))
    additions.append(box("DcJackSeat", 23, -8, floor_top + " - 0.1 mm", 10, 11,
                         "0 mm - (" + floor_top + ") + 0.1 mm"))
    dc_centres = ("23 mm - " + p("BoardBossRadius") + " - " + p("FitClearance"),
                  "33 mm + " + p("BoardBossRadius") + " + " + p("FitClearance"))
    for i, x in enumerate(dc_centres):
        support(f"DcJackCradle{i}", x, -2, 10, p("BoardBossRadius"))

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
    base_holes.append(cylinder("DaughterAudioWindow", right_x, p("AudioBoardY") + " + 18 mm", 4,
                               4.2, p("Wall") + " + 2 mm", axis=(1, 0, 0)))
    base_holes.append(cylinder("PowerButtonOpening", 245, p("CaseY") + " + " + p("CaseWidth") + " + 1 mm",
                               6, 6.1, p("Wall") + " + 2 mm", axis=(0, -1, 0)))
    base_holes.append(cylinder("DcPowerOpening", 28, p("CaseY") + " - 1 mm", 5,
                               4.6, p("Wall") + " + 2 mm", axis=(0, 1, 0)))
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
    for i, (y, width, z, height) in enumerate(((33, 20, -0.5, 15), (58, 18, -0.5, 9),
                                             (79, 20, -0.5, 8), (100, 18, -0.5, 9))):
        panel_tools.append(box(f"EstimatedPortCut{i}", p("CaseX") + " - " + p("IoPanelThickness") + " - 1 mm",
                               y, z, p("IoPanelThickness") + " + 2 mm", width, height))
    panel_tools.append(cylinder("EstimatedAudioCut", p("CaseX") + " - " + p("IoPanelThickness") + " - 1 mm",
                                128, 3.5, 4, p("IoPanelThickness") + " + 2 mm", axis=(1, 0, 0)))
    for i, (y, z) in enumerate(panel_fasteners):
        insert_pocket(f"IoPanelMount{i}", (p("CaseX") + " - " + p("IoPanelBossDepth"), y, z),
                      2, panel_tools, axis=(1, 0, 0))
    panel = finish(cut("IoPanel", panel, panel_tools), printed,
                   "05 Replaceable I-O panel - ESTIMATED openings", CASE_LID_GREY, True)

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
    strap = box("DcStrapBlank", dc_centres[0] + " - 3 mm", -7, 10,
                "16 mm + 2 * " + p("BoardBossRadius") + " + 2 * " + p("FitClearance"), 9, 2)
    strap_holes = [cylinder(f"DcStrapHole{i}", x, -2, 9.9, p("M2Clearance") + " / 2", 2.2)
                   for i, x in enumerate(dc_centres)]
    strap = finish(cut("DcJackStrap", strap, strap_holes), printed,
                   "DC jack retaining strap - ESTIMATED", BLUE, True)

    # All following hardware envelopes are estimates, not modifications to the measured board.
    def estimated(obj, label, color=GREEN):
        return finish(obj, hardware, "ESTIMATED " + label, color, True)

    fan_body = cylinder("FanHousing", p("FanX"), p("FanY"), 0, p("FanRadius"), p("FanHeight"))
    fan_outlet = box("FanOutlet", 190, 20, 1, 70, 23, p("FanHeight") + " - 1 mm")
    fan_pieces = [fan_body, fan_outlet]
    fan_holes = [cylinder("FanInlet", p("FanX"), p("FanY"), p("FanHeight") + " - 2 mm",
                          p("FanInletRadius"), 3)]
    for i, (x, y) in enumerate(fan_tabs):
        fan_pieces.append(cylinder(f"FanTab{i}", x, y, 0, 4, 2))
        fan_holes.append(cylinder(f"FanTabHole{i}", x, y, -0.1, 1.1, 2.2))
    fan = estimated(cut("BlowerFan", fuse("FanWithTabs", fan_pieces), fan_holes), "blower fan + outlet", BLACK)
    radiator_pieces = [box("FinBase", p("RadiatorX"), p("RadiatorY"), p("RadiatorZ"),
                           p("RadiatorLength"), p("RadiatorDepth"), 1)]
    for i in range(38):
        radiator_pieces.append(box(f"RadiatorFin{i}", p("RadiatorX") + f" + {i*2} mm",
                                   p("RadiatorY"), p("RadiatorZ") + " + 0.9 mm",
                                   0.6, p("RadiatorDepth"), p("RadiatorHeight") + " - 0.9 mm"))
    radiator = estimated(fuse("Radiator", radiator_pieces), "radiator fins", SILVER)
    ram = estimated(box("RamEnvelope", 18, 104, 1, 70, 28, 5), "SO-DIMM clearance")
    wifi = estimated(box("WifiEnvelope", 146, 102, 0, 22, 30, 4), "Wi-Fi module, antenna leads not modelled")

    ssd_blank = box("SsdBlank", p("SsdX"), p("SsdY"), 0,
                    p("SsdWidth"), p("SsdLength"), p("SsdThickness"))
    ssd = estimated(cut("SsdEnvelope", ssd_blank, [
        cylinder("SsdMountHole", p("SsdX") + " + " + p("SsdWidth") + " / 2",
                 p("SsdY") + " + " + p("SsdLength") + " - 3.5 mm", -0.1, 1.1, 2)
    ]), "M.2 2280 SSD, straight extension beyond board edge")
    ssd_socket = estimated(box("SsdSocket", p("SsdX"), p("SsdY") + " - 6 mm", 0,
                               p("SsdWidth"), 6, 5), "SSD socket keep-out", BLACK)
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
    ports = []
    for i, (name, y, width, height) in enumerate((("Ethernet", 34, 18, 14), ("USB A", 59, 16, 7),
                                                ("HDMI", 80, 18, 6), ("USB A second", 101, 16, 7))):
        ports.append(estimated(box(f"MainPort{i}", -3, y, 0, 20 if i == 0 else 15, width, height),
                               name + " socket", SILVER))
    ports.append(estimated(cylinder("MainAudioJack", -3, 128, 3.5, 3, 12, axis=(1, 0, 0)),
                           "main audio jack", BLACK))
    dc_jack = estimated(fuse("DcJack", [
        box("DcJackBody", 23, -8, 0, 10, 10, 10),
        cylinder("DcJackBarrel", 28, -12, 5, 4, 5, axis=(0, 1, 0)),
    ]), "original wired DC jack, cradle and strap", BLACK)
    hardware_objects = [board, pipe, fan, radiator, ram, wifi, ssd, ssd_socket,
                        *daughters, daughter_usb, daughter_audio, *ports, dc_jack]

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

    solids = [base_left, base_right, lid_left, lid_right, panel, *feet, strap,
              coupon, sample_left, sample_right, *lid_samples, template, skeleton, *inserts.Group]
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
    corrected_overlap = measured_board.common(corrected_pipe).Volume
    if corrected_overlap > 1e-5:
        raise RuntimeError(f"Heat pipe still penetrates board: {corrected_overlap} mm^3")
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
    parts = list(printed.Group)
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
    export_mesh(skeleton, "11-motherboard-alignment-skeleton.stl")
    for side, obj in zip(("left", "right"), lid_samples):
        export_mesh(obj, f"12-lid-seam-coupon-{side}.stl", ((1, 0, 0), 180))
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
        "case_outer_mm_excluding_panel_and_feet": [config["CaseLength"], config["CaseWidth"],
                                                   config["WallTop"] + config["LidThickness"] - config["FloorZ"]],
        "height_with_feet_mm": config["WallTop"] + config["LidThickness"] - config["FloorZ"] + config["FootHeight"],
        "hardware_plastic_intersections_mm3": collisions,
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
        '<text x="-15" y="-24" font-family="sans-serif" font-size="5" fill="#111111">Acer homelab v10: base and lid joint fit tests, CPU side up</text>',
        '<text x="-15" y="-16" font-family="sans-serif" font-size="3.5" fill="#333333">Measured motherboard + corrected heat pipe. Other hardware and ports are estimated.</text>',
    ]
    for shape, color in shapes:
        for edge in shape.Edges:
            points = edge.discretize(Deflection=0.3)
            coords = " ".join(f"{p.x:.3f},{230-p.y:.3f}" for p in points)
            lines.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="0.35"/>')
    for x, y, text in ((30, 78, "CPU / heat pipe"), (199, 31, "BLOWER"),
                        (190, 5, "EXHAUST"), (6, 175, "SSD 2280"),
                        (185, 185, "EXPANSION / CABLE BAY")):
        lines.append(f'<text x="{x}" y="{230-y}" font-family="sans-serif" font-size="3.5" fill="#111111">{text}</text>')
    lines.append("</svg>")
    (OUTPUT / "open-case-plan.svg").write_text("\n".join(lines))


if __name__ == "__main__":
    build()
