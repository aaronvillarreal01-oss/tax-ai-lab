# case study – invoice anomaly review workflow

## business problem
invoice review in tax operations is often manual, repetitive, and difficult to prioritize. reviewers need a way to separate high-risk tax issues from lower-risk completeness issues and reduce duplicate review effort.

## approach
i built a python-based workflow that reads invoice data, applies deterministic anomaly checks, generates reviewer-facing comments, assigns severity and issue categories, and groups flagged rows into case-level review outputs.

## dataset
the prototype uses a sample invoice csv containing both clean and suspicious rows, including duplicate ids, vat mismatches, missing vat ids, unknown tax codes, future dates, and missing invoice identifiers.

## rule engine
the first layer is deterministic. it flags anomalies such as duplicate invoice ids, vat mismatches, zero vat on domestic invoices, unusual tax rates, and missing identifiers. this keeps the system explainable and testable.

## review workflow
flagged invoices are turned into a review queue with analyst comments, recommended next steps, severity, and issue category. a second grouped output consolidates related rows into one review case to reduce reviewer noise.

## limitations
the current version uses a small synthetic dataset and does not yet connect to live source systems, invoice schemas, or workflow tools. the ai comment layer is also currently fallback-friendly due to api quota constraints.

## value
this prototype shows how tax controls can move from raw rule hits to reviewer-ready outputs that support triage, explainability, and operational follow-up.