import unittest
from dataclasses import replace
from discovery import Advertisement, Discovery

class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.d = Discovery(lambda: self.now)
        self.a = Advertisement('a', 'instance', 'handicap', (1, 2), 0, 10)
        self.d.announce('a', self.a)

    def test_version(self):
        self.assertEqual(self.d.candidates('handicap', (1, 2)), [('a', 'instance', 2)])
        self.assertEqual(self.d.candidates('handicap', (3,)), [])

    def test_substitution(self):
        self.d.announce('b', replace(self.a, provider='b'))
        self.d.withdraw('a', replace(self.a, sequence=1))
        self.assertEqual(self.d.candidates('handicap', (1,)), [('b', 'instance', 1)])

    def test_duplicate_expiry(self):
        self.now = 9
        self.assertFalse(self.d.announce('a', self.a))
        self.now = 10
        self.assertEqual(self.d.candidates('handicap', (1,)), [])
        self.assertFalse(self.d.announce('a', self.a))

    def test_identity(self):
        with self.assertRaises(PermissionError):
            self.d.announce('b', self.a)
        with self.assertRaises(PermissionError):
            self.d.withdraw('b', self.a)

    def test_invalid(self):
        for change in ({'lease': 0}, {'versions': (True,)}, {'sequence': -1}):
            with self.assertRaises(ValueError):
                self.d.announce('a', replace(self.a, **change))

    def test_withdraw_replay(self):
        self.assertTrue(self.d.withdraw('a', replace(self.a, sequence=1)))
        self.assertFalse(self.d.announce('a', self.a))
        self.assertEqual(self.d.candidates('handicap', (1,)), [])

    def test_restart(self):
        self.assertEqual(Discovery().candidates('handicap', (1,)), [])

if __name__ == '__main__':
    unittest.main()
