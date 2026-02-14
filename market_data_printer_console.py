from market_data_printer import MarketDataPrinter
from typing import List, Dict

class MarketDataPrinterConsole(MarketDataPrinter):

    BID_PAD_SIZE = 30
    ASK_PAD_CHARS = " " * BID_PAD_SIZE
    # Adjust (QTY + PX) pad size within BID_PAD_SIZE
    PX_PAD_SIZE = 15
    QTY_PAD_SIZE = 15

    def print(self, bids: List, asks: List):
        print(f"{"BID".rjust(self.BID_PAD_SIZE)} ASK")

        if len(asks) == 0:
            print(f"{self.ASK_PAD_CHARS} N/A")
        else:
            for level in reversed(asks):


                print(f"{self.ASK_PAD_CHARS} {self._get_price(level).ljust(self.PX_PAD_SIZE)}{self._get_size(level)}")

        if len(bids) == 0:
            print(f"{"N/A".rjust(self.BID_PAD_SIZE)}")
        else:
            for level in bids:
                print(f"{self._get_size(level).rjust(self.QTY_PAD_SIZE)}{self._get_price(level).rjust(self.PX_PAD_SIZE)}")

        print("==============================================================\n")


    def _get_price(self, level: Dict) -> str:
        """
        Get formatted value of price
        """
        return f"{float(level.get("price")):,.3f}"


    def _get_size(self, level: Dict) -> str:
        """
        Get formatted value of size
        """
        return f"{int(level.get("size")):,d}"

