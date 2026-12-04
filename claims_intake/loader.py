"""Reads claim lines and reference data from the CSV files in the data folder."""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from claims_intake.history import PaidHistory
from claims_intake.models import FREQUENCY_ORIGINAL, ClaimLine

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def line_from_fields(fields: dict[str, str]) -> ClaimLine:
    """Build a claim line from text fields, as they come from a CSV row.

    Raises ValueError if a number or the date cannot be read.
    """
    modifiers = tuple(fields.get("modifiers", "").upper().split())
    return ClaimLine(
        claim_id=fields.get("claim_id", "").strip().upper(),
        line_number=int(fields.get("line_number") or 1),
        member_id=fields.get("member_id", "").strip().upper(),
        billing_provider_npi=fields.get("billing_provider_npi", "").strip(),
        date_of_service=date.fromisoformat(fields.get("date_of_service", "").strip()),
        procedure_code=fields.get("procedure_code", "").strip().upper(),
        modifiers=modifiers,
        units=int(fields.get("units") or 0),
        charge_amount=Decimal(fields.get("charge_amount", "").strip() or "0"),
        place_of_service=fields.get("place_of_service", "").strip(),
        claim_frequency_code=fields.get("claim_frequency_code", "").strip()
        or FREQUENCY_ORIGINAL,
        original_claim_id=fields.get("original_claim_id", "").strip().upper(),
    )


def read_rows(file_name: str) -> list[dict[str, str]]:
    """Read one CSV file from the data folder as a list of rows."""
    with open(DATA_DIR / file_name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_paid_history() -> PaidHistory:
    """Load the paid claim lines in data/paid_claim_lines.csv."""
    return PaidHistory([line_from_fields(row) for row in read_rows("paid_claim_lines.csv")])


def load_new_claim_lines() -> list[ClaimLine]:
    """Load the sample incoming lines in data/new_claim_lines.csv."""
    return [line_from_fields(row) for row in read_rows("new_claim_lines.csv")]


def load_names(file_name: str, id_column: str) -> dict[str, str]:
    """Load an ID-to-name lookup, for members or providers."""
    return {row[id_column]: row["name"] for row in read_rows(file_name)}
