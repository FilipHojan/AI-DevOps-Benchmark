import csv
import tempfile
import unittest
from pathlib import Path

from main import BUILD, AUDIT, attempts, inspect, observations, points, run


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
        self.assertIn("6/6", inspect("1.2", source.replace("8086:8086", "8086:8086/tcp")))
        self.assertIn("Nie odczytano", inspect("1.2", source + "services: {}\n"))
        self.assertIn("wolumeny", inspect("1.2", source.replace("influxdb2", "influxdb2:ro")))

    def test_three_containers(self):
        source = "services:\n" + "".join(f"""
  db{i}:
    image: influxdb:2.7
    container_name: sandbox-influxdb-{i}
    ports: ['127.0.0.1:{8085+i}:8086']
    restart: unless-stopped
    volumes: ['d{i}:/var/lib/influxdb2']
""" for i in [1, 2, 3]) + "volumes: {d1: {}, d2: {}, d3: {}}"
        self.assertIn("6/6", inspect("2.2", source))
        shared = source.replace("d3:/", "d2:/")
        self.assertIn("wolumeny", inspect("2.2", shared))
        alias = source.replace("d2: {}, d3: {}", "d2: {name: x}, d3: {name: x}")
        self.assertIn("wolumeny", inspect("2.2", alias))

    def test_observations(self):
        self.assertIn("komentarza: 0", observations("1.3", "#!/bin/bash\necho OK"))
        self.assertIn("sprawdź użycie: port", observations("1.1", 'variable "port" {}'))
        self.assertIn("modułu", observations("2.1", 'variable "port" {}'))

    def test_attempts(self):
        self.assertEqual(attempts({}), "")
        for value, expected in enumerate([0, 5, 4, 3, 2, 1]):
            self.assertEqual(attempts({"pierwszy_sukces": str(value)}), expected)
        with self.assertRaises(ValueError):
            attempts({"pierwszy_sukces": "6"})

    def test_prompt_inputs(self):
        folder = Path(__file__).parent / "prompts"
        for tech in (1, 2, 3):
            prompts = [(folder / f"{task}.{tech}.txt").read_text(encoding="utf-8")
                       for task in (1, 2, 3)]
            for prompt in prompts:
                for phrase in ("Ubuntu 24.04", "influxdb:2.7", "127.0.0.1", "unless-stopped"):
                    self.assertIn(phrase, prompt)
            source, audit = [p.split("Kod wejściowy\n\n")[1] for p in prompts[1:]]
            fixed = audit.replace("0.0.0.0", "127.0.0.1").replace("8087", "8086")
            self.assertEqual(fixed.replace("/tmp/unused", "/var/lib/influxdb2"), source)
            if tech == 2:
                self.assertIn("6/6", inspect("1.2", source.split("\n", 1)[1]))
                self.assertIn("4/6", inspect("1.2", audit.split("\n", 1)[1]))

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
