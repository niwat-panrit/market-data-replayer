from typing import List, Dict, Tuple
from fix_constant import *


class FixMessageParser:

    # ===============================
    # Public API
    # ===============================

    def parse(self, fix_str: str) -> Dict:
        fields = self._split_fields(fix_str)

        # Expected only one message type per message
        msg_type_field = [f for f in fields if f[0] == FIX_MSG_TYPE_TAG]

        # Still ensure that there is one and only message type field
        if not len(msg_type_field):
            raise ValueError(f"Couldn't get message type from {fields}")
        if len(msg_type_field) > 1:
            raise ValueError(f"Unexpected number of message type fields {msg_type_field}")

        msg_type = msg_type_field[0][1]

        # Route to specific parsers
        if msg_type == "X":
            msg, fields = self._parse_fields_until(fields, FIX_NOMDENTRIES_TAG)
            return self._parse_incremental(fields, msg)

        elif msg_type == "W":
            msg, fields = self._parse_fields_until(fields, FIX_NOMDENTRIES_TAG)
            return self._parse_snapshot(fields, msg)

        return {} # Not supported

    # ===============================
    # Core parsing
    # ===============================

    def _split_fields(self, fix_str: str) -> List[Tuple[str, str]]:
        """
        Split message to a list of tag-value pairs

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


    def _parse_fields_until(self, fields, until_field_tag) -> Tuple[Dict, Dict]:
        """
        Parse fields until specified until_field_tag.
        Return dictionary of tag-value pairs and the remaining fields

        until_field_tag: a tag indicate repeating groups e.g. NoMDEntries<268>

        Logic assumption:
        1. The fields before until_field_tag isn't part of repeating groups
        """
        parsed_fields = {}

        while len(fields):
            if fields[0][0] == until_field_tag:
                break # Reach the expected until_field_tag

            tag, value = fields.pop(0)
            parsed_fields[tag] = value

        return (parsed_fields, fields)


    # ===============================
    # Market Data Incremental (35=X)
    # ===============================

    def _parse_incremental(self, fields, base_msg):
        # Use MDUpdateAction<279> to indicate start of each entry
        return self._parse_mdentries(fields, base_msg, FIX_MDUPDATEACTION_TAG)
        

    # ===============================
    # Market Data Snapshot (35=W)
    # ===============================

    def _parse_snapshot(self, fields, base_msg):
        # Use MDEntryType<269> to indicate start of each entry
        return self._parse_mdentries(fields, base_msg, FIX_MDENTRYTYPE_TAG)


    def _parse_mdentries(self, fields, base_msg, begin_field):
        """
        Logic assumption:
        1. Each MDEntry in repeating groups being with MDUpdateAction<279> tag
        2. All repeating groups have the same number of fields
        """
        msg = dict(base_msg)
        # List of MDEntry
        entries = []

        i = 0
        total = len(fields)

        # Iterate over the list of fields
        while i < total:
            tag, value = fields[i]

            if tag == "268":  # NoMDEntries -> number of repeating groups
                count = int(value)
                i += 1

                # Iterate over the repeating fields in the group
                print(f"Parsing {count} NoMDEntries...")
                for _ in range(count):
                    entry = {}

                    # Read until next entry starts
                    while i < total:
                        t, v = fields[i]

                        if t == begin_field and entry:
                            # For 2nd and later,
                            # not increment index to 
                            # include it in the next entry
                            break  # next entry begins
                        elif t == FIX_CHECKSUM_TAG:
                            # To not include it in the entry
                            # Not return to continue adding last entry
                            break

                        entry[t] = v
                        i += 1

                    entries.append(entry)

                continue

            i += 1

        msg["MDEntries"] = entries
        return msg

