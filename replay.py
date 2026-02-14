import sys
import re
from typing import List, Tuple, Optional
from market_data_handler import MarketDataHandler
from market_data_handler_by_position import MarketDataHandlerByPosition
from market_data_printer_console import MarketDataPrinterConsole
from fix_message_parser import FixMessageParser
from fix_constant import *
from market_data_inspector import MarketDataInspector

PARSE_FIX_MSG_TYPES = ["X", "f", "W", "V", "A"]

def extract_fix_from_line(line: str) -> Optional[str]:
    """
    Extract FIX message starting from '8=FIX'.
    Returns None if no FIX message found.
    """
    idx = line.find(FIX_START)
    if idx == -1:
        return None
    return line[idx:].strip()


# Replaced by fix_message_parser.py
# def parse_fix_message(fix_str: str) -> Tuple[int, str, str ,List[Tuple[str, str]]]:
#     """
#     Parse FIX string into list of (tag, value) pairs
#     """
#     seq_num = None
#     symbol = None
#     md_req_id = None
#     fields = []
#     for field in fix_str.split("|"):
#         if "=" in field:
#             tag, value = field.split("=", 1)
#             fields.append((tag, value))

#             if tag == FIX_SEQNUM_TAG:
#                 seq_num = int(value)
#             elif tag == FIX_SYMBOL_TAG:
#                 symbol = value
#             elif tag == FIX_MDREQID_TAG:
#                 md_req_id = value
#     return (seq_num, symbol, md_req_id, fields)


def extract_log_timestamp(line: str) -> Optional[str]:
    """
    Extract timestamp from the beginning of the line.
    Adjust regex to match your log format.
    Example matches:
      2026-02-09 10:15:23.456
    """
    m = re.match(r"^(\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?)", line)
    return m.group(1) if m else None


def replay_market_data(
    log_path: str,
    symbol: str,
    mdreqid: str,
    parser: FixMessageParser, 
    md_handler: MarketDataHandler
):
    """
    Read FIX log and feed matching market data messages into parser.
    """

    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            fix_raw = extract_fix_from_line(line)
            if not fix_raw:
                continue # Skip lines without FIX message

            print(line)

            print(f"Parsing {fix_raw} to fix_fields...")
            fix_fields = parser.parse(fix_raw)
            print(f"fix_fields: {fix_fields}")

            # Filter market data messages
            if fix_fields.get(FIX_MSG_TYPE_TAG) not in PARSE_FIX_MSG_TYPES:
                continue

            # Filter by Symbol (55) and MDReqID (262)
            if fix_fields.get(FIX_SYMBOL_TAG) != symbol:
                continue

            # Filter market data request
            if fix_fields.get(FIX_MDREQID_TAG) != mdreqid:
                continue

            # # Line by line manual debugging
            # print(fix_raw)
            # print(fix_fields)
            # input("Enter to continue...")

            log_timestamp = extract_log_timestamp(line)

            # Feed to MarketDataParser
            md_handler.on_message(
                fix_msg=fix_fields,
                raw_fix=fix_raw,
                log_timestamp=log_timestamp
            )

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage: python replay.py FIX-MD.log SYMBOL dep|sum MIC")
        sys.exit(1)

    # Read input from command-line arguments
    log_file = sys.argv[1]
    symbol = sys.argv[2]
    mdreqid_prefix = sys.argv[3]
    mic = sys.argv[4]

    # Prepare input
    print(f"Log_file:: {log_file} Symbol: {symbol} MDReqID_prefix: {mdreqid_prefix} MIC: {mic}\n")
    if not (mdreqid_prefix in ['dep', 'sum']):
        print(f"Invalid MDReqID prefix: either dep OR sum")
        sys.exit(2)
    mdreqid = f"{mdreqid_prefix}-{symbol}@{mic}"

    # Prepare dependency handlers
    printer = MarketDataPrinterConsole()
    inspector = MarketDataInspector()
    md_handler = MarketDataHandlerByPosition(printer, inspector)
    parser = FixMessageParser()

    # Begin replaying messages
    replay_market_data(
        log_path=log_file,
        symbol=symbol,
        mdreqid=mdreqid,
        parser=parser,
        md_handler=md_handler
    )
    
