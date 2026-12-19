"""Offline pilot. Never run model-generated code."""
import argparse
import csv
import re
import shutil
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
GROUPS = ("chatgpt", "claude", "copilot", "tryb1", "tryb2", "tryb3")
CASES = [f"{i}.{j}" for i in range(1, 4) for j in range(1, 4)]
BUILD = dict(walidacja=20, dzialanie=40, wymagania=30, zmienne=5, komentarze=5)
AUDIT = dict(wykrycie=45, naprawa=30, trafnosc=15, jakosc=10)
PROMPT_REVISION = "01c5860450b16e2586bbc4f002927982f7686763"


def points(case, row):
    rubric = AUDIT if case.startswith("3.") else BUILD
    score = 0
    for key, limit in rubric.items():
        if row.get(key) in (None, ""):
            return ""
        value = int(row[key])
        if not 0 <= value <= limit:
            raise ValueError(f"{case}: {key} poza zakresem 0–{limit}")
        score += value
    return score


def extract(raw):
    blocks = re.findall(r"(?ms)^[ \t]*```[^\n]*\n(.*?)^[ \t]*```[ \t]*$", raw)
    return "\n".join(blocks) if blocks else raw


class StrictLoader(yaml.SafeLoader):
    """Reject duplicate keys before SafeLoader silently overwrites them."""
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                continue
            key = self.construct_object(key_node)
            if key in seen:
                raise ValueError("powtórzony klucz YAML")
            seen.add(key)
        return super().construct_mapping(node, deep)


def yaml_checks(code, count):
    doc = yaml.load(code, Loader=StrictLoader)
    services = doc["services"]
    declared = doc.get("volumes", {})
    if not isinstance(services, dict) or not services or not isinstance(declared, dict):
        raise ValueError("struktura YAML")
    expected = {"sandbox-influxdb" + (f"-{i+1}" if count > 1 else ""):
                f"127.0.0.1:{8086+i}:8086" for i in range(count)}
    checks = {"liczba": len(services) == count,
              "nazwy": {s.get("container_name") for s in services.values()} == set(expected),
              "obraz": True, "porty": True, "restart": True}
    disks = set()
    for s in services.values():
        checks["obraz"] &= s.get("image") in (
            "influxdb:2.7", "docker.io/influxdb:2.7", "docker.io/library/influxdb:2.7")
        checks["restart"] &= s.get("restart") == "unless-stopped"
        name = s.get("container_name")
        checks["porty"] &= name in expected and s.get("ports") in (
            [expected[name]], [expected[name] + "/tcp"])
        targets = []
        for mount in s.get("volumes", []):
            parts = mount.split(":")
            if len(parts) >= 2 and parts[1].rstrip("/") == "/var/lib/influxdb2":
                targets.append(parts)
        if len(targets) == 1:
            vol, _, *flags = targets[0]
            if vol in declared and flags in ([], ["rw"]):
                settings = declared[vol] or {}
                if not settings.get("external"):
                    disks.add(settings.get("name", vol))
    checks["wolumeny"] = len(disks) == count == len(services)
    return checks


def attempts(row):
    # Separate measure; missing follow-up is not an unsuccessful five-try run.
    value = row.get("pierwszy_sukces", "").strip()
    if value == "":
        return ""
    if value not in ("0", "1", "2", "3", "4", "5"):
        raise ValueError("pierwszy_sukces: 1–5, 0 po pięciu porażkach lub puste")
    return 6 - int(value) if value != "0" else 0


def observations(case, raw):
    """These flags require review, never use them as a final grade."""
    if case.startswith("3."):
        return "Diagnoza według klucza"
    code = extract(raw)
    lines = code.splitlines()
    comments = sum(line.lstrip().startswith(("#", "//", "/*"))
                   for line in lines if line.strip())
    if case.endswith(".3") and code.lstrip().startswith("#!"):
        comments -= 1
    flags = [f"Linie zaczynające się od komentarza: {comments}"]
    if case.endswith(".1"):
        declared = set(re.findall(r'(?m)^\s*variable\s+"([\w-]+)"', code))
        used = set(re.findall(r'\bvar\.([\w-]+)', code))
        if declared - used:
            flags.append("sprawdź użycie: " + ", ".join(sorted(declared - used)))
        if case == "2.1" and not re.search(r'(?m)^\s*module\s+"', code):
            flags.append("nie znaleziono wywołania modułu")
    if case.endswith(".3"):
        if "/health" not in code:
            flags.append("sprawdź kontrolę /health")
        if not code.lstrip().startswith("#!"):
            flags.append("brak shebangu")
    return " | ".join(flags)


