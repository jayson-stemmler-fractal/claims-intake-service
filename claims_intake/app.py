"""One-page screen for processing incoming claim lines, on Python's built-in web server.

    python -m claims_intake.app          then open http://localhost:8000
    python -m claims_intake.app 8010     to use another port
"""

import sys
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from claims_intake.adjudication import process_claim_line
from claims_intake.history import PaidHistory
from claims_intake.loader import load_names, load_new_claim_lines, load_paid_history
from claims_intake.models import FREQUENCY_CODES, PAY, ClaimLine, Decision

PACKAGE_DIR = Path(__file__).resolve().parent
PAGE = Template((PACKAGE_DIR / "templates" / "page.html").read_text(encoding="utf-8"))
STYLE = (PACKAGE_DIR / "static" / "style.css").read_bytes()
PORT = 8000

Names = dict[str, dict[str, str]]
Decisions = dict[tuple[str, int], Decision]


def line_ref(line: ClaimLine) -> tuple[str, int]:
    """The claim ID and line number that identify a claim line."""
    return (line.claim_id, line.line_number)


def decision_message(line: ClaimLine, decision: Decision) -> str:
    """Say in one line what happened to a claim line that was processed."""
    if decision.outcome == PAY:
        return f"Claim {line.claim_id} line {line.line_number} is paid"
    return decision.reason


def render_status(decision: Decision | None) -> str:
    """Build the status label for a line: its outcome, or 'Not processed'.

    The style sheet has colors for today's outcomes. Any other outcome is shown in amber.
    """
    if decision is None:
        return '<span class="status new">Not processed</span>'
    outcome = escape(decision.outcome)
    return f'<span class="status {outcome.lower()}">{outcome}</span>'


def render_incoming_table(
    incoming: list[ClaimLine], decisions: Decisions, names: Names, selected: ClaimLine | None
) -> str:
    """Build the left-hand table: every incoming claim line and its status."""
    rows = ""
    for line in incoming:
        procedure = names["procedures"].get(line.procedure_code, "")
        modifiers = f" · modifier {' '.join(line.modifiers)}" if line.modifiers else ""
        rows += (
            f'<tr class="{"selected" if line == selected else ""}">'
            f'<td><a href="/?claim={escape(line.claim_id)}&amp;line={line.line_number}">'
            f"{escape(line.claim_id)}</a>"
            f'<span class="small">Member {escape(line.member_id)}</span></td>'
            f"<td>{escape(line.procedure_code)}"
            f'<span class="small">{escape(procedure + modifiers)}</span></td>'
            f"<td>{line.date_of_service.strftime('%m/%d/%Y')}</td>"
            f'<td class="num">{line.charge_amount:,.2f}</td>'
            f"<td>{render_status(decisions.get(line_ref(line)))}</td></tr>"
        )
    return (
        "<table><tr><th>Claim</th><th>Procedure</th><th>Service date</th>"
        f'<th class="num">Charge ($)</th><th>Status</th></tr>{rows}</table>'
    )


def render_field(label: str, value: str, small: str = "") -> str:
    """Build one labeled value in the claim line details."""
    extra = f'<span class="small">{escape(small)}</span>' if small else ""
    return (
        f'<div><div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(value) or "&ndash;"}{extra}</div></div>'
    )


def render_line_panel(line: ClaimLine | None, decisions: Decisions, names: Names) -> str:
    """Build the details of the selected claim line, with its outcome or a Process button."""
    if line is None:
        return '<p class="empty">Select an incoming claim line to see its details.</p>'
    decision = decisions.get(line_ref(line))
    if decision is None:
        action = (
            '<form method="post" action="/process">'
            f'<input type="hidden" name="claim_id" value="{escape(line.claim_id)}">'
            f'<input type="hidden" name="line_number" value="{line.line_number}">'
            '<button type="submit">Process claim line</button></form>'
        )
        banner = ""
    else:
        action = ""
        banner = (
            f'<div class="banner {escape(decision.outcome.lower())}">'
            f"{render_status(decision)}{escape(decision_message(line, decision))}</div>"
        )
    frequency = FREQUENCY_CODES.get(line.claim_frequency_code, "")
    fields = "".join(
        [
            render_field("Member", line.member_id, names["members"].get(line.member_id, "")),
            render_field(
                "Billing provider NPI",
                line.billing_provider_npi,
                names["providers"].get(line.billing_provider_npi, ""),
            ),
            render_field("Date of service", line.date_of_service.strftime("%m/%d/%Y")),
            render_field("Place of service", line.place_of_service),
            render_field(
                "Procedure code",
                line.procedure_code,
                names["procedures"].get(line.procedure_code, ""),
            ),
            render_field("Modifiers", " ".join(line.modifiers)),
            render_field("Units", str(line.units)),
            render_field("Charge amount", f"${line.charge_amount:,.2f}"),
            render_field("Claim frequency code", line.claim_frequency_code, frequency),
            render_field("Original claim ID", line.original_claim_id),
        ]
    )
    return (
        f'<div class="linetop"><span class="id">{escape(line.claim_id)}</span>'
        f"<span>Line {line.line_number}</span>{action}</div>"
        f'<div class="fields">{fields}</div>{banner}'
    )


