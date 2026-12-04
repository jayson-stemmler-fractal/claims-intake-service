"""Shared test helpers: build claim lines, a paid history and screen calls."""

import io
from datetime import date
from decimal import Decimal
from urllib.parse import urlencode

from claims_intake.app import make_app
from claims_intake.history import PaidHistory
from claims_intake.loader import load_paid_history
from claims_intake.models import ClaimLine


def make_line(**overrides) -> ClaimLine:
    """Build a claim line, with defaults for the fields a test does not care about.

    The default line is for member M1004, who has no paid claim lines.
    """
    fields = dict(
        claim_id="CLM-TEST-0001",
        line_number=1,
        member_id="M1004",
        billing_provider_npi="1900000011",
        date_of_service=date(2027, 1, 20),
        procedure_code="99213",
        modifiers=(),
        units=1,
        charge_amount=Decimal("150.00"),
        place_of_service="11",
        claim_frequency_code="1",
        original_claim_id="",
    )
    fields.update(overrides)
    return ClaimLine(**fields)


def sample_history() -> PaidHistory:
    """A fresh paid history loaded from data/paid_claim_lines.csv."""
    return load_paid_history()


def make_screen(history: PaidHistory | None = None):
    """Return a function that calls the screen without a browser or a running server.

    screen("GET", "/?member=M1001") or screen("POST", "/process", {...})
    returns the page as text.
    """
    app = make_app(history or sample_history())

    def call(method, path, form=None):
        path_only, _, query = path.partition("?")
        body = urlencode(form or {}).encode("utf-8")
        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": path_only,
            "QUERY_STRING": query,
            "CONTENT_LENGTH": str(len(body)),
            "wsgi.input": io.BytesIO(body),
        }
        chunks = app(environ, lambda status, headers: None)
        return b"".join(chunks).decode("utf-8")

    return call
