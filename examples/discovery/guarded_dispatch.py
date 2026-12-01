"""Local reference gate. Active handlers must cooperate with cancellation."""
from threading import RLock, Event
from connection_policy import ConnectionPolicy

class GuardedDispatch:
    def __init__(self):
        self._policy = ConnectionPolicy()
        self._lock = RLock()
        self._active = {}

    def enable(self):
        with self._lock:
            self._policy.enabled = True

    def approve(self, permission):
        with self._lock:
            self._policy.approve(permission)

    def close(self, peer):
        with self._lock:
            self._policy.close(peer)
            for token, owner in self._active.items():
                if owner == peer:
                    token.set()

    def disable(self):
        with self._lock:
            self._policy.disable()
            for token in self._active:
                token.set()

    def dispatch(self, permission, authenticated_peer, authenticated_club, handler):
        return self.dispatch_cancellable(permission, authenticated_peer,
                                         authenticated_club, lambda token: handler())

    def dispatch_cancellable(self, permission, authenticated_peer, authenticated_club, handler):
        with self._lock:
            if not self._policy.permits(permission, authenticated_peer, authenticated_club):
                raise PermissionError("connection not permitted")
            token = Event()
            self._active[token] = authenticated_peer
        try:
            if token.is_set():
                raise PermissionError("connection closed")
            result = handler(token)
            with self._lock:
                if token.is_set():
                    raise PermissionError("connection closed during operation")
                return result
        finally:
            with self._lock:
                self._active.pop(token, None)
