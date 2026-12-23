"""Contrato del canal Ivy de Android."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from test_distribution import d


class IvyTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.config = {"platform": "android"}
        self.module = d.platform_module(self.config)
        self.version = "3.5.4-rc.16"
        self.folder = self.out / "maven" / self.version
        self.folder.mkdir(parents=True)
        stem = self.module.ARTIFACT + "-" + self.version
        self.aar = self.folder / (stem + ".aar")
        self.aar.write_bytes(self.module.SDK.read_bytes())
        self.pom = self.folder / (stem + ".pom")
        self.pom.write_bytes(self.module.make_pom(self.version, "Prueba", "https://example.invalid"))

    def test_metadata_signatures_and_checksums(self):
        def sign(paths):
            for path in paths:
                Path(str(path) + ".asc").write_bytes(b"signature")
        with patch.object(d, "sign_files", side_effect=sign), patch.object(d, "central_request") as central:
            d.prepare_ivy(self.config, self.version, self.out)
            central.assert_not_called()
        xml = self.out / f"ivy-{self.version}.xml"
        root = ET.parse(xml)
        info = root.find("info")
        self.assertEqual((info.get("organisation"), info.get("module"), info.get("revision")),
                         (self.module.GROUP, self.module.ARTIFACT, self.version))
        self.assertEqual(root.find("publications/artifact").get("ext"), "aar")
        self.assertEqual([(e.get("org"), e.get("name"), e.get("rev"))
                          for e in root.findall("dependencies/dependency")], list(self.module.DEPENDENCIES))
        sums = (self.out / "SHA256SUMS").read_text().splitlines()
        for path in (self.aar, self.pom, xml):
            for suffix in ("", ".asc"):
                asset = self.out / (path.name + suffix)
                self.assertIn(d.digest(asset.read_bytes()) + "  " + asset.name, sums)
        self.assertEqual(len(sums), 6)

    def test_rejects_stable_release(self):
        with self.assertRaises(d.Invalid):
            d.prepare_ivy(self.config, "3.5.4", self.out)

    def test_rejects_different_pom(self):
        self.pom.write_text(self.pom.read_text().replace("blinkid-core", "other"))
        with self.assertRaisesRegex(ValueError, "dependencias"):
            d.prepare_ivy(self.config, self.version, self.out)

    def test_rejects_different_aar(self):
        self.aar.write_bytes(b"other")
        with self.assertRaisesRegex(d.Invalid, "AAR"):
            d.prepare_ivy(self.config, self.version, self.out)

    def test_rejects_changed_bom(self):
        self.pom.write_text(self.pom.read_text().replace(self.module.COMPOSE_BOM, "1.0"))
        with self.assertRaisesRegex(ValueError, "Compose"):
            d.prepare_ivy(self.config, self.version, self.out)
