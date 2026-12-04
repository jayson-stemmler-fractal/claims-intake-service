"""Tests for the paid history."""

import unittest

from tests.helpers import sample_history


class PaidHistoryTests(unittest.TestCase):
    def test_lines_for_member_are_newest_date_of_service_first(self):
        lines = sample_history().lines_for_member("M1001")

        claim_ids = [line.claim_id for line in lines]
        self.assertEqual(
            claim_ids,
            ["CLM-2027-0002", "CLM-2027-0001", "CLM-2027-0003", "CLM-2027-0004"],
        )


if __name__ == "__main__":
    unittest.main()
