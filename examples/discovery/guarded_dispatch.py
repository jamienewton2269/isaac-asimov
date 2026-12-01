"""Reference gate for synchronous, bounded local handlers, not a network server."""
from threading import RLock
from connection_policy import ConnectionPolicy

class GuardedDispatch:
    def __init__(self):
        self._policy = ConnectionPolicy()
        self._lock = RLock()

    def enable(self):
        with self._lock:
            self._policy.enabled = True

    def approve(self, permission):
        with self._lock:
            self._policy.approve(permission)

    def close(self, peer):
        with self._lock:
            self._policy.close(peer)

    def disable(self):
        with self._lock:
            self._policy.disable()

    def dispatch(self, permission, authenticated_peer, authenticated_club, handler):
        # Handler is selected by trusted local code, never by incoming executable data.
        with self._lock:
            if not self._policy.permits(permission, authenticated_peer, authenticated_club):
                raise PermissionError("connection not permitted")
            return handler()
