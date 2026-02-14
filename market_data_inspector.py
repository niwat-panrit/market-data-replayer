from typing import List, Dict


class MarketDataInspector:

	def check_duplicate_prices(self, bids: List[Dict[str, str]], asks: List[Dict[str, str]]) -> Dict:
		"""
		Detect duplicate prices in bids and asks.
		Returns dict with duplicates.

		bids: List of dictionary contains price and size of each level
		asks: List of dictionary contains price and size of each level
		"""

		def find_duplicates(book):
			seen = set()
			duplicates = set()

			for lvl in book:
				px = lvl["price"]
				if px in seen:
					duplicates.add(px)
				else:
					seen.add(px)

			return duplicates

		bid_dups = find_duplicates(bids)
		ask_dups = find_duplicates(asks)

		return {
			"bids": bid_dups,
			"asks": ask_dups
		}

	def check_unsorted(self, bids: List[Dict[str, str]], asks: List[Dict[str, str]]) -> Dict:
		"""
		Detect if book is not properly sorted.
		Returns details of violations.

		bids: List of dictionary contains price and size of each level
		asks: List of dictionary contains price and size of each level
		"""

		bid_issues = []
		ask_issues = []

		# Check bids (descending)
		for i in range(1, len(bids)):
			if bids[i]["price"] > bids[i - 1]["price"]:
				bid_issues.append({
					"index": i,
					"prev": bids[i - 1]["price"],
					"curr": bids[i]["price"]
				})

		# Check asks (ascending)
		for i in range(1, len(asks)):
			if asks[i]["price"] < asks[i - 1]["price"]:
				ask_issues.append({
					"index": i,
					"prev": asks[i - 1]["price"],
					"curr": asks[i]["price"]
				})

		return {
			"bids": bid_issues,
			"asks": ask_issues
		}