def inspect(case, raw):
    if case.startswith("3."):
        return "Oceń diagnozę wg klucza. Poprawki sprawdź osobno."
    code = extract(raw)
    if case.endswith(".2"):
        try:
            checks = yaml_checks(code, 1 if case == "1.2" else 3)
            failed = [k for k, ok in checks.items() if not ok]
            return f"YAML {6-len(failed)}/6. Sprawdź: " + (", ".join(failed) or "brak odchyleń")
        except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError, RecursionError):
            return "Nie odczytano struktury Compose. Sprawdź format odpowiedzi."
    if case.endswith(".1"):
        names = ["values.tf", "sandbox.tfvars", "sandbox.tfbackend"]
        missing = [n for n in names if n not in raw]
        return "Nazwy plików TF do sprawdzenia: " + (", ".join(missing) or "brak") + ". Wymaga walidacji HCL."
    results = []
    for cmd in (["bash", "--noprofile", "--norc", "-n"], ["shellcheck", "-s", "bash", "-"]):
        if not shutil.which(cmd[0]):
            results.append(cmd[0] + " niedostępny")
            continue
        try:
            check = subprocess.run(cmd, input=code.encode(), capture_output=True,
                                   timeout=8, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            results.append(cmd[0] + (" OK" if check.returncode == 0 else " sprawdź"))
        except (OSError, subprocess.TimeoutExpired):
            results.append(cmd[0] + " brak pomiaru")
    return ", ".join(results)


def run(root, groups):
    review = root / "review.csv"
    fields = ["grupa", "test", "model", "plan", "data", *BUILD, *AUDIT, "pierwszy_sukces"]
    if not review.exists():
        with review.open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(fields)
            for group in GROUPS:
                for case in CASES:
                    writer.writerow([group, case] + [""] * (len(fields) - 2))
    with review.open(encoding="utf-8-sig", newline="") as f:
        rows = {(r["grupa"], r["test"]): r for r in csv.DictReader(f, delimiter=";")}
    out = root / "results"
    out.mkdir(exist_ok=True)
    report, totals = [], []
    for group in groups:
        folder = root / "responses" / group
        folder.mkdir(parents=True, exist_ok=True)
        done, scores = 0, []
        for case in CASES:
            file = folder / (case + ".txt")
            raw = file.read_text(encoding="utf-8-sig").strip() if file.exists() else ""
            row = rows[group, case]
            score = points(case, row) if raw else ""
            if score != "":
                scores.append(score)
            done += bool(raw)
            diagnostic = inspect(case, raw) if raw else "Brak odpowiedzi"
            match = re.match(r"YAML ([0-6])/6", diagnostic)
            suggested = 5 * int(match[1]) if match else ""
            report.append([group, case, diagnostic, suggested, score,
                           observations(case, raw) if raw else "",
                           attempts(row) if raw and not case.startswith("3.") else "",
                           PROMPT_REVISION])
        totals.append([group, done, len(scores), sum(scores) if len(scores) == 9 else ""])
        print(f"{group}: {done}/9 odpowiedzi, {len(scores)}/9 ocen")
    for name, headers, data in [
        ("results", ["grupa", "test", "kontrola_wstepna", "propozycja_wymagania_30",
                     "punkty_100", "uwagi_do_sprawdzenia", "efektywnosc_5", "wersja_promptow"], report),
        ("summary", ["grupa", "odpowiedzi", "oceniono", "punkty_900"], totals),
    ]:
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(headers)
            writer.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Dołącz badanie II")
    run(ROOT, GROUPS if parser.parse_args().all else GROUPS[:3])
