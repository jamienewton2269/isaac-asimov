import unittest
from dataclasses import replace
from discovery import Advertisement, Discovery
from handicap_client import HandicapClient

class ClientTests(unittest.TestCase):
    def setUp(self):
        self.d = Discovery(lambda: 0)
        self.a = Advertisement("a", "i", "handicap", (1,), 0, 10)
        self.d.announce("a", self.a)
        self.d.announce("b", replace(self.a, provider="b"))
        self.providers = {("a","i",1): lambda e,r: (2*e*1000+r)//(2*r), ("b","i",1): lambda e,r: (2*e*1000+r)//(2*r)}
        self.c = HandicapClient(self.d, self.providers)
    def test_switch(self):
        self.assertEqual(self.c.calculate(1200,1000)["provider"], "a")
        self.d.withdraw("a", replace(self.a, sequence=1))
        self.assertEqual(self.c.calculate(1200,1000), {"status":"calculated","elapsed":1200,"corrected":1200,"provider":"b"})
    def test_timeout(self):
        def fail(e,r): raise TimeoutError()
        self.providers[("a","i",1)] = fail
        self.assertEqual(self.c.calculate(1200,1000)["provider"], "b")
    def test_absence(self):
        self.providers.clear()
        self.assertEqual(self.c.calculate(1200,1000), {"status":"unavailable","elapsed":1200})
    def test_invalid_result(self):
        self.providers[("a","i",1)] = lambda e,r: -1
        with self.assertRaises(ValueError): self.c.calculate(1200,1000)
    def test_invalid_input(self):
        with self.assertRaises(ValueError): self.c.calculate(1200,0)
