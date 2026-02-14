from abc import ABC, abstractmethod
from market_data_printer import MarketDataPrinter
from typing import Dict

class MarketDataHandler(ABC):

    def __init__(self, depth_printer: MarketDataPrinter):
        """
        Initi Market Data Parser with Depth Printer
        depth_printer: an object handle displaying of Market Depth (Bids and Asks)
        """
        self.depth_printer = depth_printer
        self.bids: List[Dict] = []
        self.asks: List[Dict] = []


    def reset_depth(self):
        print('Reseting market depth...')
        self.print()
        self.bids.clear()
        self.asks.clear()
        print('Market depth reseted.')


    def print(self):
        self.depth_printer.print(self.bids, self.asks)


    @abstractmethod
    def on_message(self, fix_msg: Dict, raw_fix: str, log_timestamp: str):
        pass