import time
from src.logger import getLogger

logger = getLogger(__name__)


class QueryTimer:
    def __init__(self):
        self.timings = {}
        pass

    def start(self, name: str):
        self._start_time = time.perf_counter()
        logger.info(f"Starting query for '{name}'")

    def stop(self, name: str):
        self.timings[name] = time.perf_counter() - self._start_time
        logger.info(f"Finished query for '{name}' in {self.timings[name]:.4f}s ")

    def identify_slowest3(self):
        slowest3 = sorted(self.timings.items(), key=lambda x: x[1], reverse=True)[:3]
        return " ".join([f"'{item[0]}' with {item[1]:.4f}s;" for item in slowest3])

    def identify_slowest(self):
        return max(self.timings, key=self.timings.get)
