import unittest
import sys
from pathlib import Path
from dataclasses import replace
from discovery import Advertisement, Discovery
from handicap_client import HandicapClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "substitution"))
from demo import IntegerProvider, DecimalProvider

class IndependentProviderTests(unittest.TestCase):
    def test_independent_substitution(self):
        discovery = Discovery(lambda: 0)
        first = Advertisement("integer", "i", "handicap", (1,), 0, 30)
        second = replace(first, provider="decimal")
        discovery.announce("integer", first)
        client = HandicapClient(discovery, {
            ("integer", "i", 1): IntegerProvider().corrected_seconds,
            ("decimal", "i", 1): DecimalProvider().corrected_seconds,
        })
        cases = [(0, 1000), (1, 2000), (1234, 987), (864000, 1)]
        before = [client.calculate(e, r) for e, r in cases]
        discovery.announce("decimal", second)
        discovery.withdraw("integer", replace(first, sequence=1))
        after = [client.calculate(e, r) for e, r in cases]
        self.assertTrue(all(x["provider"] == "integer" for x in before))
        self.assertTrue(all(x["provider"] == "decimal" for x in after))
        self.assertEqual([x["corrected"] for x in before],
                         [x["corrected"] for x in after])
        self.assertEqual(after[1]["corrected"], 1)
