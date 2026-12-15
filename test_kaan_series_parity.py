from pathlib import Path
import unittest
from kaan_kizilelma_tab import SERIES_39 as TAB_SERIES
from test_kaan_core_ext import SERIES_MILLI as EXT_SERIES
from test_kaan_verify_log import SERIES_39 as CLI_SERIES


class TestKaanSeriesParity(unittest.TestCase):
    def test_all_series_sources_match_39_samples(self):
        txt_vals = [
            int(x)
            for x in Path("series_milli.txt").read_text(encoding="utf-8").split()
        ]
        self.assertEqual(len(txt_vals), 39)
        self.assertEqual(sum(txt_vals), 6060)
        self.assertEqual(txt_vals[-1], 286)
        self.assertEqual(txt_vals, TAB_SERIES)
        self.assertEqual(txt_vals, EXT_SERIES)
        self.assertEqual(txt_vals, CLI_SERIES)


if __name__ == "__main__":
    unittest.main()
