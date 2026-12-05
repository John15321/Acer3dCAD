"""Focused geometry regression checks, run with FreeCAD's Python."""

import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
import zipfile

import FreeCAD as App
import Mesh
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "v23"
sys.path.insert(0, str(ROOT / "cad"))
from gui_state import read_gui_state, set_appearance, write_gui_state
from build_homelab import heat_set_melt_band, support_hull_margin


def global_shape(obj):
    shape = obj.Shape.copy()
    shape.Placement = obj.getGlobalPlacement()
    return shape


def difference_outside(before, after, allowed):
    difference = before.cut(after)
    return difference if not difference.Vertexes else difference.cut(allowed)


def changed_base_regions(*documents):
    names = {"MainIoWindow", "DcPowerOpening", "DcJackSeat", "DcPodFloor",
             "DcJackCradle0", "DcJackCradle1", "DcFrontFence", "DcRearFence",
             "EstimatedSsdMount", "DcFrameMountClearance0", "DcFrameMountClearance1",
             "DcAntiRotationKeyRelief",
             "SsdEdgeSeat0", "SsdEdgeSeat1", "SsdEdgeGuide0", "SsdEdgeGuide1", "CornerNotchSupport",
             "FanCasingRest", "UsbFarEdgeSeat", "AudioFarEdgeSeat", "UsbBoardWallRelief"}
    return Part.makeCompound([obj.Shape for document in documents for obj in document.Objects
                              if obj.Name in names or obj.Name.startswith(
                                  ("IoFrameClearance", "SsdMount22"))])


class HomelabGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = App.openDocument(str(OUTPUT / "acer-homelab.FCStd"))
        cls.original = App.openDocument(str(ROOT / "v4/v4.FCStd"))
        cls.doc.recompute()

    @classmethod
    def tearDownClass(cls):
        App.closeDocument(cls.doc.Name)
        App.closeDocument(cls.original.Name)

    def test_corrected_pipe_contacts_cpu_without_penetrating_board(self):
        board = global_shape(self.doc.Body)
        pipe = global_shape(self.doc.Body001)
        original_pipe = self.original.Body001.Shape
        self.assertGreater(self.original.Body.Shape.common(original_pipe).Volume, 100)
        self.assertLess(board.common(pipe).Volume, 1e-5)
        cpu = next(f for f in self.doc.Pad002.Shape.Faces
                   if f.BoundBox.ZLength < 1e-5
                   and abs(f.BoundBox.XLength - 18) < 1e-5
                   and abs(f.BoundBox.YLength - 18) < 1e-5)
        cpu = cpu.copy()
        cpu.Placement = self.doc.Pad002.getGlobalPlacement().multiply(cpu.Placement)
        self.assertLess(cpu.distToShape(pipe)[0], 1e-5)

    def test_measured_board_shape_and_features_are_preserved(self):
        actual = self.doc.Body.Shape
        expected = self.original.Body.Shape
        self.assertAlmostEqual(actual.Volume, expected.Volume, places=5)
        self.assertLess(actual.cut(expected).Volume, 1e-5)
        self.assertLess(expected.cut(actual).Volume, 1e-5)
        for name in ("Sketch", "Sketch001", "Sketch002"):
            self.assertEqual(self.doc.getObject(name).GeometryCount, self.original.getObject(name).GeometryCount)
            self.assertEqual(self.doc.getObject(name).ConstraintCount, self.original.getObject(name).ConstraintCount)
        for name in ("Pad", "Pad001", "Pad002"):
            self.assertEqual(self.doc.getObject(name).Length, self.original.getObject(name).Length)

    def test_all_printed_solids_are_valid_and_do_not_overlap(self):
        parts = list(self.doc.PrintedParts.Group)
        for obj in parts:
            with self.subTest(part=obj.Name):
                self.assertTrue(obj.Shape.isValid())
                self.assertEqual(len(obj.Shape.Solids), 1)
                self.assertGreater(obj.Shape.Volume, 0)
        for left, right in itertools.combinations(parts, 2):
            with self.subTest(pair=(left.Name, right.Name)):
                self.assertLess(left.Shape.common(right.Shape).Volume, 1e-5)
        self.assertFalse([(o.Name, o.getStatusString()) for o in self.doc.Objects if "Invalid" in o.State])

    def test_all_exported_meshes_are_watertight_and_fit_p2s_xyz_volume(self):
        paths = sorted((OUTPUT / "print").glob("*.stl"))
        self.assertEqual(len(paths), 27)
        for path in paths:
            with self.subTest(mesh=path.name):
                mesh = Mesh.Mesh(str(path))
                self.assertTrue(mesh.isSolid())
                self.assertEqual(mesh.countComponents(), 1)
                bounds = mesh.BoundBox
                for size in (bounds.XLength, bounds.YLength, bounds.ZLength):
                    self.assertLessEqual(size, 256 + 1e-5)
                self.assertAlmostEqual(bounds.ZMin, 0, places=5)

    def test_internal_clamps_clear_the_heat_pipe_footprint(self):
        pipe = global_shape(self.doc.Body001)
        bosses = [self.doc.getObject(f"{part}Clamp{i}{side}")
                  for part in ("Base", "Lid") for i in range(2) for side in ("HeadBoss", "InsertBoss")]
        for obj in bosses:
            with self.subTest(boss=obj.Name):
                bounds = obj.Shape.BoundBox
                projection = Part.makeBox(bounds.XLength, bounds.YLength, pipe.BoundBox.ZLength + 2,
                                          App.Vector(bounds.XMin, bounds.YMin, pipe.BoundBox.ZMin - 1))
                self.assertGreaterEqual(projection.distToShape(pipe)[0],
                                        self.doc.Parameters.SeamHeatPipeClearance.Value)

    def test_3mf_exports_preserve_units_geometry_orientation_and_printer_fit(self):
        paths = sorted((OUTPUT / "print").glob("*.3mf"))
        self.assertEqual(len(paths), 27)
        namespace = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
        for path in paths:
            with self.subTest(model=path.name):
                with zipfile.ZipFile(path) as archive:
                    model = ET.fromstring(archive.read("3D/3dmodel.model"))
                    self.assertEqual(model.get("unit"), "millimeter")
                    self.assertEqual(len(model.findall("m:build/m:item", namespace)), 1)
                mesh = Mesh.Mesh(str(path))
                stl = Mesh.Mesh(str(path.with_suffix(".stl")))
                self.assertTrue(mesh.isSolid())
                self.assertEqual(mesh.countComponents(), 1)
                self.assertEqual(mesh.CountFacets, stl.CountFacets)
                for axis in ("X", "Y", "Z"):
                    self.assertAlmostEqual(getattr(mesh.BoundBox, axis + "Min"), 0, places=5)
                    size = getattr(mesh.BoundBox, axis + "Length")
                    self.assertLessEqual(size, 256 + 1e-5)
                    self.assertAlmostEqual(size, getattr(stl.BoundBox, axis + "Length"), delta=0.001)

    def test_skeleton_pins_use_measured_hole_centres_and_diameters(self):
        pins = sorted((obj for obj in self.doc.Objects
                       if obj.Name.startswith("SkeletonPin") and not obj.Name.startswith("SkeletonPinTip")),
                      key=lambda obj: obj.Name)
        face = max((f for f in self.original.Pad.Shape.Faces if f.BoundBox.ZLength < 1e-5),
                   key=lambda f: f.Area)
        holes = sorted((w.Edges[0].Curve.Center.x,
                        self.original.Pad.Shape.BoundBox.YMax - w.Edges[0].Curve.Center.y,
                        w.Edges[0].Curve.Radius * 2)
                       for w in face.Wires if not w.isSame(face.OuterWire))
        self.assertEqual(len(pins), len(holes))
        for pin, (x, y, diameter) in zip(pins, holes):
            with self.subTest(pin=pin.Name):
                self.assertAlmostEqual(pin.Placement.Base.x, x, places=5)
                self.assertAlmostEqual(pin.Placement.Base.y, y, places=5)
                self.assertAlmostEqual(diameter - pin.Radius.Value * 2,
                                       self.doc.Parameters.SkeletonPinClearance.Value, places=5)

    def test_skeleton_is_open_connected_and_does_not_hit_the_seated_board(self):
        skeleton = self.doc.AlignmentSkeleton.Shape
        self.assertTrue(skeleton.isValid())
        self.assertEqual(len(skeleton.Solids), 1)
        self.assertLess(skeleton.Volume, self.doc.MeasuredBoardTemplate.Shape.Volume * 0.25)
        board = global_shape(self.doc.Body)
        board.translate(App.Vector(0, 0, self.doc.Parameters.SkeletonSeatZ.Value
                                   - global_shape(self.doc.Pad).BoundBox.ZMin))
        self.assertLess(skeleton.common(board).Volume, 1e-5)
        footprint = global_shape(self.doc.Pad)
        footprint.translate(App.Vector(0, 0, -footprint.BoundBox.ZMin))
        self.assertGreaterEqual(self.doc.SkeletonPerimeter.Shape.distToShape(footprint)[0],
                                self.doc.Parameters.SkeletonEdgeClearance.Value - 1e-5)
        self.assertGreater(skeleton.BoundBox.ZMax, board.BoundBox.ZMin + self.doc.Pad.Length.Value)

    def test_headless_outputs_preserve_visible_assembly_and_standalone_skeleton(self):
        for filename, visible, hidden in (
            ("acer-homelab.FCStd", ("PrintedParts", "Hardware", "SourceHardware", "BaseLeft",
                                    "Body", "Pad002", "Body001", "AdditivePipe", "MetalInserts"),
             ("Construction", "FitTests", "AlignmentSkeleton", "LidLeft", "LidRight")),
            ("motherboard-alignment-skeleton.FCStd", ("AlignmentSkeleton",), ()),
        ):
            with self.subTest(file=filename), zipfile.ZipFile(OUTPUT / filename) as archive:
                gui = ET.fromstring(archive.read("GuiDocument.xml"))
                for name, value in [(name, "true") for name in visible] + [(name, "false") for name in hidden]:
                    node = gui.find(f".//ViewProvider[@name='{name}']/Properties/Property[@name='Visibility']/Bool")
                    self.assertIsNotNone(node)
                    self.assertEqual(node.get("value"), value)
                for node in gui.iter():
                    if node.get("file"):
                        self.assertIn(node.get("file"), archive.namelist())
                names = archive.namelist()
                references = [node.get("file") for node in gui.iter() if node.get("file")]
                self.assertEqual(len(references), len(set(references)))
                self.assertEqual(sorted(references, key=names.index), references)
                self.assertTrue(all(names.index(name) > names.index("GuiDocument.xml")
                                    for name in references))
                native = ET.fromstring(archive.read("Document.xml"))
                native_files = {node.get("file") for node in native.iter() if node.get("file")}
                self.assertTrue(native_files.isdisjoint(references))
                for properties in gui.findall(".//Properties"):
                    self.assertEqual(int(properties.get("Count")), len(properties.findall("Property")))
                    self.assertEqual(int(properties.get("TransientCount", "0")),
                                     len(properties.findall("_Property")))
        fixture_doc = App.openDocument(str(OUTPUT / "motherboard-alignment-skeleton.FCStd"))
        try:
            fixture_doc.recompute()
            self.assertTrue(fixture_doc.AlignmentSkeleton.Shape.isValid())
            self.assertAlmostEqual(fixture_doc.AlignmentSkeleton.Shape.Volume,
                                   self.doc.AlignmentSkeleton.Shape.Volume, places=5)
        finally:
            App.closeDocument(fixture_doc.Name)

    def test_supports_use_the_original_five_hole_centres(self):
        face = max((f for f in self.original.Pad.Shape.Faces if f.BoundBox.ZLength < 1e-5),
                   key=lambda f: f.Area)
        board_height = self.original.Pad.Shape.BoundBox.YMax
        centres = sorted((w.Edges[0].Curve.Center.x,
                          board_height - w.Edges[0].Curve.Center.y)
                         for w in face.Wires if not w.isSame(face.OuterWire))
        supports = sorted((o.Placement.Base.x, o.Placement.Base.y)
                          for o in self.doc.Objects
                          if o.Name.startswith("MeasuredBoardMount")
                          and o.Name[len("MeasuredBoardMount"):].isdigit())
        self.assertEqual(len(centres), 5)
        self.assertEqual(len(supports), 5)
        for measured, support in zip(centres, supports):
            self.assertAlmostEqual(measured[0], support[0], places=5)
            self.assertAlmostEqual(measured[1], support[1], places=5)

    def test_corner_support_uses_measured_half_hole_and_bears_without_a_pcb_pin(self):
        doc, sheet = self.doc, self.doc.Parameters
        original_face = max((f for f in self.original.Pad.Shape.Faces if f.BoundBox.ZLength < 1e-5),
                            key=lambda f: f.Area)
        arcs = [edge for edge in original_face.OuterWire.Edges
                if isinstance(edge.Curve, Part.Circle)
                and abs(edge.LastParameter - edge.FirstParameter - 3.141592653589793) < 1e-6
                and abs(edge.Curve.Center.y) < 1e-6 and edge.Curve.Center.x < sheet.SsdX.Value]
        self.assertEqual(len(arcs), 1)
        centre = arcs[0].Curve.Center
        self.assertAlmostEqual(sheet.CornerNotchX.Value, centre.x)
        self.assertAlmostEqual(sheet.CornerNotchY.Value, self.original.Pad.Shape.BoundBox.YMax - centre.y)
        self.assertAlmostEqual(sheet.CornerNotchRadius.Value, arcs[0].Curve.Radius)
        support = doc.CornerNotchSupport.Shape
        self.assertAlmostEqual(support.BoundBox.ZMax, sheet.BoardSupportZ.Value)
        self.assertEqual(doc.CornerNotchSupport.MeasuredSource, doc.Pad)
        board = global_shape(doc.Body)
        self.assertLess(board.common(doc.BaseLeft.Shape).Volume, 1e-5)
        self.assertLess(board.distToShape(support)[0], 1e-5)
        probe = support.copy()
        probe.translate(App.Vector(0, 0, 0.01))
        self.assertGreater(probe.common(board).Volume / 0.01, 10)
        self.assertGreater(support.common(doc.BaseLeft.Shape).Volume, 100)
        self.assertLess(doc.CornerNotchSupportInsertPocket.Shape.common(doc.BaseLeft.Shape).Volume, 1e-5)
        self.assertGreaterEqual(doc.CornerNotchSupportScrewRelief.Shape.BoundBox.ZMin - sheet.FloorZ.Value,
                                sheet.InsertMinimumWall.Value)
        self.assertLess(doc.CornerNotchSupportMetalInsert.Shape.common(board).Volume, 1e-5)
        for neighbour in (doc.SsdEnvelope, doc.SsdSocket, doc.RamEnvelope, doc.FanCable):
            self.assertGreater(support.distToShape(neighbour.Shape)[0], 0.1, neighbour.Name)
        coupon, region = doc.CornerSupportFitCoupon.Shape, doc.CornerSupportCouponRegion.Shape
        expected = doc.BaseLeft.Shape.common(region)
        self.assertLess(coupon.cut(expected).Volume, 1e-5)
        self.assertLess(expected.cut(coupon).Volume, 1e-5)
        self.assertEqual(len(coupon.Solids), 1)
        self.assertLess(coupon.Volume, 500)
        self.assertEqual(doc.CornerSupportFitCoupon.InstalledParent, doc.BaseLeft)
        self.assertIn("DETACHED", doc.CornerSupportFitCoupon.TestScope)

    def test_corner_support_saved_radius_edit_revert_and_v20_preservation(self):
        doc, sheet = self.doc, self.doc.Parameters
        names = ("BaseLeft", "CornerSupportFitCoupon", "CornerNotchSupport")
        original_shapes = {name: doc.getObject(name).Shape.copy() for name in names}
        cell = sheet.getCellFromAlias("CornerSupportRadius")
        original = sheet.getContents(cell)
        try:
            sheet.set(cell, "=3.3 mm")
            doc.recompute()
            self.assertAlmostEqual(doc.CornerNotchSupport.Radius.Value, 3.3)
            self.assertGreater(doc.BaseLeft.Shape.Volume, original_shapes["BaseLeft"].Volume)
            with tempfile.TemporaryDirectory(prefix="acer-corner-test-") as directory:
                path = Path(directory) / "corner.FCStd"
                doc.saveCopy(str(path))
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    self.assertAlmostEqual(copy.CornerNotchSupport.Radius.Value, 3.3)
                    copy.Parameters.set(copy.Parameters.getCellFromAlias("CornerSupportRadius"), original)
                    copy.recompute()
                    copy.save()
                finally:
                    App.closeDocument(copy.Name)
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    for name, before in original_shapes.items():
                        after = copy.getObject(name).Shape
                        self.assertTrue(after.isValid())
                        self.assertLess(before.cut(after).Volume, 1e-5, name)
                        self.assertLess(after.cut(before).Volume, 1e-5, name)
                finally:
                    App.closeDocument(copy.Name)
        finally:
            sheet.set(cell, original)
            doc.recompute()
        previous = App.openDocument(str(ROOT / "v20/acer-homelab.FCStd"))
        try:
            for a, b in ((previous.BaseLeft.Shape, doc.BaseLeft.Shape),
                         (doc.BaseLeft.Shape, previous.BaseLeft.Shape)):
                self.assertLess(difference_outside(a, b, doc.CornerNotchSupport.Shape).Volume, 1e-5)
            objects = [*previous.PrintedParts.Group, *previous.MetalInserts.Group,
                       *previous.FitTests.Group, previous.Body, previous.Body001]
            objects += [obj for obj in previous.Hardware.Group if "Shape" in obj.PropertiesList]
            allowed = Part.makeCompound([doc.FanCasingRest.Shape, doc.UsbFarEdgeSeat.Shape,
                                         doc.AudioFarEdgeSeat.Shape, doc.UsbBoardWallRelief.Shape])
            for a, b in ((previous.BaseRight.Shape, doc.BaseRight.Shape),
                         (doc.BaseRight.Shape, previous.BaseRight.Shape)):
                self.assertLess(difference_outside(a, b, allowed).Volume, 1e-5)
            for name in {obj.Name for obj in objects} - {"BaseLeft", "BaseRight"}:
                before, after = global_shape(previous.getObject(name)), global_shape(doc.getObject(name))
                self.assertLess(before.cut(after).Volume, 1e-5, name)
                self.assertLess(after.cut(before).Volume, 1e-5, name)
            for path in (ROOT / "v20/print").glob("*.stl"):
                if path.name.startswith(("01-", "02-")):
                    continue
                current = OUTPUT / "print" / path.name
                if path.read_bytes() == current.read_bytes():
                    continue
                before, after = Mesh.Mesh(str(path)), Mesh.Mesh(str(current))
                self.assertEqual(before.CountFacets, after.CountFacets, path.name)
                self.assertAlmostEqual(before.Volume, after.Volume, delta=0.001, msg=path.name)
                self.assertEqual({tuple(round(v, 5) for v in p.Vector) for p in before.Points},
                                 {tuple(round(v, 5) for v in p.Vector) for p in after.Points}, path.name)
        finally:
            App.closeDocument(previous.Name)

    def test_component_seats_add_real_bearing_and_stable_open_skeletons(self):
        doc, sheet = self.doc, self.doc.Parameters
        hardware = [doc.Body, doc.Body001] + [o for o in doc.Hardware.Group if "Shape" in o.PropertiesList]
        for prefix, seat_name, target_names, standalone in (
                ("Fan", "FanCasingRest", ("BlowerFan", "FanCover", "FanImpeller", "FanHub"), "fan"),
                ("Usb", "UsbFarEdgeSeat", ("UsbDaughterboard", "DaughterUsbSocket"), "usb-daughterboard"),
                ("Audio", "AudioFarEdgeSeat", ("AudioDaughterboard", "DaughterAudioJack"), "audio-daughterboard")):
            fixture = doc.getObject(prefix + "AlignmentSkeleton")
            seats = [doc.getObject(f"Estimated{prefix}Mount{i}") for i in range(2)] + [doc.getObject(seat_name)]
            targets = [doc.getObject(name) for name in target_names]
            contact_points = []
            with self.subTest(component=prefix):
                for seat in seats:
                    self.assertAlmostEqual(seat.Shape.BoundBox.ZMax, 0)
                    self.assertGreater(seat.Shape.common(doc.BaseRight.Shape).Volume, 1)
                    probe = seat.Shape.common(doc.BaseRight.Shape)
                    probe.translate(App.Vector(0, 0, 0.01))
                    bearing = probe.common(targets[0].Shape)
                    self.assertGreater(bearing.Volume / 0.01, 5)
                    contact_points.extend((v.x, v.y) for v in bearing.tessellate(0.01)[0])
                for target in targets:
                    centre = sum((s.CenterOfMass * s.Volume for s in target.Shape.Solids),
                                 App.Vector()) / target.Shape.Volume
                    self.assertGreater(support_hull_margin(contact_points, centre), 0.1, target.Name)
                    self.assertLess(fixture.Shape.common(target.Shape).Volume, 1e-5)
                for target in hardware:
                    shape = global_shape(target)
                    self.assertLess(seats[-1].Shape.common(shape).Volume, 1e-5, target.Name)
                    if target is targets[0]:
                        continue
                    required = sheet.PipePlasticClearance.Value if target is doc.Body001 else 0.1
                    self.assertGreater(seats[-1].Shape.distToShape(shape)[0], required, target.Name)
                self.assertTrue(fixture.Shape.isValid())
                self.assertEqual(len(fixture.Shape.Solids), 1)
                bounds = fixture.Shape.BoundBox
                self.assertAlmostEqual(bounds.ZMin, sheet.FloorZ.Value)
                self.assertAlmostEqual(bounds.ZMax, 0)
                self.assertLess(fixture.Shape.Volume, bounds.XLength * bounds.YLength * bounds.ZLength * 0.25)
                bed_faces = [f for f in fixture.Shape.Faces
                             if f.BoundBox.ZLength < 1e-6
                             and abs(f.BoundBox.ZMin - sheet.FloorZ.Value) < 1e-6]
                bed_columns = Part.makeCompound([f.extrude(App.Vector(0, 0, bounds.ZLength + 0.1))
                                                for f in bed_faces])
                self.assertLess(fixture.Shape.cut(bed_columns).Volume, 1e-5)
                self.assertNotIn(fixture, doc.PrintedParts.Group)
                self.assertFalse(fixture.Visibility)
                for i, seat in enumerate(seats[:2]):
                    bore = doc.getObject(f"{prefix}AlignmentSkeletonClearance{i}")
                    self.assertAlmostEqual(bore.Placement.Base.x, seat.Placement.Base.x)
                    self.assertAlmostEqual(bore.Placement.Base.y, seat.Placement.Base.y)
                    self.assertLess(bore.Shape.common(fixture.Shape).Volume, 1e-5)
                native = App.openDocument(str(OUTPUT / f"{standalone}-alignment-skeleton.FCStd"))
                try:
                    native.recompute()
                    actual = native.getObject(fixture.Name).Shape
                    self.assertLess(actual.cut(fixture.Shape).Volume, 1e-5)
                    self.assertLess(fixture.Shape.cut(actual).Volume, 1e-5)
                    self.assertIsNotNone(native.getObject("Parameters"))
                    self.assertIsNone(native.getObject("Body"))
                    self.assertIsNone(native.getObject("MetalInserts"))
                finally:
                    App.closeDocument(native.Name)

    def test_component_seats_saved_edit_reopen_revert_and_v21_preservation(self):
        doc, sheet = self.doc, self.doc.Parameters
        names = ("BaseRight", "FanCasingRest", "UsbFarEdgeSeat", "AudioFarEdgeSeat",
                 "FanAlignmentSkeleton", "UsbAlignmentSkeleton", "AudioAlignmentSkeleton")
        before = {name: doc.getObject(name).Shape.copy() for name in names}
        values = {alias: sheet.getContents(sheet.getCellFromAlias(alias))
                  for alias in ("FanRestRadius", "DaughterSeatWidth")}
        try:
            for alias, value in (("FanRestRadius", "=2.7 mm"), ("DaughterSeatWidth", "=2.4 mm")):
                sheet.set(sheet.getCellFromAlias(alias), value)
            doc.recompute()
            for name in names:
                self.assertTrue(doc.getObject(name).Shape.isValid(), name)
                self.assertGreater(doc.getObject(name).Shape.Volume, before[name].Volume, name)
            with tempfile.TemporaryDirectory(prefix="acer-component-seats-") as directory:
                path = Path(directory) / "seats.FCStd"
                doc.saveCopy(str(path))
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    self.assertAlmostEqual(copy.FanCasingRest.Radius.Value, 2.7)
                    self.assertAlmostEqual(copy.UsbFarEdgeSeat.Length.Value, 2.4)
                    for alias, value in values.items():
                        copy.Parameters.set(copy.Parameters.getCellFromAlias(alias), value)
                    copy.recompute()
                    copy.save()
                finally:
                    App.closeDocument(copy.Name)
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    for name, shape in before.items():
                        actual = copy.getObject(name).Shape
                        self.assertTrue(actual.isValid(), name)
                        self.assertLess(shape.cut(actual).Volume, 1e-5, name)
                        self.assertLess(actual.cut(shape).Volume, 1e-5, name)
                finally:
                    App.closeDocument(copy.Name)
        finally:
            for alias, value in values.items():
                sheet.set(sheet.getCellFromAlias(alias), value)
            doc.recompute()
        previous = App.openDocument(str(ROOT / "v21/acer-homelab.FCStd"))
        try:
            allowed = Part.makeCompound([doc.FanCasingRest.Shape, doc.UsbFarEdgeSeat.Shape,
                                         doc.AudioFarEdgeSeat.Shape, doc.UsbBoardWallRelief.Shape])
            self.assertLess(difference_outside(previous.BaseRight.Shape, doc.BaseRight.Shape,
                                               doc.UsbBoardWallRelief.Shape).Volume, 1e-5)
            self.assertLess(difference_outside(doc.BaseRight.Shape, previous.BaseRight.Shape, allowed).Volume, 1e-5)
            objects = [*previous.PrintedParts.Group, *previous.FitTests.Group, *previous.MetalInserts.Group,
                       previous.Body, previous.Body001]
            objects += [o for o in previous.Hardware.Group if "Shape" in o.PropertiesList]
            for name in {o.Name for o in objects} - {"BaseRight"}:
                a, b = global_shape(previous.getObject(name)), global_shape(doc.getObject(name))
                self.assertLess(a.cut(b).Volume, 1e-5, name)
                self.assertLess(b.cut(a).Volume, 1e-5, name)
        finally:
            App.closeDocument(previous.Name)

    def test_usb_wall_gap_and_skeleton_use_finished_case_geometry_without_moving_hardware(self):
        doc, sheet = self.doc, self.doc.Parameters
        board = doc.UsbDaughterboard.Shape
        b = board.BoundBox
        wall = doc.BaseRight.Shape.common(Part.makeBox(4, b.YLength, b.ZLength,
                                                      App.Vector(b.XMax, b.YMin, b.ZMin)))
        self.assertAlmostEqual(wall.distToShape(board)[0], sheet.UsbBoardWallClearance.Value)
        insertion = Part.makeBox(sheet.UsbBoardWallClearance.Value, b.YLength, sheet.WallTop.Value + 1,
                                 App.Vector(b.XMax, b.YMin, 0))
        self.assertLess(insertion.common(doc.BaseRight.Shape).Volume, 1e-5)
        self.assertAlmostEqual(sheet.CaseX.Value + sheet.CaseLength.Value
                               - doc.UsbBoardWallRelief.Shape.BoundBox.XMax, 2.4)
        seat = doc.UsbFarEdgeSeat.Shape
        installed, fixture = seat.common(doc.BaseRight.Shape), seat.common(doc.UsbAlignmentSkeleton.Shape)
        self.assertLess(installed.cut(fixture).Volume, 1e-5)
        self.assertLess(fixture.cut(installed).Volume, 1e-5)
        probe = installed.copy()
        probe.translate(App.Vector(0, 0, 0.01))
        self.assertAlmostEqual(probe.common(board).Volume / 0.01, 92.5, places=4)
        self.assertLess(doc.UsbAlignmentSkeleton.Shape.common(doc.DaughterUsbWindow.Shape).Volume, 1e-5)
        previous = App.openDocument(str(ROOT / "v22/acer-homelab.FCStd"))
        try:
            for a, b in ((previous.BaseRight.Shape, doc.BaseRight.Shape),
                         (doc.BaseRight.Shape, previous.BaseRight.Shape)):
                self.assertLess(difference_outside(a, b, doc.UsbBoardWallRelief.Shape).Volume, 1e-5)
            for a, b in ((previous.UsbAlignmentSkeleton.Shape, doc.UsbAlignmentSkeleton.Shape),
                         (doc.UsbAlignmentSkeleton.Shape, previous.UsbAlignmentSkeleton.Shape)):
                self.assertLess(difference_outside(a, b, doc.DaughterUsbWindow.Shape).Volume, 1e-5)
            objects = [*previous.PrintedParts.Group, *previous.FitTests.Group, *previous.MetalInserts.Group,
                       previous.Body, previous.Body001]
            objects += [o for o in previous.Hardware.Group if "Shape" in o.PropertiesList]
            for name in {o.Name for o in objects} - {"BaseRight", "UsbAlignmentSkeleton"}:
                a, b = global_shape(previous.getObject(name)), global_shape(doc.getObject(name))
                self.assertLess(a.cut(b).Volume, 1e-5, name)
                self.assertLess(b.cut(a).Volume, 1e-5, name)
        finally:
            App.closeDocument(previous.Name)

    def test_usb_wall_clearance_saved_edit_reopen_revert(self):
        doc, sheet = self.doc, self.doc.Parameters
        cell = sheet.getCellFromAlias("UsbBoardWallClearance")
        value = sheet.getContents(cell)
        before = doc.BaseRight.Shape.copy()
        board = doc.UsbDaughterboard.Shape.copy()
        try:
            sheet.set(cell, "=0.8 mm")
            doc.recompute()
            self.assertLess(doc.BaseRight.Shape.Volume, before.Volume)
            self.assertLess(board.cut(doc.UsbDaughterboard.Shape).Volume, 1e-5)
            with tempfile.TemporaryDirectory(prefix="acer-usb-wall-") as directory:
                path = Path(directory) / "wall.FCStd"
                doc.saveCopy(str(path))
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    self.assertAlmostEqual(copy.UsbBoardWallRelief.Shape.BoundBox.XMax,
                                           board.BoundBox.XMax + 0.8)
                    copy.Parameters.set(copy.Parameters.getCellFromAlias("UsbBoardWallClearance"), value)
                    copy.recompute()
                    copy.save()
                finally:
                    App.closeDocument(copy.Name)
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    self.assertLess(before.cut(copy.BaseRight.Shape).Volume, 1e-5)
                    self.assertLess(copy.BaseRight.Shape.cut(before).Volume, 1e-5)
                finally:
                    App.closeDocument(copy.Name)
        finally:
            sheet.set(cell, value)
            doc.recompute()

    def test_detachable_feet_leave_base_halves_flat_for_printing(self):
        for name in ("BaseLeft", "BaseRight"):
            shape = self.doc.getObject(name).Shape
            self.assertAlmostEqual(shape.BoundBox.ZMin, -11, places=5)
            contact_area = sum(f.Area for f in shape.Faces
                               if f.BoundBox.ZLength < 1e-6 and abs(f.BoundBox.ZMin + 11) < 1e-6)
            self.assertGreater(contact_area, 20000)

    def test_exhaust_duct_floor_grows_from_supported_case_floor(self):
        duct = self.doc.ExhaustDuctFloor.Shape
        floor_top = self.doc.Parameters.FloorZ.Value + self.doc.Parameters.FloorThickness.Value
        self.assertLess(duct.BoundBox.ZMin, floor_top)
        bounds = duct.BoundBox
        support = Part.makeBox(bounds.XLength, bounds.YLength, 0.2,
                               App.Vector(bounds.XMin, bounds.YMin, floor_top - 0.2))
        self.assertAlmostEqual(self.doc.BaseRight.Shape.common(support).Volume, support.Volume, places=5)

    def test_io_notch_remains_open_to_the_top_without_a_printed_header(self):
        sheet = self.doc.Parameters
        top = sheet.WallTop.Value
        header = Part.makeBox(sheet.Wall.Value + 0.2, sheet.IoLength.Value, 0.4,
                              App.Vector(sheet.CaseX.Value - 0.1, sheet.IoY.Value, top - 0.2))
        self.assertLess(self.doc.BaseLeft.Shape.common(header).Volume, 1e-5)
        self.assertGreater(self.doc.MainIoWindow.Shape.BoundBox.ZMax, top)
        self.assertAlmostEqual(self.doc.IoPanelBlank.Shape.BoundBox.ZMax, top, places=5)

    def test_heat_pipe_has_positive_clearance_from_every_printed_part(self):
        pipe = global_shape(self.doc.Body001)
        for obj in self.doc.PrintedParts.Group:
            with self.subTest(part=obj.Name):
                self.assertGreaterEqual(obj.Shape.distToShape(pipe)[0],
                                        self.doc.Parameters.PipePlasticClearance.Value - 1e-5)

    def test_metal_screws_engage_inserts_and_clear_blind_ends_and_desk(self):
        sheet = self.doc.Parameters
        feet_bottom = min(obj.Shape.BoundBox.ZMin for obj in self.doc.PrintedParts.Group
                          if obj.Name.startswith("DetachableFoot"))
        hardware = [self.doc.Body, self.doc.Body001]
        hardware += [o for o in self.doc.Hardware.Group if "Shape" in o.PropertiesList]
        for insert in self.doc.MetalInserts.Group:
            if "Clamp" in insert.Name:
                seat = sheet.SeamX.Value - sheet.SeamHeadGrip.Value
                length = sheet.SeamScrewLength.Value
                bounds = insert.Shape.BoundBox
                engagement = min(seat + length, bounds.XMax) - max(seat, bounds.XMin)
                self.assertAlmostEqual(engagement, bounds.XLength, places=5)
                shank = Part.makeCylinder(1.5, length, App.Vector(seat, bounds.Center.y, bounds.Center.z),
                                          App.Vector(1, 0, 0))
                for obj in hardware:
                    with self.subTest(screw=insert.Name, hardware=obj.Name):
                        self.assertLess(shank.common(global_shape(obj)).Volume, 1e-5)
                relief = insert.HeatSetPocket
                axis = relief.Placement.Rotation.multVec(App.Vector(0, 0, 1))
                self.assertAlmostEqual(axis.x, 1, places=5)
                screw_relief = self.doc.getObject(insert.Name.replace("MetalInsert", "ScrewRelief"))
                self.assertGreaterEqual(screw_relief.Shape.BoundBox.XMax - (seat + length), 0.5)
        for i in range(4):
            seat = self.doc.getObject(f"FootCounterbore{i}").Shape.BoundBox.ZMax
            tip = seat + sheet.FootScrewLength.Value
            insert = self.doc.getObject(f"CaseFoot{i}MetalInsert").Shape.BoundBox
            relief = self.doc.getObject(f"CaseFoot{i}ScrewRelief").Shape.BoundBox
            self.assertAlmostEqual(min(tip, insert.ZMax) - max(seat, insert.ZMin), insert.ZLength, places=5)
            self.assertGreaterEqual(relief.ZMax - tip, 0.5)
            self.assertGreaterEqual(seat - sheet.ScrewHeadHeight.Value - feet_bottom,
                                    sheet.MinimumDeskClearance.Value - 1e-5)

    def test_native_materials_colour_the_visible_pipe_boards_and_metal_inserts(self):
        expected = ((self.doc.Body001, (0.78, 0.43, 0.20)),
                    (self.doc.AdditivePipe, (0.78, 0.43, 0.20)),
                    (self.doc.BaseLeft, (0.32, 0.34, 0.37)),
                    (self.doc.LidLeft, (0.40, 0.42, 0.45)))
        for obj, rgb in expected:
            for actual, value in zip(obj.NativeAppearance[0].DiffuseColor, rgb):
                self.assertAlmostEqual(actual, value, delta=1 / 255)
        for obj in self.doc.MetalInserts.Group:
            for actual, value in zip(obj.NativeAppearance[0].DiffuseColor, (0.83, 0.64, 0.22)):
                self.assertAlmostEqual(actual, value, delta=1 / 255)
            self.assertEqual(obj.Visibility, not obj.LidComponent)
        self.assertEqual(len(self.doc.Body.NativeAppearance), len(self.doc.Body.Shape.Faces))
        board_colours = [tuple(round(c, 2) for c in m.DiffuseColor[:3]) for m in self.doc.Body.NativeAppearance]
        self.assertIn((0.12, 0.42, 0.27), board_colours)
        self.assertIn((0.70, 0.73, 0.77), board_colours)
        with zipfile.ZipFile(OUTPUT / "acer-homelab.FCStd") as archive:
            document = ET.fromstring(archive.read("Document.xml"))
            gui = ET.fromstring(archive.read("GuiDocument.xml"))
            for obj in self.doc.Objects:
                if "NativeAppearance" not in obj.PropertiesList:
                    continue
                native = document.find(
                    f"./ObjectData/Object[@name='{obj.Name}']/Properties/Property[@name='NativeAppearance']/MaterialList")
                viewer = gui.find(
                    f".//ViewProvider[@name='{obj.Name}']/Properties/Property[@name='ShapeAppearance']/MaterialList")
                with self.subTest(part=obj.Name):
                    self.assertIsNotNone(viewer)
                    self.assertEqual(viewer.get("version"), native.get("version"))
                    self.assertNotEqual(viewer.get("file"), native.get("file"))
                    self.assertEqual(archive.read(viewer.get("file")), archive.read(native.get("file")))
                    self.assertIn(viewer.get("file"), archive.namelist())

    def test_recolouring_does_not_restore_stale_saved_material_bytes(self):
        with tempfile.TemporaryDirectory(prefix="acer-colour-test-") as directory:
            path = Path(directory) / "colours.FCStd"
            doc = App.newDocument("ColourPersistenceTest")
            try:
                obj = doc.addObject("Part::Feature", "ColourProbe")
                obj.Shape = Part.makeBox(1, 1, 1)
                obj.Visibility = True
                set_appearance(obj, (1, 0, 0))
                doc.recompute()
                doc.saveAs(str(path))
                write_gui_state(path, doc, read_gui_state(OUTPUT / "acer-homelab.FCStd"))
                old_state = read_gui_state(path)
                set_appearance(obj, (0, 0, 1))
                doc.save()
                write_gui_state(path, doc, old_state)
            finally:
                App.closeDocument(doc.Name)
            restored = App.openDocument(str(path))
            try:
                self.assertEqual(tuple(restored.ColourProbe.NativeAppearance[0].DiffuseColor[:3]), (0, 0, 1))
                with zipfile.ZipFile(path) as archive:
                    gui = ET.fromstring(archive.read("GuiDocument.xml"))
                    node = gui.find(".//Property[@name='ShapeAppearance']/MaterialList")
                    document = ET.fromstring(archive.read("Document.xml"))
                    native = document.find(".//Property[@name='NativeAppearance']/MaterialList")
                    self.assertEqual(node.get("version"), native.get("version"))
                    self.assertNotEqual(node.get("file"), native.get("file"))
                    self.assertEqual(archive.read(node.get("file")), archive.read(native.get("file")))
            finally:
                App.closeDocument(restored.Name)

    def test_insert_references_overlap_only_the_intended_heat_set_band(self):
        self.assertGreater(len(self.doc.MetalInserts.Group), 0)
        hardware = [self.doc.Body, self.doc.Body001]
        hardware += [o for o in self.doc.Hardware.Group if "Shape" in o.PropertiesList]
        for metal in self.doc.MetalInserts.Group:
            self.assertNotIn(metal, self.doc.PrintedParts.Group)
            self.assertTrue(metal.Shape.isValid())
            self.assertEqual(len(metal.Shape.Solids), 1)
            allowed = heat_set_melt_band(metal)
            total = 0
            for obj in self.doc.PrintedParts.Group:
                overlap = metal.Shape.common(obj.Shape)
                total += overlap.Volume
                with self.subTest(insert=metal.Name, plastic=obj.Name):
                    self.assertLess(overlap.cut(allowed).Volume, 1e-5)
            self.assertGreater(total, 0)
            for obj in hardware:
                with self.subTest(insert=metal.Name, electronics=obj.Name):
                    self.assertLess(metal.Shape.common(global_shape(obj)).Volume, 1e-5)
        metal = self.doc.MeasuredBoardMount0MetalInsert
        previous = App.Placement(metal.Placement.Base, metal.Placement.Rotation)
        try:
            metal.Placement.Base.x += 0.5
            self.doc.recompute()
            overlap = metal.Shape.common(self.doc.BaseLeft.Shape)
            self.assertGreater(overlap.cut(heat_set_melt_band(metal)).Volume, 1e-5)
        finally:
            metal.Placement = previous
            self.doc.recompute()

    def test_abs_insert_coupon_has_open_bores_and_solid_blind_floors(self):
        for size in (2, 3):
            for i in range(5):
                pocket = self.doc.getObject(f"CouponM{size}Sample{i}InsertPocket").Shape
                relief = self.doc.getObject(f"CouponM{size}Sample{i}ScrewRelief").Shape
                with self.subTest(size=size, sample=i):
                    self.assertLess(self.doc.FastenerCoupon.Shape.common(pocket).Volume, 1e-5)
                    bounds = relief.BoundBox
                    floor = Part.makeCylinder(0.5, 0.2,
                                               App.Vector(bounds.Center.x, bounds.Center.y, bounds.ZMin - 0.2))
                    self.assertAlmostEqual(self.doc.FastenerCoupon.Shape.common(floor).Volume,
                                           floor.Volume, places=5)

    def test_skeleton_is_compatible_with_the_frozen_v5_fit_print(self):
        previous = App.openDocument(str(ROOT / "v5/motherboard-alignment-skeleton.FCStd"))
        try:
            before = previous.AlignmentSkeleton.Shape
            after = self.doc.AlignmentSkeleton.Shape
            self.assertLess(before.cut(after).Volume, 1e-5)
            self.assertLess(after.cut(before).Volume, 1e-5)
        finally:
            App.closeDocument(previous.Name)

    def test_spreadsheet_edit_recomputes_native_geometry(self):
        sheet = self.doc.Parameters
        cell = sheet.getCellFromAlias("LidThickness")
        previous = sheet.getContents(cell)
        original_lids = [self.doc.LidLeft.Shape.copy(), self.doc.LidRight.Shape.copy()]
        original_grille_width = self.doc.FanGrille0.Length.Value
        try:
            sheet.set(cell, "=4 mm")
            self.doc.recompute()
            self.assertAlmostEqual(self.doc.LidPlate.Height.Value, 4)
            self.assertAlmostEqual(self.doc.LidLeft.Shape.BoundBox.ZMax, 22)
            self.assertTrue(self.doc.LidLeft.Shape.isValid())
            self.assertTrue(self.doc.LidRight.Shape.isValid())
        finally:
            sheet.set(cell, previous)
            self.doc.recompute()
        self.assertAlmostEqual(self.doc.FanGrille0.Length.Value, original_grille_width, places=5)
        for original, obj in zip(original_lids, (self.doc.LidLeft, self.doc.LidRight)):
            with self.subTest(lid=obj.Name):
                self.assertLess(original.cut(obj.Shape).Volume, 1e-5)
                self.assertLess(obj.Shape.cut(original).Volume, 1e-5)

    def test_seam_laps_block_straight_through_openings(self):
        sheet = self.doc.Parameters
        x = sheet.SeamX.Value
        base = self.doc.BaseLeft.Shape.fuse(self.doc.BaseRight.Shape)
        lid = self.doc.LidLeft.Shape.fuse(self.doc.LidRight.Shape)
        for dx in (0.1, 0.5, 1.5, 2.9, 3.2, 5.9):
            with self.subTest(offset=dx):
                for shape, z in ((base, sheet.FloorZ.Value), (lid, sheet.WallTop.Value)):
                    ray = Part.makeBox(0.1, 0.1, 5, App.Vector(x + dx, 150, z - 1))
                    remaining = (min(sheet.FloorThickness.Value, sheet.LidThickness.Value)
                                 - sheet.JointClearance.Value - 2 * sheet.PrintLayerHeight.Value)
                    self.assertGreaterEqual(shape.common(ray).Volume, 0.01 * remaining - 1e-6)
                for y in (sheet.CaseY.Value, sheet.CaseY.Value + sheet.CaseWidth.Value - sheet.Wall.Value):
                    ray = Part.makeBox(0.1, sheet.Wall.Value, 0.1, App.Vector(x + dx, y, 5))
                    self.assertGreater(base.common(ray).Volume, 0.012)
        for part in (self.doc.BaseScarf, self.doc.LidScarf):
            self.assertAlmostEqual(part.Xmax.Value, part.Ymax.Value, places=5)
            self.assertAlmostEqual(part.X2max.Value, 0, places=5)
        floor_top = sheet.FloorZ.Value + sheet.FloorThickness.Value
        lip_y = sheet.CaseY.Value + sheet.Wall.Value + sheet.FitClearance.Value
        for dx in (0.02, 0.12, 0.24):
            for shape, y, width, z in (
                (base, sheet.CaseY.Value, sheet.Wall.Value, floor_top + 0.02),
                (base, sheet.CaseY.Value + sheet.CaseWidth.Value - sheet.Wall.Value,
                 sheet.Wall.Value, floor_top + 0.02),
                (lid, lip_y, sheet.LipThickness.Value, sheet.WallTop.Value - 0.03),
            ):
                ray = Part.makeBox(0.01, width, 0.01, App.Vector(x + dx, y, z))
                self.assertGreater(shape.common(ray).Volume, 0.00007)
        self.assertLess(base.common(lid).Volume, 1e-5)

    def test_horizontal_clamps_and_driver_access_are_unobstructed_before_hardware(self):
        for name in ("Base", "Lid"):
            parts = (self.doc.getObject(name + "Left"), self.doc.getObject(name + "Right"))
            for i in range(2):
                for suffix in ("ScrewEnvelope", "HeadEnvelope", "DriverAccess"):
                    obj = self.doc.getObject(name + f"Clamp{i}" + suffix)
                    for part in parts:
                        with self.subTest(tool=obj.Name, part=part.Name):
                            self.assertLess(obj.Shape.common(part.Shape).Volume, 1e-5)
        self.assertFalse(any("joiner" in obj.Label.lower() for obj in self.doc.PrintedParts.Group))
        for name in ("BaseSpliceHole00", "LidSpliceHole00"):
            self.assertIsNone(self.doc.getObject(name))

    def test_seam_coupon_reproduces_the_real_joint_and_horizontal_bores(self):
        x = self.doc.Parameters.SeamX.Value
        crop = Part.makeBox(30, 24, 19, App.Vector(x - 14, -12, -11))
        for name in ("Left", "Right"):
            sample = self.doc.getObject("Sample" + name).Shape
            actual = self.doc.getObject("Base" + name).Shape.common(crop)
            with self.subTest(side=name):
                self.assertLess(sample.cut(actual).Volume, 1e-5)
                self.assertLess(actual.cut(sample).Volume, 1e-5)
                self.assertTrue(sample.isValid())
                self.assertEqual(len(sample.Solids), 1)

    def test_seam_parameter_edit_reverts_exact_native_solids(self):
        sheet = self.doc.Parameters
        originals = {name: self.doc.getObject(name).Shape.copy()
                     for name in ("BaseLeft", "BaseRight", "LidLeft", "LidRight",
                                  "LidSampleLeft", "LidSampleRight")}
        aliases = {"JointClearance": "=0.35 mm", "LapWidth": "=7 mm",
                   "SeamHeadGrip": "=6.5 mm", "PrintLayerHeight": "=0.28 mm",
                   "LipDepth": "=2.4 mm", "LidThickness": "=3.4 mm"}
        saved = {alias: sheet.getContents(sheet.getCellFromAlias(alias)) for alias in aliases}
        try:
            for alias, value in aliases.items():
                sheet.set(sheet.getCellFromAlias(alias), value)
            self.doc.recompute()
            for name in originals:
                shape = self.doc.getObject(name).Shape
                self.assertTrue(shape.isValid())
                self.assertEqual(len(shape.Solids), 1)
            self.assertAlmostEqual(self.doc.BaseClamp0HeadBoss.Length.Value, 6.85)
            self.assertAlmostEqual(self.doc.BaseScarfClearance.X2max.Value, 0.56)
        finally:
            for alias, value in saved.items():
                sheet.set(sheet.getCellFromAlias(alias), value)
            self.doc.recompute()
        for name, before in originals.items():
            after = self.doc.getObject(name).Shape
            self.assertLess(before.cut(after).Volume, 1e-5)
            self.assertLess(after.cut(before).Volume, 1e-5)

    def test_clamp_datum_stops_preserve_measured_hole_spacing_under_tightening(self):
        for name in ("Base", "Lid"):
            for i in range(2):
                head = self.doc.getObject(name + f"Clamp{i}HeadBoss").Shape
                receiver = self.doc.getObject(name + f"Clamp{i}InsertBoss").Shape
                with self.subTest(clamp=(name, i)):
                    self.assertAlmostEqual(head.BoundBox.XMax, receiver.BoundBox.XMin, places=5)
                    self.assertAlmostEqual(head.distToShape(receiver)[0], 0, places=5)
                    self.assertLess(head.common(receiver).Volume, 1e-5)

    def test_wall_and_lip_laps_grow_without_horizontal_cantilever_starts(self):
        for name in ("Base", "Lid", "Sample"):
            part = self.doc.getObject(name + "Left").Shape.copy()
            if name == "Lid":
                part.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
            part.translate(App.Vector(0, 0, -part.BoundBox.ZMin))
            unsupported = [face for face in part.Faces
                           if face.BoundBox.ZLength < 1e-6 and face.BoundBox.ZMin > 0.01
                           and face.BoundBox.XMin >= self.doc.Parameters.SeamX.Value - 0.01
                           and face.BoundBox.XMax <= (self.doc.Parameters.SeamX.Value
                                                     + self.doc.Parameters.LapWidth.Value + 0.01)
                           and face.BoundBox.YLength <= max(self.doc.Parameters.Wall.Value,
                                                          self.doc.Parameters.LipThickness.Value) / 2 + 0.01
                           and face.normalAt(0, 0).z < -0.99]
            with self.subTest(part=name):
                self.assertFalse([(face.Area, face.BoundBox) for face in unsupported])
            for i in range(2):
                lap = self.doc.getObject(name + f"WallLap{i}")
                self.assertAlmostEqual(lap.X2max.Value, 0)
                self.assertAlmostEqual(lap.Xmax.Value, lap.Ymax.Value)
        self.assertAlmostEqual(self.doc.LidWallLap0.Ymax.Value, self.doc.Parameters.LipDepth.Value
                               + self.doc.Parameters.JointClearance.Value)

    def test_sloped_joints_clear_independently_phased_layer_steps(self):
        sheet = self.doc.Parameters
        h = sheet.PrintLayerHeight.Value
        seam = sheet.SeamX.Value
        floor = sheet.FloorZ.Value
        top = sheet.WallTop.Value
        regions = (
            ("Base", 150, [floor + d for d in (0.6, 1, 1.5, 2, 2.4)]),
            ("Sample", -7, [floor + d for d in (0.6, 1, 1.5, 2, 2.4)]),
            ("Lid", 150, [top + d for d in (0.6, 1, 1.5, 2, 2.4)]),
            ("Base", -10, [-7.4, -6, -4, -3]),
            ("Base", 228, [-7.4, -6, -4, -3]),
            ("Sample", -10, [-7.4, -6, -4, -3]),
            ("Lid", -7.2, [top - d for d in (0.4, 0.8, 1.2, 1.6)]),
            ("Lid", 225.2, [top - d for d in (0.4, 0.8, 1.2, 1.6)]),
            ("LidSample", -10, [top + d for d in (0.6, 1, 1.5, 2, 2.4)]),
            ("LidSample", -7.2, [top - d for d in (0.4, 0.8, 1.2, 1.6)]),
        )
        for name, y, heights in regions:
            for z in heights:
                # Project a +/- one-layer slab: a conservative envelope of any
                # slice phase, without assuming matching half-layer heights.
                slab = Part.makeBox(20, 0.01, 2 * h, App.Vector(seam - 2, y, z - h))
                left = self.doc.getObject(name + "Left").Shape.common(slab)
                right = self.doc.getObject(name + "Right").Shape.common(slab)
                with self.subTest(part=name, y=y, z=z):
                    self.assertGreater(left.Volume, 0)
                    self.assertGreater(right.Volume, 0)
                    gap = right.BoundBox.XMin - left.BoundBox.XMax
                    self.assertGreaterEqual(gap, sheet.JointClearance.Value - 1e-5)

    def test_layer_relief_keeps_v8_mounting_and_clamp_datums(self):
        previous = App.openDocument(str(ROOT / "v8/acer-homelab.FCStd"))
        try:
            for name in ("Base", "Lid"):
                left = self.doc.getObject(name + "Left").Shape
                old_left = previous.getObject(name + "Left").Shape
                io_tools = changed_base_regions(previous, self.doc)
                self.assertLess(difference_outside(left, old_left, io_tools).Volume, 1e-5)
                self.assertLess(difference_outside(old_left, left, io_tools).Volume, 1e-5)
                for i in range(2):
                    for suffix in ("HeadBoss", "InsertBoss", "InsertPocket", "ScrewEnvelope"):
                        obj_name = name + f"Clamp{i}" + suffix
                        actual = self.doc.getObject(obj_name).Shape
                        expected = previous.getObject(obj_name).Shape
                        self.assertLess(actual.cut(expected).Volume, 1e-5)
                        self.assertLess(expected.cut(actual).Volume, 1e-5)
        finally:
            App.closeDocument(previous.Name)

    def test_lid_coupons_exactly_reproduce_the_front_lip_and_clamp(self):
        sheet = self.doc.Parameters
        depth = max(sheet.SeamBossHeight.Value, sheet.LipDepth.Value)
        crop = Part.makeBox(30, 24, depth + sheet.LidThickness.Value,
                            App.Vector(sheet.SeamX.Value - 14, sheet.CaseY.Value,
                                       sheet.WallTop.Value - depth))
        for side in ("Left", "Right"):
            sample = self.doc.getObject("LidSample" + side).Shape
            actual = self.doc.getObject("Lid" + side).Shape.common(crop)
            with self.subTest(side=side):
                self.assertTrue(sample.isValid())
                self.assertEqual(len(sample.Solids), 1)
                self.assertLess(sample.cut(actual).Volume, 1e-5)
                self.assertLess(actual.cut(sample).Volume, 1e-5)
                self.assertLess(sample.Volume, self.doc.getObject("Lid" + side).Shape.Volume * 0.02)
                if side == "Right":
                    self.assertLess(sample.common(self.doc.LidClamp0InsertPocket.Shape).Volume, 1e-5)
                self.assertLess(sample.common(self.doc.LidClamp0ScrewEnvelope.Shape).Volume, 1e-5)
                self.assertLess(sample.common(self.doc.LidClamp0DriverAccess.Shape).Volume, 1e-5)

    def test_lid_coupon_meshes_print_with_the_exterior_plate_down(self):
        for side in ("Left", "Right"):
            expected_shape = self.doc.getObject("LidSample" + side).Shape.copy()
            expected_shape.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
            bounds = expected_shape.BoundBox
            expected_shape.translate(App.Vector(-bounds.XMin, -bounds.YMin, -bounds.ZMin))
            expected = MeshPart.meshFromShape(Shape=expected_shape, LinearDeflection=0.1,
                                              AngularDeflection=0.2, Relative=False)
            actual = Mesh.Mesh(str(OUTPUT / "print" / f"12-lid-seam-coupon-{side.lower()}.3mf"))
            with self.subTest(side=side):
                self.assertEqual(actual.CountPoints, expected.CountPoints)
                for point in actual.Points:
                    self.assertLess(min((point.Vector - other.Vector).Length for other in expected.Points),
                                    0.001)
                self.assertAlmostEqual(actual.BoundBox.ZMin, 0, places=5)

    def test_card_dc_revision_preserves_v12_except_documented_mount_regions(self):
        previous = App.openDocument(str(ROOT / "v12/acer-homelab.FCStd"))
        try:
            parts = [*self.doc.PrintedParts.Group, *self.doc.MetalInserts.Group,
                     self.doc.Body, self.doc.Body001, self.doc.AlignmentSkeleton]
            for obj in parts:
                if (obj.Name in ("BaseLeft", "BaseRight", "IoPanel", "DcJackStrap", "DcInternalCradle",
                                 "EstimatedSsdMountMetalInsert")
                        or obj.Name.startswith(("DcJackCradle", "DcPanelLug", "SsdMount22", "WifiMount", "CornerNotchSupport"))):
                    continue
                before = global_shape(previous.getObject(obj.Name))
                after = global_shape(obj)
                with self.subTest(part=obj.Name):
                    self.assertLess(before.cut(after).Volume, 1e-5)
                    self.assertLess(after.cut(before).Volume, 1e-5)
            io_regions = changed_base_regions(previous, self.doc)
            before, after = previous.BaseLeft.Shape, self.doc.BaseLeft.Shape
            self.assertLess(difference_outside(before, after, io_regions).Volume, 1e-5)
            self.assertLess(difference_outside(after, before, io_regions).Volume, 1e-5)
        finally:
            App.closeDocument(previous.Name)

    def test_ssd_edge_cradle_is_supported_open_and_retains_the_existing_mount(self):
        doc, sheet = self.doc, self.doc.Parameters
        board = doc.SsdEnvelope.Shape
        for i in range(2):
            seat = doc.getObject(f"SsdEdgeSeat{i}").Shape
            guide = doc.getObject(f"SsdEdgeGuide{i}").Shape
            self.assertLess(seat.BoundBox.ZMin, sheet.FloorZ.Value + sheet.FloorThickness.Value)
            self.assertAlmostEqual(seat.BoundBox.ZMax, board.BoundBox.ZMin, places=5)
            self.assertLess(seat.common(board).Volume, 1e-5)
            top = max((f for f in seat.Faces if f.BoundBox.ZLength < 1e-6),
                      key=lambda f: f.BoundBox.ZMin)
            bottom = min((f for f in board.Faces if f.BoundBox.ZLength < 1e-6),
                         key=lambda f: f.BoundBox.ZMin)
            self.assertGreater(top.common(bottom).Area, 10)
            self.assertAlmostEqual(guide.distToShape(board)[0], sheet.CardGuideClearance.Value, places=5)
            self.assertLess(seat.common(global_shape(doc.Body)).Volume, 1e-5)
        channel = Part.makeBox(sheet.SsdWidth.Value - 2 * sheet.SsdRailEdgeSeat.Value,
                               sheet.SsdLength.Value - 19, 3,
                               App.Vector(sheet.SsdX.Value + sheet.SsdRailEdgeSeat.Value,
                                          sheet.SsdY.Value + 10, sheet.SsdSeatZ.Value - 3))
        self.assertLess(channel.common(doc.BaseLeft.Shape).Volume, 1e-5)
        hole, insert = doc.SsdMountHole, doc.SsdMount2242MetalInsert
        self.assertAlmostEqual(hole.Placement.Base.x, insert.Shape.BoundBox.Center.x, places=5)
        self.assertAlmostEqual(hole.Placement.Base.y, insert.Shape.BoundBox.Center.y, places=5)
        self.assertLess(doc.SsdRetainingScrew.Shape.common(board).Volume, 1e-5)
        self.assertLess(doc.SsdRetainingScrew.Shape.common(doc.BaseLeft.Shape).Volume, 1e-5)

    def test_wifi_has_a_floor_supported_riser_not_a_floating_oem_post(self):
        doc, sheet = self.doc, self.doc.Parameters
        self.assertIsNone(doc.getObject("WifiOemStandoff"))
        for obj in (doc.WifiEnvelope, doc.WifiSocket, doc.WifiStandoff, doc.WifiRetainingScrew):
            self.assertIn(obj, doc.Hardware.Group)
            self.assertNotIn(obj, doc.PrintedParts.Group)
            self.assertTrue(obj.Shape.isValid())
            self.assertEqual(len(obj.Shape.Solids), 1)
            self.assertLess(obj.Shape.common(global_shape(doc.Body)).Volume, 1e-5)
        self.assertAlmostEqual(doc.WifiEnvelope.Shape.BoundBox.ZMin, sheet.WifiSeatZ.Value)
        self.assertAlmostEqual(doc.WifiStandoff.Shape.BoundBox.ZMax, sheet.WifiSeatZ.Value)
        self.assertLess(doc.WifiStandoff.Shape.distToShape(doc.WifiEnvelope.Shape)[0], 1e-5)
        self.assertLess(doc.WifiRetainingScrew.Shape.common(doc.WifiEnvelope.Shape).Volume, 1e-5)
        self.assertLess(doc.WifiRetainingScrew.Shape.common(doc.WifiStandoff.Shape).Volume, 1e-5)
        self.assertGreaterEqual(doc.WifiScrewShank.Shape.BoundBox.ZMin
                                - doc.WifiStandoffFemaleThread.Shape.BoundBox.ZMin, 0.5)
        self.assertIn("Do not drill", doc.WifiStandoff.MountingNote)
        self.assertGreater(doc.WifiMount.Shape.common(doc.BaseRight.Shape).Volume, 1)
        self.assertLess(doc.WifiStandoff.Shape.distToShape(doc.BaseRight.Shape)[0], 1e-5)
        self.assertLess(doc.WifiStandoff.Shape.common(doc.BaseRight.Shape).Volume, 1e-5)
        bearing_probe = doc.WifiStandoff.Shape.copy()
        bearing_probe.translate(App.Vector(0, 0, -0.01))
        self.assertGreater(bearing_probe.common(doc.BaseRight.Shape).Volume, 0.05)
        self.assertGreater(doc.WifiMount.Shape.distToShape(global_shape(doc.Body))[0], 2)
        self.assertGreaterEqual(doc.WifiMountScrewRelief.Shape.BoundBox.ZMin
                                - sheet.FloorZ.Value, sheet.InsertMinimumWall.Value)
        region = doc.WifiRetentionCouponRegion.Shape
        expected = doc.BaseRight.Shape.common(region)
        coupon = doc.WifiRetentionFitCoupon.Shape
        self.assertLess(expected.cut(coupon).Volume, 1e-5)
        self.assertLess(coupon.cut(expected).Volume, 1e-5)
        self.assertEqual(len(coupon.Solids), 1)
        self.assertLess(coupon.Volume, 1000)
        self.assertIn("DETACHED", doc.WifiRetentionFitCoupon.TestScope)
        self.assertEqual(doc.WifiSocket.MountedOn, doc.Body)

    def test_charging_jack_is_side_facing_captured_and_does_not_block_ethernet(self):
        doc, sheet = self.doc, self.doc.Parameters
        body = doc.DcJack.Shape
        self.assertGreater(body.BoundBox.XMax, 0)
        self.assertGreaterEqual(body.BoundBox.XMin, sheet.CaseX.Value - sheet.IoPanelThickness.Value - 1e-5)
        self.assertAlmostEqual(doc.BaseLeft.Shape.BoundBox.XMin, sheet.CaseX.Value)
        self.assertLess(body.BoundBox.YMax, sheet.EthernetY.Value)
        self.assertAlmostEqual(doc.DcJackBarrel.Placement.Rotation.multVec(App.Vector(0, 0, 1)).x, 1)
        self.assertLess(body.common(doc.BaseLeft.Shape).Volume, 1e-5)
        self.assertLess(body.common(doc.DcInternalCradle.Shape).Volume, 1e-5)
        self.assertGreater(doc.DcInternalCradle.Shape.distToShape(global_shape(doc.Body))[0], 0.1)
        self.assertLess(body.common(doc.DcJackStrap.Shape).Volume, 1e-5)
        self.assertLess(body.distToShape(doc.DcJackSeat.Shape)[0], 1e-5)
        for dx in (-0.5, 0.5):
            shifted = body.copy()
            shifted.translate(App.Vector(dx, 0, 0))
            self.assertGreater(shifted.common(doc.DcInternalCradle.Shape).Volume, 0.1)
        old_opening = Part.makeCylinder(4.5, sheet.Wall.Value, App.Vector(28, sheet.CaseY.Value, 5),
                                       App.Vector(0, 1, 0))
        self.assertAlmostEqual(old_opening.common(doc.BaseLeft.Shape).Volume, old_opening.Volume, places=5)
        access = doc.MainPort0Access.Shape
        for obj in (doc.BaseLeft, doc.IoPanel, doc.DcInternalCradle, doc.DcJackStrap):
            self.assertLess(access.common(obj.Shape).Volume, 1e-5)
        for obj in (doc.BaseLeft, doc.DcInternalCradle, doc.DcJackStrap):
            self.assertGreater(access.distToShape(obj.Shape)[0], 0.1)
        self.assertIn("NOT", doc.MainPort0.RepairStatus)

    def test_card_and_dc_parameters_survive_saved_edit_and_revert(self):
        sheet = self.doc.Parameters
        values = {"SsdWidth": "23 mm", "SsdThickness": "2.1 mm", "TabScrewLength": "6 mm",
                  "WifiSeatZ": "4.5 mm", "WifiLength": "32 mm",
                  "DcBodyY": "26 mm", "SsdSeatZ": "3 mm",
                  "SsdInsertionDepth": "2 mm", "SsdLength": "80 mm",
                  "SsdStandoffHeight": "7 mm", "SsdStandoffThreadDepth": "4.5 mm",
                  "SsdX": "11.5 mm", "SsdSocketInset": "4 mm", "SsdMountEndInset": "0.3 mm",
                  "SsdDriverDiameter": "7 mm", "SsdDriverLength": "35 mm",
                  "Rj45BenchPlugWidth": "12.8 mm",
                  "Rj45BenchCatchX": "8.5 mm", "Rj45BenchSeatZ": "4.8 mm",
                  "Rj45BenchEntryLength": "1.5 mm", "Rj45BenchEntryFlare": "0.6 mm"}
        originals = {name: sheet.getContents(sheet.getCellFromAlias(name)) for name in values}
        names = ("BaseLeft", "BaseRight", "WifiRetentionFitCoupon", "SsdEnvelope", "SsdRetainingScrew", "WifiEnvelope", "WifiSocket",
                 "WifiStandoff", "WifiRetainingScrew", "DcJack", "DcJackStrap", "IoPanel",
                 "DcInternalCradle", "SsdSocket", "Rj45BenchGuide", "Rj45BenchLid",
                 "Rj45BenchPlugBodyGauge", "DcFrameFitCoupon", "DcPodFitCoupon",
                 "Rj45BenchEntryFlare0", "Rj45BenchEntryFlare1", "Rj45BenchReleaseProbe",
                 "SsdRetentionFitCoupon", "SsdDriverAccess", "SsdStandoff")
        shapes = {name: self.doc.getObject(name).Shape.copy() for name in names}
        try:
            for name, value in values.items():
                sheet.set(sheet.getCellFromAlias(name), "=" + value)
            self.doc.recompute()
            for name in names:
                self.assertTrue(self.doc.getObject(name).Shape.isValid(), name)
            self.assertAlmostEqual(self.doc.WifiEnvelope.Shape.BoundBox.ZMin, 4.5)
            self.assertAlmostEqual(self.doc.WifiEnvelope.Shape.BoundBox.YMin,
                                   sheet.WifiY.Value + sheet.WifiInsertionDepth.Value - 32)
            self.assertAlmostEqual(self.doc.WifiMountHole.Placement.Base.y,
                                   sheet.WifiY.Value + sheet.WifiInsertionDepth.Value - 32 + sheet.WifiMountEndInset.Value)
            self.assertAlmostEqual(self.doc.DcPanelJackOpening.Placement.Base.y, 31)
            self.assertLess(self.doc.SsdScrewShank.Shape.common(self.doc.SsdEnvelope.Shape).Volume, 1e-5)
            self.assertGreater(self.doc.SsdMountHole.Shape.BoundBox.ZMax,
                               self.doc.SsdEnvelope.Shape.BoundBox.ZMax)
            self.assertAlmostEqual(self.doc.SsdEnvelope.Shape.BoundBox.YMin,
                                   sheet.SourceBoardHeight.Value - 4 - 2)
            self.assertAlmostEqual(self.doc.SsdEnvelope.Shape.BoundBox.ZMin, 3)
            self.assertLess(self.doc.SsdSocket.Shape.common(self.doc.SsdEnvelope.Shape).Volume, 1e-5)
            self.assertLess(self.doc.SsdRetainingScrew.Shape.common(self.doc.SsdRetentionFitCoupon.Shape).Volume, 1e-5)
            self.assertAlmostEqual(self.doc.SsdDriverAccess.Radius.Value, 3.5)
            self.assertAlmostEqual(self.doc.SsdDriverAccess.Shape.BoundBox.ZLength, 35)
            expected = self.doc.BaseLeft.Shape.common(self.doc.SsdRetentionCouponRegion.Shape)
            self.assertLess(expected.cut(self.doc.SsdRetentionFitCoupon.Shape).Volume, 1e-5)
            self.assertLess(self.doc.SsdRetentionFitCoupon.Shape.cut(expected).Volume, 1e-5)
            self.assertLess(self.doc.Rj45BenchGuide.Shape.common(self.doc.Rj45BenchPlugBodyGauge.Shape).Volume, 1e-5)
            self.assertAlmostEqual(self.doc.Rj45BenchReleaseOpening.Shape.BoundBox.XMax,
                                   self.doc.Rj45BenchCatch.Shape.BoundBox.XMin)
            self.assertLess(self.doc.BaseLeft.Shape.common(self.doc.IoPanel.Shape).Volume, 1e-5)
            self.assertLess(self.doc.DcJack.Shape.common(self.doc.BaseLeft.Shape).Volume, 1e-5)
            with tempfile.TemporaryDirectory(prefix="acer-card-test-") as directory:
                path = Path(directory) / "cards.FCStd"
                self.doc.saveCopy(str(path))
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    for name, value in originals.items():
                        copy.Parameters.set(copy.Parameters.getCellFromAlias(name), value)
                    copy.recompute()
                    for name, before in shapes.items():
                        after = copy.getObject(name).Shape
                        self.assertLess(before.cut(after).Volume, 1e-5, name)
                        self.assertLess(after.cut(before).Volume, 1e-5, name)
                finally:
                    App.closeDocument(copy.Name)
        finally:
            for name, value in originals.items():
                sheet.set(sheet.getCellFromAlias(name), value)
            self.doc.recompute()

    def test_internal_jack_fence_roots_are_supported_by_the_flat_printed_seat(self):
        doc, sheet = self.doc, self.doc.Parameters
        for name in ("DcFrontFence", "DcRearFence"):
            bounds = doc.getObject(name).Shape.BoundBox
            below = Part.makeBox(bounds.XLength, bounds.YLength, 0.2,
                                  App.Vector(bounds.XMin, bounds.YMin, bounds.ZMin - 0.2))
            self.assertLess(below.cut(doc.DcInternalCradle.Shape).Volume, 1e-5, name)
        bounds = doc.DcJackSeat.Shape.BoundBox
        under = Part.makeBox(bounds.XLength, bounds.YLength, 0.2,
                              App.Vector(bounds.XMin, bounds.YMin, bounds.ZMin))
        self.assertLess(under.cut(doc.DcInternalCradle.Shape).Volume, 1e-5)
        self.assertLess(doc.BaseLeft.Shape.common(doc.IoPanel.Shape).Volume, 1e-5)

    def test_local_card_and_jack_fit_coupons_are_exact_supported_base_crops(self):
        for name, region in (("DcPodFitCoupon", "DcPodCouponRegion"),
                             ("SsdGuideFitCoupon", "SsdGuideCouponRegion")):
            sample = self.doc.getObject(name)
            parent = self.doc.IoPanel if name == "DcPodFitCoupon" else self.doc.BaseLeft
            expected = parent.Shape.common(self.doc.getObject(region).Shape)
            with self.subTest(coupon=name):
                self.assertIn(sample, self.doc.FitTests.Group)
                self.assertNotIn(sample, self.doc.PrintedParts.Group)
                self.assertFalse(sample.Visibility)
                self.assertTrue(sample.Shape.isValid())
                self.assertEqual(len(sample.Shape.Solids), 1)
                self.assertLess(sample.Shape.cut(expected).Volume, 1e-5)
                self.assertLess(expected.cut(sample.Shape).Volume, 1e-5)
                self.assertLess(sample.Shape.Volume, self.doc.BaseLeft.Shape.Volume * 0.1)

    def test_ssd_socket_is_board_mounted_and_the_card_enters_its_open_mouth(self):
        doc, sheet = self.doc, self.doc.Parameters
        socket, card = doc.SsdSocket.Shape, doc.SsdEnvelope.Shape
        self.assertEqual(doc.SsdSocket.MountedOn, doc.Body)
        self.assertAlmostEqual(socket.BoundBox.YMax, sheet.SourceBoardHeight.Value - sheet.SsdSocketInset.Value)
        self.assertAlmostEqual(socket.BoundBox.YMax - card.BoundBox.YMin, sheet.SsdInsertionDepth.Value)
        self.assertAlmostEqual(socket.BoundBox.ZMin, 0)
        self.assertLess(socket.distToShape(global_shape(doc.Body))[0], 1e-5)
        self.assertGreater(card.distToShape(global_shape(doc.Body))[0], 0.1)
        self.assertLess(socket.common(card).Volume, 1e-5)
        self.assertGreater(socket.distToShape(card)[0], 0.1)
        self.assertAlmostEqual(doc.SsdMount2242.Shape.BoundBox.ZMax, sheet.SsdAnchorZ.Value)
        self.assertAlmostEqual(doc.SsdStandoff.Shape.BoundBox.ZMax, sheet.SsdSeatZ.Value)

    def test_ssd_retention_fixture_copies_both_full_rails_and_the_complete_mount(self):
        doc, sheet = self.doc, self.doc.Parameters
        coupon = doc.SsdRetentionFitCoupon
        self.assertEqual(coupon.InstalledParent, doc.BaseLeft)
        self.assertIn(coupon, doc.FitTests.Group)
        self.assertNotIn(coupon, doc.PrintedParts.Group)
        self.assertFalse(coupon.Visibility)
        self.assertTrue(coupon.Shape.isValid())
        self.assertEqual(len(coupon.Shape.Solids), 1)
        expected = doc.BaseLeft.Shape.common(doc.SsdRetentionCouponRegion.Shape)
        self.assertLess(expected.cut(coupon.Shape).Volume, 1e-5)
        self.assertLess(coupon.Shape.cut(expected).Volume, 1e-5)
        for name in ("SsdEdgeSeat0", "SsdEdgeSeat1", "SsdEdgeGuide0", "SsdEdgeGuide1",
                     "SsdMount2230", "SsdMount2242", "SsdMount2260", "SsdMount2280"):
            feature = doc.getObject(name).Shape.common(doc.BaseLeft.Shape)
            self.assertLess(feature.cut(coupon.Shape).Volume, 1e-5, name)
        self.assertGreater(doc.SsdMount2242.Shape.cut(doc.SsdGuideFitCoupon.Shape).Volume, 1)
        for obj in (doc.SsdEnvelope, doc.SsdRetainingScrew, doc.SsdDriverAccess):
            self.assertLess(coupon.Shape.common(obj.Shape).Volume, 1e-5, obj.Name)
        melt_band = heat_set_melt_band(doc.SsdMount2242MetalInsert)
        interference = coupon.Shape.common(doc.SsdMount2242MetalInsert.Shape)
        self.assertLess(interference.cut(melt_band).Volume, 1e-5)
        self.assertGreater(interference.Volume, 0)
        self.assertLess(coupon.Shape.Volume, doc.BaseLeft.Shape.Volume * 0.1)
        self.assertAlmostEqual(coupon.Shape.BoundBox.ZMin, sheet.FloorZ.Value, places=5)
        shape = coupon.Shape.copy()
        bounds = shape.BoundBox
        shape.translate(App.Vector(-bounds.XMin, -bounds.YMin, -bounds.ZMin))
        expected_mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.1,
                                               AngularDeflection=0.2, Relative=False)
        for extension in ("stl", "3mf"):
            actual_mesh = Mesh.Mesh(str(OUTPUT / "print" / f"19-ssd-retention-fit-coupon.{extension}"))
            self.assertEqual(actual_mesh.CountPoints, expected_mesh.CountPoints)
            self.assertEqual(actual_mesh.CountFacets, expected_mesh.CountFacets)
            for left, right in ((actual_mesh, expected_mesh), (expected_mesh, actual_mesh)):
                for point in left.Points:
                    self.assertLess(min((point.Vector - other.Vector).Length for other in right.Points), 0.001)

    def test_ssd_service_driver_clears_the_installed_lid_off_assembly(self):
        doc = self.doc
        driver = doc.SsdDriverAccess
        self.assertIn(driver, doc.Construction.Group)
        self.assertFalse(driver.Visibility)
        self.assertAlmostEqual(driver.Shape.BoundBox.ZMin, doc.SsdScrewHead.Shape.BoundBox.ZMax)
        obstacles = [*doc.PrintedParts.Group, *doc.MetalInserts.Group, doc.Body, doc.Body001]
        obstacles += [o for o in doc.Hardware.Group if "Shape" in o.PropertiesList]
        for obj in obstacles:
            if "LidComponent" in obj.PropertiesList and obj.LidComponent:
                continue
            self.assertLess(driver.Shape.common(global_shape(obj)).Volume, 1e-5, obj.Name)
        self.assertGreater(driver.Shape.common(doc.LidLeft.Shape).Volume, 1)
        for obj in doc.FitTests.Group:
            self.assertIn("PLA permitted" if obj.Name in ("MeasuredBoardTemplate", "AlignmentSkeleton")
                          else "ABS", obj.MaterialNote, obj.Name)

    def test_ssd_pose_matches_the_photographed_short_card_not_the_long_metal_carrier(self):
        doc, sheet = self.doc, self.doc.Parameters
        evidence = json.loads((OUTPUT / "photo-placement.json").read_text())
        observations = evidence["approximate_world_observations_mm"]
        mouth = App.Vector(sheet.SsdX.Value + sheet.SsdWidth.Value / 2, sheet.SsdSocketMouthY.Value, 0)
        tail = doc.SsdMountHole.Placement.Base
        for point, name in ((mouth, "socket_mouth_centre"), (tail, "card_tail_screw_centre")):
            expected = App.Vector(*observations[name], 0)
            self.assertLess(App.Vector(point.x, point.y, 0).distanceToPoint(expected), 2.5, name)
        self.assertLess(doc.SsdEnvelope.Shape.BoundBox.YLength, 50)
        end = doc.SsdEnvelope.Shape.BoundBox.YMax
        notch_exit = Part.makeBox(1, 1, sheet.SsdThickness.Value + 0.2,
                                  App.Vector(tail.x - 0.5, end - 0.5, sheet.SsdSeatZ.Value - 0.1))
        self.assertLess(notch_exit.common(doc.SsdEnvelope.Shape).Volume, 1e-5)
        for obj in (doc.SsdEnvelope, doc.SsdSocket, doc.SsdRetainingScrew):
            for neighbour in (doc.RamEnvelope, doc.MainAudioJack):
                self.assertGreater(obj.Shape.distToShape(neighbour.Shape)[0], 0.1, obj.Name)

    def test_multi_length_revision_preserves_unrelated_v17_parts_and_print_meshes(self):
        previous = App.openDocument(str(ROOT / "v17/acer-homelab.FCStd"))
        try:
            changed = {"BaseLeft", "BaseRight", "EstimatedSsdMountMetalInsert",
                       "SsdGuideFitCoupon", "SsdRetentionFitCoupon",
                       "WifiEnvelope", "WifiSocket", "WifiOemStandoff", "WifiRetainingScrew"}
            objects = [*previous.PrintedParts.Group, *previous.MetalInserts.Group,
                       *previous.FitTests.Group, previous.Body, previous.Body001]
            objects += [o for o in previous.Hardware.Group if "Shape" in o.PropertiesList]
            names = {obj.Name for obj in objects if obj.Name not in changed}
            for name in names:
                before, after = global_shape(previous.getObject(name)), global_shape(self.doc.getObject(name))
                self.assertLess(before.cut(after).Volume, 1e-5, name)
                self.assertLess(after.cut(before).Volume, 1e-5, name)
            for path in (ROOT / "v17/print").glob("*.stl"):
                if path.name.startswith(("01-", "02-", "14-", "19-")):
                    continue
                self.assertEqual(path.read_bytes(), (OUTPUT / "print" / path.name).read_bytes(), path.name)
        finally:
            App.closeDocument(previous.Name)

    def test_four_standard_ssd_lengths_have_fixed_spaced_anchors_and_one_movable_standoff(self):
        doc, sheet = self.doc, self.doc.Parameters
        lengths = (30, 42, 60, 80)
        anchors = [doc.getObject(f"SsdMount22{length}") for length in lengths]
        centres = [anchor.Placement.Base.y for anchor in anchors]
        for left, right, expected in zip(centres, centres[1:], (12, 18, 20)):
            self.assertAlmostEqual(right - left, expected)
        for anchor in anchors:
            self.assertAlmostEqual(anchor.Shape.BoundBox.ZMax, sheet.SsdAnchorZ.Value)
        socket = doc.SsdSocket.Shape.copy()
        cell = sheet.getCellFromAlias("SsdLength")
        original = sheet.getContents(cell)
        try:
            with tempfile.TemporaryDirectory(prefix="acer-ssd-lengths-") as directory:
                for length in lengths:
                    sheet.set(cell, f"={length} mm")
                    doc.recompute()
                    insert = doc.getObject(f"SsdMount22{length}MetalInsert")
                    self.assertAlmostEqual(doc.SsdStandoff.Shape.BoundBox.Center.y, insert.Shape.BoundBox.Center.y)
                    self.assertAlmostEqual(doc.SsdStandoff.Shape.BoundBox.ZMax, doc.SsdEnvelope.Shape.BoundBox.ZMin)
                    self.assertLess(doc.SsdStandoff.Shape.common(doc.BaseLeft.Shape).Volume, 1e-5)
                    self.assertLess(doc.SsdStandoff.Shape.common(doc.SsdEnvelope.Shape).Volume, 1e-5)
                    self.assertLess(doc.SsdStandoff.Shape.common(doc.SsdRetainingScrew.Shape).Volume, 1e-5)
                    self.assertLess(doc.SsdStandoff.Shape.common(insert.Shape).Volume, 1e-5)
                    self.assertLess(socket.cut(doc.SsdSocket.Shape).Volume, 1e-5)
                    self.assertLess(doc.SsdSocket.Shape.cut(socket).Volume, 1e-5)
                    for anchor, y in zip(anchors, centres):
                        self.assertAlmostEqual(anchor.Placement.Base.y, y)
                        self.assertGreater(anchor.Shape.distToShape(doc.SsdUnderbodyKeepout.Shape)[0], 1)
                    for obj in (doc.BaseLeft, doc.SsdStandoff):
                        self.assertGreater(obj.Shape.distToShape(doc.SsdUnderbodyKeepout.Shape)[0], 0.1)
                    path = Path(directory) / f"22{length}.FCStd"
                    doc.saveCopy(str(path))
                    copy = App.openDocument(str(path))
                    try:
                        copy.recompute()
                        self.assertAlmostEqual(copy.Parameters.SsdLength.Value, length)
                        for name in ("SsdStandoff", "SsdEnvelope", "BaseLeft"):
                            before, after = doc.getObject(name).Shape, copy.getObject(name).Shape
                            self.assertLess(before.cut(after).Volume, 1e-5, name)
                            self.assertLess(after.cut(before).Volume, 1e-5, name)
                    finally:
                        App.closeDocument(copy.Name)
        finally:
            sheet.set(cell, original)
            doc.recompute()

    def test_ssd_movable_standoff_has_blind_floor_and_both_thread_engagements(self):
        doc, sheet = self.doc, self.doc.Parameters
        self.assertGreaterEqual(sheet.SsdStandoffStudLength.Value, sheet.InsertM2Length.Value)
        self.assertGreaterEqual(doc.SsdScrewShank.Shape.BoundBox.ZMin
                                - doc.SsdStandoffFemaleThread.Shape.BoundBox.ZMin, 0.5)
        for length in (30, 42, 60, 80):
            relief = doc.getObject(f"SsdMount22{length}ScrewRelief").Shape
            self.assertGreaterEqual(relief.BoundBox.ZMin - sheet.FloorZ.Value, sheet.InsertMinimumWall.Value)
            pocket = doc.getObject(f"SsdMount22{length}InsertPocket").Shape
            self.assertLess(pocket.common(doc.BaseLeft.Shape).Volume, 1e-5)
        self.assertGreaterEqual(sheet.InsertM2ReliefDepth.Value - sheet.SsdStandoffStudLength.Value, 0.5)
        self.assertIn("only one", doc.SsdStandoff.MountingNote)

    def test_second_ssd_bay_is_removed_without_changing_main_bay_or_other_parts(self):
        doc, sheet = self.doc, self.doc.Parameters
        self.assertFalse(any(obj.Name.startswith("WifiNvme") for obj in doc.Objects))
        self.assertFalse(any(name.startswith("WifiNvme") for name in sheet.PropertiesList))
        previous = App.openDocument(str(ROOT / "v18/acer-homelab.FCStd"))
        try:
            region = previous.WifiNvmeCouponRegion.Shape
            bounds = region.BoundBox
            floor = Part.makeBox(bounds.XLength, bounds.YLength, sheet.FloorThickness.Value,
                                 App.Vector(bounds.XMin, bounds.YMin, sheet.FloorZ.Value))
            actual = doc.BaseLeft.Shape.common(region)
            self.assertLess(actual.cut(floor).Volume, 1e-5)
            self.assertLess(floor.cut(actual).Volume, 1e-5)
            before, after = previous.BaseLeft.Shape, doc.BaseLeft.Shape
            allowed = Part.makeCompound([region, doc.CornerNotchSupport.Shape])
            self.assertLess(difference_outside(before, after, allowed).Volume, 1e-5)
            self.assertLess(difference_outside(after, before, allowed).Volume, 1e-5)
            objects = [*previous.PrintedParts.Group, *previous.MetalInserts.Group,
                       *previous.FitTests.Group, previous.Body, previous.Body001]
            objects += [obj for obj in previous.Hardware.Group if "Shape" in obj.PropertiesList]
            for name in {obj.Name for obj in objects}:
                if (name in ("BaseLeft", "BaseRight", "WifiEnvelope", "WifiSocket", "WifiOemStandoff", "WifiRetainingScrew")
                        or name.startswith("WifiNvme")):
                    continue
                before, after = global_shape(previous.getObject(name)), global_shape(doc.getObject(name))
                self.assertLess(before.cut(after).Volume, 1e-5, name)
                self.assertLess(after.cut(before).Volume, 1e-5, name)
            for path in (ROOT / "v18/print").glob("*.stl"):
                if path.name.startswith(("01-", "02-", "21-")):
                    continue
                current = OUTPUT / "print" / path.name
                if path.read_bytes() == current.read_bytes():
                    continue
                before_mesh, after_mesh = Mesh.Mesh(str(path)), Mesh.Mesh(str(current))
                self.assertEqual(before_mesh.CountFacets, after_mesh.CountFacets, path.name)
                self.assertAlmostEqual(before_mesh.Volume, after_mesh.Volume, delta=0.001, msg=path.name)
                self.assertEqual(
                    {tuple(round(value, 5) for value in point.Vector) for point in before_mesh.Points},
                    {tuple(round(value, 5) for value in point.Vector) for point in after_mesh.Points}, path.name)
            for extension in ("stl", "3mf"):
                self.assertFalse((OUTPUT / "print" / f"21-wifi-nvme-fit-coupon.{extension}").exists())
        finally:
            App.closeDocument(previous.Name)

    def test_wifi_photo_pose_insertion_notch_and_direction_toward_heat_pipe(self):
        doc, sheet = self.doc, self.doc.Parameters
        self.assertAlmostEqual(doc.WifiEnvelope.Shape.BoundBox.YMax, sheet.WifiY.Value + sheet.WifiInsertionDepth.Value)
        self.assertAlmostEqual(doc.WifiEnvelope.Shape.BoundBox.YMin, sheet.WifiCardY.Value)
        self.assertAlmostEqual(doc.WifiSocket.Shape.BoundBox.YMin, sheet.WifiY.Value)
        self.assertAlmostEqual(doc.WifiMountHole.Placement.Base.y,
                               sheet.WifiMountY.Value)
        self.assertLess(doc.WifiEnvelope.Shape.common(doc.WifiSocket.Shape).Volume, 1e-5)
        pipe = global_shape(doc.Body001)
        tail = App.Vector(sheet.WifiX.Value + sheet.WifiWidth.Value / 2,
                          doc.WifiMountHole.Placement.Base.y, sheet.WifiSeatZ.Value)
        mouth = App.Vector(tail.x, sheet.WifiY.Value, tail.z)
        self.assertLess(Part.Vertex(tail).distToShape(pipe)[0], Part.Vertex(mouth).distToShape(pipe)[0])
        evidence = json.loads((OUTPUT / "wifi-photo-placement.json").read_text())
        for name, point in (("socket_mouth_centre", mouth), ("card_tail_screw_centre", tail)):
            observed = App.Vector(*evidence["observed_world_xy_mm"][name], point.z)
            self.assertLess(point.distanceToPoint(observed), 2.5, name)
        exit_probe = Part.makeBox(1, 1, sheet.WifiThickness.Value + 0.2,
                                  App.Vector(tail.x - 0.5, tail.y - 0.5, sheet.WifiSeatZ.Value - 0.1))
        self.assertLess(exit_probe.common(doc.WifiEnvelope.Shape).Volume, 1e-5)
        previous = App.openDocument(str(ROOT / "v19/acer-homelab.FCStd"))
        try:
            changed = {"BaseLeft", "BaseRight", "WifiEnvelope", "WifiSocket", "WifiOemStandoff", "WifiRetainingScrew"}
            objects = [*previous.PrintedParts.Group, *previous.MetalInserts.Group,
                       *previous.FitTests.Group, previous.Body, previous.Body001]
            objects += [obj for obj in previous.Hardware.Group if "Shape" in obj.PropertiesList]
            for name in {obj.Name for obj in objects} - changed:
                before, after = global_shape(previous.getObject(name)), global_shape(doc.getObject(name))
                self.assertLess(before.cut(after).Volume, 1e-5, name)
                self.assertLess(after.cut(before).Volume, 1e-5, name)
            before, after = previous.BaseRight.Shape, doc.BaseRight.Shape
            for a, b in ((before, after), (after, before)):
                allowed = Part.makeCompound([doc.WifiMount.Shape, doc.FanCasingRest.Shape,
                                             doc.UsbFarEdgeSeat.Shape, doc.AudioFarEdgeSeat.Shape,
                                             doc.UsbBoardWallRelief.Shape])
                self.assertLess(difference_outside(a, b, allowed).Volume, 1e-5)
            for name in ("WifiEnvelope", "WifiSocket", "WifiStandoff", "WifiRetainingScrew"):
                after = global_shape(doc.getObject(name))
                self.assertGreater(after.distToShape(pipe)[0], 0.1, name)
                for neighbour in (doc.RamEnvelope, doc.SsdEnvelope, doc.SsdSocket, doc.FanCable):
                    self.assertGreater(after.distToShape(neighbour.Shape)[0], 0.1, (name, neighbour.Name))
            driver = Part.makeCylinder(3, 30, App.Vector(tail.x, tail.y, sheet.WifiSeatZ.Value
                                                        + sheet.WifiThickness.Value + 1.5))
            for obj in [*doc.PrintedParts.Group, doc.Body, doc.Body001, doc.FanCover,
                        doc.FanCable, doc.FanCablePlug, doc.FanBoardHeader]:
                if "LidComponent" in obj.PropertiesList and obj.LidComponent:
                    continue
                self.assertGreater(driver.distToShape(global_shape(obj))[0], 0.1, obj.Name)
        finally:
            App.closeDocument(previous.Name)

    def test_complete_dc_fixture_has_the_actual_wall_key_and_m2x8_stack(self):
        doc, sheet = self.doc, self.doc.Parameters
        frame = doc.DcFrameFitCoupon.Shape
        expected = doc.BaseLeft.Shape.common(doc.DcPodCouponRegion.Shape)
        self.assertTrue(frame.isValid())
        self.assertEqual(len(frame.Solids), 1)
        self.assertLess(frame.cut(expected).Volume, 1e-5)
        self.assertLess(expected.cut(frame).Volume, 1e-5)
        self.assertLess(frame.common(doc.DcInternalCradle.Shape).Volume, 1e-5)
        self.assertLess(frame.common(doc.DcPodFitCoupon.Shape).Volume, 1e-5)
        self.assertAlmostEqual(doc.DcAntiRotationKey.Shape.distToShape(frame)[0], 0.2, places=5)
        shank = Part.makeCylinder(1, sheet.DcPanelScrewLength.Value,
                                  App.Vector(sheet.CaseX.Value - sheet.IoPanelThickness.Value,
                                             sheet.DcBodyY.Value - 5, sheet.DcBodyZ.Value + 2),
                                  App.Vector(1, 0, 0))
        for obj in (doc.DcPodFitCoupon, doc.DcFrameFitCoupon, doc.DcInternalCradle):
            self.assertLess(shank.common(obj.Shape).Volume, 1e-5, obj.Name)
        wrong_stack = doc.DcInternalCradle.Shape.copy()
        wrong_stack.translate(App.Vector(-sheet.Wall.Value, 0, 0))
        self.assertGreater(wrong_stack.common(doc.DcPodFitCoupon.Shape).Volume, 0.1)
        self.assertGreater(shank.common(wrong_stack).Volume, 0.1)
        self.assertAlmostEqual(doc.DcPodFitCoupon.Shape.BoundBox.ZMax, sheet.WallTop.Value)

    def test_rj45_bench_concept_has_clear_body_path_catch_and_release_opening(self):
        doc = self.doc
        for obj in (doc.Rj45BenchGuide, doc.Rj45BenchLid, doc.Rj45BenchCatchPlate):
            self.assertTrue(obj.Shape.isValid(), obj.Name)
            self.assertEqual(len(obj.Shape.Solids), 1)
            self.assertIn(obj, doc.FitTests.Group)
            self.assertNotIn(obj, doc.PrintedParts.Group)
            self.assertFalse(obj.Visibility)
            self.assertGreater(obj.Shape.distToShape(global_shape(doc.Body))[0], 1)
            self.assertLess(obj.Shape.common(doc.Rj45BenchPlugBodyGauge.Shape).Volume, 1e-5)
        body = doc.Rj45BenchPlugBodyGauge.Shape.BoundBox
        approach = Part.makeBox(body.XLength + 20, body.YLength, body.ZLength,
                                App.Vector(body.XMin - 20, body.YMin, body.ZMin))
        self.assertLess(approach.common(doc.Rj45BenchGuide.Shape).Volume, 1e-5)
        self.assertLess(approach.common(doc.Rj45BenchLid.Shape).Volume, 1e-5)
        self.assertLess(doc.Rj45BenchReleaseOpening.Shape.common(doc.Rj45BenchGuide.Shape).Volume, 1e-5)
        self.assertLess(doc.Rj45BenchGuide.Shape.common(doc.Rj45BenchLid.Shape).Volume, 1e-5)
        catch = doc.Rj45BenchCatch.Shape
        self.assertLess(catch.cut(doc.Rj45BenchCatchPlate.Shape).Volume, 1e-5)
        self.assertLess(doc.Rj45BenchCatchPlate.Shape.common(doc.Rj45BenchGuide.Shape).Volume, 1e-5)
        self.assertEqual(doc.MainPort0.OffBoardBenchGuide, doc.Rj45BenchGuide)

    def test_bench_entry_flares_only_the_body_mouth_and_release_tool_stays_clear(self):
        doc, sheet = self.doc, self.doc.Parameters
        plain = doc.Rj45BenchBlank.Shape.cut(doc.Rj45BenchBodyChannel.Shape)
        plain = plain.cut(doc.Rj45BenchLatchChannel.Shape).cut(doc.Rj45BenchReleaseOpening.Shape)
        removed = []
        for i in range(2):
            lead = doc.getObject(f"Rj45BenchEntryFlare{i}").Shape
            self.assertTrue(lead.isValid())
            self.assertEqual(len(lead.Solids), 1)
            self.assertLess(lead.BoundBox.XMax, doc.Rj45BenchCatch.Shape.BoundBox.XMin)
            self.assertAlmostEqual(lead.BoundBox.XMax, -40 + sheet.Rj45BenchEntryLength.Value, places=5)
            self.assertGreater(plain.common(lead).Volume, 0.1)
            self.assertLess(doc.Rj45BenchGuide.Shape.common(lead).Volume, 1e-5)
            removed.append(plain.common(lead).Volume)
        self.assertAlmostEqual(removed[0], removed[1], places=5)
        for obj in (doc.Rj45BenchGuide, doc.Rj45BenchLid, doc.Rj45BenchCatchPlate):
            self.assertLess(obj.Shape.common(doc.Rj45BenchReleaseProbe.Shape).Volume, 1e-5)
        self.assertNotIn(doc.Rj45BenchReleaseProbe, doc.PrintedParts.Group)
        self.assertFalse(doc.Rj45BenchReleaseProbe.Visibility)

    def test_rj45_catch_is_ramped_serviceable_and_has_complete_blind_screw_stacks(self):
        doc, sheet = self.doc, self.doc.Parameters
        guide, lid, plate = (doc.getObject(name).Shape for name in
                             ("Rj45BenchGuide", "Rj45BenchLid", "Rj45BenchCatchPlate"))
        ramp = doc.Rj45BenchCatchRamp.Shape
        self.assertGreater(ramp.Volume, 0)
        self.assertGreaterEqual(sheet.Rj45BenchCatchRamp.Value, sheet.Rj45BenchCatchHeight.Value)
        self.assertLess(sheet.Rj45BenchCatchRamp.Value, ramp.BoundBox.XLength)
        self.assertLess(plate.common(guide).Volume, 1e-5)
        self.assertLess(lid.common(doc.Rj45BenchInspectionWindow.Shape).Volume, 1e-5)
        for i in range(2):
            hole = doc.getObject(f"Rj45BenchCatchPlateHole{i}")
            lower = doc.getObject(f"Rj45BenchCatchMount{i}InsertPocket").Shape
            upper = doc.getObject(f"Rj45BenchMount{i}InsertPocket").Shape
            self.assertGreater(lower.distToShape(upper)[0], sheet.InsertMinimumWall.Value)
            self.assertLess(hole.Shape.common(plate).Volume, 1e-5)
            axis = App.Vector(hole.Placement.Base.x, hole.Placement.Base.y,
                              -sheet.Rj45BenchCatchPlateThickness.Value)
            shank = Part.makeCylinder(1, sheet.Rj45BenchScrewLength.Value, axis)
            head = Part.makeCylinder(1.9, 1.5, axis - App.Vector(0, 0, 1.5))
            for part in (guide, plate, lid):
                self.assertLess(part.common(shank).Volume, 1e-5)
                self.assertLess(part.common(head).Volume, 1e-5)
        withdrawn = plate.copy()
        for distance in (0.5, 2, 6):
            withdrawn = plate.copy()
            withdrawn.translate(App.Vector(0, 0, -distance))
            self.assertLess(withdrawn.common(guide).Volume, 1e-5)

    def test_rj45_standalone_remains_parametric_through_saved_edit_and_revert(self):
        doc = App.openDocument(str(OUTPUT / "rj45-mechanical-prototype.FCStd"))
        names = ("Rj45BenchGuide", "Rj45BenchLid", "Rj45BenchCatchPlate")
        originals = {name: doc.getObject(name).Shape.copy() for name in names}
        edits = {"Rj45BenchCatchX": "8.5 mm", "Rj45BenchCatchHeight": "1 mm",
                 "Rj45BenchCatchRamp": "1.5 mm", "Rj45BenchPlugWidth": "12.8 mm",
                 "Rj45BenchCatchClearance": "0.4 mm", "Rj45BenchReleaseDiameter": "4.5 mm"}
        values = {name: doc.Parameters.getContents(doc.Parameters.getCellFromAlias(name)) for name in edits}
        try:
            for name, value in edits.items():
                doc.Parameters.set(doc.Parameters.getCellFromAlias(name), "=" + value)
            doc.recompute()
            for name in names:
                shape = doc.getObject(name).Shape
                self.assertTrue(shape.isValid())
                self.assertEqual(len(shape.Solids), 1)
                self.assertGreater(originals[name].cut(shape).Volume + shape.cut(originals[name]).Volume, 0.01)
            with tempfile.TemporaryDirectory(prefix="acer-rj45-test-") as directory:
                path = Path(directory) / "edited.FCStd"
                doc.saveCopy(str(path))
                App.closeDocument(doc.Name)
                doc = App.openDocument(str(path))
                doc.recompute()
                for name, value in values.items():
                    doc.Parameters.set(doc.Parameters.getCellFromAlias(name), value)
                doc.recompute()
                doc.save()
                App.closeDocument(doc.Name)
                doc = App.openDocument(str(path))
                doc.recompute()
                for name, shape in originals.items():
                    self.assertLess(shape.cut(doc.getObject(name).Shape).Volume, 1e-5, name)
                    self.assertLess(doc.getObject(name).Shape.cut(shape).Volume, 1e-5, name)
        finally:
            App.closeDocument(doc.Name)

    def test_fan_has_a_thin_open_cover_curved_rotor_and_clear_outlet(self):
        sheet = self.doc.Parameters
        casing = self.doc.BlowerFan.Shape
        cover = self.doc.FanCover.Shape
        rotor = self.doc.FanImpeller.Shape
        hub = self.doc.FanHub.Shape
        self.assertAlmostEqual(cover.BoundBox.ZLength, sheet.FanCoverThickness.Value, places=5)
        intake = Part.makeCylinder(sheet.FanInletRadius.Value - 0.01, 1,
                                   App.Vector(sheet.FanX.Value, sheet.FanY.Value,
                                              sheet.FanHeight.Value - 0.7))
        self.assertLess(cover.common(intake).Volume, 1e-5)
        mouth = Part.makeBox(2 * (sheet.FanRadius.Value - sheet.FanWallThickness.Value) - 0.2,
                             1, sheet.FanHeight.Value - 2,
                             App.Vector(sheet.FanX.Value - sheet.FanRadius.Value
                                        + sheet.FanWallThickness.Value + 0.1,
                                        sheet.RadiatorY.Value + sheet.RadiatorDepth.Value
                                        + sheet.FanOutletGap.Value - 0.5, 1))
        self.assertLess(casing.common(mouth).Volume, 1e-5)
        self.assertLess(cover.common(mouth).Volume, 1e-5)
        for a, b in ((rotor, casing), (rotor, cover), (hub, casing), (hub, cover)):
            self.assertGreater(a.distToShape(b)[0], 0.1)
            self.assertLess(a.common(b).Volume, 1e-5)
        blades = [o for o in self.doc.Objects if o.Name.startswith("FanBlade")
                  and o.Name[len("FanBlade"):].isdigit()]
        self.assertEqual(len(blades), 48)
        self.assertTrue(all(any(isinstance(f.Surface, Part.Cylinder) for f in o.Shape.Faces)
                            for o in blades))
        for obj in (self.doc.BlowerFan, self.doc.FanCover, self.doc.FanImpeller, self.doc.FanHub):
            self.assertIn(obj, self.doc.Hardware.Group)
            self.assertNotIn(obj, self.doc.PrintedParts.Group)
            self.assertTrue(obj.Shape.isValid())
            self.assertEqual(len(obj.Shape.Solids), 1)
            self.assertIn("PROVISIONAL", obj.GeometryNote)

    def test_photo_inferred_ears_have_matching_supports_and_open_screw_paths(self):
        self.assertIsNone(self.doc.getObject("EstimatedFanMount2"))
        for i in range(2):
            tab = self.doc.getObject(f"FanTab{i}")
            support = self.doc.getObject(f"EstimatedFanMount{i}")
            hole = self.doc.getObject(f"FanTabHole{i}")
            with self.subTest(ear=i):
                self.assertAlmostEqual(tab.Placement.Base.x, support.Placement.Base.x, places=5)
                self.assertAlmostEqual(tab.Placement.Base.y, support.Placement.Base.y, places=5)
                self.assertAlmostEqual(tab.Shape.BoundBox.ZMin, support.Shape.BoundBox.ZMax, places=5)
                self.assertLess(self.doc.BlowerFan.Shape.common(hole.Shape).Volume, 1e-5)
                access = Part.makeCylinder(2.2, 15, App.Vector(tab.Placement.Base.x,
                                                              tab.Placement.Base.y, 2))
                for obj in (self.doc.BlowerFan, self.doc.FanCover):
                    self.assertLess(obj.Shape.common(access).Volume, 1e-5)

    def test_fan_parameter_edit_save_reopen_and_revert_restores_geometry(self):
        sheet = self.doc.Parameters
        names = ("BlowerFan", "FanCover", "FanImpeller", "FanHub", "BaseRight",
                 "FanCable", "FanCableKeepout", "FanCasingRest", "FanAlignmentSkeleton")
        original = {name: self.doc.getObject(name).Shape.copy() for name in names}
        cell = sheet.getCellFromAlias("FanX")
        value = sheet.getContents(cell)
        try:
            sheet.set(cell, "=222 mm")
            self.doc.recompute()
            self.assertAlmostEqual(self.doc.FanTab0.Placement.Base.x,
                                   sheet.FanX.Value + sheet.FanMount0OffsetX.Value, places=5)
            self.assertAlmostEqual(self.doc.FanInlet.Placement.Base.x, 222, places=5)
            for name in names:
                self.assertTrue(self.doc.getObject(name).Shape.isValid())
            with tempfile.TemporaryDirectory(prefix="acer-fan-test-") as directory:
                path = Path(directory) / "fan.FCStd"
                self.doc.saveCopy(str(path))
                copy = App.openDocument(str(path))
                try:
                    copy.recompute()
                    copy.Parameters.set(cell, value)
                    copy.recompute()
                    for name, before in original.items():
                        after = copy.getObject(name).Shape
                        with self.subTest(part=name):
                            self.assertLess(before.cut(after).Volume, 1e-5)
                            self.assertLess(after.cut(before).Volume, 1e-5)
                finally:
                    App.closeDocument(copy.Name)
        finally:
            sheet.set(cell, value)
            self.doc.recompute()

    def test_fan_lead_has_continuous_slack_route_and_clearance_allowance(self):
        doc, sheet = self.doc, self.doc.Parameters
        cable = doc.FanCable.Shape
        keepout = doc.FanCableKeepout.Shape
        for obj in (doc.FanCable, doc.FanCablePlug, doc.FanBoardHeader, doc.FanCableKeepout):
            self.assertTrue(obj.Shape.isValid(), obj.Name)
            self.assertEqual(len(obj.Shape.Solids), 1, obj.Name)
            self.assertNotIn(obj, doc.PrintedParts.Group)
        self.assertIn(doc.FanCableKeepout, doc.RoutingKeepouts.Group)
        self.assertNotIn(doc.FanCableKeepout, doc.Hardware.Group)
        self.assertFalse(doc.FanCableKeepout.Visibility)
        self.assertLess(cable.distToShape(doc.FanCablePlug.Shape)[0], 1e-5)
        self.assertLess(doc.FanCablePlug.Shape.distToShape(doc.FanBoardHeader.Shape)[0], 1e-5)
        self.assertLess(cable.common(doc.BlowerFan.Shape).Volume, 1e-5)
        self.assertAlmostEqual(doc.FanCableBend0.Radius.Value, sheet.FanCableBendRadius.Value)
        self.assertAlmostEqual(doc.FanCableKeepoutProfile.Radius.Value,
                               sheet.FanCableRadius.Value + sheet.FanCableClearance.Value)
        hardware = [doc.Body, doc.Body001]
        hardware += [o for o in doc.Hardware.Group if "Shape" in o.PropertiesList
                     and o not in (doc.FanCable, doc.FanCablePlug)]
        for obj in hardware + list(doc.PrintedParts.Group):
            with self.subTest(route_vs=obj.Name):
                self.assertGreater(keepout.distToShape(global_shape(obj))[0], 1e-5)
                self.assertGreater(cable.distToShape(global_shape(obj))[0], 0.1)
        for insert in doc.MetalInserts.Group:
            self.assertGreater(keepout.distToShape(insert.Shape)[0], 1e-5)

    def test_mainboard_ports_straddle_pcb_and_leave_the_board_untouched(self):
        doc, sheet = self.doc, self.doc.Parameters
        board = global_shape(doc.Body)
        floor = sheet.FloorZ.Value + sheet.FloorThickness.Value
        ports = [doc.getObject(f"MainPort{i}") for i in range(4)] + [doc.MainAudioJack]
        for obj in ports:
            with self.subTest(port=obj.Name):
                self.assertTrue(obj.Shape.isValid())
                self.assertEqual(len(obj.Shape.Solids), 1)
                self.assertLess(obj.Shape.BoundBox.ZMin, -doc.Pad.Length.Value)
                self.assertGreater(obj.Shape.BoundBox.ZMax, 0)
                self.assertGreater(obj.Shape.BoundBox.ZMin - floor, 2)
                self.assertLess(obj.Shape.common(board).Volume, 1e-5)
                self.assertGreaterEqual(obj.Shape.distToShape(board)[0],
                                        sheet.PortPcbClearance.Value - 1e-5)
                for part in doc.PrintedParts.Group:
                    self.assertLess(obj.Shape.common(part.Shape).Volume, 1e-5)
        for i in range(4):
            access = doc.getObject(f"MainPort{i}Access").Shape
            for part in doc.PrintedParts.Group:
                self.assertLess(access.common(part.Shape).Volume, 1e-5)
        for part in doc.PrintedParts.Group:
            self.assertLess(doc.MainAudioAccess.Shape.common(part.Shape).Volume, 1e-5)

    def test_port_vertical_edit_recomputes_opening_and_survives_saved_revert(self):
        sheet = self.doc.Parameters
        cell = sheet.getCellFromAlias("Usb1BottomZ")
        old = sheet.getContents(cell)
        names = ("MainPort1", "EstimatedPortCut1", "IoPanel")
        original = {name: self.doc.getObject(name).Shape.copy() for name in names}
        try:
            sheet.set(cell, "=-3.8 mm")
            self.doc.recompute()
            self.assertAlmostEqual(self.doc.MainPort1.Shape.BoundBox.ZMin, -3.8, places=5)
            self.assertAlmostEqual(self.doc.EstimatedPortCut1.Shape.BoundBox.ZMin,
                                   -3.8 - sheet.PortPanelClearance.Value, places=5)
            self.assertTrue(self.doc.IoPanel.Shape.isValid())
            with tempfile.TemporaryDirectory(prefix="acer-ports-test-") as directory:
                path = Path(directory) / "ports.FCStd"
                self.doc.saveCopy(str(path))
                restored = App.openDocument(str(path))
                try:
                    restored.recompute()
                    self.assertAlmostEqual(restored.MainPort1.Shape.BoundBox.ZMin, -3.8, places=5)
                    restored.Parameters.set(cell, old)
                    restored.recompute()
                    for name, before in original.items():
                        after = restored.getObject(name).Shape
                        self.assertLess(before.cut(after).Volume, 1e-5)
                        self.assertLess(after.cut(before).Volume, 1e-5)
                finally:
                    App.closeDocument(restored.Name)
        finally:
            sheet.set(cell, old)
            self.doc.recompute()


if __name__ == "__main__":
    unittest.main(verbosity=2)
