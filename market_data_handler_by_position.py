from typing import Dict, List
from market_data_handler import MarketDataHandler
from fix_constant import *

class MarketDataHandlerByPosition(MarketDataHandler):

    def __init__(self, depth_printer, md_inspector):
        super().__init__(depth_printer)
        # self.print()
        self.md_inspector = md_inspector


    def on_message(self, fix_msg, raw_fix, log_timestamp):
        print(f"Processing {raw_fix}...")

        msg_type = fix_msg.get(FIX_MSG_TYPE_TAG)
        
        if msg_type == "X":
            self._on_incremental_refresh(fix_msg)
            self.print()

        elif msg_type == "W":
            self._on_snapshot(fix_msg)
            self.print()

        elif msg_type in ["V", "A"]:
            # Reset on subscription/desubscription and logon messages
            self.reset_depth()

        duplicates = self.md_inspector.check_duplicate_prices(self.bids, self.asks)
        unsorted = self.md_inspector.check_unsorted(self.bids, self.asks)

        if len(duplicates.get("bids")) > 0 or \
            len(duplicates.get("asks")) > 0 or \
            len(unsorted.get("bids")) > 0 or \
            len(unsorted.get("asks")) > 0:
            print("Market data issues detected!!!")


    # ==========================================
    # Logic for each market data type
    # ==========================================

    def _on_snapshot(self, fix_msg: Dict):
        """
        Handle FIX 35=W (MarketDataSnapshotFullRefresh)

        Rebuild entire order book from snapshot.
        Uses:
            269 = MDEntryType (0=Bid,1=Offer)
            270 = Price
            271 = Size
            290 = Position (1-based)
        """

        self.reset_depth()

        md_entries = fix_msg.get("MDEntries", [])

        for entry in md_entries:
            entry_type = entry.get(FIX_MDENTRYTYPE_TAG)
            pos = entry.get("290")

            if entry_type not in ("0", "1"):
                print(f"Skip MDEntry={entry}")
                continue

            if pos is None:
                raise ValueError(f"MDEntryPositionNo<290> missing of incorrect: {entry}")

            book = self.bids if entry_type == "0" else self.asks

            position = int(pos) - 1  # convert to 0-based

            level = {
                "price": float(entry.get("270", 0)),
                "size": float(entry.get("271", 0))
            }

            book.insert(position, level)

            # # Ensure list is large enough
            # while len(book) <= position:
            #     book.append({"price": 0.0, "size": 0.0})
            # book[position] = level


    def _on_incremental_refresh(self, fix_msg: Dict):
        """
        Handle FIX 35=X (MarketDataIncrementalRefresh)

        Update levels on the order book
        Uses:
            269 = MDEntryType (0=Bid,1=Offer)
            270 = Price
            271 = Size
            290 = Position (1-based)
        """
        md_entries = fix_msg.get("MDEntries", [])

        for entry in md_entries:
            action = entry.get("279")  # MDUpdateAction
            side = entry.get("269")    # MDEntryType
            pos = entry.get("290")     # MDEntryPositionNo

            if side not in ("0", "1"):
                print(f"Skip MDEntry: {entry}")
                continue  # Ignore trades etc.

            if pos is None:
                raise ValueError(f"MDEntryPositionNo<290> missing of incorrect: {entry}")

            book = self.bids if side == "0" else self.asks

            position = int(pos) - 1  # Convert to 0-based index

            if action == "0":        # New
                self._insert(book, position, entry)

            elif action == "1":      # Change
                self._update(book, position, entry)

            elif action == "2":      # Delete
                self._delete(book, position)

            else:
                print(f"Skip: MDEntry={entry}")


    # ==========================================
    # Position-based operations for MarketDataIncrementalRefresh actions
    # ==========================================

    def _insert(self, book: List[Dict], position: int, entry: Dict):
        level = {
            "price": float(entry.get("270", 0)),
            "size": float(entry.get("271", 0))
        }

        print(f"Inserting {level} at {position}...")

        if position >= len(book):
            book.append(level)
        else:
            book.insert(position, level)

    def _update(self, book: List[Dict], position: int, entry: Dict):
        total_level = len(book)

        level = book[position]
        print(f"Updating {level} at {position} with {entry}...")

        if 0 <= position < total_level:
            level["price"] = float(entry.get("270", 0))
            level["size"] = float(entry.get("271", 0))
            book[position] = level
        else:
            raise IndexError(f"Total level {total_level}, position {position}")

    def _delete(self, book: List[Dict], position: int):
        total_level = len(book)

        level = book[position]
        print(f"Deleting {level} at {position}...")

        if 0 <= position < total_level:
            book.pop(position)
        else:
            raise IndexError(f"Total level {total_level}, position {position}")
