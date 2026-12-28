from __future__ import unicode_literals

import os
import shutil
import tempfile
try:
    import unittest2 as unittest
except ImportError:
    import unittest

import ezodf
from ezodf.xmlns import CN, etree

XML_ID = "{http://www.w3.org/XML/1998/namespace}id"


class TestCopyForms(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.directory)

    def test_copied_forms_reopen_with_separate_controls(self):
        filename = os.path.join(self.directory, "forms.ods")
        doc = ezodf.newdoc(doctype="ods", filename=filename)
        sheet = ezodf.Sheet("Original", size=(1, 1))
        doc.sheets += sheet

        forms = etree.SubElement(sheet.xmlnode, CN("office:forms"))
        form = etree.SubElement(forms, CN("form:form"))
        button = etree.SubElement(form, CN("form:button"))
        button.set(XML_ID, "control9")
        button.set(CN("form:id"), "control9")
        label = etree.SubElement(form, CN("form:fixed-text"))
        label.set(CN("form:for"), "control9,external")
        shapes = etree.SubElement(sheet.xmlnode, CN("table:shapes"))
        control = etree.SubElement(shapes, CN("draw:control"))
        control.set(CN("draw:control"), "control9")
        control.set(XML_ID, "shape9")
        control.set(CN("draw:id"), "shape9")
        connector = etree.SubElement(shapes, CN("draw:connector"))
        connector.set(CN("draw:start-shape"), "shape9")
        connector.set(CN("draw:end-shape"), "external-shape")
        doc.save()

        # Prepare both copies before adding either. Saving and reopening must
        # work as it does in a read-modify-save loop.
        doc = ezodf.opendoc(filename)
        original = doc.sheets["Original"]
        first = original.copy("First copy")
        second = original.copy("Second copy")
        doc.sheets += first
        doc.sheets += second
        doc.save()
        doc = ezodf.opendoc(filename)

        for exported in doc.sheets:
            copied_button = next(exported.xmlnode.iter(CN("form:button")))
            copied_label = next(exported.xmlnode.iter(CN("form:fixed-text")))
            copied_shape = next(exported.xmlnode.iter(CN("draw:control")))
            copied_connector = next(
                exported.xmlnode.iter(CN("draw:connector"))
            )
            identifier = copied_button.get(XML_ID)
            self.assertEqual(copied_button.get(CN("form:id")), identifier)
            self.assertEqual(copied_shape.get(CN("draw:control")), identifier)
            shape_id = copied_shape.get(XML_ID)
            self.assertEqual(copied_shape.get(CN("draw:id")), shape_id)
            self.assertEqual(
                copied_connector.get(CN("draw:start-shape")), shape_id,
            )
            self.assertEqual(
                copied_connector.get(CN("draw:end-shape")), "external-shape",
            )
            self.assertEqual(
                copied_label.get(CN("form:for")), identifier + ",external"
            )
            if exported.name == "Original":
                self.assertEqual(identifier, "control9")
            else:
                self.assertNotEqual(identifier, "control9")


    def test_legacy_form_id_is_relinked_without_adding_an_xml_id(self):
        sheet = ezodf.Sheet("Legacy", size=(1, 1))
        forms = etree.SubElement(sheet.xmlnode, CN("office:forms"))
        form = etree.SubElement(forms, CN("form:form"))
        button = etree.SubElement(form, CN("form:button"))
        button.set(CN("form:id"), "legacy")
        shapes = etree.SubElement(sheet.xmlnode, CN("table:shapes"))
        control = etree.SubElement(shapes, CN("draw:control"))
        control.set(CN("draw:control"), "legacy")

        copied = sheet.copy()
        copied_button = next(copied.xmlnode.iter(CN("form:button")))
        copied_control = next(copied.xmlnode.iter(CN("draw:control")))
        new_id = copied_button.get(CN("form:id"))

        self.assertNotEqual(new_id, "legacy")
        self.assertIsNone(copied_button.get(XML_ID))
        self.assertEqual(copied_control.get(CN("draw:control")), new_id)
        self.assertEqual(button.get(CN("form:id")), "legacy")


    def test_only_form_controls_are_relabelled(self):
        sheet = ezodf.Sheet("Sheet", size=(1, 1))
        forms = etree.SubElement(sheet.xmlnode, CN("office:forms"))
        model = etree.SubElement(forms, CN("xforms:model"))
        bind = etree.SubElement(model, CN("xforms:bind"))
        bind.set("id", "binding")
        instance = etree.SubElement(model, CN("xforms:instance"))
        payload = etree.SubElement(instance, "item")
        payload.set(XML_ID, "instance-item")

        form = etree.SubElement(forms, CN("form:form"))
        button = etree.SubElement(form, CN("form:button"))
        button.set(XML_ID, "current-id")
        # A legacy file may contain mismatched aliases even though ODF
        # requires them to agree. Don't merge two existing linked values.
        button.set(CN("form:id"), "legacy-id")
        button.set(CN("xforms:bind"), "binding")
        shapes = etree.SubElement(sheet.xmlnode, CN("table:shapes"))
        for target in ("current-id", "legacy-id", "external"):
            control = etree.SubElement(shapes, CN("draw:control"))
            control.set(CN("draw:control"), target)

        copied = sheet.copy()
        copied_forms = copied.xmlnode.find(CN("office:forms"))
        self.assertEqual(
            etree.tostring(copied_forms.find(CN("xforms:model"))),
            etree.tostring(model),
        )
        copied_button = next(copied_forms.iter(CN("form:button")))
        modern_id = copied_button.get(XML_ID)
        legacy_id = copied_button.get(CN("form:id"))
        self.assertNotEqual(modern_id, "current-id")
        self.assertNotEqual(legacy_id, "legacy-id")
        self.assertNotEqual(modern_id, legacy_id)
        self.assertEqual(copied_button.get(CN("xforms:bind")), "binding")
        self.assertEqual(
            [element.get(CN("draw:control"))
             for element in copied.xmlnode.iter(CN("draw:control"))],
            [modern_id, legacy_id, "external"],
        )
