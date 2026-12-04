# CLM-204: Stop paying duplicate claim lines

| Field | Value |
|---|---|
| Type | User story |
| Epic | Claims payment accuracy |
| Priority | High |
| Reporter | Claims Operations |
| Source | Claims Intake business requirements, section 3.4 (see `requirements_extract.md`) |

## Story

As a claims operations lead, I want Claims Intake to stop paying a claim line
that we have already paid, so that we do not pay providers twice for the same
service and then have to recover the money.

## Background

Claims Intake only checks whether the claim ID and line number were processed
before. When a provider's billing system sends the same service again under a
new claim ID, the line is paid a second time. Last quarter the recovery team
found these by audit, after payment.

## Acceptance criteria

1. A new claim line for the same member, billing provider, date of service and
   procedure code as a paid line, with the same charge, is denied as a duplicate.
2. A line billed with a repeat procedure modifier (76 or 77) is not treated as
   a duplicate.
3. A line that looks like a duplicate but is not an exact match is pended for a
   claims examiner to review.
