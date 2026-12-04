import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from guarded_dispatch import GuardedDispatch
from persistent_policy import PersistentPolicy
from connection_policy import Permission

class IntegratedPolicyTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"policy.db"
        self.store = PersistentPolicy(self.path)
        self.gate = GuardedDispatch(self.store)
        self.grant = Permission("peer","club","read","incoming","v1")
        self.gate.enable()
        self.gate.approve(self.grant)
    def invoke(self, gate):
        return gate.dispatch(self.grant,"peer","club",lambda: 42)
    def test_restart_and_close(self):
        self.assertEqual(self.invoke(GuardedDispatch(PersistentPolicy(self.path))),42)
        self.gate.close("peer")
        with self.assertRaises(PermissionError):
            self.invoke(GuardedDispatch(PersistentPolicy(self.path)))
    def test_failed_revocation(self):
        for method in ("close","disable"):
            with self.subTest(method=method):
                gate = GuardedDispatch(self.store)
                with patch.object(self.store,method,side_effect=OSError("storage failure")):
                    with self.assertRaises(OSError):
                        gate.close("peer") if method == "close" else gate.disable()
                with self.assertRaises(PermissionError):
                    self.invoke(gate)
                with self.assertRaises(RuntimeError):
                    gate.enable()