def render_member_panel(
    history: PaidHistory, names: Names, line: ClaimLine | None, decisions: Decisions
) -> str:
    """Build the table of paid claim lines for the selected line's member."""
    if line is None:
        return ""
    name = names["members"].get(line.member_id, "")
    paid_lines = history.lines_for_member(line.member_id)
    just_paid = decisions.get(line_ref(line), Decision("")).outcome == PAY
    rows = ""
    for paid in paid_lines:
        is_new = just_paid and paid == line
        tag = '<span class="newtag">This line</span>' if is_new else ""
        procedure = names["procedures"].get(paid.procedure_code, "")
        provider = names["providers"].get(paid.billing_provider_npi, "")
        rows += (
            f'<tr class="{"new" if is_new else ""}">'
            f"<td>{escape(paid.claim_id)}{tag}"
            f'<span class="small">Line {paid.line_number}</span></td>'
            f"<td>{paid.date_of_service.strftime('%m/%d/%Y')}</td>"
            f"<td>{escape(paid.procedure_code)}"
            f'<span class="small">{escape(procedure)}</span></td>'
            f"<td>{escape(' '.join(paid.modifiers))}</td>"
            f'<td class="num">{paid.units}</td>'
            f'<td class="num">{paid.charge_amount:,.2f}</td>'
            f"<td>{escape(paid.billing_provider_npi)}"
            f'<span class="small">{escape(provider)}</span></td></tr>'
        )
    count_label = f"{len(paid_lines)} paid line{'' if len(paid_lines) == 1 else 's'}"
    heading = (
        f'<h2 class="gap">Paid claim lines for {escape(name or line.member_id)}'
        f'<span class="count">{count_label}</span></h2>'
        '<p class="hint">Newest date of service first</p>'
    )
    if not rows:
        return heading + '<p class="empty">No paid claim lines for this member.</p>'
    return (
        f"{heading}<table><tr><th>Claim</th><th>Date of service</th><th>Procedure</th>"
        '<th>Modifiers</th><th class="num">Units</th><th class="num">Charge ($)</th>'
        f"<th>Billing provider</th></tr>{rows}</table>"
    )


def make_app(history: PaidHistory, incoming: list[ClaimLine] | None = None):
    """Create the web application around one paid history and one list of incoming lines."""
    incoming = load_new_claim_lines() if incoming is None else incoming
    decisions: Decisions = {}
    names: Names = {
        "members": load_names("members.csv", "member_id"),
        "providers": load_names("providers.csv", "billing_provider_npi"),
        "procedures": load_names("procedures.csv", "procedure_code"),
    }

    def find_line(fields: dict[str, list[str]], id_field: str, number_field: str) -> ClaimLine | None:
        """Find the incoming line named by a claim ID and line number in the request."""
        wanted = (fields.get(id_field, [""])[0], fields.get(number_field, ["1"])[0])
        for line in incoming:
            if (line.claim_id, str(line.line_number)) == wanted:
                return line
        return None

    def process(line: ClaimLine) -> None:
        """Process a line once and keep its decision for the screen."""
        if line_ref(line) not in decisions:
            decisions[line_ref(line)] = process_claim_line(line, history)

    def app(environ, start_response):
        """Handle one request: the page, a processing action or the style sheet."""
        path = environ.get("PATH_INFO", "/")
        method = environ.get("REQUEST_METHOD", "GET")
        if path == "/static/style.css":
            start_response("200 OK", [("Content-Type", "text/css; charset=utf-8")])
            return [STYLE]
        if path not in ("/", "/process", "/process-all"):
            start_response("404 Not Found", [("Content-Type", "text/plain")])
            return [b"Not found"]

        selected = None
        if method == "POST":
            size = int(environ.get("CONTENT_LENGTH") or 0)
            fields = parse_qs(environ["wsgi.input"].read(size).decode("utf-8"))
            if path == "/process-all":
                for line in incoming:
                    process(line)
            else:
                selected = find_line(fields, "claim_id", "line_number")
                if selected:
                    process(selected)
        else:
            query = parse_qs(environ.get("QUERY_STRING", ""))
            selected = find_line(query, "claim", "line")

        html = PAGE.substitute(
            incoming_table=render_incoming_table(incoming, decisions, names, selected),
            line_panel=render_line_panel(selected, decisions, names),
            member_panel=render_member_panel(history, names, selected, decisions),
        )
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [html.encode("utf-8")]

    return app


def main() -> None:
    """Start the screen with the paid history and incoming lines in the data folder."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    app = make_app(load_paid_history())
    try:
        server = make_server("127.0.0.1", port, app)
    except OSError:
        print(
            f"Port {port} is in use. Start with another port, "
            f"for example: python -m claims_intake.app {port + 10}"
        )
        sys.exit(1)
    with server:
        print(f"Claims Intake screen running at http://localhost:{port}  (Ctrl+C to stop)")
        print("Stop and start the screen to go back to the starting data.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
