"""Tests for the business rules that decide the outcome of a claim line."""

import unittest

from claims_intake.adjudication import process_claim_line
from claims_intake.models import ADJUSTMENT, DENY, PAY, REJECT
from tests.helpers import make_line, sample_history


class AdjudicationTests(unittest.TestCase):
    def setUp(self):
        self.history = sample_history()

    def test_complete_line_is_paid_and_added_to_paid_history(self):
        line = make_line()
        decision = process_claim_line(line, self.history)

        self.assertEqual(decision.outcome, PAY)
        self.assertEqual(self.history.lines_for_member("M1004"), [line])

    def test_line_with_a_problem_is_rejected_and_not_added(self):
        decision = process_claim_line(make_line(units=0), self.history)

        self.assertEqual(decision.outcome, REJECT)
        self.assertEqual(decision.reason, "Units must be 1 or more")
        self.assertEqual(self.history.lines_for_member("M1004"), [])

    def test_claim_id_and_line_number_already_paid_is_denied(self):
        line = make_line(claim_id="CLM-2027-0001", member_id="M1001")
        decision = process_claim_line(line, self.history)

        self.assertEqual(decision.outcome, DENY)
        self.assertEqual(len(self.history.lines_for_member("M1001")), 4)

    def test_replacement_claim_is_passed_to_adjustment_processing(self):
        line = make_line(claim_frequency_code="7", original_claim_id="CLM-2027-0008")
        decision = process_claim_line(line, self.history)

        self.assertEqual(decision.outcome, ADJUSTMENT)
        self.assertIn("CLM-2027-0008", decision.reason)

    def test_replacement_claim_without_original_claim_id_is_rejected(self):
        line = make_line(claim_frequency_code="7", original_claim_id="")
        decision = process_claim_line(line, self.history)

        self.assertEqual(decision.outcome, REJECT)


if __name__ == "__main__":
    unittest.main()
