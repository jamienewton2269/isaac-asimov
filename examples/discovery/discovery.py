"""Local advisory discovery. Transport must authenticate identity and reject stale sessions."""
from dataclasses import dataclass
from time import monotonic

@dataclass(frozen=True)
class Advertisement:
    provider: str
    instance: str
    capability: str
    versions: tuple[int, ...]
    sequence: int
    lease: int

class Discovery:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.active = {}
        self.highwater = {}

    def announce(self, identity, ad):
        if identity != ad.provider:
            raise PermissionError('identity mismatch')
        if not all(isinstance(x, str) and x for x in (ad.provider, ad.instance, ad.capability)) or type(ad.lease) is not int or not 1 <= ad.lease <= 300 or type(ad.sequence) is not int or ad.sequence < 0 or not ad.versions or any(type(v) is not int or v < 1 for v in ad.versions):
            raise ValueError('invalid advertisement')
        key = (identity, ad.instance, ad.capability)
        if ad.sequence <= self.highwater.get(key, -1):
            return False
        self.highwater[key] = ad.sequence
        self.active[key] = (ad, self.clock() + ad.lease)
        return True

    def withdraw(self, identity, ad):
        if identity != ad.provider:
            raise PermissionError('identity mismatch')
        key = (identity, ad.instance, ad.capability)
        if type(ad.sequence) is not int or ad.sequence <= self.highwater.get(key, -1):
            return False
        self.highwater[key] = ad.sequence
        self.active.pop(key, None)
        return True

    def candidates(self, capability, versions):
        now = self.clock()
        result = []
        for key, (ad, expiry) in list(self.active.items()):
            if expiry <= now:
                del self.active[key]
                continue
            common = set(versions).intersection(ad.versions)
            if ad.capability == capability and common:
                result.append((ad.provider, ad.instance, max(common)))
        return sorted(result)
