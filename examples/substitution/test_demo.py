import unittest
from demo import IntegerProvider, DecimalProvider, consumer

class ContractTests(unittest.TestCase):
    def test_substitution(self):
        for elapsed in (0, 1, 3600, 864000):
            for rating in (1, 800, 1000, 1200, 10000):
                self.assertEqual(consumer(IntegerProvider(), elapsed, rating), consumer(DecimalProvider(), elapsed, rating))
    def test_known_result(self):
        for provider in (IntegerProvider(), DecimalProvider()):
            self.assertEqual(consumer(provider, 3600, 1200)['corrected'], 3000)
    def test_rounding(self):
        for provider in (IntegerProvider(), DecimalProvider()):
            self.assertEqual(consumer(provider, 1, 2000)['corrected'], 1)
    def test_invalid(self):
        for provider in (IntegerProvider(), DecimalProvider()):
            for elapsed, rating in ((-1,1000),(1,0),(True,1000),(1,10001)):
                with self.assertRaises(ValueError): consumer(provider, elapsed, rating)
    def test_absent(self):
        self.assertEqual(consumer(None, 3600, 1200), {'status':'unavailable','elapsed':3600})
