"""Paid history: the claim lines that have already been paid."""

from claims_intake.models import ClaimLine


class PaidHistory:
    """Holds the paid claim lines in memory and answers questions about them."""

    def __init__(self, lines: list[ClaimLine] | None = None):
        self._lines: list[ClaimLine] = list(lines or [])

    def add(self, line: ClaimLine) -> None:
        """Record a line that has been paid."""
        self._lines.append(line)

    def has_claim_line(self, claim_id: str, line_number: int) -> bool:
        """Say whether this claim ID and line number has already been paid."""
        return any(
            paid.claim_id == claim_id and paid.line_number == line_number
            for paid in self._lines
        )

    def lines_for_member(self, member_id: str) -> list[ClaimLine]:
        """Return a member's paid lines, newest date of service first."""
        lines = [paid for paid in self._lines if paid.member_id == member_id]
        return sorted(
            lines,
            key=lambda paid: (paid.date_of_service, paid.claim_id, paid.line_number),
            reverse=True,
        )

    def __len__(self) -> int:
        return len(self._lines)
