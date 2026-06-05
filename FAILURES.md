# failures

## false positives
- invoice_id:
- what was flagged:
- why it seems wrong:

## false negatives
- invoice_id:
- what should have been flagged:
- what was missed:

## unclear cases
- invoice_id: INV-1014
- what feels ambiguous: expected file assumed only one issue, but the invoice had both a blank customer vat id and an unknown tax code


case comparison:

invoice_id: INV-1012
expected: ['missing_supplier_vat_id']
actual:   []
match:    False
----------------------------------------
invoice_id: INV-1013
expected: ['missing_customer_vat_id']
actual:   []
match:    False
----------------------------------------
invoice_id: 
expected: ['missing_invoice_id']
actual:   []
match:    False