"""Preserve FreeCAD view metadata when rebuilding without a GUI process."""

import copy
from pathlib import Path
from xml.etree import ElementTree as ET
import zipfile


def set_appearance(obj, color, face_colors=None):
    import FreeCAD as App

    if "PreviewColor" not in obj.PropertiesList:
        obj.addProperty("App::PropertyColor", "PreviewColor", "Documentation")
    obj.PreviewColor = tuple(float(channel) for channel in color)
    if "NativeAppearance" not in obj.PropertiesList:
        obj.addProperty("App::PropertyMaterialList", "NativeAppearance", "Documentation")
    obj.NativeAppearance = [
        App.Material(DiffuseColor=tuple(float(channel) for channel in value), AmbientColor=(0.12, 0.12, 0.12),
                     SpecularColor=(0.35, 0.35, 0.35), Shininess=0.6)
        for value in (face_colors if face_colors is not None else [color])
    ]
    if obj.ViewObject:
        obj.ViewObject.ShapeAppearance = obj.NativeAppearance


def read_gui_state(path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("GuiDocument.xml"))
        references = {node.get("file") for node in root.iter() if node.get("file")}
        files = {name: archive.read(name) for name in references}
        return root, files


def write_gui_state(path, doc, state, camera=None):
    with zipfile.ZipFile(path) as archive:
        contents = {name: archive.read(name) for name in archive.namelist()}
    document = ET.fromstring(contents["Document.xml"])
    root = copy.deepcopy(state[0])
    providers = root.find("ViewProviderData")
    originals = {node.get("name"): node for node in providers}
    fallback_material = next((node.find("./Properties/Property[@name='ShapeAppearance']")
                              for node in originals.values()
                              if node.find("./Properties/Property[@name='ShapeAppearance']") is not None), None)
    for node in list(providers):
        if doc.getObject(node.get("name")) is None:
            providers.remove(node)
    for obj in doc.Objects:
        node = next((node for node in providers if node.get("name") == obj.Name), None)
        if node is None:
            node = ET.SubElement(providers, "ViewProvider", name=obj.Name, expanded="0")
            properties = ET.SubElement(node, "Properties", Count="0", TransientCount="0")
            if "PreviewColor" in obj.PropertiesList and fallback_material is not None:
                properties.append(copy.deepcopy(fallback_material))
        properties = node.find("Properties")
        if "NativeAppearance" in obj.PropertiesList:
            appearance = document.find(
                f"./ObjectData/Object[@name='{obj.Name}']/Properties/Property[@name='NativeAppearance']")
            if appearance is None or appearance.find("MaterialList") is None:
                raise ValueError(f"Native material was not serialized for {obj.Name}")
            old = properties.find("./Property[@name='ShapeAppearance']")
            replacement = ET.Element("Property", name="ShapeAppearance", type="App::PropertyMaterialList",
                                     status=old.get("status", "1") if old is not None else "1")
            material = copy.deepcopy(appearance.find("MaterialList"))
            native_file = material.get("file")
            gui_file = f"GuiAppearance_{obj.Name}"
            # FreeCAD restores each embedded file into only one property.
            contents[gui_file] = contents[native_file]
            material.set("file", gui_file)
            replacement.append(material)
            if old is not None:
                properties.remove(old)
            properties.append(replacement)
        visibility = properties.find("./Property[@name='Visibility']")
        if visibility is None:
            visibility = ET.SubElement(properties, "Property", name="Visibility",
                                       type="App::PropertyBool", status="1")
            ET.SubElement(visibility, "Bool")
        visibility.find("Bool").set("value", str(bool(obj.Visibility)).lower())
        properties.set("Count", str(len(properties.findall("Property"))))
        properties.set("TransientCount", str(len(properties.findall("_Property"))))
    providers.set("Count", str(len(providers)))
    if camera is not None:
        root.find("Camera").set("settings", camera)
    for name, data in state[1].items():
        contents.setdefault(name, data)
    contents["GuiDocument.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    path = Path(path)
    temporary = path.with_suffix(".view-build")
    gui_files = list(dict.fromkeys(node.get("file") for node in root.iter() if node.get("file")))
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        # FreeCAD streams native payloads first, then GUI XML and its payloads.
        for name, data in contents.items():
            if name != "GuiDocument.xml" and name not in gui_files:
                archive.writestr(name, data)
        archive.writestr("GuiDocument.xml", contents["GuiDocument.xml"])
        for name in gui_files:
            archive.writestr(name, contents[name])
    temporary.replace(path)
