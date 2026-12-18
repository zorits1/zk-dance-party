"""Offline checks against the published catalogue, independent of selection order."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import pro_moves as pm


ROOT = Path(__file__).resolve().parents[2]


def generate(keys):
    ids = pm.MoveIds()
    return {key: ids.allocate(*key) for key in keys}


class ProIds(unittest.TestCase):
    def test_published_ids_by_original_window(self):
        moves = json.loads((ROOT / "data/pro_moves.json").read_text(encoding="utf-8"))["moves"]
        self.assertEqual(len(moves), len({m["id"] for m in moves}))
        legacy = pm.MoveIds().legacy
        self.assertEqual(len(legacy), 237)
        expected = {}
        for m in moves:
            mid, name, kind = m["id"], m["src"], m["kind"]
            if "X" in mid[3:]:
                continue  # new-format IDs have no embedded beat
            genre, mode, _, dancer, _, phrase = name.split("_")
            prefix = ("P" if kind == "m" else "F") + genre[1:] + phrase[-2:] + dancer[1:]
            self.assertTrue(mid.startswith(prefix))
            start = int(mid[len(prefix):].removesuffix("b")) - {"sBM": 1, "sFM": 2}[mode]
            expected[kind, name, start] = mid
        self.assertEqual(expected, legacy)
        self.assertEqual(generate(reversed(list(expected))), expected)
        self.assertEqual(expected["m", "gMH_sBM_cAll_d22_mMH1_ch05", 3], "PMH05224b")
        self.assertEqual(expected["m", "gWA_sBM_cAll_d25_mWA3_ch08", 5], "PWA08256b")

    def test_new_windows_order_and_regeneration(self):
        keys = [("m", f"gMH_sBM_cAll_d22_mMH{i}_ch05", b)
                for i in (0, 1, 3, 5) for b in (3, 800)]
        result = generate(keys)
        self.assertEqual(result, generate(reversed(keys)))
        self.assertEqual(result, generate(keys))
        self.assertEqual(len(set(result.values())), len(keys))
        self.assertEqual(result[keys[4]], "PMH05224")
        self.assertRegex(result[keys[0]], r"^PMHX[0-9a-f]{16}$")

    def test_duplicate_window_rejected(self):
        key = ("f", "gBR_sFM_cAll_d04_mBR0_ch01", 0)
        with self.assertRaisesRegex(ValueError, "duplicate move ID"):
            generate([key, key])

    def test_collision_with_absent_legacy_id(self):
        with patch.object(pm, "new_move_id", return_value="PMH05224b"):
            with self.assertRaisesRegex(ValueError, "duplicate move ID"):
                generate([("m", "gMH_sBM_cAll_d22_mMH5_ch05", 3)])

    def test_collision_between_new_windows(self):
        with patch.object(pm, "new_move_id", return_value="PMHX123"):
            with self.assertRaisesRegex(ValueError, "duplicate move ID"):
                generate([("m", "gMH_sBM_cAll_d22_mMH5_ch05", b) for b in (0, 1)])

    def test_invalid_registry(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "registry.json"
            for row in [["f", "gBR", 0, "ID"], ["m", "gWA", 0, "other"]]:
                path.write_text(json.dumps([["m", "gWA", 0, "ID"], row]))
                with self.assertRaisesRegex(ValueError, "duplicate registry"):
                    pm.MoveIds(path)
