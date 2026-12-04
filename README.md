# Claims Intake (training sample)

A small sample application used in the Claude Code workshop. All data is made up.

## What the application does

Claims Intake takes in professional claim lines, one service line at a time,
and decides what happens to each one.

| Outcome | Meaning |
|---|---|
| PAY | The line goes on to payment and is added to paid history |
| DENY | The line was processed and will not be paid |
| REJECT | The line is sent back before processing because information is missing or invalid |
| ADJUSTMENT | The line belongs to a replacement or void claim and is passed to adjustment processing |

## Set up

Needs Python 3.10 or later and nothing else. The application and the tests use
only the Python standard library.

On a Mac, use `python3` in place of `python` in every command here.

## Run the tests

    python -m unittest

## Run the screen

    python -m claims_intake.app

It prints the address it is running at. Open http://localhost:8000 in a browser. Stop it with Ctrl+C.
If port 8000 is in use, give another port: `python -m claims_intake.app 8010`.

The screen lists the incoming claim lines in `data/new_claim_lines.csv`. Select
one to see it next to the member's paid claim lines, then process it. Results
are kept in memory: stop and start the screen to go back to the starting data.

## Layout

| Path | What it holds |
|---|---|
| `claims_intake/adjudication.py` | The business rules that decide the outcome of a claim line |
| `claims_intake/validation.py` | The checks that a claim line is complete |
| `claims_intake/history.py` | Paid history: the claim lines already paid |
| `claims_intake/models.py` | The data classes and the outcome names |
| `claims_intake/loader.py` | Reads the CSV files in `data/` |
| `claims_intake/app.py` | The one-page screen |
| `data/` | Paid claim lines, sample new claim lines, and member, provider and procedure names |
| `docs/` | The user story for the next change and the requirements document extract |
| `tests/` | The tests and their shared helpers |

## Data fields

The columns in the claim line files use the fields of the 837P, the standard
electronic format for a professional claim.

| Column | Meaning | Where it is in the 837P |
|---|---|---|
| `claim_id` | The claim number | Loop 2300, CLM01 |
| `line_number` | The service line on the claim | Loop 2400, LX01 |
| `member_id` | The health plan member | Loop 2010BA, NM109 |
| `billing_provider_npi` | National Provider Identifier (NPI) of the provider who bills | Loop 2010AA, NM109 |
| `date_of_service` | The day the service was given | Loop 2400, DTP with qualifier 472 |
| `procedure_code` | The code for the service | Loop 2400, SV101-2 |
| `modifiers` | Up to four two-character additions to the procedure code, separated by spaces | Loop 2400, SV101-3 to SV101-6 |
| `units` | How many units of the service | Loop 2400, SV104 |
| `charge_amount` | The amount billed for the line, in dollars | Loop 2400, SV102 |
| `place_of_service` | Where the service was given, for example 11 for an office | Loop 2400, SV105 |
| `claim_frequency_code` | 1 original, 7 replacement, 8 void | Loop 2300, CLM05-3 |
| `original_claim_id` | For code 7 or 8, the claim being replaced or voided | Loop 2300, REF with qualifier F8 |
