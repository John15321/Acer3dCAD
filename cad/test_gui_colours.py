"""Actual view-provider tests, run inside a separate FreeCAD GUI process."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtWidgets

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
from gui_state import read_gui_state, write_gui_state


class GuiColourTests(unittest.TestCase):
    artifact_directory = None

    def assert_saved_appearance(self, doc, visibility):
        styled = 0
        for obj in doc.Objects:
            if "NativeAppearance" in obj.PropertiesList:
                styled += 1
                with self.subTest(object=obj.Name):
                    actual = obj.ViewObject.ShapeAppearance
                    expected = obj.NativeAppearance
                    self.assertEqual(len(actual), len(expected))
                    for shown, saved in zip(actual, expected):
                        for channel, reference in zip(shown.DiffuseColor, saved.DiffuseColor):
                            self.assertAlmostEqual(channel, reference, places=6)
            if obj.Name in visibility:
                with self.subTest(visibility=obj.Name):
                    self.assertEqual(obj.ViewObject.Visibility, visibility[obj.Name])
        self.assertGreater(styled, 0)

    def check_document(self, filename, assembly=False):
        path = ROOT / "v22" / filename
        state = read_gui_state(path)
        visibility = {
            node.get("name"): node.find("./Properties/Property[@name='Visibility']/Bool").get("value") == "true"
            for node in state[0].findall("./ViewProviderData/ViewProvider")
        }
        with tempfile.TemporaryDirectory(prefix="acer-gui-colours-") as directory:
            doc = App.openDocument(str(path))
            try:
                self.assert_saved_appearance(doc, visibility)
                doc.recompute()
                self.assert_saved_appearance(doc, visibility)
                if assembly:
                    for name, rgb in (("FanCover", (0.70, 0.73, 0.77)),
                                      ("BlowerFan", (0.08, 0.09, 0.11)),
                                      ("FanHub", (0.08, 0.09, 0.11)),
                                      ("FanImpeller", (0.16, 0.17, 0.19)),
                                      ("FanCable", (0.08, 0.09, 0.11)),
                                      ("FanCablePlug", (0.88, 0.86, 0.78)),
                                      ("FanBoardHeader", (0.88, 0.86, 0.78)),
                                      ("MainPort0", (0.70, 0.73, 0.77))):
                        obj = doc.getObject(name)
                        self.assertTrue(obj.ViewObject.Visibility)
                        for shown, reference in zip(obj.ViewObject.ShapeAppearance[0].DiffuseColor, rgb):
                            self.assertAlmostEqual(shown, reference, delta=1 / 255)
                    for name in ("WifiEnvelope", "WifiSocket", "WifiStandoff",
                                 "WifiRetainingScrew", "SsdRetainingScrew", "DcJack", "DcJackStrap",
                                 "DcInternalCradle", "SsdSocket", "SsdStandoff"):
                        self.assertTrue(doc.getObject(name).ViewObject.Visibility, name)
                    self.assertTrue(doc.Body001.ViewObject.Visibility)
                    self.assertFalse(doc.LidLeft.ViewObject.Visibility)
                    self.assertFalse(doc.LidRight.ViewObject.Visibility)
                    self.assertFalse(doc.RoutingKeepouts.ViewObject.Visibility)
                    self.assertFalse(doc.FanCableKeepout.ViewObject.Visibility)
                    self.assertFalse(doc.Rj45BenchGuide.ViewObject.Visibility)
                    self.assertFalse(doc.Rj45BenchLid.ViewObject.Visibility)
                    self.assertFalse(doc.SsdRetentionFitCoupon.ViewObject.Visibility)
                    self.assertFalse(doc.WifiRetentionFitCoupon.ViewObject.Visibility)
                    self.assertFalse(doc.CornerSupportFitCoupon.ViewObject.Visibility)
                    for name in ("FanAlignmentSkeleton", "UsbAlignmentSkeleton", "AudioAlignmentSkeleton"):
                        self.assertFalse(doc.getObject(name).ViewObject.Visibility)
                    self.assertFalse(doc.SsdDriverAccess.ViewObject.Visibility)
                    Gui.updateGui()
                    QtWidgets.QApplication.processEvents()
                    view = Gui.activeDocument().activeView()
                    # Do not inherit the measured board's tight clipping range.
                    view.setCamera(
                        "OrthographicCamera { position 487 -237 346 "
                        "orientation 0.74290609 0.30772209 0.59447283 1.2171158 "
                        "nearDistance 0.1 farDistance 10000 focalDistance 600 height 360 }")
                    view.saveImage(str(self.artifact_directory / "freecad-colours.png"), 1400, 1000, "White")
                copy = Path(directory) / filename
                doc.saveAs(str(copy))
                App.closeDocument(doc.Name)
                doc = App.openDocument(str(copy))
                self.assert_saved_appearance(doc, visibility)
                # Exercise the headless serializer against real GUI view providers too.
                write_gui_state(copy, doc, state)
                App.closeDocument(doc.Name)
                doc = App.openDocument(str(copy))
                self.assert_saved_appearance(doc, visibility)
            finally:
                App.closeDocument(doc.Name)

    def test_assembly_colours_survive_recompute_save_and_reopen(self):
        self.check_document("acer-homelab.FCStd", assembly=True)

    def test_skeleton_colours_survive_recompute_save_and_reopen(self):
        self.check_document("motherboard-alignment-skeleton.FCStd")

    def test_rj45_prototype_colours_survive_recompute_save_and_reopen(self):
        self.check_document("rj45-mechanical-prototype.FCStd")

    def test_component_skeleton_colours_survive_recompute_save_and_reopen(self):
        for name in ("fan", "usb-daughterboard", "audio-daughterboard"):
            self.check_document(f"{name}-alignment-skeleton.FCStd")


def run(artifact_directory):
    if not App.GuiUp:
        raise RuntimeError("Run these tests in a separate FreeCAD GUI process")
    GuiColourTests.artifact_directory = Path(artifact_directory)
    GuiColourTests.artifact_directory.mkdir(parents=True, exist_ok=True)
    with (GuiColourTests.artifact_directory / "tests.log").open("w") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(GuiColourTests))
    (GuiColourTests.artifact_directory / "results.json").write_text(json.dumps({
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
    }, indent=2) + "\n")
    return result.wasSuccessful()
