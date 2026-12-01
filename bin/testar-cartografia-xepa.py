"""Confere as parcelas da cena MacQUPS e o formato consumido pelo mapa M."""

from pathlib import Path
from runpy import run_path
import unittest

from shapely.geometry import Polygon, box


BIN = Path(__file__).resolve().parent
Scene = run_path(str(BIN / "restaurar-xepa-gallery.py"))["Scene"]
build_map = run_path(str(BIN / "xepa-cartografia.py"))["build_map"]


class CartographyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = Scene(BIN.parent / "docs/insumos/xepa-objectos-pista-uv0.glb")
        cls.layers = {
            "pista": box(0, 0, 10, 10).difference(box(2, 2, 5, 5)),
            "passeio": box(10, 0, 15, 10),
            "terreno": box(15, 0, 20, 10),
        }
        cls.point = {"id": "XY 01", "name": "Xepa Gallery", "x": 0, "z": 85}

    def test_macqups_uses_all_original_parcels(self):
        city_map = build_map(self.scene, self.layers, [self.point])
        self.assertEqual([lot["id"] for lot in city_map["lots"]], [f"R{i:02}" for i in range(1, 35)])
        for lot in city_map["lots"]:
            exterior, *holes = lot["polygon"]
            polygon = Polygon(exterior, holes)
            self.assertTrue(polygon.is_valid)
            self.assertAlmostEqual(polygon.area, 60 * 48, places=2)
            self.assertIsNone(lot["owner"])
            self.assertEqual(lot["contents"], [])
            self.assertNotEqual(exterior[0], exterior[-1])
        self.assertEqual(city_map["points"], [self.point])

    def test_map_retains_layer_holes(self):
        city_map = build_map(self.scene, self.layers, [])
        exterior, *holes = city_map["layers"]["pista"][0]
        self.assertEqual(len(holes), 1)
        self.assertEqual(Polygon(exterior, holes).area, self.layers["pista"].area)

    def test_duplicate_points_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "XY 01"):
            build_map(self.scene, self.layers, [self.point, self.point])


if __name__ == "__main__":
    unittest.main()
