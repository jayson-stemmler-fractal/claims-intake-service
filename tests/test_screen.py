"""Tests that go through the screen: the page and the processing actions."""

import unittest

from tests.helpers import make_screen


class ScreenTests(unittest.TestCase):
    def test_page_lists_the_incoming_claim_lines_as_not_processed(self):
        page = make_screen()("GET", "/")

        self.assertIn("CLM-2027-0101", page)
        self.assertEqual(page.count("Not processed"), 10)

    def test_selecting_a_line_shows_the_members_paid_claim_lines(self):
        page = make_screen()("GET", "/?claim=CLM-2027-0101&line=1")

        self.assertIn("Paid claim lines for Dana Brooks", page)
        self.assertIn("CLM-2027-0001", page)
        self.assertIn("4 paid lines", page)

    def test_processing_a_line_for_a_member_with_no_history_shows_it_is_paid(self):
        page = make_screen()("POST", "/process", {"claim_id": "CLM-2027-0110", "line_number": "1"})

        self.assertIn("Claim CLM-2027-0110 line 1 is paid", page)
        self.assertIn("1 paid line", page)


if __name__ == "__main__":
    unittest.main()
