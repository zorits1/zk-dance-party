"""Executable examples for ASTRA-001. No model or network required."""
import json
from pathlib import Path
import unittest

SPEC = Path(__file__).resolve().parents[2] / "docs/choreo/choreo_timeline_spec.md"


def check(doc):
    def require(ok):
        if not ok:
            raise ValueError("invalid timeline")

    grid = doc["beatMs"]
    require(all(type(t) is int and 0 <= t <= doc["durationMs"] for t in grid))
    require(all(a < b for a, b in zip(grid, grid[1:])))
    runs = {}
    end = 0
    for run in doc["runs"]:
        require(run["cutId"] not in runs)
        require(end <= run["startMs"] < run["endMs"] <= doc["durationMs"])
        runs[run["cutId"]] = run
        end = run["endMs"]
    items = {}
    for c in doc["candidates"]:
        key = c["occurrenceId"]
        require(key not in items and c["cutId"] in runs)
        items[key] = c
        run = runs[c["cutId"]]
        i, n = c["beatStart"], c["beatCount"]
        require(0 <= i < i+n < len(grid))
        require(run["startMs"] <= grid[i] == c["startMs"] < c["endMs"] == grid[i+n] <= run["endMs"])
    seq = doc["selected"]
    require(set(seq) <= items.keys() and len(set(seq)) == len(seq))
    edges = []
    for left, right in zip(seq, seq[1:]):
        a, b = items[left], items[right]
        require(a["endMs"] <= b["startMs"])
        joined = a["cutId"] == b["cutId"] and a["endMs"] == b["startMs"]
        edges.append([left, right, "join" if joined else "break"])
    require(edges == doc["transitions"])
    for first, last, beats in doc["phrases"]:
        i, j = seq.index(first), seq.index(last)
        require(i <= j and beats in (8, 16, 32))
        require("firstOne" in doc and (items[first]["beatStart"]-doc["firstOne"]) % 8 == 0)
        require(all(edge[2] == "join" for edge in edges[i:j]))
        require(sum(items[key]["beatCount"] for key in seq[i:j+1]) == beats)
    return [items[key].get("moveId") for key in seq]


class TimelineSpec(unittest.TestCase):
    def setUp(self):
        self.d = json.loads(SPEC.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0])

    def test_return_and_unresolved(self):
        self.assertEqual(check(self.d), ["A", "A_prime", "B", "A", None])

    def test_cut(self):
        self.d["transitions"][-1][2] = "join"
        self.assertRaises(ValueError, check, self.d)

    def test_cross_cut_phrase(self):
        self.d["phrases"].append(["d", "e", 16])
        self.assertRaises(ValueError, check, self.d)

    def test_overlap(self):
        self.d.update(selected=["a", "x"], transitions=[["a", "x", "break"]], phrases=[])
        self.assertRaises(ValueError, check, self.d)

    def test_gap(self):
        self.d.update(selected=["a", "c"], transitions=[["a", "c", "break"]], phrases=[])
        check(self.d)
        self.d["transitions"][0][2] = "join"
        self.assertRaises(ValueError, check, self.d)

    def test_duplicate_occurrence(self):
        self.d["candidates"][1]["occurrenceId"] = "a"
        self.assertRaises(ValueError, check, self.d)

    def test_variable_tempo(self):
        self.d["beatMs"][8] += 37
        self.assertRaises(ValueError, check, self.d)
        self.d["candidates"][0]["endMs"] += 37
        self.d["candidates"][2]["startMs"] += 37
        check(self.d)

    def test_no_downbeat(self):
        del self.d["firstOne"]
        self.assertRaises(ValueError, check, self.d)
        self.d["phrases"] = []
        check(self.d)
