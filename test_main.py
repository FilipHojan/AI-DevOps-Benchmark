import csv
import tempfile
import unittest
from pathlib import Path

from main import BUILD, AUDIT, OLD_IDS, attempts, cli, inspect, observations, points, run


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.reader(stream, delimiter=";"))


class StudyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "results"

    def test_default_and_independent_scores(self):
        cli([], self.root)
        review = self.root / "review.csv"
        header, *rows = read_table(review)
        self.assertEqual(len(rows), 54)
        for r in rows:
            group, case = r[:2]
            if group not in ("chatgpt", "openai_szybki", "openai_sredni"):
                continue
            if group == "openai_sredni" and case != "1.2":
                continue
            (self.root / "responses" / group / (case + ".txt")).write_text("test", encoding="utf-8")
            r[header.index("model")] = "model A"
            r[header.index("tryb_ui")] = "próba"
            for key, limit in (AUDIT if case.startswith("3.") else BUILD).items():
                r[header.index(key)] = str(0 if group == "chatgpt" else limit)
        with review.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream, delimiter=";").writerows([header, *rows])
        cli(["--all"], self.root)
        for study in ("openai", "narzedzia"):
            self.assertEqual(len(read_table(self.out / study / "results.csv")), 28)
        tools = read_table(self.out / "narzedzia/porownanie.csv")
        modes = read_table(self.out / "openai/porownanie.csv")
        self.assertEqual(tools[0], ["Test", "ChatGPT", "Claude", "Microsoft Copilot"])
        self.assertEqual(modes[0], ["Test", "Szybki", "Średni", "Wysoki"])
        self.assertEqual(tools[-1], ["Suma / 900", "0", "", ""])
        self.assertEqual(modes[-1], ["Suma / 900", "900", "", ""])
        self.assertEqual(modes[2], ["1.2", "100", "100", ""])

    def test_legacy_and_conflict(self):
        cli(["--study", "openai"], self.root)
        self.assertFalse((self.out / "narzedzia").exists())
        old = self.root / "responses/tryb2"
        old.mkdir()
        (old / "1.2.txt").write_text("test", encoding="utf-8")
        review = self.root / "review.csv"
        original = review.read_text(encoding="utf-8-sig")
        for new_id, old_id in OLD_IDS.items():
            original = original.replace(new_id, old_id)
        review.write_text(original, encoding="utf-8-sig")
        cli(["--study", "openai"], self.root)
        self.assertEqual(read_table(self.out / "openai/summary.csv")[2][1], "1")
        self.assertEqual(review.read_text(encoding="utf-8-sig"), original)
        (self.root / "responses/openai_sredni/1.2.txt").write_text("inne", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Różne odpowiedzi"):
            cli([], self.root)

    def test_saved_cards_and_local_override(self):
        cli(["--study", "narzedzia"], self.root)
        folder = self.root / "responses" / "chatgpt"
        dest = self.out / "narzedzia"
        for task, count in [(1, 35), (2, 35), (3, 100)]:
            case = f"{task}.1"
            (folder / f"{case}.txt").write_text("test", encoding="utf-8")
            (folder / f"{case}.review.csv").write_text(
                "grupa;test;proba;potwierdzone;punkty_100\n"
                f"chatgpt;{case};1;{count};{100 if task == 3 else ''}\n", encoding="utf-8")
        cli(["--study", "narzedzia"], self.root)
        tech = read_table(dest / "technologie.csv")
        self.assertEqual(tech[1], ["Terraform", "170", "", ""])
        self.assertEqual(tech[-1][1], "")
        self.assertIn(">170</text>", (dest / "technologie.svg").read_text(encoding="utf-8"))
        self.assertEqual(read_table(dest / "summary.csv")[1], ["chatgpt", "3", "1", ""])
        review = self.root / "review.csv"
        header, *rows = read_table(review)
        for key in BUILD:
            rows[0][header.index(key)] = "0"
        with review.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream, delimiter=";").writerows([header, *rows])
        cli(["--study", "narzedzia"], self.root)
        self.assertEqual(read_table(dest / "technologie.csv")[1][1], "135")

    def test_tools_only(self):
        cli(["--study", "narzedzia"], self.root)
        self.assertFalse((self.out / "openai").exists())
        self.assertEqual(len(read_table(self.out / "narzedzia/results.csv")), 28)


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
