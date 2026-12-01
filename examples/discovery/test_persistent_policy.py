import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from dataclasses import replace
from persistent_policy import PersistentPolicy
from connection_policy import Permission

class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/"policy.db"
        self.p = Permission("peer","club","read","incoming","v1")
        self.store = PersistentPolicy(self.path)
    def allowed(self, store=None, p=None):
        return (store or self.store).permits(p or self.p,"peer","club")
    def test_default(self):
        self.assertFalse(self.allowed())
    def test_restart(self):
        self.store.approve(self.p)
        self.store.enable()
        self.assertTrue(self.allowed(PersistentPolicy(self.path)))
    def test_close_persists(self):
        self.store.enable()
        self.store.approve(self.p)
        self.store.close("peer")
        self.assertFalse(self.allowed(PersistentPolicy(self.path)))
    def test_disable_persists(self):
        self.store.enable()
        self.store.approve(self.p)
        self.store.disable()
        reopened = PersistentPolicy(self.path)
        self.assertFalse(self.allowed(reopened))
        reopened.enable()
        self.assertFalse(self.allowed(reopened))
    def test_changed_contract(self):
        self.store.enable()
        self.store.approve(self.p)
        self.assertFalse(self.allowed(p=replace(self.p,contract_digest="v2")))
    def test_corrupt_storage(self):
        self.path.write_bytes(b"not a database")
        self.assertFalse(self.allowed())
    def test_missing_storage(self):
        self.path.unlink()
        self.assertFalse(self.allowed())
