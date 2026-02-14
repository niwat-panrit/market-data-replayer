from abc import ABC, abstractmethod
from typing import List

class MarketDataPrinter(ABC):

    @abstractmethod
    def print(self, bids: List, asks: List):
        pass