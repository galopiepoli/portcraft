"""Regression coverage for legacy resource names and missing model textures."""
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation import auto_convert
from asset_audit import audit_assets


class ResourceTests(unittest.TestCase):
    def test_legacy_uppercase_names_resolve_to_copied_texture(self):
        archive = io.BytesIO()
        png = b'\x89PNG\r\n\x1a\nfixture'
        source = ('class Mod { static Item myItem = new Item().setTextureName("TestMod:ShinyGem"); '
                  'void x(){ GameRegistry.registerItem(myItem, "gem"); }}')
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('mcmod.info', json.dumps([{'modid': 'testmod', 'mcversion': '1.7.10'}]))
            z.writestr('Mod.java', source)
            z.writestr('assets/TestMod/textures/items/ShinyGem.png', png)
        jar, report, _, _ = auto_convert(archive.getvalue(), 'test.jar')
        with zipfile.ZipFile(io.BytesIO(jar)) as z:
            model = json.loads(z.read('assets/testmod/models/item/gem.json'))
            self.assertEqual(model['textures']['layer0'], 'testmod:item/shinygem')
            self.assertEqual(z.read('assets/testmod/textures/item/shinygem.png'), png)
        self.assertFalse(report['validacion_visual']['faltantes'])

    def test_missing_own_reference_is_detected(self):
        entries = {'assets/testmod/models/item/a.json': json.dumps({'textures': {'layer0': 'testmod:item/lost'}})}
        audit = audit_assets(entries, 'testmod')
        self.assertEqual(audit['faltantes'][0]['archivo'], 'assets/testmod/textures/item/lost.png')

    def test_minecraft_reference_reported(self):
        entries = {'assets/testmod/models/item/a.json': json.dumps({'textures': {'layer0': 'minecraft:item/stone'}})}
        audit = audit_assets(entries, 'testmod')
        self.assertEqual(len(audit['referencias_minecraft']), 1)


if __name__ == '__main__':
    unittest.main()
