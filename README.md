# Task001-invoice-tax-control-cockpit – invoice anomaly detection and review workflow

## problem
tax teams often review invoice issues manually, mixing tax logic errors, master data gaps, and document control issues in the same process. this slows review and makes prioritization harder.

## solution
this project applies deterministic invoice checks to identify anomalies, explain why they were flagged, generate reviewer-friendly comments, assign severity and issue categories, and group flagged rows into case-level review outputs.

## outputs
- `outputs/flags.csv` – raw flagged invoices with rule-based explanations
- `outputs/review_queue.csv` – reviewer queue with comments, severity, and recommended next steps
- `outputs/review_cases.csv` – grouped case-level view to reduce noise and support prioritization

## controls implemented
- duplicate invoice id
- vat amount mismatch
- missing supplier vat id
- missing customer vat id
- unknown tax code
- future invoice date
- domestic zero vat suspicious
- negative amount without credit note
- unusually high vat rate
- missing invoice id

## current workflow
1. invoice data is loaded from csv
2. anomalies are flagged using deterministic checks
3. flagged rows receive plain-language explanations
4. reviewer comments and next steps are generated
5. severity and issue categories are assigned
6. flagged rows are grouped into review cases

## next steps
- add control ids for traceability
- add reviewer status tracking
- export to excel with tabs for queue and cases
- connect to workflow/orchestration layer
- extend rules to real invoice schemas and source systems