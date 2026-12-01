import unittest
from threading import Event, Thread
from guarded_dispatch import GuardedDispatch
from connection_policy import Permission

class CancellationTests(unittest.TestCase):
    def test_close_and_disable_during_work(self):
        for master in (False, True):
            with self.subTest(master=master):
                gate = GuardedDispatch()
                grant = Permission("peer", "club", "read", "incoming", "v1")
                gate.enable()
                gate.approve(grant)
                started, release, closed = Event(), Event(), Event()
                outcomes = []
                def handler(token):
                    started.set()
                    if not release.wait(5):
                        raise RuntimeError("test timeout")
                    outcomes.append(token.is_set())
                    return 42
                def worker():
                    try:
                        gate.dispatch_cancellable(grant, "peer", "club", handler)
                    except PermissionError:
                        outcomes.append("denied")
                def closer():
                    if master:
                        gate.disable()
                    else:
                        gate.close("peer")
                    closed.set()
                t = Thread(target=worker, daemon=True)
                c = Thread(target=closer, daemon=True)
                t.start()
                try:
                    self.assertTrue(started.wait(2))
                    c.start()
                    self.assertTrue(closed.wait(2))
                    with self.assertRaises(PermissionError):
                        gate.dispatch(grant, "peer", "club", lambda: 1)
                    gate.enable()
                    gate.approve(grant)
                finally:
                    release.set()
                    t.join(5)
                    if c.ident is not None:
                        c.join(5)
                self.assertEqual(outcomes, [True, "denied"])
                self.assertEqual(gate.dispatch(grant, "peer", "club", lambda: 7), 7)
