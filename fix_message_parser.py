from typing import List, Dict, Tuple


class FixMessageParser:

    # ===============================
    # Public API
    # ===============================

    def parse(self, fix_str: str) -> Dict:
        fields = self._split_fields(fix_str)
        msg = self._to_dict(fields)

        msg_type = msg.get("35")

        # Route to specific parsers
        if msg_type == "X":
            return self._parse_incremental(fields, msg)

        elif msg_type == "W":
            return self._parse_snapshot(fields, msg)

        elif msg_type in ("x", "y", "V", "f"):
            return msg  # simple dict is enough

        else:
            # Other FIX messages → minimal parsing
            return msg

    # ===============================
    # Core parsing
    # ===============================

    def _split_fields(self, fix_str: str) -> List[Tuple[str, str]]:
        """
        Logic assumption:
        1. '|' sign represented field separator in logs (Actual separator is non-display character)
        2. THere is no FIX values contains '|' sign
        """
        pairs = []
        for field in fix_str.split("|"):
            if "=" in field:
                tag, value = field.split("=", 1)
                pairs.append((tag, value))
        return pairs

    def _to_dict(self, fields: List[Tuple[str, str]]) -> Dict:
        return {tag: value for tag, value in fields}

    # ===============================
    # Market Data Incremental (35=X)
    # ===============================

    def _parse_incremental(self, fields, base_msg):
        """
        Logic assumption:
        1. Each MDEntry in repeating groups being with MDUpdateAction<279> tag
        """
        msg = dict(base_msg)
        entries = []

        i = 0
        total = len(fields)

        while i < total:
            tag, value = fields[i]

            if tag == "268":  # NoMDEntries
                count = int(value)
                i += 1

                for _ in range(count):
                    entry = {}

                    # Read until next entry starts
                    while i < total:
                        t, v = fields[i]

                        if t == "279" and entry:
                            break  # next entry begins

                        entry[t] = v
                        i += 1

                    entries.append(entry)

                continue

            i += 1

        msg["MDEntries"] = entries
        return msg

    # ===============================
    # Market Data Snapshot (35=W)
    # ===============================

    def _parse_snapshot(self, fields, base_msg):
        msg = dict(base_msg)
        entries = []

        i = 0
        total = len(fields)

        while i < total:
            tag, value = fields[i]

            if tag == "268":  # NoMDEntries
                count = int(value)
                i += 1

                for _ in range(count):
                    entry = {}

                    while i < total:
                        t, v = fields[i]

                        # Snapshot entries start with 269 usually
                        if t == "269" and entry:
                            break

                        entry[t] = v
                        i += 1

                    entries.append(entry)

                continue

            i += 1

        msg["MDEntries"] = entries
        return msg