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

def valid_advertisement(ad):
    return (
        all(isinstance(x, str) and 1 <= len(x) <= 128
            for x in (ad.provider, ad.instance, ad.capability))
        and type(ad.lease) is int and 1 <= ad.lease <= 300
        and type(ad.sequence) is int and 0 <= ad.sequence <= 9007199254740991
        and isinstance(ad.versions, (tuple, list))
        and 1 <= len(ad.versions) <= 16
        and all(type(v) is int and 1 <= v <= 2147483647 for v in ad.versions)
        and len(set(ad.versions)) == len(ad.versions)
    )

class Discovery:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.active = {}
        self.highwater = {}

    def announce(self, identity, ad):
        if identity != ad.provider:
            raise PermissionError('identity mismatch')
        if not valid_advertisement(ad):
            raise ValueError('invalid advertisement')
        key = (identity, ad.instance, ad.capability)
        if ad.sequence <= self.highwater.get(key, -1):
            return False
        self.highwater[key] = ad.sequence
        self.active[key] = (Advertisement(ad.provider, ad.instance, ad.capability, tuple(ad.versions), ad.sequence, ad.lease), self.clock() + ad.lease)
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
