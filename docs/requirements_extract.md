# Claims Intake business requirements: extract

Extract from the Claims Intake business requirements document, version 2.3.
Section 3.4 only. All examples use made-up data.

## 3.4 Duplicate claim line check

### 3.4.1 Purpose

Providers sometimes send the same service more than once: a billing system
resends a batch, or an office resubmits because it has not yet received
payment. Paying each copy costs money and recovery work. Claims Intake must
check each new professional claim line against paid history before it pays.

### 3.4.2 Requirements in scope for this release

| ID | Requirement |
|---|---|
| BR-1 | A new claim line matches a paid claim line when the member, the billing provider, the date of service and the procedure code are the same. |
| BR-2 | Exact duplicate. A new line that matches a paid line and has the same units and the same charge amount is denied. The denial uses claim adjustment reason code 18, "Exact duplicate claim/service", and names the paid claim it duplicates. |
| BR-3 | Suspect duplicate. A new line that matches a paid line but has different units or a different charge amount is pended for a claims examiner to review. |
| BR-4 | Repeat procedures. A new line billed with modifier 76 (repeat procedure by the same physician) or modifier 77 (repeat procedure by another physician) is not a duplicate. It is paid. |

### 3.4.3 Requirements planned for a later release

| ID | Requirement |
|---|---|
| BR-5 | Other modifiers that can show a service is separate, such as 91 (repeat laboratory test), RT and LT (right and left side), 26 and TC (professional and technical part), and 59 (distinct service). |
| BR-6 | Finding and recovering duplicates that were paid before this check existed. |

### 3.4.4 Example

Dana Brooks (member M1001) had an office visit, procedure code 99213, at
Riverside Family Clinic on January 15, 2027. The clinic billed $150.00 and
claim CLM-2027-0001 was paid.

| What arrives next | Result |
|---|---|
| The same visit again, $150.00, under a new claim ID | Denied as an exact duplicate of CLM-2027-0001 |
| The same visit again, $175.00, under a new claim ID | Pended for review |
| An office visit at the same clinic on January 22, 2027 | Paid |

On the same day Dana Brooks also had a chest X-ray, procedure code 71046, at
Oakmont Imaging Center, paid on claim CLM-2027-0002. A second chest X-ray that
day, billed with modifier 76, is paid.
