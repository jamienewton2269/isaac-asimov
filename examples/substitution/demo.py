"""Local contract demonstration; not a network SDK."""
from typing import Protocol

class HandicapProvider(Protocol):
    def corrected_seconds(self, elapsed: int, rating: int) -> int: ...

class IntegerProvider:
    def corrected_seconds(self, elapsed, rating):
        validate(elapsed, rating)
        return (2 * elapsed * 1000 + rating) // (2 * rating)

class DecimalProvider:
    def corrected_seconds(self, elapsed, rating):
        from decimal import Decimal, ROUND_HALF_UP, localcontext
        validate(elapsed, rating)
        with localcontext() as ctx:
            ctx.prec = 40
            return int((Decimal(elapsed) * 1000 / rating).quantize(Decimal(1), rounding=ROUND_HALF_UP))

def validate(elapsed, rating):
    if type(elapsed) is not int or type(rating) is not int or not 0 <= elapsed <= 864000 or not 1 <= rating <= 10000:
        raise ValueError('invalid contract input')

def consumer(provider: HandicapProvider | None, elapsed: int, rating: int):
    if provider is None:
        return {'status': 'unavailable', 'elapsed': elapsed}
    return {'status': 'calculated', 'elapsed': elapsed, 'corrected': provider.corrected_seconds(elapsed, rating)}
