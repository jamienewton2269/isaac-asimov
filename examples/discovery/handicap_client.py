"""Local integration demonstration; not an official handicap engine."""
from discovery import Discovery
from typing import Callable

class HandicapClient:
    def __init__(self, discovery: Discovery, providers: dict):
        self.discovery = discovery
        self.providers = providers

    def calculate(self, elapsed: int, rating: int):
        if type(elapsed) is not int or type(rating) is not int or not 0 <= elapsed <= 864000 or not 1 <= rating <= 10000:
            raise ValueError("invalid calculation input")
        for provider, instance, version in self.discovery.candidates("handicap", (1,)):
            call = self.providers.get((provider, instance, version))
            if call is None:
                continue
            try:
                corrected = call(elapsed, rating)
            except (ConnectionError, TimeoutError):
                continue
            if type(corrected) is not int or not 0 <= corrected <= 864000000:
                raise ValueError("invalid provider result")
            return {"status": "calculated", "elapsed": elapsed, "corrected": corrected, "provider": provider}
        return {"status": "unavailable", "elapsed": elapsed}
