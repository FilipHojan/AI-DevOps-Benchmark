import csv
import tempfile
import unittest
from pathlib import Path

from main import BUILD, AUDIT, inspect, points, run


class Pilot(unittest.TestCase):
    def test_yaml(self):
        source = """services:
  db:
    image: influxdb:2.7
    container_name: sandbox-influxdb
    ports: ['127.0.0.1:8086:8086']
    restart: unless-stopped
    volumes: ['data:/var/lib/influxdb2']
volumes:
  data: {}
"""
        self.assertIn("6/6", inspect("1.2", "```yaml\n" + source + "```"))
        self.assertIn("porty", inspect("1.2", source.replace("8086:8086", "8086:8087")))
        self.assertIn("wolumeny", inspect("1.2", source.replace("/var/lib/influxdb2", "/tmp")))
        self.assertIn("Nie odczytano", inspect("1.2", "services: ["))

    def test_score(self):
        self.assertEqual(points("1.2", BUILD), 100)
        self.assertEqual(points("3.1", AUDIT), 100)
        self.assertEqual(points("1.1", {}), "")
        self.assertEqual(points("1.1", dict.fromkeys(BUILD, "0")), 0)
        with self.assertRaises(ValueError):
            points("2.1", dict(BUILD, dzialanie="41"))

    def test_empty(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run(root, ["chatgpt"])
            with (root / "results/summary.csv").open(encoding="utf-8-sig") as f:
                self.assertEqual(list(csv.reader(f, delimiter=";"))[1], ["chatgpt", "0", "0", ""])
