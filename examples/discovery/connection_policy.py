"""Local reference policy; authenticated identity must come from transport."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Permission:
    peer: str
    club: str
    capability: str
    direction: str
    contract_digest: str

class ConnectionPolicy:
    def __init__(self):
        self.enabled = False
        self._grants = set()

    def enable(self):
        self.enabled = True

    def approve(self, permission):
        if not isinstance(permission, Permission):
            raise ValueError("invalid permission")
        if permission.direction not in ("incoming", "outgoing"):
            raise ValueError("invalid direction")
        if not all(isinstance(v, str) and v.strip() for v in (
            permission.peer, permission.club, permission.capability,
            permission.contract_digest)):
            raise ValueError("invalid scope")
        self._grants.add(permission)

    def close(self, peer):
        self._grants = {p for p in self._grants if p.peer != peer}

    def disable(self):
        self.enabled = False
        self._grants.clear()

    def permits(self, permission, authenticated_peer, authenticated_club):
        return (
            self.enabled is True
            and isinstance(permission, Permission)
            and permission.peer == authenticated_peer
            and permission.club == authenticated_club
            and permission in self._grants
        )
