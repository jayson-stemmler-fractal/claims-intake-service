"""Tests for the checks that a claim line is complete."""

import unittest
from decimal import Decimal

from claims_intake.validation import find_problem
from tests.helpers import make_line


class ValidationTests(unittest.TestCase):
    def test_complete_line_has_no_problem(self):
        self.assertEqual(find_problem(make_line()), "")

    def test_line_without_member_id_has_a_problem(self):
        self.assertEqual(find_problem(make_line(member_id="")), "Member ID is missing")

    def test_charge_of_zero_has_a_problem(self):
        line = make_line(charge_amount=Decimal("0"))
        self.assertEqual(find_problem(line), "Charge amount must be more than 0")


if __name__ == "__main__":
    unittest.main()
