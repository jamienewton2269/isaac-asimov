import unittest
from dataclasses import replace
from connection_policy import ConnectionPolicy, Permission

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = ConnectionPolicy()
        self.grant = Permission("peer-a", "club-a", "handicap", "incoming", "v1")
    def allowed(self, grant=None, peer="peer-a", club="club-a"):
        return self.policy.permits(grant or self.grant, peer, club)
    def enable(self):
        self.policy.approve(self.grant)
        self.policy.enabled = True
    def test_default_closed(self):
        self.assertFalse(self.allowed())
        self.policy.approve(self.grant)
        self.assertFalse(self.allowed())
    def test_explicit_approval(self):
        self.enable()
        self.assertTrue(self.allowed())
    def test_identity(self):
        self.enable()
        self.assertFalse(self.allowed(peer="peer-b"))
        self.assertFalse(self.allowed(club="club-b"))
    def test_scope(self):
        self.enable()
        for field, value in [("peer","peer-b"),("club","club-b"),
                             ("capability","admin"),("direction","outgoing"),
                             ("contract_digest","v2")]:
            with self.subTest(field=field):
                self.assertFalse(self.allowed(replace(self.grant, **{field:value})))
    def test_close(self):
        self.enable()
        self.policy.close("peer-a")
        self.assertFalse(self.allowed())
    def test_master_disable(self):
        self.enable()
        self.policy.disable()
        self.policy.enabled = True
        self.assertFalse(self.allowed())
    def test_restart_defaults_closed(self):
        self.enable()
        self.policy = ConnectionPolicy()
        self.assertFalse(self.allowed())
    def test_invalid_direction(self):
        with self.assertRaises(ValueError):
            self.policy.approve(replace(self.grant, direction="both"))
