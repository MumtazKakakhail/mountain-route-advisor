"""Focused checks for added destinations and optional via-waypoint planning."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from api import _make_plan, _meta  # noqa: E402


class ExtendedNetworkTests(unittest.TestCase):
    def test_metadata_includes_gilgit_baltistan_destinations(self):
        names = {city["name"] for city in _meta()["cities"]}
        self.assertTrue({
            "Chitral", "Shandur Pass", "Ghizer", "Naltar Valley",
            "Khunjerab Pass", "Shigar", "Khaplu", "Deosai Plains",
            "Astore", "Rama Meadows",
        }.issubset(names))

    def test_shandur_waypoint_connects_chitral_to_gilgit_in_summer(self):
        result = _make_plan({
            "start": "Islamabad", "goal": "Gilgit", "via": "Shandur Pass",
            "month": 7, "weather": "none", "vehicle": "sedan",
        })
        path = result["recommended"]["path"]
        for city in ("Peshawar", "Chitral", "Mastuj", "Shandur Pass", "Phander", "Ghizer", "Gilgit"):
            self.assertIn(city, path)
        self.assertEqual(path[0], "Islamabad")
        self.assertEqual(path[-1], "Gilgit")

    def test_shandur_approaches_are_closed_in_winter(self):
        result = _make_plan({
            "start": "Islamabad", "goal": "Gilgit", "via": "Shandur Pass",
            "month": 1, "weather": "none", "vehicle": "sedan",
        })
        shandur_roads = [
            segment for segment in result["segments"]
            if "Shandur Pass" in (segment["a"], segment["b"])
        ]
        self.assertTrue(shandur_roads)
        self.assertTrue(all(segment["risk"] == "closed" for segment in shandur_roads))
        self.assertIsNone(result["recommended"])

    def test_waypoint_must_be_a_different_known_city(self):
        payload = {
            "start": "Islamabad", "goal": "Gilgit", "via": "Gilgit",
            "month": 7, "weather": "none", "vehicle": "sedan",
        }
        with self.assertRaisesRegex(ValueError, "waypoint must differ"):
            _make_plan(payload)


if __name__ == "__main__":
    unittest.main()
