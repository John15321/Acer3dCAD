"""Focused geometry regression checks, run with FreeCAD's Python."""

import itertools
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
import zipfile

import FreeCAD as App
import Mesh
import Part

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "v7"
sys.path.insert(0, str(ROOT / "cad"))
from gui_state import read_gui_state, set_appearance, write_gui_state
from build_homelab import heat_set_melt_band


def global_shape(obj):
    shape = obj.Shape.copy()
    shape.Placement = obj.getGlobalPlacement()
    return shape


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
        self.assertEqual(len(paths), 11)
        for path in paths:
            with self.subTest(mesh=path.name):
                mesh = Mesh.Mesh(str(path))
                self.assertTrue(mesh.isSolid())
                self.assertEqual(mesh.countComponents(), 1)
                bounds = mesh.BoundBox
                for size in (bounds.XLength, bounds.YLength, bounds.ZLength):
                    self.assertLessEqual(size, 256 + 1e-5)
                self.assertAlmostEqual(bounds.ZMin, 0, places=5)

    def test_no_joiner_is_above_or_below_the_heat_pipe_footprint(self):
        pipe = global_shape(self.doc.Body001)
        for obj in self.doc.PrintedParts.Group:
            if "joiner" not in obj.Label:
                continue
            with self.subTest(joiner=obj.Label):
                bounds = obj.Shape.BoundBox
                projection = Part.makeBox(bounds.XLength, bounds.YLength, pipe.BoundBox.ZLength + 2,
                                          App.Vector(bounds.XMin, bounds.YMin, pipe.BoundBox.ZMin - 1))
                self.assertGreaterEqual(projection.distToShape(pipe)[0],
                                        self.doc.Parameters.JoinerHeatPipeClearance.Value)

    def test_3mf_exports_preserve_units_geometry_orientation_and_printer_fit(self):
        paths = sorted((OUTPUT / "print").glob("*.3mf"))
        self.assertEqual(len(paths), 11)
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
        bolt_tip = sheet.FloorZ.Value + sheet.FloorThickness.Value - sheet.BaseJoinerBoltLength.Value
        feet_bottom = min(obj.Shape.BoundBox.ZMin for obj in self.doc.PrintedParts.Group
                          if obj.Name.startswith("DetachableFoot"))
        self.assertGreaterEqual(bolt_tip - feet_bottom, sheet.MinimumDeskClearance.Value)
        hardware = [self.doc.Body, self.doc.Body001]
        hardware += [o for o in self.doc.Hardware.Group if "Shape" in o.PropertiesList]
        for insert in self.doc.MetalInserts.Group:
            if "joiner" in insert.Label:
                seat = (sheet.WallTop.Value + sheet.LidThickness.Value if insert.LidComponent
                        else sheet.FloorZ.Value + sheet.FloorThickness.Value)
                length = (sheet.LidJoinerBoltLength.Value if insert.LidComponent
                          else sheet.BaseJoinerBoltLength.Value)
                bounds = insert.Shape.BoundBox
                engagement = min(seat, bounds.ZMax) - max(seat - length, bounds.ZMin)
                self.assertAlmostEqual(engagement, bounds.ZLength, places=5)
                shank = Part.makeCylinder(1.5, length, App.Vector(bounds.Center.x, bounds.Center.y, seat),
                                          App.Vector(0, 0, -1))
                for obj in hardware:
                    with self.subTest(screw=insert.Name, hardware=obj.Name):
                        self.assertLess(shank.common(global_shape(obj)).Volume, 1e-5)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
