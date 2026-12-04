"""Local reference gate. Active handlers must cooperate with cancellation."""
from threading import RLock, Event
from connection_policy import ConnectionPolicy

class GuardedDispatch:
    def __init__(self, policy=None):
        self._policy = policy if policy is not None else ConnectionPolicy()
        self._failed = False
        self._lock = RLock()
        self._active = {}

    def enable(self):
        with self._lock:
            if self._failed:
                raise RuntimeError('policy storage failure; restart closed after repair')
            self._policy.enable()

    def approve(self, permission):
        with self._lock:
            self._policy.approve(permission)

    def close(self, peer):
        with self._lock:
            for token, owner in self._active.items():
                if owner == peer:
                    token.set()
            try:
                self._policy.close(peer)
            except Exception:
                self._failed = True
                for token in self._active:
                    token.set()
                raise

    def disable(self):
        with self._lock:
            for token in self._active:
                token.set()
            try:
                self._policy.disable()
            except Exception:
                self._failed = True
                raise

    def dispatch(self, permission, authenticated_peer, authenticated_club, handler):
        return self.dispatch_cancellable(permission, authenticated_peer,
                                         authenticated_club, lambda token: handler())

    def dispatch_cancellable(self, permission, authenticated_peer, authenticated_club, handler):
        with self._lock:
            if self._failed or not self._policy.permits(permission, authenticated_peer, authenticated_club):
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
