#!/usr/bin/env python
# coding:utf-8
# Purpose: test bayte stream manager
# Created: 25.02.2011
# Copyright (C) 2011, Manfred Moitzi
# License: MIT license
from __future__ import division, print_function, unicode_literals

__author__ = "mozman <mozman@gmx.at>"

# Standard Library
try:
    import unittest2 as unittest
except ImportError:
    import unittest

import os
import tempfile
import zipfile
from io import BytesIO

# trusted or separately tested modules
from mytesttools import getdatafile

# object to test
from ezodf.bytestreammanager import ByteStreamManager
from ezodf.compatibility import is_zipfile


class ZipMock:
    writtenfiles = []

    def writestr(self, zipinfo, stream):
        ZipMock.writtenfiles.append(zipinfo.filename)


class TestByteStreamManager(unittest.TestCase):
    def get_empty_odt(self):
        with open(getdatafile("empty.odt"), "rb") as fp:
            return fp.read()

    def test_constructor(self):
        data = self.get_empty_odt()
        fm = ByteStreamManager(data)
        self.assertTrue(fm.has_zip())

    def test_to_zip_manifest(self):
        fm = ByteStreamManager()
        fm.register("addfirst", "SilentHill")
        fm.register("addsecond", "SinCity")
        fm.register("mimetype", "MaxPayne")
        zippo = ZipMock()
        fm._tozip(zippo)
        self.assertEqual(
            zippo.writtenfiles[0],
            "mimetype",
            "file 'mimetype' SHOULD be the first written file",
        )

    def test_failed_save_preserves_destination_and_allows_retry(self):
        class BrokenPart:
            def tobytes(self):
                raise ValueError("cannot serialize part")

        original = self.get_empty_odt()
        fm = ByteStreamManager(original)
        fm.register("mimetype", fm.get_bytes("mimetype"))
        fm.register("extra.txt", BrokenPart())
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "existing.odt")
            with open(path, "wb") as stream:
                stream.write(original)

            with self.assertRaises(ValueError):
                fm.save(path)
            with open(path, "rb") as stream:
                self.assertEqual(stream.read(), original)

            fm.register("extra.txt", "recovered")
            fm.save(path)
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.namelist()[0], "mimetype")
                self.assertEqual(archive.read("extra.txt"), b"recovered")
                self.assertIn("content.xml", archive.namelist())

    def test_tobytes_result_type(self):
        fm = ByteStreamManager()
        fm.register("addfirst", "SilentHill")
        fm.register("addsecond", "SinCity")
        fm.register("mimetype", "MaxPayne")
        resultbuffer = fm.tobytes()
        self.assertTrue(is_zipfile(BytesIO(resultbuffer)))

    def test_tobytes_result_content(self):
        def get_filelist(buffer):
            z = zipfile.ZipFile(BytesIO(buffer), "r")
            files = z.namelist()
            z.close()
            return files

        data = self.get_empty_odt()
        fm = ByteStreamManager(data)
        mimetype = fm.get_bytes("mimetype")
        fm.register("mimetype", mimetype)
        result = fm.tobytes()
        self.assertEqual(mimetype, result[38:77])

        expected_files = get_filelist(data)
        result_files = get_filelist(result)
        self.assertSetEqual(set(expected_files), set(result_files))


if __name__ == "__main__":
    unittest.main()
