import unittest
from dataclasses import replace
from guarded_dispatch import GuardedDispatch
from connection_policy import Permission

class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.gate = GuardedDispatch()
        self.grant = Permission("peer-a", "club-a", "handicap", "incoming", "v1")
        self.calls = []
    def handler(self):
        self.calls.append(1)
        return 42
    def invoke(self, grant=None, peer="peer-a", club="club-a"):
        return self.gate.dispatch(grant or self.grant, peer, club, self.handler)
    def approve(self):
        self.gate.enable()
        self.gate.approve(self.grant)
    def test_default_denial(self):
        with self.assertRaises(PermissionError):
            self.invoke()
        self.assertEqual(self.calls, [])
    def test_approved_handler(self):
        self.approve()
        self.assertEqual(self.invoke(), 42)
        self.assertEqual(self.calls, [1])
    def test_closed_peer(self):
        self.approve()
        self.gate.close("peer-a")
        with self.assertRaises(PermissionError):
            self.invoke()
        self.assertEqual(self.calls, [])
    def test_disabled(self):
        self.approve()
        self.gate.disable()
        self.gate.enable()
        with self.assertRaises(PermissionError):
            self.invoke()
        self.assertEqual(self.calls, [])
    def test_wrong_scope(self):
        self.approve()
        for grant, peer, club in [(self.grant,"other","club-a"),
                                  (self.grant,"peer-a","other"),
                                  (replace(self.grant, capability="admin"),"peer-a","club-a")]:
            with self.assertRaises(PermissionError):
                self.invoke(grant, peer, club)
        self.assertEqual(self.calls, [])
